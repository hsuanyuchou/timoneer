import { Client } from '@atproto/lex'

import { getFeed, login, sendInteraction } from './api'
import { AccountConfig, createLogger, loadAccountConfigs } from './config'
import { KNOWN_SIGNALS } from './constants'
import {
  findTargetPost,
  findTargetPostByPreference,
  findTargetPostsByPreferenceAndStrategy,
} from './util'

async function fetchPrivateFeed(account: AccountConfig) {
  console.log(`🔐 Logging in as ${account.handle}...`)

  try {
    const session = await login(account)
    const client = new Client(session)
    const hydratedFeed = await getFeed(client)
    const feedLogger = createLogger(`feed-${account.handle}.jsonl`)

    feedLogger.info({ hydratedFeed: hydratedFeed })
    console.log(`✅ Feed logged`)

    // Phase 2: New signal strategy approach
    if (account.signalStrategy) {
      if (!account.preference) {
        console.log('⚠️ Signal strategy configured without preference.')
        return
      }

      const recommendations = await findTargetPostsByPreferenceAndStrategy(
        hydratedFeed.feed,
        account.preference,
        account.signalStrategy,
      )

      if (recommendations.length === 0) {
        console.log('⚠️ No recommendations - skipping interactions.')
        return
      }

      const interaction_logger = createLogger(
        `interaction-${account.handle}.jsonl`,
      )

      for (const rec of recommendations) {
        const targetPost = hydratedFeed.feed[rec.postIndex]
        if (!targetPost) {
          console.error(
            `⚠️ Post at index ${rec.postIndex} not found - skipping`,
          )
          continue
        }

        console.log(`📤 Sending ${rec.signal}...`)

        await sendInteraction(
          client,
          rec.signal,
          targetPost.feedContext,
          targetPost.post.uri,
          targetPost.reqId,
        )
        console.log(`✅ Signal sent`)

        interaction_logger.info({
          event: rec.signal,
          feedContext: targetPost.feedContext,
          item: targetPost.post.uri,
          reqId: targetPost.reqId,
          strategy: account.signalStrategy,
          preference: account.preference,
          reasoning: rec.reasoning,
          postIndex: rec.postIndex,
        })
        console.log(`✅ Interaction logged`)
      }

      return
    }

    // Phase 1: Legacy signal approach (for backward compatibility)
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
