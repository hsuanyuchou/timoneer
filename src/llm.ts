import { AnthropicBedrock } from '@anthropic-ai/bedrock-sdk'

import * as app from './lexicons/app'
import { loadAwsCredentials, SignalStrategy } from './config'

// Load AWS credentials from .env.aws.anthropic
loadAwsCredentials()

const client = new AnthropicBedrock()

export interface LLMRecommendation {
  postIndex: number
  postUri: string
  signal: string
  reasoning: string
}

interface PostSummary {
  index: number
  authorHandle: string
  authorDisplayName: string
  text: string
  // hasImage: boolean
  // hasVideo: boolean
  // hasLink: boolean
}

function summarizePosts(
  feedViewPosts: app.bsky.feed.defs.$defs.FeedViewPost[],
): PostSummary[] {
  return feedViewPosts.map((item, index) => {
    const post = item.post
    // const embed = post.embed
    // const hasImage = embed?.$type?.includes('images') || false
    // const hasVideo = embed?.$type?.includes('video') || false
    // const hasLink = embed?.$type?.includes('external') || false

    return {
      index,
      authorHandle: post.author.handle || 'unknown',
      authorDisplayName: post.author.displayName || 'unknown',
      text: (post.record as any).text?.substring(0, 280) || '', // Truncate for LLM context
      // hasImage,
      // hasVideo,
      // hasLink,
    }
  })
}

export async function findMostRelevantPost(
  feedViewPosts: app.bsky.feed.defs.$defs.FeedViewPost[],
  preference: string,
): Promise<number> {
  const summaries = summarizePosts(feedViewPosts)

  const postsDescription = summaries.map((p) => JSON.stringify(p)).join('\n\n')

  const prompt = `You are analyzing a social media feed to find the post most relevant to the user preference: "${preference}".

Here are the posts:

${postsDescription}

Please respond with ONLY the number (index) of the post that is most relevant to the user preference "${preference}". Consider the post's text content, author, and any media/links when making your decision.

If no posts are clearly relevant to the preference, choose the one with the loosest connection or most general relevance.

Respond with only a single number (the post index).`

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
      max_tokens: 50,
    })

    const contentBlock = message.content[0]
    const responseText = contentBlock?.type === 'text' ? contentBlock.text : ''
    console.log('🤖 LLM Response:', responseText)

    const postIndex = parseInt(responseText.trim(), 10)

    if (
      isNaN(postIndex) ||
      postIndex < 0 ||
      postIndex >= feedViewPosts.length
    ) {
      throw new Error(
        `Invalid post index returned by LLM: ${responseText}. Defaulting to first post.`,
      )
    }

    return postIndex
  } catch (error) {
    console.error('❌ Error using LLM to find relevant post:', error)
    console.log('⚠️ Falling back to first post')
    return 0
  }
}

export async function findPostsByStrategy(
  feedViewPosts: app.bsky.feed.defs.$defs.FeedViewPost[],
  preference: string,
  strategy: SignalStrategy,
): Promise<LLMRecommendation[]> {
  const summaries = summarizePosts(feedViewPosts)
  const postsDescription = summaries.map((p) => JSON.stringify(p)).join('\n\n')

  let prompt: string
  let maxTokens: number

  if (strategy === 'requestMore') {
    prompt = `You are analyzing a social media feed to find the post most aligned with the user preference: "${preference}".

Here are the posts:

${postsDescription}

Find the ONE post that is MOST aligned with the user preference "${preference}". Consider the post's text content, author, and any media.

Respond with a JSON object containing:
{
  "postIndex": <number>,
  "reasoning": "<brief explanation>"
}

Respond with ONLY valid JSON, no other text.`
    maxTokens = 200
  } else if (strategy === 'requestLess') {
    prompt = `You are analyzing a social media feed to find the post least aligned with the user preference: "${preference}".

Here are the posts:

${postsDescription}

Find the ONE post that is LEAST aligned with (most contrary to) the user preference "${preference}". Consider the post's text content, author, and any media.

Respond with a JSON object containing:
{
  "postIndex": <number>,
  "reasoning": "<brief explanation>"
}

Respond with ONLY valid JSON, no other text.`
    maxTokens = 200
  } else {
    // strategy === 'both'
    prompt = `You are analyzing a social media feed to find posts based on the user preference: "${preference}".

Here are the posts:

${postsDescription}

Find TWO posts:
1. The post MOST aligned with the user preference "${preference}"
2. The post LEAST aligned with (most contrary to) the user preference "${preference}"

These should be two different posts. Consider the post's text content, author, and any media.

Respond with a JSON object containing:
{
  "mostAligned": {
    "postIndex": <number>,
    "reasoning": "<brief explanation>"
  },
  "leastAligned": {
    "postIndex": <number>,
    "reasoning": "<brief explanation>"
  }
}

Respond with ONLY valid JSON, no other text.`
    maxTokens = 400
  }

  console.log(`🤖 LLM Prompt (strategy: ${strategy}):`, prompt)

  try {
    const message = await client.messages.create({
      model: 'us.anthropic.claude-haiku-4-5-20251001-v1:0',
      messages: [
        {
          role: 'user',
          content: prompt,
        },
      ],
      max_tokens: maxTokens,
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
    const recommendations: LLMRecommendation[] = []

    if (strategy === 'requestMore') {
      const postIndex = parsed.postIndex
      if (
        typeof postIndex !== 'number' ||
        postIndex < 0 ||
        postIndex >= feedViewPosts.length
      ) {
        throw new Error(`Invalid post index: ${postIndex}`)
      }
      const targetPost = feedViewPosts[postIndex]
      if (!targetPost) {
        throw new Error(`Post at index ${postIndex} is undefined`)
      }
      recommendations.push({
        postIndex,
        postUri: targetPost.post.uri,
        signal: 'app.bsky.feed.defs#requestMore',
        reasoning: parsed.reasoning || 'No reasoning provided',
      })
    } else if (strategy === 'requestLess') {
      const postIndex = parsed.postIndex
      if (
        typeof postIndex !== 'number' ||
        postIndex < 0 ||
        postIndex >= feedViewPosts.length
      ) {
        throw new Error(`Invalid post index: ${postIndex}`)
      }
      const targetPost = feedViewPosts[postIndex]
      if (!targetPost) {
        throw new Error(`Post at index ${postIndex} is undefined`)
      }
      recommendations.push({
        postIndex,
        postUri: targetPost.post.uri,
        signal: 'app.bsky.feed.defs#requestLess',
        reasoning: parsed.reasoning || 'No reasoning provided',
      })
    } else {
      // strategy === 'both'
      const mostAlignedIndex = parsed.mostAligned?.postIndex
      const leastAlignedIndex = parsed.leastAligned?.postIndex

      if (
        typeof mostAlignedIndex !== 'number' ||
        mostAlignedIndex < 0 ||
        mostAlignedIndex >= feedViewPosts.length
      ) {
        throw new Error(`Invalid mostAligned post index: ${mostAlignedIndex}`)
      }
      if (
        typeof leastAlignedIndex !== 'number' ||
        leastAlignedIndex < 0 ||
        leastAlignedIndex >= feedViewPosts.length
      ) {
        throw new Error(`Invalid leastAligned post index: ${leastAlignedIndex}`)
      }

      const mostAlignedPost = feedViewPosts[mostAlignedIndex]
      const leastAlignedPost = feedViewPosts[leastAlignedIndex]
      if (!mostAlignedPost) {
        throw new Error(
          `Most aligned post at index ${mostAlignedIndex} is undefined`,
        )
      }
      if (!leastAlignedPost) {
        throw new Error(
          `Least aligned post at index ${leastAlignedIndex} is undefined`,
        )
      }

      recommendations.push({
        postIndex: mostAlignedIndex,
        postUri: mostAlignedPost.post.uri,
        signal: 'app.bsky.feed.defs#requestMore',
        reasoning: parsed.mostAligned?.reasoning || 'No reasoning provided',
      })
      recommendations.push({
        postIndex: leastAlignedIndex,
        postUri: leastAlignedPost.post.uri,
        signal: 'app.bsky.feed.defs#requestLess',
        reasoning: parsed.leastAligned?.reasoning || 'No reasoning provided',
      })
    }

    return recommendations
  } catch (error) {
    console.error('❌ Error using LLM to find posts by strategy:', error)
    console.log('⚠️ Skipping signal for this feed refresh')
    return []
  }
}
