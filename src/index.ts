import { Client } from '@atproto/lex'

import * as app from './lexicons/app'
import { getFeed, login, sendInteractions } from './api'
import { ScoreCaches, loadCaches } from './cache'
import { AccountConfig, loadAccountConfigs } from './config'
import { InteractionEvent, PreferenceCode, Score, SIGNALS } from './constants'
import { InteractionRecord, logFeed, logInteractions } from './logging'
import { scorePostByPreference } from './llm-vllm'
import { selectTargetsFromScores } from './selection'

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
  caches: ScoreCaches,
  feed: app.bsky.feed.defs.$defs.FeedViewPost[],
  prefCode: PreferenceCode,
  handle: string,
): Promise<Score[]> {
  const scores: Score[] = []

  for (const item of feed) {
    let score = caches.get(prefCode, item.post.uri)

    if (score === undefined) {
      score = await scorePostByPreference(item.post, prefCode, handle)
      caches.set(prefCode, item.post.uri, score)
    }

    scores.push(score)
  }

  return scores
}

async function fetchFeed(
  client: Client,
  handle: string,
): Promise<app.bsky.feed.defs.$defs.FeedViewPost[]> {
  const hydratedFeed = await getFeed(client)

  logFeed(hydratedFeed, handle)
  console.log(`✅ Feed logged`)

  return hydratedFeed.feed
}

async function buildInteractionQueue(
  account: AccountConfig,
  feed: app.bsky.feed.defs.$defs.FeedViewPost[],
  caches: ScoreCaches,
): Promise<InteractionRecord[]> {
  if (account.strategy === '0-rM') {
    const postIndex = Math.floor(Math.random() * feed.length)

    return [toInteraction(SIGNALS.rM, feed[postIndex], postIndex)]
  }

  const scores = await scoreFeedPosts(
    caches,
    feed,
    account.prefCode!,
    account.handle,
  )

  return selectTargetsFromScores(account.strategy, scores).map(
    ({ postIndex, event }) =>
      toInteraction(event, feed[postIndex], postIndex, scores[postIndex]),
  )
}

async function handleAccount(account: AccountConfig, caches: ScoreCaches) {
  try {
    console.log(`🔐 Logging in as ${account.handle}...`)
    const session = await login(account)
    const client = new Client(session)

    const feed = await fetchFeed(client, account.handle)

    if (!feed || feed.length === 0) {
      console.warn('⚠️ Empty feed - skipping signals.')
      return
    }

    if (account.strategy === '0-0') {
      console.log('No signal configured - control group.')
      return
    }

    const interactionQueue = await buildInteractionQueue(account, feed, caches)

    if (interactionQueue.length === 0) return

    console.log(`📤 Sending ${interactionQueue.length} interaction(s)...`)
    await sendInteractions(client, interactionQueue)
    console.log(`✅ Interactions sent`)

    logInteractions(interactionQueue, account.handle)
  } catch (error) {
    console.error(`❌ Error fetching feed for ${account.handle}:`, error)
  }
}

async function main() {
  const accounts = loadAccountConfigs()

  console.log(`✅ Found ${accounts.length} account(s)`)

  const caches = loadCaches()

  console.log(`📊 Fetching feeds for ${accounts.length} account(s)...`)

  console.info(`Fetching from public API (unauthenticated)...`)
  try {
    const publicClient = new Client('https://public.api.bsky.app')

    await fetchFeed(publicClient, 'public')
  } catch (error) {
    console.error('❌ Error fetching public feed:', error)
  }

  for (const account of accounts) {
    await handleAccount(account, caches)
  }
}

main().catch(console.error)
