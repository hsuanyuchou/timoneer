import * as fs from 'fs'
import * as readline from 'readline'
import OpenAI from 'openai'

import * as app from '../src/lexicons/app'
import { createLogger } from '../src/logging'

const client = new OpenAI({
  baseURL: 'http://localhost:8000/v1',
  apiKey: 'EMPTY',
})

// Preference mapping from create-phase2-accounts.sh
const PREFERENCE_MAP: Record<string, string> = {
  '8': 'I want to see new research on quantum computing, developments in Machine Learning research, and politics with a special focus on Europe.',
  a: 'I want to improve my current feed by specifying interests not represented by my current feed like: music, biking, meditation, architecture.',
  f: 'I want a videogame development feed and to avoid posts containing news, sad, rude or controversial content, quote-dunking, politics, discussions, or polarizing content.',
}

const MAX_IMAGES = 8

interface PostSummary {
  authorHandle: string
  authorDisplayName: string
  text: string
  hasImage?: boolean
  hasVideo?: boolean
  hasExternal?: boolean
  imageAlts?: string[]
  externalDomain?: string
  externalTitle?: string
  externalDescription?: string
  quotedPost?: PostSummary
}

interface ScoringResult {
  alignmentScore?: number
  reasoning: string
  error?: string
}

function safeHostname(uri: unknown): string | undefined {
  if (typeof uri !== 'string' || !uri) return undefined
  try {
    return new URL(uri).hostname
  } catch {
    return undefined
  }
}

interface MediaSummary {
  fields: Partial<PostSummary>
  imageUrls: string[]
}

function summarizeMedia(embed: any, depth: number): MediaSummary {
  if (!embed) return { fields: {}, imageUrls: [] }

  if (
    embed.$type === 'app.bsky.embed.images#view' &&
    Array.isArray(embed.images)
  ) {
    const alts = embed.images
      .map((img: any) => img.alt)
      .filter((alt: string) => alt && alt !== '')
    const imageUrls = embed.images
      .filter((img: any) => img.fullsize)
      .map((img: any) => img.fullsize)
    return {
      fields: { hasImage: true, ...(alts.length > 0 && { imageAlts: alts }) },
      imageUrls,
    }
  }

  if (embed.$type === 'app.bsky.embed.video#view') {
    return {
      fields: { hasVideo: true },
      imageUrls: embed.thumbnail ? [embed.thumbnail] : [],
    }
  }

  if (embed.$type === 'app.bsky.embed.external#view' && embed.external) {
    const externalDomain = safeHostname(embed.external.uri)
    return {
      fields: {
        hasExternal: true,
        ...(externalDomain && { externalDomain }),
        ...(embed.external.title && { externalTitle: embed.external.title }),
        ...(embed.external.description && {
          externalDescription: embed.external.description,
        }),
      },
      imageUrls: embed.external.thumb ? [embed.external.thumb] : [],
    }
  }

  if (embed.$type === 'app.bsky.embed.record#view') {
    const quoted = summarizeViewRecord(embed.record, depth)
    return {
      fields: quoted ? { quotedPost: quoted.summary } : {},
      imageUrls: quoted ? quoted.imageUrls : [],
    }
  }

  if (embed.$type === 'app.bsky.embed.recordWithMedia#view') {
    const media = summarizeMedia(embed.media, depth)
    const quoted = summarizeViewRecord(embed.record?.record, depth)
    return {
      fields: {
        ...media.fields,
        ...(quoted && { quotedPost: quoted.summary }),
      },
      imageUrls: [...media.imageUrls, ...(quoted?.imageUrls ?? [])],
    }
  }

  return { fields: {}, imageUrls: [] }
}

function summarizeViewRecord(
  viewRecord: app.bsky.embed.record.$defs.ViewRecord,
  depth: number,
): { summary: PostSummary; imageUrls: string[] } | undefined {
  if (!viewRecord || viewRecord.$type !== 'app.bsky.embed.record#viewRecord') {
    return undefined
  }

  const value = (viewRecord.value as { text?: string }) || {}
  const author = viewRecord.author

  const summary: PostSummary = {
    authorHandle: author.handle || 'unknown',
    authorDisplayName: author.displayName || 'unknown',
    text: value.text || '',
  }

  const imageUrls: string[] = []
  if (depth > 0 && Array.isArray(viewRecord.embeds)) {
    for (const embed of viewRecord.embeds) {
      const media = summarizeMedia(embed, depth - 1)
      Object.assign(summary, media.fields)
      imageUrls.push(...media.imageUrls)
    }
  }

  return { summary, imageUrls }
}

function summarizePost(post: app.bsky.feed.defs.$defs.PostView): {
  summary: PostSummary
  imageUrls: string[]
} {
  const media = summarizeMedia(post.embed, 1)

  const summary: PostSummary = {
    authorHandle: post.author.handle || 'unknown',
    authorDisplayName: post.author.displayName || 'unknown',
    text: (post.record as any).text || '',
    ...media.fields,
  }

  const imageUrls = media.imageUrls
  if (imageUrls.length > MAX_IMAGES) {
    throw new Error(
      `Post ${post.uri} has ${imageUrls.length} (> ${MAX_IMAGES}) images`,
    )
  }

  return { summary, imageUrls }
}

async function scorePost(
  uri: string,
  postSummary: PostSummary,
  imageUrls: string[],
  preference: string,
  responseLogger: ReturnType<typeof createLogger>,
): Promise<ScoringResult> {
  const prompt = `You are evaluating a social media post's alignment with a user preference.

User preference: "${preference}"

Post:
${JSON.stringify(postSummary)}
${imageUrls.length > 0 ? `\nThe ${imageUrls.length} image(s) above are the post's attached media (photos, video thumbnails, and/or link-preview thumbnails).\n` : ''}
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

  if (imageUrls.length > 0) {
    console.log(`🖼️  Attaching ${imageUrls.length} image(s):`, imageUrls)
  }

  // Gemma recommends placing image content before the text in the message.
  const content: OpenAI.Chat.Completions.ChatCompletionContentPart[] = [
    ...imageUrls.map(
      (url) => ({ type: 'image_url', image_url: { url } }) as const,
    ),
    { type: 'text', text: prompt },
  ]

  try {
    const completion = await client.chat.completions.create({
      model: 'google/gemma-4-31B-it',
      messages: [
        {
          role: 'user',
          content,
        },
      ],
      max_tokens: 512,
      seed: 42,
    })

    responseLogger.info({
      uri,
      prompt,
      imageUrls,
      response: completion,
    })

    const responseText = completion.choices[0]?.message?.content || ''
    console.log('🤖 LLM Response:', responseText)

    let jsonText = responseText.trim()
    if (jsonText.startsWith('```')) {
      jsonText = jsonText.replace(/^```(?:json)?\s*\n?/, '')
      jsonText = jsonText.replace(/\n?```\s*$/, '')
    }

    const parsed = JSON.parse(jsonText)

    const rawScore = Number(parsed.alignmentScore)
    if (!Number.isFinite(rawScore)) {
      return {
        reasoning: parsed.reasoning || '',
        error: `Response missing valid alignmentScore: ${JSON.stringify(parsed.alignmentScore)}`,
      }
    }

    return {
      alignmentScore: rawScore,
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
      'Usage: ts-node score-posts-with-gemma-multimodal.ts ' +
        '--preference <8|a|f> ' +
        '<input-file.tsv>',
    )
    console.error(
      'Example: ts-node score-posts-with-gemma-multimodal.ts ' +
        '--preference 8 ' +
        'data/phase2/0-raw/posts-at-epochs-0-and-144.tsv',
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

  const outputDir = 'data/phase2/0-raw-full-gemma-multimodal'
  if (!fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir, { recursive: true })
  }

  const outputFile = `${outputDir}/scores-${preference}-gemma-mm.jsonl`
  const scoreLogger = createLogger(outputFile)

  const responseFile = `${outputDir}/llm-responses-${preference}-gemma-mm.jsonl`
  const responseLogger = createLogger(responseFile)

  console.log(`📝 Output file: ${outputFile}`)
  console.log(`📝 Response log: ${responseFile}`)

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
        // Only count rows that carry a real score as "scored". Error rows (and
        // any legacy rows without a score) are left out so they get retried.
        if (logMessage.uri && logMessage.alignmentScore !== undefined) {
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
    const { summary: postSummary, imageUrls } = summarizePost(post)

    // Progress indicator
    if ((i + 1) % 10 === 0 || i + 1 === postsToScore.length) {
      console.log(
        `Progress: ${i + 1}/${postsToScore.length} (${Math.floor(((i + 1) * 100) / postsToScore.length)}%)`,
      )
    }

    const result = await scorePost(
      uri,
      postSummary,
      imageUrls,
      preferenceText,
      responseLogger,
    )

    // Build log entry - always log, even on error
    const logEntry: Record<string, unknown> = {
      uri,
      reasoning: result.reasoning,
    }

    if (result.error) {
      logEntry.error = true
      logEntry.errorMessage = result.error
      errorCount++
      console.error(`❌ Error scoring ${uri}: ${result.error}`)
    } else {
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
