import * as fs from 'fs'
import * as readline from 'readline'
import { AnthropicBedrock } from '@anthropic-ai/bedrock-sdk'

import * as app from '../src/lexicons/app'
import {
  KNOWN_PREFERENCE_CODES,
  KNOWN_PREFERENCES,
  PreferenceCode,
  Score,
  isScore,
} from '../src/constants'
import { loadAwsCredentials } from '../src/config'
import { getLogger } from '../src/logging'
import { parseScoreResponse } from '../src/llm-vllm'
import { promptForLikert } from '../src/prompts'
import { summarizePostView } from '../src/summary'
import { runInBatches } from '../src/util'

// Load AWS credentials from .env.aws.anthropic
loadAwsCredentials()

const HAIKU_MODEL = 'us.anthropic.claude-haiku-4-5-20251001-v1:0'

const MAX_POST_CONCURRENCY = 10

const client = new AnthropicBedrock()

function logSampledLlmRecord(
  entry: Record<string, unknown>,
  prefCode: PreferenceCode,
) {
  getLogger(`sampled-haiku-llm-records-${prefCode}.jsonl`).info(entry)
}

const CACHE_DIR = 'cache-sampled-haiku'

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

class SampledScoreCaches {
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
        `${CACHE_DIR}/scores-${prefcode}.tsv`,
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

function loadCaches(): SampledScoreCaches {
  fs.mkdirSync(CACHE_DIR, { recursive: true })

  const caches = new Map<PreferenceCode, Map<string, Promise<Score>>>()

  for (const prefcode of KNOWN_PREFERENCE_CODES) {
    caches.set(
      prefcode,
      loadScoresFromFile(`${CACHE_DIR}/scores-${prefcode}.tsv`),
    )
  }

  return new SampledScoreCaches(caches)
}

async function collectPostViews(
  feedFiles: Set<string>,
): Promise<Map<string, app.bsky.feed.defs.$defs.PostView>> {
  const posts = new Map<string, app.bsky.feed.defs.$defs.PostView>()

  let fileIndex = 0
  for (const feedFile of feedFiles) {
    fileIndex++
    const lines = fs.readFileSync(feedFile, 'utf-8').split('\n')

    for (const line of lines) {
      if (!line.trim()) continue

      const entry = JSON.parse(line)
      const feed = entry.message.hydratedFeed.feed

      for (const item of feed) {
        posts.set(item.post.uri, item.post)
      }
    }

    console.log(`[INFO] Parsed ${feedFile} (${fileIndex}/${feedFiles.size}); `)
  }

  return posts
}

const BEDROCK_MAX_IMAGE_BYTES = 5 * 1024 * 1024

type BedrockImageMediaType =
  | 'image/jpeg'
  | 'image/png'
  | 'image/gif'
  | 'image/webp'

const BEDROCK_SUPPORTED_IMAGE_MEDIA_TYPES: readonly BedrockImageMediaType[] = [
  'image/jpeg',
  'image/png',
  'image/gif',
  'image/webp',
]

function isClaudeSupportedImageFormat(
  mediaType: string,
): mediaType is BedrockImageMediaType {
  return (BEDROCK_SUPPORTED_IMAGE_MEDIA_TYPES as readonly string[]).includes(
    mediaType,
  )
}

async function fetchImageAsBase64(url: string): Promise<{
  type: 'base64'
  media_type: BedrockImageMediaType
  data: string
}> {
  const response = await fetch(url)
  if (!response.ok) {
    throw new Error(`Failed to fetch image ${url}: HTTP ${response.status}`)
  }

  const contentType = response.headers.get('content-type') || ''
  const mediaType = isClaudeSupportedImageFormat(contentType)
    ? contentType
    : new URL(url).pathname.endsWith('.jpg')
      ? 'image/jpeg'
      : undefined
  if (!mediaType) {
    throw new Error(`Unsupported image media type for ${url}: ${contentType}`)
  }

  const data = Buffer.from(await response.arrayBuffer()).toString('base64')
  if (data.length > BEDROCK_MAX_IMAGE_BYTES) {
    throw new Error(
      `Image ${url} is ${data.length} bytes base64-encoded, exceeding Bedrock's ${BEDROCK_MAX_IMAGE_BYTES}-byte limit`,
    )
  }

  return { type: 'base64', media_type: mediaType, data }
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

  const imageSources = await Promise.all(imageUrls.map(fetchImageAsBase64))

  const content: Array<
    | {
        type: 'image'
        source: {
          type: 'base64'
          media_type: BedrockImageMediaType
          data: string
        }
      }
    | { type: 'text'; text: string }
  > = [
    ...imageSources.map((source) => ({ type: 'image' as const, source })),
    { type: 'text', text: prompt },
  ]

  const message = await client.messages.create({
    model: HAIKU_MODEL,
    messages: [{ role: 'user', content }],
    max_tokens: 512,
  })

  logSampledLlmRecord({ uri: post.uri, imageUrls, prompt, message }, prefCode)

  const contentBlock = message.content[0]
  const responseText = contentBlock?.type === 'text' ? contentBlock.text : ''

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
      'Usage: ts-node scripts/score-sampled-posts-with-haiku.ts <uri-preference-pairs.tsv> <feed-file.jsonl> [more-feed-files.jsonl ...]',
    )
    console.error(
      'Example: ts-node scripts/score-sampled-posts-with-haiku.ts data/annotate-phase3/epoch72-12prefs-uris.tsv data/phase3/0-raw/feeds-bot3-*.jsonl',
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

  const caches = loadCaches()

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
