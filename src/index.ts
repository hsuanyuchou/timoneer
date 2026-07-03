import { Client } from '@atproto/lex'

import * as app from './lexicons/app'
import { getFeed, login, sendInteractions } from './api'
import { ScoreCaches, loadCaches } from './cache'
import { AccountConfig, loadAccountConfigs } from './config'
import { InteractionEvent, PreferenceCode, Score, SIGNALS } from './constants'
import { InteractionRecord, logFeed, logInteractions } from './logging'
import { scorePostByPreference } from './llm-vllm'
import { selectTargetsFromScores } from './selection'
import { runInBatches, shuffle } from './util'

const MAX_ACCOUNT_CONCURRENCY = 2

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
): Promise<Score[]> {
  return Promise.all(
    feed.map((item) =>
      caches.getOrCompute(prefCode, item.post.uri, () =>
        scorePostByPreference(item.post, prefCode),
      ),
    ),
  )
}

async function fetchFeed(
  client: Client,
  handle: string,
): Promise<app.bsky.feed.defs.$defs.FeedViewPost[]> {
  console.log(`[INFO] Fetching feed for ${handle}...`)
  const hydratedFeed = await getFeed(client)

  logFeed(hydratedFeed, handle)
  console.log(`[INFO] Feed logged for ${handle}`)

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

  const scores = await scoreFeedPosts(caches, feed, account.prefCode!)

  return selectTargetsFromScores(account.strategy, scores).map(
    ({ postIndex, event }) =>
      toInteraction(event, feed[postIndex], postIndex, scores[postIndex]),
  )
}

async function handleAccount(account: AccountConfig, caches: ScoreCaches) {
  console.log(`[INFO] Handling account ${account.handle}...`)

  try {
    const session = await login(account)
    const client = new Client(session)

    const feed = await fetchFeed(client, account.handle)

    if (!feed || feed.length === 0) {
      console.warn(`[WARN] Empty feed for ${account.handle}, skipping signals`)
      return
    }

    if (account.strategy === '0-0') return

    const interactionQueue = await buildInteractionQueue(account, feed, caches)

    if (interactionQueue.length === 0) {
      console.warn(`[WARN] Empty queue for ${account.handle}, skipping signals`)
      return
    }

    await sendInteractions(client, interactionQueue)

    logInteractions(interactionQueue, account.handle)
  } catch (error) {
    console.error(`[ERROR] Failed handling account ${account.handle}:`, error)
  } finally {
    console.log(`[INFO] Done handling account ${account.handle}`)
  }
}

async function main() {
  const accounts = shuffle(loadAccountConfigs())

  const caches = loadCaches()

  console.log('[INFO] Fetching from public API (unauthenticated)...')
  try {
    const publicClient = new Client('https://public.api.bsky.app')

    await fetchFeed(publicClient, 'public')
  } catch (error) {
    console.error('[ERROR] Failed fetching public feed:', error)
  }

  await runInBatches(accounts, MAX_ACCOUNT_CONCURRENCY, (account) =>
    handleAccount(account, caches),
  )
}

main().catch(console.error)
