import { AtUriString, Client } from '@atproto/lex'
import { PasswordSession } from '@atproto/lex-password-session'

import * as app from './lexicons/app'
import { AccountConfig } from './config'
import { WHATS_HOT_URI } from './constants'

export async function login(config: AccountConfig): Promise<PasswordSession> {
  return PasswordSession.login({
    service: config.pds,
    identifier: config.handle,
    password: config.password,
  })
}

export async function getFeed(client: Client) {
  const feed = await client.call(app.bsky.feed.getFeed, {
    feed: WHATS_HOT_URI,
    limit: 30,
  })

  return feed
}

export async function sendInteraction(
  client: Client,
  signal: string,
  feedContext: string = '',
  postUri: AtUriString,
  reqId: string = '',
) {
  try {
    const result = await client.xrpc(app.bsky.feed.sendInteractions, {
      headers: { 'atproto-proxy': 'did:web:discover.bsky.app#bsky_fg' },
      body: {
        feed: WHATS_HOT_URI,
        interactions: [
          {
            event: signal,
            feedContext: feedContext,
            item: postUri,
            reqId: reqId,
          },
        ],
      },
    })

    return result
  } catch (error) {
    console.error(`❌ Error sending interaction for post ${postUri}:`, error)

    throw error
  }
}
