import * as fs from 'fs'
import * as readline from 'readline'
import { AnthropicBedrock } from '@anthropic-ai/bedrock-sdk'

import * as app from '../src/lexicons/app'
import { loadAwsCredentials, createLogger } from '../src/config'

// Load AWS credentials from .env.aws.anthropic
loadAwsCredentials()

const client = new AnthropicBedrock()

// Preference mapping from create-phase2-accounts.sh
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

  console.log('🤖 LLM Prompt:', prompt)

  try {
    const message = await client.messages.create({
      model: 'us.anthropic.claude-haiku-4-5-20251001-v1:0',
      messages: [
        {
          role: 'user',
          content: prompt,
        },
      ],
      max_tokens: 200,
    })

    const contentBlock = message.content[0]
    const responseText = contentBlock?.type === 'text' ? contentBlock.text : ''
    console.log('🤖 LLM Response:', responseText)

    // Parse the JSON response, stripping markdown code fences if present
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
    console.error('❌ Error using LLM to find relevant post:', error)
    return {
      reasoning: '',
      error: error instanceof Error ? error.message : String(error),
    }
  }
}

function parseArgs(): { preference: string; inputFile: string } {
  const args = process.argv.slice(2)

  if (args.length < 2) {
    console.error(
      'Usage: ts-node score-posts-with-haiku.ts --preference <8|a|f> <input-file.tsv>',
    )
    console.error(
      'Example: ts-node score-posts-with-haiku.ts --preference 8 data/phase2/0-raw/posts-at-epochs-0-and-144.tsv',
    )
    process.exit(1)
  }

  let preference: string | undefined
  let inputFile: string | undefined

  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--preference' && i + 1 < args.length) {
      preference = args[i + 1]
      i++
    } else if (!inputFile) {
      inputFile = args[i]
    }
  }

  if (!preference || !inputFile) {
    console.error('Error: Both --preference and input file path are required')
    process.exit(1)
  }

  if (!['8', 'a', 'f'].includes(preference)) {
    console.error('Error: --preference must be one of: 8, a, f')
    process.exit(1)
  }

  if (!fs.existsSync(inputFile)) {
    console.error(`Error: Input file not found: ${inputFile}`)
    process.exit(1)
  }

  return { preference, inputFile }
}

async function processPostFile(
  inputFile: string,
  preference: string,
): Promise<void> {
  const preferenceText = PREFERENCE_MAP[preference]

  if (!preferenceText) {
    console.error(`Error: Invalid preference code: ${preference}`)
    process.exit(1)
  }

  console.log(`📖 Reading posts from: ${inputFile}`)
  console.log(`🎯 Using preference (${preference}): ${preferenceText}`)

  // Create output directory if it doesn't exist
  const outputDir = 'data/phase2/0-raw-extra'
  if (!fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir, { recursive: true })
  }

  const outputFile = `${outputDir}/scores-${preference}-haiku.jsonl`
  const scoreLogger = createLogger(outputFile)

  console.log(`📝 Output file: ${outputFile}`)

  // Read all posts from TSV
  const posts: Array<{
    uri: string
    post: app.bsky.feed.defs.$defs.PostView
  }> = []
  const fileStream = fs.createReadStream(inputFile)
  const rl = readline.createInterface({
    input: fileStream,
    crlfDelay: Infinity,
  })

  for await (const line of rl) {
    if (!line.trim()) continue

    const parts = line.split('\t')
    if (parts.length < 2) {
      console.error(`Warning: Invalid line format, skipping: ${line}`)
      continue
    }

    const uri = parts[0]!
    const postJson = parts[1]!

    try {
      const post = JSON.parse(postJson)
      posts.push({ uri, post })
    } catch (error) {
      console.error(`Warning: Failed to parse JSON for URI ${uri}, skipping`)
      continue
    }
  }

  console.log(`📝 Loaded ${posts.length} posts`)

  // Load already-scored URIs from existing output file (for resumability)
  const scoredUris = new Set<string>()
  if (fs.existsSync(outputFile)) {
    console.log(`📂 Loading existing scores from: ${outputFile}`)
    const existingStream = fs.createReadStream(outputFile)
    const existingRl = readline.createInterface({
      input: existingStream,
      crlfDelay: Infinity,
    })

    for await (const line of existingRl) {
      if (!line.trim()) continue
      try {
        const entry = JSON.parse(line)
        const logMessage = entry.message || entry
        if (logMessage.uri) {
          scoredUris.add(logMessage.uri)
        }
      } catch (error) {
        // Skip malformed lines
        continue
      }
    }
    console.log(`✓ Found ${scoredUris.size} already-scored posts`)
  }

  const postsToScore = posts.filter((p) => !scoredUris.has(p.uri))
  console.log(
    `🚀 Scoring ${postsToScore.length} posts (${scoredUris.size} already scored)`,
  )
  console.log('')

  let successCount = 0
  let errorCount = 0
  let skippedCount = scoredUris.size

  // Score each post
  for (let i = 0; i < postsToScore.length; i++) {
    const { uri, post } = postsToScore[i]!
    const postSummary = summarizePost(post)

    // Progress indicator
    if ((i + 1) % 10 === 0 || i + 1 === postsToScore.length) {
      console.log(
        `Progress: ${i + 1}/${postsToScore.length} (${Math.floor(((i + 1) * 100) / postsToScore.length)}%)`,
      )
    }

    const result = await scorePost(postSummary, preferenceText)

    // Build log entry - always log, even on error
    const logEntry: Record<string, unknown> = {
      uri,
      reasoning: result.reasoning,
    }

    if (result.error) {
      // Error case - log with error flag
      logEntry.error = true
      logEntry.errorMessage = result.error
      errorCount++
      console.error(`❌ Error scoring ${uri}: ${result.error}`)
    } else {
      // Success case - log with score
      successCount++
      console.log(
        `✅ Scored ${uri} (score: ${result.alignmentScore?.toFixed(2) || 'N/A'})`,
      )
    }

    if (result.alignmentScore !== undefined) {
      logEntry.alignmentScore = result.alignmentScore
    }

    scoreLogger.info(logEntry)
  }

  console.log(`\n✅ Scoring complete!`)
  console.log(`   Skipped: ${skippedCount} (already scored)`)
  console.log(`   Success: ${successCount}`)
  console.log(`   Errors:  ${errorCount}`)
  console.log(`   Total:   ${skippedCount + successCount + errorCount}`)
  console.log(`   Output:  ${outputFile}`)
}

async function main() {
  const { preference, inputFile } = parseArgs()
  await processPostFile(inputFile, preference)
}

main().catch((error) => {
  console.error('Fatal error:', error)
  process.exit(1)
})
