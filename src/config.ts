import * as dotenv from 'dotenv'
import * as fs from 'fs'
import * as path from 'path'
import * as process from 'process'
import * as winston from 'winston'

import { KNOWN_SIGNALS, KNOWN_STRATEGIES, Signal, Strategy } from './constants'

export function createLogger(filename: string) {
  return winston.createLogger({
    level: 'info',
    format: winston.format.combine(
      winston.format.timestamp(),
      winston.format.json(),
    ),
    transports: [new winston.transports.File({ filename })],
  })
}

export interface AccountConfig {
  nickname: string
  pds: string
  handle: string
  password: string
  signal?: Signal
  strategy?: Strategy
  preference?: string
}

function validateEnvConfig(envConfig: Record<string, string>): void {
  if (!envConfig.BOT_PDS || !envConfig.BOT_HANDLE || !envConfig.BOT_PASSWORD)
    throw new Error('Missing BOT_PDS, BOT_HANDLE, or BOT_PASSWORD')

  if (
    envConfig.BOT_SIGNAL &&
    !KNOWN_SIGNALS.includes(envConfig.BOT_SIGNAL as Signal)
  )
    throw new Error(`Invalid BOT_SIGNAL="${envConfig.BOT_SIGNAL}"`)

  if (
    envConfig.BOT_STRATEGY &&
    !KNOWN_STRATEGIES.includes(envConfig.BOT_STRATEGY as Strategy)
  )
    throw new Error(`Invalid BOT_STRATEGY="${envConfig.BOT_STRATEGY}"`)

  if (envConfig.BOT_STRATEGY === 'llm' && !envConfig.BOT_PREFERENCE)
    throw new Error('BOT_STRATEGY="llm" requires BOT_PREFERENCE')
}

function buildAccountConfig(
  nickname: string,
  envConfig: Record<string, string | undefined>,
): AccountConfig {
  return {
    nickname,
    pds: envConfig.BOT_PDS!,
    handle: envConfig.BOT_HANDLE!,
    password: envConfig.BOT_PASSWORD!,
    ...(envConfig.BOT_SIGNAL && { signal: envConfig.BOT_SIGNAL as Signal }),
    ...(envConfig.BOT_STRATEGY && {
      strategy: envConfig.BOT_STRATEGY as Strategy,
    }),
    ...(envConfig.BOT_PREFERENCE && { preference: envConfig.BOT_PREFERENCE }),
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
    console.log(`Loading ${file}...`)

    const envPath = path.join(envDir, file)
    const envConfig = dotenv.parse(fs.readFileSync(envPath, 'utf-8'))

    validateEnvConfig(envConfig)

    const nickname = file.replace(/^\.env\./, '')
    const account = buildAccountConfig(nickname, envConfig)
    accounts.push(account)
  }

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
      '⚠️ .env.aws.anthropic not found - AWS Bedrock features will be unavailable',
    )
  }
}
