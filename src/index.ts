import { AtUriString, Client } from '@atproto/lex'
import { PasswordSession } from '@atproto/lex-password-session'
import * as dotenv from 'dotenv'
import * as fs from 'fs'
import * as path from 'path'
import * as process from 'process'
import * as winston from 'winston'

import * as app from './lexicons/app'

const KNOWN_SIGNALS = [
  'app.bsky.feed.defs#requestLess',
  'app.bsky.feed.defs#requestMore',
  'app.bsky.feed.defs#clickthroughItem',
  'app.bsky.feed.defs#clickthroughAuthor',
  'app.bsky.feed.defs#clickthroughReposter',
  'app.bsky.feed.defs#clickthroughEmbed',
  'app.bsky.feed.defs#interactionSeen',
  'app.bsky.feed.defs#interactionLike',
  'app.bsky.feed.defs#interactionRepost',
  'app.bsky.feed.defs#interactionReply',
  'app.bsky.feed.defs#interactionQuote',
  'app.bsky.feed.defs#interactionShare',
]

function createLogger(filename: string) {
  return winston.createLogger({
    level: 'info',
    format: winston.format.combine(
      winston.format.timestamp(),
      winston.format.json(),
    ),
    transports: [new winston.transports.File({ filename })],
  })
}

interface AccountConfig {
  nickname: string
  pds: string
  handle: string
  password: string
  signal?: string | undefined
}

function loadAccountConfigs(pattern: string = '.env.account'): AccountConfig[] {
  const accounts: AccountConfig[] = []
  const envDir = process.cwd()

  try {
    const files = fs.readdirSync(envDir)
    const accountEnvFiles = files.filter((file) => file.startsWith(pattern))

    accountEnvFiles.forEach((file) => {
      const envPath = path.join(envDir, file)
      const envConfig = dotenv.parse(fs.readFileSync(envPath, 'utf-8'))

      if (envConfig.BOT_PDS && envConfig.BOT_HANDLE && envConfig.BOT_PASSWORD) {
        accounts.push({
          nickname: file.replace(/^\.env\./, ''),
          pds: envConfig.BOT_PDS,
          handle: envConfig.BOT_HANDLE,
          password: envConfig.BOT_PASSWORD,
          signal: envConfig.BOT_SIGNAL,
        })
      } else {
        console.warn(
          `⚠️  Skipping ${file}: Missing required variables (BOT_PDS, BOT_HANDLE, BOT_PASSWORD)`,
        )
      }
    })
  } catch (error) {
    console.error('Error loading account configurations:', error)
  }

  return accounts
}

async function login(config: AccountConfig): Promise<PasswordSession> {
  return PasswordSession.login({
    service: config.pds,
    identifier: config.handle,
    password: config.password,
  })
}

async function getFeed(client: Client) {
  const feed = await client.call(app.bsky.feed.getFeed, {
    feed: 'at://did:plc:z72i7hdynmk6r22z27h6tvur/app.bsky.feed.generator/whats-hot',
    limit: 30,
  })

  return feed
}

function findTargetPost(
  hydratedFeed: {
    feed: app.bsky.feed.defs.$defs.FeedViewPost[]
    cursor?: string | undefined
  },
  contextMatch: string,
): app.bsky.feed.defs.$defs.FeedViewPost {
  console.log(`🔍 Finding target post...`)

  if (!hydratedFeed.feed || hydratedFeed.feed.length === 0)
    throw new Error('The hydrated feed is empty or undefined.')

  const targetPost = hydratedFeed.feed.find((item) =>
    item.feedContext?.includes(contextMatch),
  )

  if (!targetPost)
    throw new Error(`No post found matching context: ${contextMatch}`)

  return targetPost
}

async function sendInteraction(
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
        feed: 'at://did:plc:z72i7hdynmk6r22z27h6tvur/app.bsky.feed.generator/whats-hot',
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

    const targetPost = findTargetPost(hydratedFeed, 't-pets-blip2')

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
