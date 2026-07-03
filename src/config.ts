import * as dotenv from 'dotenv'
import * as fs from 'fs'
import * as path from 'path'
import * as process from 'process'

import {
  KNOWN_PREFERENCE_CODES,
  KNOWN_STRATEGIES,
  PreferenceCode,
  Strategy,
} from './constants'

export interface AccountConfig {
  pds: string
  handle: string
  password: string
  strategy: Strategy
  prefCode?: PreferenceCode
}

function validateEnvConfig(envConfig: dotenv.DotenvParseOutput): void {
  if (!envConfig.BOT_PDS || !envConfig.BOT_HANDLE || !envConfig.BOT_PASSWORD)
    throw new Error('Missing BOT_PDS, BOT_HANDLE, or BOT_PASSWORD')

  if (!envConfig.BOT_STRATEGY) throw new Error('Missing BOT_STRATEGY')

  if (!KNOWN_STRATEGIES.includes(envConfig.BOT_STRATEGY as Strategy))
    throw new Error(`Invalid BOT_STRATEGY="${envConfig.BOT_STRATEGY}"`)

  if (envConfig.BOT_STRATEGY !== '0-0' && envConfig.BOT_STRATEGY !== '0-rM') {
    if (!envConfig.BOT_PREFCODE)
      throw new Error(
        `BOT_STRATEGY="${envConfig.BOT_STRATEGY}" requires BOT_PREFCODE`,
      )

    if (
      !KNOWN_PREFERENCE_CODES.includes(envConfig.BOT_PREFCODE as PreferenceCode)
    )
      throw new Error(`Invalid BOT_PREFCODE="${envConfig.BOT_PREFCODE}"`)
  }
}

function buildAccountConfig(
  envConfig: dotenv.DotenvParseOutput,
): AccountConfig {
  validateEnvConfig(envConfig)

  return {
    pds: envConfig.BOT_PDS!,
    handle: envConfig.BOT_HANDLE!,
    password: envConfig.BOT_PASSWORD!,
    strategy: envConfig.BOT_STRATEGY as Strategy,
    prefCode: envConfig.BOT_PREFCODE as PreferenceCode | undefined,
  }
}

export function loadAccountConfigs(
  pattern: string = '.env.account',
): AccountConfig[] {
  const accounts: AccountConfig[] = []
  const envDir = process.cwd()

  const files = fs.readdirSync(envDir)
  const accountEnvFiles = files.filter((file) => file.startsWith(pattern))

  for (const file of accountEnvFiles) {
    console.log(`[INFO] Loading ${file}...`)
    const envPath = path.join(envDir, file)
    const envConfig = dotenv.parse(fs.readFileSync(envPath, 'utf-8'))

    const account = buildAccountConfig(envConfig)
    accounts.push(account)
    console.log(`[INFO] Loaded account ${account.handle}`)
  }

  console.log(`[INFO] Found ${accounts.length} account(s)`)

  return accounts
}

export function loadAwsCredentials(): void {
  const envPath = path.join(process.cwd(), '.env.aws.anthropic')

  if (fs.existsSync(envPath)) {
    const envConfig = dotenv.parse(fs.readFileSync(envPath, 'utf-8'))

    if (envConfig.AWS_BEARER_TOKEN_BEDROCK) {
      process.env.AWS_BEARER_TOKEN_BEDROCK = envConfig.AWS_BEARER_TOKEN_BEDROCK
    }
    if (envConfig.CLAUDE_CODE_USE_BEDROCK) {
      process.env.CLAUDE_CODE_USE_BEDROCK = envConfig.CLAUDE_CODE_USE_BEDROCK
    }
    if (envConfig.AWS_REGION) {
      process.env.AWS_REGION = envConfig.AWS_REGION
    }
    if (envConfig.ANTHROPIC_DEFAULT_OPUS_MODEL) {
      process.env.ANTHROPIC_DEFAULT_OPUS_MODEL =
        envConfig.ANTHROPIC_DEFAULT_OPUS_MODEL
    }
    if (envConfig.ANTHROPIC_DEFAULT_SONNET_MODEL) {
      process.env.ANTHROPIC_DEFAULT_SONNET_MODEL =
        envConfig.ANTHROPIC_DEFAULT_SONNET_MODEL
    }
    if (envConfig.ANTHROPIC_DEFAULT_HAIKU_MODEL) {
      process.env.ANTHROPIC_DEFAULT_HAIKU_MODEL =
        envConfig.ANTHROPIC_DEFAULT_HAIKU_MODEL
    }
  } else {
    console.warn(
      '[WARN] .env.aws.anthropic not found, AWS Bedrock features will be unavailable',
    )
  }
}
