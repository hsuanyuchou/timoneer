import { Client } from '@atproto/lex'

import { getFeed, login, sendInteraction } from './api'
import { AccountConfig, createLogger, loadAccountConfigs } from './config'
import {
  selectFirstFeedContextMatched,
  selectLLMTarget,
  selectRandomTarget,
  TargetSelection,
} from './selection'

async function fetchAndLogFeed(account: AccountConfig) {
  console.log(`🔐 Logging in as ${account.handle}...`)

  const session = await login(account)
  const client = new Client(session)
  const hydratedFeed = await getFeed(client)
  const feedLogger = createLogger(`feed-${account.handle}.jsonl`)

  feedLogger.info({ hydratedFeed: hydratedFeed })
  console.log(`✅ Feed logged`)

  return { client, feed: hydratedFeed.feed }
}

async function sendAndLogSignal(
  client: Client,
  signal: string,
  target: TargetSelection,
  handle: string,
) {
  console.log(`📤 Sending ${signal}...`)

  await sendInteraction(
    client,
    signal,
    target.post.feedContext,
    target.post.post.uri,
    target.post.reqId,
  )
  console.log(`✅ Signal sent`)

  const interactionLogger = createLogger(`interaction-${handle}.jsonl`)

  const logEntry: Record<string, unknown> = {
    event: signal,
    feedContext: target.post.feedContext,
    item: target.post.post.uri,
    reqId: target.post.reqId,
    postIndex: target.postIndex,
  }

  if (target.reasoning) {
    logEntry.reasoning = target.reasoning
  }

  if (target.alignmentScore !== undefined) {
    logEntry.alignmentScore = target.alignmentScore
  }

  interactionLogger.info(logEntry)
  console.log(`✅ Interaction logged`)
}

async function fetchPrivateFeed(account: AccountConfig) {
  try {
    const { client, feed } = await fetchAndLogFeed(account)

    if (!feed || feed.length === 0) {
      console.log('⚠️ Empty feed - skipping signal.')
      return
    }
    if (!account.signal) {
      console.log('⚠️ No signal configured - control group.')
      return
    }

    let target: TargetSelection | null = null

    if (account.strategy === 'random') {
      target = selectRandomTarget(feed)
    } else if (account.strategy === 'llm') {
      target = await selectLLMTarget(feed, account.preference!)
    } else if (account.strategy) {
      target = selectFirstFeedContextMatched(feed, account.strategy)
    }

    if (!target) {
      return
    }

    await sendAndLogSignal(client, account.signal, target, account.handle)
  } catch (error) {
    console.error(`❌ Error fetching feed for ${account.handle}:`, error)
  }
}

async function fetchAllFeeds(accounts: AccountConfig[]) {
  console.log(`📊 Fetching feeds for ${accounts.length} account(s)...`)

  console.info(`Fetching from public API (unauthenticated)...`)
  try {
    const client_public = new Client('https://public.api.bsky.app')
    const hydratedFeed_public = await getFeed(client_public)
    const feedLogger_public = createLogger('feed-public.jsonl')

    feedLogger_public.info({ hydratedFeed: hydratedFeed_public })
    console.log('✅ Public feed logged')
  } catch (error) {
    console.error('❌ Error fetching public feed:', error)
  }

  for (const account of accounts) {
    await fetchPrivateFeed(account)
  }
}

async function main() {
  const accounts = loadAccountConfigs()

  console.log(`✅ Found ${accounts.length} account(s)`)

  await fetchAllFeeds(accounts)
}

main().catch(console.error)
