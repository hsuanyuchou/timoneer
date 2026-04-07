import { AnthropicBedrock } from '@anthropic-ai/bedrock-sdk'

import * as app from './lexicons/app'
import { loadAwsCredentials } from './config'

// Load AWS credentials from .env.aws.anthropic
loadAwsCredentials()

const client = new AnthropicBedrock()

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

    const responseText =
      message.content[0]?.type === 'text' ? message.content[0].text : ''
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
