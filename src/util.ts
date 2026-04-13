import * as app from './lexicons/app'
import { SignalStrategy } from './config'
import {
  findMostRelevantPost,
  findPostsByStrategy,
  LLMRecommendation,
} from './llm'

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

export async function findTargetPostsByPreferenceAndStrategy(
  feedViewPosts: app.bsky.feed.defs.$defs.FeedViewPost[],
  preference: string,
  strategy: SignalStrategy,
): Promise<LLMRecommendation[]> {
  console.log(
    `🤖 Using LLM to find posts by strategy: ${strategy}, preference: "${preference}"...`,
  )

  const recommendations = await findPostsByStrategy(
    feedViewPosts,
    preference,
    strategy,
  )

  if (recommendations.length === 0) {
    console.log('⚠️ No recommendations returned')
    return []
  }

  recommendations.forEach((rec) => {
    console.log(`✅ Recommendation: post ${rec.postIndex} -> ${rec.signal}`)
    console.log(`   Reasoning: ${rec.reasoning}`)
  })

  return recommendations
}
