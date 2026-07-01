import { AnthropicBedrock } from '@anthropic-ai/bedrock-sdk'

import * as app from './lexicons/app'
import { loadAwsCredentials } from './config'
import {
  promptForTop,
  promptForTopAndBottom,
  promptForTops,
  promptForTopN,
} from './prompts'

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

export interface LLMTopNRecommendations {
  topPosts: LLMRecommendation[]
}

export interface LLMTopAndBottomRecommendation {
  topPost: LLMRecommendation
  bottomPost: LLMRecommendation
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

export function parseJsonFromMarkdown(responseText: string): any {
  let jsonText = responseText.trim()
  if (jsonText.startsWith('```')) {
    jsonText = jsonText.replace(/^```(?:json)?\s*\n?/, '')
    jsonText = jsonText.replace(/\n?```\s*$/, '')
  }
  return JSON.parse(jsonText)
}

async function callLLM(prompt: string, maxTokens: number): Promise<any> {
  console.log('🤖 LLM Prompt:', prompt)

  const message = await client.messages.create({
    model: 'us.anthropic.claude-haiku-4-5-20251001-v1:0',
    messages: [{ role: 'user', content: prompt }],
    max_tokens: maxTokens,
  })

  const contentBlock = message.content[0]
  const responseText = contentBlock?.type === 'text' ? contentBlock.text : ''
  console.log('🤖 LLM Response:', responseText)

  return parseJsonFromMarkdown(responseText)
}

function parseSingleRecommendation(
  entry: any,
  feedViewPosts: app.bsky.feed.defs.$defs.FeedViewPost[],
  label: string,
): LLMRecommendation {
  const postIndex = entry?.postIndex

  if (
    typeof postIndex !== 'number' ||
    postIndex < 0 ||
    postIndex >= feedViewPosts.length
  ) {
    throw new Error(`Invalid postIndex in "${label}": ${JSON.stringify(entry)}`)
  }

  const post = feedViewPosts[postIndex]!

  return {
    postIndex,
    postUri: post.post.uri,
    signal: '',
    reasoning: entry.reasoning || '',
    alignmentScore:
      typeof entry.alignmentScore === 'number'
        ? entry.alignmentScore
        : undefined,
  }
}

export async function findTopPostByPreference(
  feedViewPosts: app.bsky.feed.defs.$defs.FeedViewPost[],
  preference: string,
): Promise<LLMRecommendation> {
  const postsDescription = summarizePosts(feedViewPosts)
    .map((p) => JSON.stringify(p))
    .join('\n\n')
  const prompt = promptForTop(preference, postsDescription)

  try {
    const parsed = await callLLM(prompt, 200)
    return parseSingleRecommendation(parsed, feedViewPosts, 'postIndex')
  } catch (error) {
    console.error('❌ Error using LLM to find top 1 post:', error)
    throw error
  }
}

export async function findTopNPostsByPreference(
  feedViewPosts: app.bsky.feed.defs.$defs.FeedViewPost[],
  preference: string,
  n?: number,
): Promise<LLMTopNRecommendations> {
  const postsDescription = summarizePosts(feedViewPosts)
    .map((p) => JSON.stringify(p))
    .join('\n\n')
  const prompt =
    n !== undefined
      ? promptForTops(preference, postsDescription, n)
      : promptForTopN(preference, postsDescription)
  const maxTokens = n !== undefined ? 200 * n : 2000

  try {
    const parsed = await callLLM(prompt, maxTokens)

    if (!Array.isArray(parsed.topPosts)) {
      throw new Error(`Expected topPosts array, got: ${JSON.stringify(parsed)}`)
    }

    const seen = new Set<number>()
    const topPosts: LLMRecommendation[] = []

    for (const entry of parsed.topPosts) {
      const postIndex = entry?.postIndex

      if (
        typeof postIndex !== 'number' ||
        postIndex < 0 ||
        postIndex >= feedViewPosts.length ||
        seen.has(postIndex)
      ) {
        console.warn(`⚠️ Skipping invalid or duplicate postIndex: ${postIndex}`)
        continue
      }

      seen.add(postIndex)
      const post = feedViewPosts[postIndex]!
      topPosts.push({
        postIndex,
        postUri: post.post.uri,
        signal: '',
        reasoning: entry.reasoning || '',
        alignmentScore:
          typeof entry.alignmentScore === 'number'
            ? entry.alignmentScore
            : undefined,
      })
    }

    if (topPosts.length === 0) {
      throw new Error('LLM returned no valid posts')
    }

    if (n !== undefined && topPosts.length < n) {
      console.warn(`⚠️ LLM only returned ${topPosts.length}/${n} valid posts`)
    } else if (n === undefined) {
      console.log(`✅ topN: LLM recommended ${topPosts.length} post(s)`)
    }

    return { topPosts }
  } catch (error) {
    console.error(
      n !== undefined
        ? `❌ Error using LLM to find top-${n} posts:`
        : '❌ Error using LLM for topN selection:',
      error,
    )
    throw error
  }
}

export async function findTopAndBottomPostsByPreference(
  feedViewPosts: app.bsky.feed.defs.$defs.FeedViewPost[],
  preference: string,
): Promise<LLMTopAndBottomRecommendation> {
  const postsDescription = summarizePosts(feedViewPosts)
    .map((p) => JSON.stringify(p))
    .join('\n\n')
  const prompt = promptForTopAndBottom(preference, postsDescription)

  try {
    const parsed = await callLLM(prompt, 200 * 2)
    const topPost = parseSingleRecommendation(
      parsed.topPost,
      feedViewPosts,
      'topPost',
    )
    const bottomPost = parseSingleRecommendation(
      parsed.bottomPost,
      feedViewPosts,
      'bottomPost',
    )

    if (topPost.postIndex === bottomPost.postIndex) {
      throw new Error('LLM returned same postIndex for topPost and bottomPost')
    }

    return { topPost, bottomPost }
  } catch (error) {
    console.error('❌ Error using LLM to find top and bottom post:', error)
    throw error
  }
}
