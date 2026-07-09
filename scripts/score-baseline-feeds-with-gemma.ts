import * as fs from 'fs'
import OpenAI from 'openai'

import * as app from '../src/lexicons/app'
import {
  KNOWN_PREFERENCE_CODES,
  KNOWN_PREFERENCES,
  PreferenceCode,
  Score,
  isScore,
} from '../src/constants'
import { getLogger } from '../src/logging'
import { parseScoreResponse } from '../src/llm-vllm'
import { promptForLikert } from '../src/prompts'
import { summarizePostView } from '../src/summary'
import { runInBatches } from '../src/util'

const GEMMA_MODEL = 'google/gemma-4-31B-it'
const MAX_POST_CONCURRENCY = 100

const gemma = new OpenAI({
  baseURL: 'http://localhost:8000/v1',
  apiKey: 'EMPTY',
})

function logBaselineLlmRecord(
  entry: Record<string, unknown>,
  prefCode: PreferenceCode,
) {
  getLogger(`baseline-llm-records-${prefCode}.jsonl`).info(entry)
}

const LIVE_CACHE_DIR = 'cache'
const BASELINE_CACHE_DIR = 'cache-baseline'

function loadScoresFromFile(path: string): Map<string, Promise<Score>> {
  const cache = new Map<string, Promise<Score>>()

  if (!fs.existsSync(path)) return cache

  for (const line of fs.readFileSync(path, 'utf-8').split('\n')) {
    if (!line.trim()) continue

    const [uri, scoreStr] = line.split('\t')
    const score = Number(scoreStr)

    if (!uri || !isScore(score)) {
      console.warn(`[WARN] Bad cache line in ${path}, skipping line ${line}`)
      continue
    }

    cache.set(uri, Promise.resolve(score))
  }

  return cache
}

class BaselineScoreCaches {
  private caches: Map<PreferenceCode, Map<string, Promise<Score>>>

  constructor(caches: Map<PreferenceCode, Map<string, Promise<Score>>>) {
    this.caches = caches
  }

  async getOrCompute(
    prefcode: PreferenceCode,
    uri: string,
    compute: () => Promise<Score>,
  ): Promise<Score> {
    const cache = this.caches.get(prefcode)!
    const cached = cache.get(uri)
    if (cached !== undefined) {
      console.debug(`[DEBUG] Cache HIT for ${uri} (${prefcode})`)
      return cached
    }

    console.debug(`[DEBUG] Cache MISS for ${uri} (${prefcode}), scoring...`)

    const scoring = compute().then((score) => {
      fs.appendFileSync(
        `${BASELINE_CACHE_DIR}/scores-${prefcode}.tsv`,
        `${uri}\t${score}\n`,
      )
      console.debug(`[DEBUG] Scored ${uri} for ${prefcode}: ${score}`)
      return score
    })

    cache.set(uri, scoring)
    scoring.catch(() => cache.delete(uri))

    return scoring
  }
}

function loadCachesFromLiveThenBaseline(): BaselineScoreCaches {
  fs.mkdirSync(BASELINE_CACHE_DIR, { recursive: true })

  const caches = new Map<PreferenceCode, Map<string, Promise<Score>>>()

  for (const prefcode of KNOWN_PREFERENCE_CODES) {
    const liveScores = loadScoresFromFile(
      `${LIVE_CACHE_DIR}/scores-${prefcode}.tsv`,
    )
    const baselineScores = loadScoresFromFile(
      `${BASELINE_CACHE_DIR}/scores-${prefcode}.tsv`,
    )

    caches.set(prefcode, new Map([...liveScores, ...baselineScores]))
  }

  return new BaselineScoreCaches(caches)
}

async function collectPostViews(
  feedFiles: Set<string>,
): Promise<Map<string, app.bsky.feed.defs.$defs.PostView>> {
  const posts = new Map<string, app.bsky.feed.defs.$defs.PostView>()

  for (const feedFile of feedFiles) {
    const lines = fs.readFileSync(feedFile, 'utf-8').split('\n')

    for (const line of lines) {
      if (!line.trim()) continue

      const entry = JSON.parse(line)
      const feed = entry.message.hydratedFeed.feed

      for (const item of feed) {
        posts.set(item.post.uri, item.post)
      }
    }
  }

  return posts
}

async function scorePostByPreference(
  post: app.bsky.feed.defs.$defs.PostView,
  prefCode: PreferenceCode,
): Promise<Score> {
  const { summary, imageUrls } = summarizePostView(post)
  const prompt = promptForLikert(
    KNOWN_PREFERENCES[prefCode],
    JSON.stringify(summary),
    imageUrls.length,
  )

  const content: OpenAI.Chat.Completions.ChatCompletionContentPart[] = [
    ...imageUrls.map(
      (url) => ({ type: 'image_url', image_url: { url } }) as const,
    ),
    { type: 'text', text: prompt },
  ]

  const completion = await gemma.chat.completions.create({
    model: GEMMA_MODEL,
    messages: [{ role: 'user', content }],
    max_tokens: 512,
    seed: 42,
    temperature: 1.0,
    top_p: 0.95,
    ...({ top_k: 64 } as object),
  })

  logBaselineLlmRecord(
    { uri: post.uri, imageUrls, prompt, completion },
    prefCode,
  )

  const responseText = completion.choices[0]?.message?.content || ''
  return parseScoreResponse(responseText)
}

function parseArgs(): Set<string> {
  const feedFiles = new Set(process.argv.slice(2))

  if (feedFiles.size === 0) {
    console.error(
      'Usage: ts-node scripts/score-baseline-feeds-with-gemma.ts <feed-file.jsonl> [more-feed-files.jsonl ...]',
    )
    console.error(
      'Example: ts-node scripts/score-baseline-feeds-with-gemma.ts data/phase3/0-raw/feeds-public.jsonl data/phase3/0-raw/feeds-bot3-0-0-0.taipei.hsuanyuchou.net.jsonl',
    )
    process.exit(1)
  }

  return feedFiles
}

async function main() {
  const feedFiles = parseArgs()
  console.log(`[INFO] Scoring ${feedFiles.size} unique baseline feed files:`)
  for (const f of feedFiles) console.log(`  - ${f}`)

  const posts = await collectPostViews(feedFiles)
  console.log(`[INFO] Found ${posts.size} unique postViews`)

  const caches = loadCachesFromLiveThenBaseline()

  for (const prefCode of KNOWN_PREFERENCE_CODES) {
    console.log(`[INFO] Scoring against preference ${prefCode}...`)
    await runInBatches(
      [...posts.entries()],
      MAX_POST_CONCURRENCY,
      async ([uri, post]) => {
        try {
          await caches.getOrCompute(prefCode, uri, () =>
            scorePostByPreference(post, prefCode),
          )
        } catch (error) {
          console.error(`[ERROR] Failed scoring ${uri} for ${prefCode}:`, error)
        }
      },
    )
    console.log(`[INFO] Done scoring against preference ${prefCode}`)
  }
}

main().catch((error) => {
  console.error('Fatal error:', error)
  process.exitCode = 1
})
