import { AtUriString, Client } from '@atproto/lex'
import { PasswordSession } from '@atproto/lex-password-session'
import { CronJob } from 'cron'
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
  name: string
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
          name: file.replace(/^\.env\./, ''),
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

async function login(config: AccountConfig): Promise<Client> {
  const session = await PasswordSession.login({
    service: config.pds,
    identifier: config.handle,
    password: config.password,
  })
  return new Client(session)
}

async function getFeed(client: Client) {
  const feed = await client.call(app.bsky.feed.getFeed, {
    feed: 'at://did:plc:z72i7hdynmk6r22z27h6tvur/app.bsky.feed.generator/whats-hot',
    limit: 30,
  })

  return feed
}

function findPostByFeedContext(
  hydratedFeed: {
    feed: app.bsky.feed.defs.$defs.FeedViewPost[]
    cursor?: string | undefined
  },
  contextMatch: string,
): app.bsky.feed.defs.$defs.FeedViewPost | null {
  if (!hydratedFeed.feed || hydratedFeed.feed.length === 0) {
    return null
  }

  return (
    hydratedFeed.feed.find((item) =>
      item.feedContext?.includes(contextMatch),
    ) || null
  )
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
    console.error(`Error sending interaction for post ${postUri}:`, error)

    throw error
  }
}

async function fetchAllFeeds(accounts: AccountConfig[]) {
  console.log(`📊 Fetching feeds for ${accounts.length} account(s)...`)

  console.info(`Fetching from public API (unauthenticated)...`)
  try {
    const client_public = new Client('https://public.api.bsky.app')
    const hydratedFeed_public = await getFeed(client_public)
    const feedLogger_public = createLogger('feed-public.jsonl')

    feedLogger_public.info({
      hydratedFeed: hydratedFeed_public,
    })
    console.log('✅ Public feed logged')
  } catch (error) {
    console.error('❌ Error fetching public feed:', error)
  }

  for (const account of accounts) {
    console.log(`🔐 Logging in as ${account.handle}...`)
    try {
      const client = await login(account)
      const hydratedFeed = await getFeed(client)
      const feedLogger = createLogger(`feed-${account.name}.jsonl`)

      feedLogger.info({
        hydratedFeed: hydratedFeed,
      })
      console.log(`✅ Feed logged for ${account.handle}`)

      if (account.signal && KNOWN_SIGNALS.includes(account.signal)) {
        console.log(
          `🔍 Looking for post with feedContext containing 't-pets-blip2' for ${account.handle}...`,
        )

        const targetPost = findPostByFeedContext(hydratedFeed, 't-pets-blip2')

        if (targetPost) {
          console.log(
            `📤 Found target post ${targetPost.post.uri}, sending requestMore signal...`,
          )
          try {
            await sendInteraction(
              client,
              account.signal,
              targetPost.feedContext,
              targetPost.post.uri,
              targetPost.reqId,
            )
            console.log(
              `✅ Successfully sent requestMore signal for ${account.handle}`,
            )

            const interaction_logger = createLogger(
              `interaction-${account.name}.jsonl`,
            )

            interaction_logger.info({
              event: account.signal,
              feedContext: targetPost.feedContext,
              item: targetPost.post.uri,
              reqId: targetPost.reqId,
            })
            console.log(`✅ Feed logged for ${account.handle}`)
          } catch (error) {
            console.error(
              `❌ Failed to send signal for ${account.handle}:`,
              error,
            )
          }
        } else {
          console.log(
            `⚠️  No post with 't-pets-blip2' feedContext found for ${account.handle}`,
          )
        }
      } else {
        console.log('⚠️ No known signal found.')
      }
    } catch (error) {
      console.error(`❌ Error fetching feed for ${account.handle}:`, error)
    }
  }
}

async function main() {
  const accounts = loadAccountConfigs()

  if (accounts.length === 0) {
    console.error(
      '❌ No account configurations found. Create .env.account* files.',
    )
    process.exit(1)
  }

  console.log(
    `🎯 Found ${accounts.length} account(s): ${accounts.map((a) => a.handle).join(', ')}`,
  )

  const scheduleExpression = '*/30 * * * *' // Every 30 minutes

  const job = new CronJob(scheduleExpression, async () => {
    await fetchAllFeeds(accounts)
  })

  job.start()
  console.log('⏰ Cron job started. Running every 30 minutes.')
  console.log('Press Ctrl+C to stop.')
}

main().catch(console.error)
