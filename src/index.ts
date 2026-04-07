import { Client } from '@atproto/lex'

import { getFeed, login, sendInteraction } from './api'
import { AccountConfig, createLogger, loadAccountConfigs } from './config'
import { KNOWN_SIGNALS } from './constants'
import { findTargetPost, findTargetPostByPreference } from './util'

async function fetchPrivateFeed(account: AccountConfig) {
  console.log(`🔐 Logging in as ${account.handle}...`)

  try {
    const session = await login(account)
    const client = new Client(session)
    const hydratedFeed = await getFeed(client)
    const feedLogger = createLogger(`feed-${account.handle}.jsonl`)

    feedLogger.info({ hydratedFeed: hydratedFeed })
    console.log(`✅ Feed logged`)

    if (!account.signal) {
      console.log('⚠️ Signal not configured.')
      return
    }
    if (!(account.signal && KNOWN_SIGNALS.includes(account.signal))) {
      console.log(`⚠️ Signal ${account.signal} unknown.`)
      return
    }

    let targetPost
    if (account.preference) {
      targetPost = await findTargetPostByPreference(
        hydratedFeed.feed,
        account.preference,
      )
    } else {
      targetPost = findTargetPost(hydratedFeed.feed, 't-pets-blip2')
    }

    console.log(`✅ Target post found`)
    console.log(`📤 Sending ${account.signal}...`)

    await sendInteraction(
      client,
      account.signal,
      targetPost.feedContext,
      targetPost.post.uri,
      targetPost.reqId,
    )
    console.log(`✅ Signal sent`)

    const interaction_logger = createLogger(
      `interaction-${account.handle}.jsonl`,
    )

    interaction_logger.info({
      event: account.signal,
      feedContext: targetPost.feedContext,
      item: targetPost.post.uri,
      reqId: targetPost.reqId,
    })
    console.log(`✅ Interaction logged`)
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
