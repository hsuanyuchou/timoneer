import { Client } from '@atproto/lex'

import * as app from './lexicons/app'
import { getFeed, login, sendInteractions } from './api'
import { ScoreCaches, loadCaches } from './cache'
import { AccountConfig, loadAccountConfigs } from './config'
import { InteractionEvent, PreferenceCode, Score, SIGNALS } from './constants'
import {
  InteractionRecord,
  logFeed,
  logInteractions,
  logPublicFeed,
} from './logging'
import { scorePostByPreference } from './llm-vllm'
import { selectTargetsFromScores } from './selectionv3'

function toInteraction(
  event: InteractionEvent,
  post: app.bsky.feed.defs.$defs.FeedViewPost,
  postIndex: number,
  score?: Score,
): InteractionRecord {
  return {
    event,
    feedContext: post.feedContext ?? '',
    item: post.post.uri,
    reqId: post.reqId ?? '',
    postIndex,
    ...(score !== undefined && { score }),
  }
}

async function scoreFeedPosts(
  handle: string,
  feed: app.bsky.feed.defs.$defs.FeedViewPost[],
  prefCode: PreferenceCode,
  caches: ScoreCaches,
): Promise<Score[]> {
  const scores: Score[] = []

  for (const item of feed) {
    let score = caches.get(prefCode, item.post.uri)

    if (score === undefined) {
      score = await scorePostByPreference(handle, item.post, prefCode)
      caches.set(prefCode, item.post.uri, score)
    }

    scores.push(score)
  }

  return scores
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

    if (account.strategy === '0-0') {
      console.log('No signal configured - control group.')
      return
    }

    let interactionQueue: InteractionRecord[] = []

    if (account.strategy === '0-rM') {
      const postIndex = Math.floor(Math.random() * feed.length)

      interactionQueue = [toInteraction(SIGNALS.rM, feed[postIndex], postIndex)]
    } else {
      const scores = await scoreFeedPosts(
        account.handle,
        feed,
        account.prefCode!,
        caches,
      )

      interactionQueue = selectTargetsFromScores(account.strategy, scores).map(
        ({ postIndex, event }) =>
          toInteraction(event, feed[postIndex], postIndex, scores[postIndex]),
      )
    }

    if (interactionQueue.length === 0) return

    console.log(`📤 Sending ${interactionQueue.length} interaction(s)...`)
    await sendInteractions(client, interactionQueue)
    console.log(`✅ Interactions sent`)

    logInteractions(account.handle, interactionQueue)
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
