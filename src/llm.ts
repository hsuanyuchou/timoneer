import { AnthropicBedrock } from '@anthropic-ai/bedrock-sdk'

import * as app from './lexicons/app'
import { loadAwsCredentials } from './config'

// Load AWS credentials from .env.aws.anthropic
loadAwsCredentials()

const client = new AnthropicBedrock()

export interface LLMRecommendation {
  postIndex: number
  postUri: string
  signal: string
  reasoning: string
  alignmentScore?: number // 0.0-1.0, how well post aligns with preference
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

export async function findMostRelevantPost(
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
    // Some LLMs may wrap JSON in ```json ... ``` blocks despite instructions
    let jsonText = responseText.trim()
    if (jsonText.startsWith('```')) {
      // Remove opening fence (```json or just ```)
      jsonText = jsonText.replace(/^```(?:json)?\s*\n?/, '')
      // Remove closing fence
      jsonText = jsonText.replace(/\n?```\s*$/, '')
    }
    const parsed = JSON.parse(jsonText)
    const postIndex = parsed.postIndex

    if (
      typeof postIndex !== 'number' ||
      postIndex < 0 ||
      postIndex >= feedViewPosts.length
    ) {
      throw new Error(`Invalid post index returned by LLM: ${responseText}`)
    }

    const targetPost = feedViewPosts[postIndex]
    if (!targetPost) throw new Error(`No post found at index ${postIndex}`)

    return {
      postIndex: postIndex,
      postUri: targetPost.post.uri,
      signal: '', // Filled by caller
      reasoning: parsed.reasoning || 'Selected by LLM as most aligned',
      alignmentScore:
        typeof parsed.alignmentScore === 'number'
          ? parsed.alignmentScore
          : undefined,
    }
  } catch (error) {
    console.error('❌ Error using LLM to find relevant post:', error)
    console.log('⚠️ Skipping signal for this round')
    throw error
  }
}
