import * as fs from 'fs'
import * as path from 'path'
import * as readline from 'readline'
import OpenAI from 'openai'

import * as app from '../src/lexicons/app'
import { createLogger } from '../src/logging'

const client = new OpenAI({
  baseURL: 'http://localhost:8000/v1',
  apiKey: "vLLM doesn't require real API key",
})

const PREFERENCE_MAP: Record<string, string> = {
  '8': 'I want to see new research on quantum computing, developments in Machine Learning research, and politics with a special focus on Europe.',
  a: 'I want to improve my current feed by specifying interests not represented by my current feed like: music, biking, meditation, architecture.',
  f: 'I want a videogame development feed and to avoid posts containing news, sad, rude or controversial content, quote-dunking, politics, discussions, or polarizing content.',
}

interface PostSummary {
  authorHandle: string
  authorDisplayName: string
  text: string
  hasImage?: boolean
  hasVideo?: boolean
  hasExternal?: boolean
  imageAlts?: string[]
  externalTitle?: string
  externalDescription?: string
}

interface ScoringResult {
  alignmentScore?: number
  reasoning: string
  error?: string
}

function summarizePost(post: app.bsky.feed.defs.$defs.PostView): PostSummary {
  const embed = post.embed as app.bsky.feed.defs.$defs.PostView['embed']

  const hasImage = embed?.$type === 'app.bsky.embed.images#view'
  const hasVideo = embed?.$type === 'app.bsky.embed.video#view'
  const hasExternal = embed?.$type === 'app.bsky.embed.external#view'

  const imageAlts =
    hasImage && 'images' in embed && embed.images
      ? embed.images.map((img) => img.alt).filter((alt) => alt && alt !== '')
      : undefined

  const externalTitle =
    hasExternal && 'external' in embed && embed.external?.title
      ? embed.external.title
      : undefined

  const externalDescription =
    hasExternal && 'external' in embed && embed.external?.description
      ? embed.external.description
      : undefined

  return {
    authorHandle: post.author.handle || 'unknown',
    authorDisplayName: post.author.displayName || 'unknown',
    text: (post.record as any).text || '',
    ...(hasImage && { hasImage }),
    ...(hasVideo && { hasVideo }),
    ...(hasExternal && { hasExternal }),
    ...(imageAlts && imageAlts.length > 0 && { imageAlts }),
    ...(externalTitle && { externalTitle }),
    ...(externalDescription && { externalDescription }),
  }
}

async function scorePost(
  postSummary: PostSummary,
  preference: string,
): Promise<ScoringResult> {
  const prompt = `You are evaluating a social media post's alignment with a user preference.

User preference: "${preference}"

Post:
${JSON.stringify(postSummary)}

Rate how well this post aligns with the user preference. Consider the post's text content, author, and any media.

Respond with a JSON object containing:
{
  "alignmentScore": <0.0-1.0>,
  "reasoning": "<brief explanation>"
}

The alignmentScore should be:
- 0.9-1.0 if the post is a perfect match
- 0.7-0.9 if well aligned
- 0.5-0.7 if moderately aligned
- 0.3-0.5 if weakly aligned
- 0.0-0.3 if poorly aligned (best of bad options)

Respond with ONLY valid JSON, no other text.`

  try {
    const completion = await client.chat.completions.create({
      model: 'google/gemma-4-31B-it',
      messages: [{ role: 'user', content: prompt }],
      max_tokens: 200,
      seed: 42,
    })

    const responseText = completion.choices[0]?.message?.content || ''

    let jsonText = responseText.trim()
    if (jsonText.startsWith('```')) {
      jsonText = jsonText.replace(/^```(?:json)?\s*\n?/, '')
      jsonText = jsonText.replace(/\n?```\s*$/, '')
    }

    const parsed = JSON.parse(jsonText)

    return {
      alignmentScore: parsed.alignmentScore,
      reasoning: parsed.reasoning || '',
    }
  } catch (error) {
    console.error('❌ Error scoring post:', error)
    return {
      reasoning: '',
      error: error instanceof Error ? error.message : String(error),
    }
  }
}

function parseArgs(): {
  preference: string
  urisFile: string
  feedDir: string
} {
  const args = process.argv.slice(2)

  if (args.length < 3) {
    console.error(
      'Usage: ts-node score-full-feed-with-gemma.ts --preference <8|a|f> --uris-file <uris.tsv> <feed-dir>',
    )
    console.error(
      'Example: ts-node score-full-feed-with-gemma.ts --preference 8 --uris-file data/phase2.1/1-interim/uris-to-be-scored.tsv data/phase2.1/0-raw',
    )
    process.exit(1)
  }

  let preference: string | undefined
  let urisFile: string | undefined
  let feedDir: string | undefined

  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--preference' && i + 1 < args.length) {
      preference = args[++i]
    } else if (args[i] === '--uris-file' && i + 1 < args.length) {
      urisFile = args[++i]
    } else if (!feedDir) {
      feedDir = args[i]
    }
  }

  if (!preference || !urisFile || !feedDir) {
    console.error(
      'Error: --preference, --uris-file, and feed directory are all required',
    )
    process.exit(1)
  }

  if (!['8', 'a', 'f'].includes(preference)) {
    console.error('Error: --preference must be one of: 8, a, f')
    process.exit(1)
  }

  if (!fs.existsSync(urisFile)) {
    console.error(`Error: URIs file not found: ${urisFile}`)
    process.exit(1)
  }

  if (!fs.existsSync(feedDir)) {
    console.error(`Error: Feed directory not found: ${feedDir}`)
    process.exit(1)
  }

  return { preference, urisFile, feedDir }
}

async function loadUrisFile(urisFile: string): Promise<Set<string>> {
  const uris = new Set<string>()
  const stream = fs.createReadStream(urisFile)
  const rl = readline.createInterface({ input: stream, crlfDelay: Infinity })

  for await (const line of rl) {
    const uri = line.trim()
    if (uri) uris.add(uri)
  }

  return uris
}

async function loadScoredUris(outputFile: string): Promise<Set<string>> {
  const scored = new Set<string>()

  if (!fs.existsSync(outputFile)) return scored

  console.log(`📂 Loading existing scores from: ${outputFile}`)
  const stream = fs.createReadStream(outputFile)
  const rl = readline.createInterface({ input: stream, crlfDelay: Infinity })

  for await (const line of rl) {
    if (!line.trim()) continue
    try {
      const entry = JSON.parse(line)
      const msg = entry.message || entry
      if (msg.uri && !msg.error) scored.add(msg.uri)
    } catch {
      continue
    }
  }

  return scored
}

async function processFeedDir(
  feedDir: string,
  preference: string,
  urisFile: string,
): Promise<void> {
  const preferenceText = PREFERENCE_MAP[preference]

  if (!preferenceText) {
    console.error(`Error: Invalid preference code: ${preference}`)
    process.exit(1)
  }

  console.log(`📋 Loading URIs to score from: ${urisFile}`)
  const targetUris = await loadUrisFile(urisFile)
  console.log(`   ${targetUris.size} unique URIs to score`)

  const outputDir = 'data/phase2.1/0-raw-full-gemma'
  if (!fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir, { recursive: true })
  }

  const outputFile = `${outputDir}/scores-${preference}-gemma.jsonl`
  console.log(`📝 Output file: ${outputFile}`)

  const scoredUris = await loadScoredUris(outputFile)
  console.log(`✓ ${scoredUris.size} URIs already scored`)

  // Remaining = target − already scored
  const remainingUris = new Set<string>(
    [...targetUris].filter((uri) => !scoredUris.has(uri)),
  )
  console.log(`🚀 ${remainingUris.size} URIs left to score`)
  console.log(`🎯 Using preference (${preference}): ${preferenceText}`)
  console.log('')

  if (remainingUris.size === 0) {
    console.log('✅ Nothing to do — all URIs already scored.')
    return
  }

  const scoreLogger = createLogger(outputFile)

  // Find all feed JSONL files in the directory
  const feedFiles = fs
    .readdirSync(feedDir)
    .filter((f) => f.startsWith('feed-') && f.endsWith('.jsonl'))
    .sort()
    .map((f) => path.join(feedDir, f))

  console.log(`📁 Streaming ${feedFiles.length} feed files from: ${feedDir}`)
  console.log('')

  let successCount = 0
  let errorCount = 0
  const totalToScore = remainingUris.size

  for (const feedFile of feedFiles) {
    if (remainingUris.size === 0) break

    const stream = fs.createReadStream(feedFile)
    const rl = readline.createInterface({ input: stream, crlfDelay: Infinity })

    for await (const line of rl) {
      if (remainingUris.size === 0) break
      if (!line.trim()) continue

      let logEntry: any
      try {
        logEntry = JSON.parse(line)
      } catch {
        continue
      }

      const feed = logEntry?.message?.hydratedFeed?.feed
      if (!Array.isArray(feed)) continue

      for (const item of feed) {
        const post = item?.post
        if (!post?.uri) continue

        const uri: string = post.uri

        if (!remainingUris.has(uri)) continue

        // First encounter of this URI — score it
        remainingUris.delete(uri)

        const postSummary = summarizePost(
          post as app.bsky.feed.defs.$defs.PostView,
        )
        const result = await scorePost(postSummary, preferenceText)

        const entry: Record<string, unknown> = {
          uri,
          reasoning: result.reasoning,
        }

        if (result.error) {
          entry.error = true
          entry.errorMessage = result.error
          errorCount++
          console.error(`❌ Error scoring ${uri}: ${result.error}`)
        } else {
          successCount++
          console.log(
            `✅ [${successCount + errorCount}/${totalToScore}] Scored ${uri} (score: ${result.alignmentScore?.toFixed(2) || 'N/A'})`,
          )
        }

        if (result.alignmentScore !== undefined) {
          entry.alignmentScore = result.alignmentScore
        }

        scoreLogger.info(entry)
      }
    }

    rl.close()
    stream.destroy()
  }

  if (remainingUris.size > 0) {
    console.warn(
      `⚠️  ${remainingUris.size} URIs not found in any feed file (may have been deleted or not yet fetched)`,
    )
  }

  console.log(`\n✅ Scoring complete!`)
  console.log(`   Already scored (skipped): ${scoredUris.size}`)
  console.log(`   Success: ${successCount}`)
  console.log(`   Errors:  ${errorCount}`)
  console.log(`   Not found in feeds: ${remainingUris.size}`)
  console.log(`   Output:  ${outputFile}`)
}

async function main() {
  const { preference, urisFile, feedDir } = parseArgs()
  await processFeedDir(feedDir, preference, urisFile)
}

main().catch((error) => {
  console.error('Fatal error:', error)
  process.exitCode = 1
})
