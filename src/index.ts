import { Client } from '@atproto/lex'
import { PasswordSession } from '@atproto/lex-password-session'
import * as dotenv from 'dotenv'
import { CronJob } from 'cron'
import * as process from 'process'
import * as fs from 'fs'
import * as path from 'path'
import * as app from './lexicons/app'
import * as winston from 'winston'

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
          name: file.replace(/^\.env\./, ''), // Extract account name from filename
          pds: envConfig.BOT_PDS,
          handle: envConfig.BOT_HANDLE,
          password: envConfig.BOT_PASSWORD,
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

function createAccountLogger(accountName: string) {
  return createLogger(`feed-${accountName}.jsonl`)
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

async function fetchAllFeeds(accounts: AccountConfig[]) {
  console.log(`📊 Fetching feeds for ${accounts.length} account(s)...`)

  console.info(`Fetching from public API (unauthenticated)...`)
  try {
    const client_public = new Client('https://public.api.bsky.app')
    const feed_public = await getFeed(client_public)
    const logger_public = createLogger('feed-public.jsonl')

    logger_public.info({
      account: 'public',
      data: feed_public,
    })
    console.log('✅ Public feed logged')
  } catch (error) {
    console.error('❌ Error fetching public feed:', error)
  }

  for (const account of accounts) {
    console.log(`🔐 Logging in as ${account.handle}...`)
    try {
      const client = await login(account)
      const feed = await getFeed(client)
      const logger = createAccountLogger(account.name)
      logger.info({
        account: account.handle,
        data: feed,
      })
      console.log(`✅ Feed logged for ${account.handle}`)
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
