import { Client } from '@atproto/lex'
import { PasswordSession } from '@atproto/lex-password-session'

import * as app from './lexicons/app'
import { AccountConfig } from './config'
import { FEED_GENERATOR_URI, FEED_GENERATOR_DID } from './constants'

export async function login(config: AccountConfig): Promise<PasswordSession> {
  console.log(`[INFO] Logging in as ${config.handle}...`)
  try {
    const session = await PasswordSession.login({
      service: config.pds,
      identifier: config.handle,
      password: config.password,
    })

    console.log(`[INFO] Logged in as ${config.handle}`)
    return session
  } catch (error) {
    console.error(`[ERROR] Failed logging in as ${config.handle}:`, error)
    throw error
  }
}

export async function getFeed(client: Client) {
  const feed = await client.call(app.bsky.feed.getFeed, {
    feed: FEED_GENERATOR_URI,
    limit: 30,
  })

  return feed
}

export async function sendInteractions(
  client: Client,
  interactions: app.bsky.feed.defs.$defs.Interaction[],
) {
  console.log(`[INFO] Sending ${interactions.length} interaction(s)...`)

  try {
    const result = await client.xrpc(app.bsky.feed.sendInteractions, {
      headers: { 'atproto-proxy': `${FEED_GENERATOR_DID}#bsky_fg` },
      body: {
        feed: FEED_GENERATOR_URI,
        interactions: interactions.map((i) => ({
          event: i.event,
          feedContext: i.feedContext ?? '',
          item: i.item,
          reqId: i.reqId ?? '',
        })),
      },
    })

    console.log('[INFO] Interactions sent')

    return result
  } catch (error) {
    console.error('[ERROR] Failed sending interaction(s):', error)
    throw error
  }
}
