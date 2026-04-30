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
  index: number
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

interface LLMRecommendation {
  postIndex: number
  postUri?: string
  alignmentScore?: number
  reasoning: string
  error?: string
  rawResponse?: string
}

function summarizePosts(
  feedViewPosts: app.bsky.feed.defs.$defs.FeedViewPost[],
): PostSummary[] {
  return feedViewPosts.map((item, index) => {
    const post = item.post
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
      index,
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
  })
}

async function findMostRelevantPost(
  feedViewPosts: app.bsky.feed.defs.$defs.FeedViewPost[],
  preference: string,
): Promise<LLMRecommendation> {
  const summaries = summarizePosts(feedViewPosts)

  const postsDescription = summaries.map((p) => JSON.stringify(p)).join('\n\n')

  const prompt = `You are analyzing a social media feed to find the post most aligned with the user preference: "${preference}".

Here are the posts:

${postsDescription}

Find the ONE post that is MOST aligned with the user preference "${preference}". Consider the post's text content, author, and any media.

Respond with a JSON object containing:
{
  "postIndex": <number>,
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
    const postIndex = parsed.postIndex

    // Validate postIndex but don't throw - return error result instead
    if (
      typeof postIndex !== 'number' ||
      postIndex < 0 ||
      postIndex >= feedViewPosts.length
    ) {
      return {
        postIndex: typeof postIndex === 'number' ? postIndex : -1,
        reasoning: parsed.reasoning || 'Invalid index returned by LLM',
        alignmentScore:
          typeof parsed.alignmentScore === 'number'
            ? parsed.alignmentScore
            : undefined,
        error: `Invalid post index: ${postIndex} (valid range: 0-${feedViewPosts.length - 1})`,
        rawResponse: responseText,
      }
    }

    const targetPost = feedViewPosts[postIndex]
    if (!targetPost) {
      return {
        postIndex: postIndex,
        reasoning: parsed.reasoning || 'Post not found at index',
        alignmentScore:
          typeof parsed.alignmentScore === 'number'
            ? parsed.alignmentScore
            : undefined,
        error: `No post found at index ${postIndex}`,
        rawResponse: responseText,
      }
    }

    return {
      postIndex: postIndex,
      postUri: targetPost.post.uri,
      reasoning: parsed.reasoning || 'Selected by LLM as most aligned',
      alignmentScore:
        typeof parsed.alignmentScore === 'number'
          ? parsed.alignmentScore
          : undefined,
    }
  } catch (error) {
    console.error('❌ Error using LLM to find relevant post:', error)
    return {
      postIndex: -1,
      reasoning: 'LLM API error or parse failure',
      error: error instanceof Error ? error.message : String(error),
    }
  }
}

function parseArgs(): { preference: string; feedFile: string } {
  const args = process.argv.slice(2)

  if (args.length < 2) {
    console.error(
      'Usage: ts-node score-feeds-with-haiku.ts --preference <8|a|f> <feed-file.jsonl>',
    )
    console.error(
      'Example: ts-node score-feeds-with-haiku.ts --preference 8 data/phase2/0-raw/feed-bot-0-0-0.taipei.hsuanyuchou.net.jsonl',
    )
    process.exit(1)
  }

  let preference: string | undefined
  let feedFile: string | undefined

  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--preference' && i + 1 < args.length) {
      preference = args[i + 1]
      i++
    } else if (!feedFile) {
      feedFile = args[i]
    }
  }

  if (!preference || !feedFile) {
    console.error('Error: Both --preference and feed file path are required')
    process.exit(1)
  }

  if (!['8', 'a', 'f'].includes(preference)) {
    console.error('Error: --preference must be one of: 8, a, f')
    process.exit(1)
  }

  if (!fs.existsSync(feedFile)) {
    console.error(`Error: Feed file not found: ${feedFile}`)
    process.exit(1)
  }

  return { preference, feedFile }
}

async function processFeedFile(
  feedFile: string,
  preference: string,
): Promise<void> {
  const preferenceText = PREFERENCE_MAP[preference]

  if (!preferenceText) {
    console.error(`Error: Invalid preference code: ${preference}`)
    process.exit(1)
  }

  console.log(`📖 Reading feed file: ${feedFile}`)
  console.log(`🎯 Using preference (${preference}): ${preferenceText}`)

  // Extract handle or "public" from feed filename
  // Format: feed-{handle}.jsonl or feed-public.jsonl
  const filenameMatch = feedFile.match(/feed-(.+?)\.jsonl$/)
  if (!filenameMatch) {
    console.error(`Error: Could not parse handle from filename: ${feedFile}`)
    process.exit(1)
  }
  const handle = filenameMatch[1]

  // Create output directory if it doesn't exist
  const outputDir = 'data/phase2/0-raw-extra'
  if (!fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir, { recursive: true })
  }

  const outputFile = `${outputDir}/interaction-${handle}-${preference}-haiku.jsonl`
  const interactionLogger = createLogger(outputFile)

  console.log(`📝 Output file: ${outputFile}`)

  const fileStream = fs.createReadStream(feedFile)
  const rl = readline.createInterface({
    input: fileStream,
    crlfDelay: Infinity,
  })

  let lineNumber = 0
  let successCount = 0
  let errorCount = 0

  for await (const line of rl) {
    lineNumber++

    if (!line.trim()) {
      continue
    }

    try {
      const logEntry = JSON.parse(line)

      if (
        !logEntry.message?.hydratedFeed?.feed ||
        !Array.isArray(logEntry.message.hydratedFeed.feed)
      ) {
        console.error(
          `⚠️ Line ${lineNumber}: Missing or invalid hydratedFeed.feed, skipping`,
        )
        errorCount++
        continue
      }

      const feed = logEntry.message.hydratedFeed.feed

      if (feed.length === 0) {
        console.log(`⚠️ Line ${lineNumber}: Empty feed, skipping`)
        errorCount++
        continue
      }

      console.log(
        `\n🔄 Processing line ${lineNumber} (${feed.length} posts)...`,
      )

      // Extract FeedViewPost array
      const feedViewPosts: app.bsky.feed.defs.$defs.FeedViewPost[] = feed

      const result = await findMostRelevantPost(feedViewPosts, preferenceText)

      // Build log entry - always log, even on error
      const interactionLogEntry: Record<string, unknown> = {
        event: 'net.hsuanyuchou#Haiku',
        postIndex: result.postIndex,
        reasoning: result.reasoning,
      }

      if (result.error) {
        // Error case - log with error flag
        interactionLogEntry.error = true
        interactionLogEntry.errorMessage = result.error
        if (result.rawResponse) {
          interactionLogEntry.rawResponse = result.rawResponse
        }
        // Try to get reqId from first post if available
        const firstPost = feed[0]
        if (firstPost) {
          interactionLogEntry.reqId = firstPost.reqId
        }
        errorCount++
        console.error(
          `❌ Line ${lineNumber}: ${result.error} (index: ${result.postIndex})`,
        )
      } else {
        // Success case - log with post details
        const selectedPost = feed[result.postIndex]
        interactionLogEntry.feedContext = selectedPost.feedContext
        interactionLogEntry.item = result.postUri
        interactionLogEntry.reqId = selectedPost.reqId
        successCount++
        console.log(
          `✅ Line ${lineNumber}: Scored post ${result.postIndex} (score: ${result.alignmentScore?.toFixed(2) || 'N/A'})`,
        )
      }

      if (result.alignmentScore !== undefined) {
        interactionLogEntry.alignmentScore = result.alignmentScore
      }

      interactionLogger.info(interactionLogEntry)
    } catch (error) {
      // This should rarely happen now, but keep as safety net
      console.error(`❌ Line ${lineNumber}: Unexpected error:`, error)
      const fallbackEntry: Record<string, unknown> = {
        event: 'net.hsuanyuchou#Haiku',
        error: true,
        errorMessage: `Unexpected error: ${error instanceof Error ? error.message : String(error)}`,
        postIndex: -1,
        reasoning: 'Unexpected processing error',
      }
      interactionLogger.info(fallbackEntry)
      errorCount++
    }
  }

  console.log(`\n✅ Processing complete!`)
  console.log(`   Success: ${successCount}`)
  console.log(`   Errors:  ${errorCount}`)
  console.log(`   Output:  ${outputFile}`)
}

async function main() {
  const { preference, feedFile } = parseArgs()
  await processFeedFile(feedFile, preference)
}

main().catch((error) => {
  console.error('Fatal error:', error)
  process.exit(1)
})
