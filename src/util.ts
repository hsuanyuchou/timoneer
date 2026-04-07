import * as app from './lexicons/app'
import { findMostRelevantPost } from './llm'

export function findTargetPost(
  feedViewPosts: app.bsky.feed.defs.$defs.FeedViewPost[],
  contextMatch: string,
): app.bsky.feed.defs.$defs.FeedViewPost {
  console.log(`🔍 Finding target post by feedContext match...`)

  const targetPost = feedViewPosts.find((item) =>
    item.feedContext?.includes(contextMatch),
  )

  if (!targetPost)
    throw new Error(`No post found matching context: ${contextMatch}`)

  console.log(`✅ Found target post`)

  return targetPost
}

export async function findTargetPostByPreference(
  feedViewPosts: app.bsky.feed.defs.$defs.FeedViewPost[],
  preference: string,
): Promise<app.bsky.feed.defs.$defs.FeedViewPost> {
  console.log(`🤖 Using LLM to find post most relevant to preference...`)

  const postIndex = await findMostRelevantPost(feedViewPosts, preference)
  const targetPost = feedViewPosts[postIndex]

  if (!targetPost) {
    throw new Error(`No post found at index ${postIndex}`)
  }

  console.log(
    `✅ Selected post ${postIndex} by @${targetPost.post.author.handle}`,
  )

  return targetPost
}
