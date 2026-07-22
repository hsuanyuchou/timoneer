import * as fs from 'fs'
import * as readline from 'readline'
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

function logOutGroupLlmRecord(
  entry: Record<string, unknown>,
  prefCode: PreferenceCode,
) {
  getLogger(`outgroup-llm-records-${prefCode}.jsonl`).info(entry)
}

const LIVE_CACHE_DIR = 'cache'
const OUTGROUP_CACHE_DIR = 'cache-outgroup'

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

class OutGroupScoreCaches {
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
        `${OUTGROUP_CACHE_DIR}/scores-${prefcode}.tsv`,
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

function loadCachesFromLiveThenOutGroup(): OutGroupScoreCaches {
  fs.mkdirSync(OUTGROUP_CACHE_DIR, { recursive: true })

  const caches = new Map<PreferenceCode, Map<string, Promise<Score>>>()

  for (const prefcode of KNOWN_PREFERENCE_CODES) {
    const liveScores = loadScoresFromFile(
      `${LIVE_CACHE_DIR}/scores-${prefcode}.tsv`,
    )
    const outGroupScores = loadScoresFromFile(
      `${OUTGROUP_CACHE_DIR}/scores-${prefcode}.tsv`,
    )

    caches.set(prefcode, new Map([...liveScores, ...outGroupScores]))
  }

  return new OutGroupScoreCaches(caches)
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

  logOutGroupLlmRecord(
    { uri: post.uri, imageUrls, prompt, completion },
    prefCode,
  )

  const responseText = completion.choices[0]?.message?.content || ''
  return parseScoreResponse(responseText)
}

async function loadAnnotationPairs(
  path: string,
): Promise<{ uri: string; prefcode: PreferenceCode }[]> {
  const pairs: { uri: string; prefcode: PreferenceCode }[] = []

  const rl = readline.createInterface({
    input: fs.createReadStream(path),
    crlfDelay: Infinity,
  })

  let isHeader = true
  for await (const line of rl) {
    if (isHeader) {
      isHeader = false
      continue
    }
    if (!line.trim()) continue

    const [uri, prefcode] = line.split('\t')
    if (!uri || !prefcode) {
      throw new Error(`Bad line in ${path}: ${line}`)
    }
    if (!(KNOWN_PREFERENCE_CODES as readonly string[]).includes(prefcode)) {
      throw new Error(`Bad prefcode in ${path}: ${line}`)
    }

    pairs.push({ uri, prefcode: prefcode as PreferenceCode })
  }

  return pairs
}

function parseArgs(): { annotationTsv: string; feedFiles: Set<string> } {
  const [annotationTsv, ...feedFileArgs] = process.argv.slice(2)
  const feedFiles = new Set(feedFileArgs)

  if (!annotationTsv || feedFiles.size === 0) {
    console.error(
      'Usage: ts-node scripts/score-out-group-posts-with-gemma.ts <uri-preference-pairs.tsv> <feed-file.jsonl> [more-feed-files.jsonl ...]',
    )
    console.error(
      'Example: ts-node scripts/score-out-group-posts-with-gemma.ts data/annotate-phase3/epoch72-12prefs-uris.tsv data/phase3/0-raw/feeds-bot3-*.jsonl',
    )
    process.exit(1)
  }

  return { annotationTsv, feedFiles }
}

async function main() {
  const { annotationTsv, feedFiles } = parseArgs()

  const pairs = await loadAnnotationPairs(annotationTsv)
  console.log(`[INFO] Loaded ${pairs.length} (uri, preference) pairs`)

  const posts = await collectPostViews(feedFiles)
  console.log(`[INFO] Found ${posts.size} unique postViews`)

  const caches = loadCachesFromLiveThenOutGroup()

  await runInBatches(pairs, MAX_POST_CONCURRENCY, async ({ uri, prefcode }) => {
    const post = posts.get(uri)
    if (!post) {
      console.error(`[ERROR] No postView found for ${uri}, skipping`)
      return
    }

    try {
      await caches.getOrCompute(prefcode, uri, () =>
        scorePostByPreference(post, prefcode),
      )
    } catch (error) {
      console.error(`[ERROR] Failed scoring ${uri} for ${prefcode}:`, error)
    }
  })

  console.log('[INFO] Done')
}

main().catch((error) => {
  console.error('Fatal error:', error)
  process.exitCode = 1
})
