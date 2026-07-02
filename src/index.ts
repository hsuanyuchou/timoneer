import { Client } from '@atproto/lex'

import { getFeed, login, sendInteractions } from './api'
import { ScoreCaches, loadCaches } from './cache'
import { AccountConfig, loadAccountConfigs } from './config'
import { InteractionEvent, SIGNAL_SEEN, SIGNAL_LESS } from './constants'
import {
  EnrichedInteraction,
  logFeed,
  logInteractions,
  logPublicFeed,
} from './logging'
import {
  TargetSelection,
  selectTargetAtRandom,
  selectTargetByFeedContext,
  selectTargetByLLM,
  selectTopNTargetsByLLM,
  selectTopAndBottomTargetsByLLM,
} from './selection'

function queueInteractions(
  queue: EnrichedInteraction[],
  signal: InteractionEvent,
  targets: TargetSelection[],
) {
  for (const target of targets) {
    queue.push({
      event: signal,
      feedContext: target.post.feedContext ?? '',
      item: target.post.post.uri,
      reqId: target.post.reqId ?? '',
      postIndex: target.postIndex,
      ...(target.reasoning && { reasoning: target.reasoning }),
      ...(target.alignmentScore !== undefined && {
        alignmentScore: target.alignmentScore,
      }),
    })
  }
}

async function fetchAndLogFeed(account: AccountConfig) {
  console.log(`🔐 Logging in as ${account.handle}...`)

  const session = await login(account)
  const client = new Client(session)
  const hydratedFeed = await getFeed(client)

  logFeed(account.handle, hydratedFeed)
  console.log(`✅ Feed logged`)

  return { client, feed: hydratedFeed.feed }
}

async function fetchPrivateFeed(account: AccountConfig, caches: ScoreCaches) {
  try {
    const { client, feed } = await fetchAndLogFeed(account)

    if (!feed || feed.length === 0) {
      console.warn('⚠️ Empty feed - skipping signals.')
      return
    }

    const queue: EnrichedInteraction[] = []

    if (account.sendAllInteractionSeen) {
      queueInteractions(
        queue,
        SIGNAL_SEEN,
        feed.map((post, postIndex) => ({ post, postIndex })),
      )
    }

    if (!account.signal) {
      console.log('No signal configured - control group.')
    } else if (account.strategy === 'random') {
      const target = selectTargetAtRandom(feed)
      if (target) queueInteractions(queue, account.signal, [target])
    } else if (account.strategy === 'llm') {
      const target = await selectTargetByLLM(feed, account.preference)
      if (target) queueInteractions(queue, account.signal, [target])
    } else if (account.strategy === 'llm-top3') {
      const result = await selectTopNTargetsByLLM(feed, account.preference, 3)
      if (result) {
        queueInteractions(
          queue,
          account.signal,
          result.topPosts.map((rec) => ({
            post: feed[rec.postIndex]!,
            postIndex: rec.postIndex,
            reasoning: rec.reasoning,
            alignmentScore: rec.alignmentScore,
          })),
        )
      }
    } else if (account.strategy === 'llm-top5') {
      const result = await selectTopNTargetsByLLM(feed, account.preference, 5)
      if (result) {
        queueInteractions(
          queue,
          account.signal,
          result.topPosts.map((rec) => ({
            post: feed[rec.postIndex]!,
            postIndex: rec.postIndex,
            reasoning: rec.reasoning,
            alignmentScore: rec.alignmentScore,
          })),
        )
      }
    } else if (account.strategy === 'llm-topN') {
      const result = await selectTopNTargetsByLLM(feed, account.preference)
      if (result) {
        queueInteractions(
          queue,
          account.signal,
          result.topPosts.map((rec) => ({
            post: feed[rec.postIndex]!,
            postIndex: rec.postIndex,
            reasoning: rec.reasoning,
            alignmentScore: rec.alignmentScore,
          })),
        )
      }
    } else if (account.strategy === 'llm-top-and-bottom') {
      const result = await selectTopAndBottomTargetsByLLM(
        feed,
        account.preference,
      )
      if (result) {
        queueInteractions(queue, account.signal, [
          {
            post: feed[result.topPost.postIndex]!,
            postIndex: result.topPost.postIndex,
            reasoning: result.topPost.reasoning,
            alignmentScore: result.topPost.alignmentScore,
          },
        ])
        queueInteractions(queue, SIGNAL_LESS, [
          {
            post: feed[result.bottomPost.postIndex]!,
            postIndex: result.bottomPost.postIndex,
            reasoning: result.bottomPost.reasoning,
            alignmentScore: result.bottomPost.alignmentScore,
          },
        ])
      }
    } else if (account.strategy) {
      const target = selectTargetByFeedContext(feed, account.strategy)
      if (target) queueInteractions(queue, account.signal, [target])
    }

    if (queue.length === 0) return

    console.log(`📤 Sending ${queue.length} interaction(s)...`)
    await sendInteractions(client, queue)
    console.log(`✅ Interactions sent`)

    logInteractions(account.handle, queue)
  } catch (error) {
    console.error(`❌ Error fetching feed for ${account.handle}:`, error)
  }
}

async function fetchAllFeeds(accounts: AccountConfig[], caches: ScoreCaches) {
  console.log(`📊 Fetching feeds for ${accounts.length} account(s)...`)

  console.info(`Fetching from public API (unauthenticated)...`)
  try {
    const client_public = new Client('https://public.api.bsky.app')
    const hydratedFeed_public = await getFeed(client_public)
    logPublicFeed(hydratedFeed_public)
    console.log('✅ Public feed logged')
  } catch (error) {
    console.error('❌ Error fetching public feed:', error)
  }

  for (const account of accounts) {
    await fetchPrivateFeed(account, caches)
  }
}

async function main() {
  const accounts = loadAccountConfigs()

  console.log(`✅ Found ${accounts.length} account(s)`)

  const caches = loadCaches()

  await fetchAllFeeds(accounts, caches)
}

main().catch(console.error)
