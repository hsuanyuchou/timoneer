import * as app from './lexicons/app'
import {
  findTopPostByPreference,
  findTopNPostsByPreference,
  findTopAndBottomPostsByPreference,
  LLMTopNRecommendations,
  LLMTopAndBottomRecommendation,
} from './llm'

export interface TargetSelection {
  post: app.bsky.feed.defs.$defs.FeedViewPost
  postIndex: number
  reasoning?: string
  alignmentScore?: number
}

export function selectTargetAtRandom(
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

export function selectTargetByFeedContext(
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

  const targetPost = feed[postIndex]!

  console.log(`✅ Target post found by @${targetPost.post.author.handle}`)

  return {
    post: targetPost,
    postIndex,
  }
}

export async function selectTargetByLLM(
  feed: app.bsky.feed.defs.$defs.FeedViewPost[],
  preference: string,
): Promise<TargetSelection | null> {
  console.log('🤖 LLM-guided mode: finding most aligned post...')

  try {
    const recommendation = await findTopPostByPreference(feed, preference)
    const targetPost = feed[recommendation.postIndex]!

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
  } catch (error) {
    console.error('❌ LLM error:', error)
    return null
  }
}

export async function selectTopNTargetsByLLM(
  feed: app.bsky.feed.defs.$defs.FeedViewPost[],
  preference: string,
  n?: number,
): Promise<LLMTopNRecommendations | null> {
  console.log(
    n !== undefined
      ? `🤖 LLM top-${n} mode: finding top posts...`
      : '🤖 LLM topN mode: finding all recommended posts...',
  )

  try {
    const result = await findTopNPostsByPreference(feed, preference, n)
    return result
  } catch (error) {
    console.error(
      n !== undefined ? `❌ LLM top-${n} error:` : '❌ LLM topN error:',
      error,
    )
    return null
  }
}

export async function selectTopAndBottomTargetsByLLM(
  feed: app.bsky.feed.defs.$defs.FeedViewPost[],
  preference: string,
): Promise<LLMTopAndBottomRecommendation | null> {
  console.log('🤖 LLM push-pull mode: finding top and bottom posts...')

  try {
    const result = await findTopAndBottomPostsByPreference(feed, preference)
    console.log(
      `✅ top=${result.topPost.postIndex} bottom=${result.bottomPost.postIndex}`,
    )
    return result
  } catch (error) {
    console.error('❌ LLM push-pull error:', error)
    return null
  }
}
