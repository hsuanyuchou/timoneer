import * as app from './lexicons/app'
import { findMostRelevantPost, LLMRecommendation } from './llm'

export interface TargetSelection {
  post: app.bsky.feed.defs.$defs.FeedViewPost
  postIndex: number
  reasoning?: string
  alignmentScore?: number
}

export function selectRandomTarget(
  feed: app.bsky.feed.defs.$defs.FeedViewPost[],
): TargetSelection | null {
  console.log('🎲 Random baseline mode: selecting random post...')

  if (feed.length === 0) {
    console.log('⚠️ Feed is empty - skipping random signal')
    return null
  }

  const randomIndex = Math.floor(Math.random() * feed.length)
  const randomPost = feed[randomIndex]

  if (!randomPost) {
    console.error(`⚠️ Random post at index ${randomIndex} not found`)
    return null
  }

  console.log(
    `🎲 Selected random post ${randomIndex} by @${randomPost.post.author.handle}`,
  )

  return {
    post: randomPost,
    postIndex: randomIndex,
  }
}

export async function selectLLMTarget(
  feed: app.bsky.feed.defs.$defs.FeedViewPost[],
  preference: string,
): Promise<TargetSelection | null> {
  console.log('🤖 LLM-guided mode: finding most aligned post...')

  const recommendation = await findTargetPostByPreference(feed, preference)

  if (!recommendation) {
    console.log('⚠️ No recommendation from LLM - skipping signal.')
    return null
  }

  const targetPost = feed[recommendation.postIndex]
  if (!targetPost) {
    console.error(
      `⚠️ Post at index ${recommendation.postIndex} not found - skipping`,
    )
    return null
  }

  console.log(
    `✅ Target post found: ${recommendation.postIndex} by @${targetPost.post.author.handle}`,
  )

  return {
    post: targetPost,
    postIndex: recommendation.postIndex,
    ...(recommendation.reasoning && { reasoning: recommendation.reasoning }),
    ...(recommendation.alignmentScore !== undefined && {
      alignmentScore: recommendation.alignmentScore,
    }),
  }
}

export function selectFirstFeedContextMatched(
  feed: app.bsky.feed.defs.$defs.FeedViewPost[],
  feedContext: string,
): TargetSelection | null {
  console.log(`🔍 Finding first post with feedContext="${feedContext}"...`)

  const postIndex = feed.findIndex((item) => item.feedContext === feedContext)

  if (postIndex === -1) {
    console.log(
      `⚠️ No post with feedContext="${feedContext}" found - skipping signal.`,
    )
    return null
  }

  const targetPost = feed[postIndex]
  if (!targetPost) {
    console.error(`⚠️ Post at index ${postIndex} not found`)
    return null
  }

  console.log(`✅ Target post found by @${targetPost.post.author.handle}`)

  return {
    post: targetPost,
    postIndex,
  }
}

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
): Promise<LLMRecommendation | null> {
  console.log(`🤖 Using LLM to find post most relevant to preference...`)

  try {
    const recommendation = await findMostRelevantPost(feedViewPosts, preference)

    const targetPost = feedViewPosts[recommendation.postIndex]
    if (targetPost) {
      console.log(
        `✅ Selected post ${recommendation.postIndex} by @${targetPost.post.author.handle}`,
      )
    }

    return recommendation
  } catch (error) {
    console.error('❌ LLM error:', error)
    return null
  }
}
