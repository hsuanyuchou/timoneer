import * as dotenv from 'dotenv'
import * as fs from 'fs'
import * as path from 'path'
import * as process from 'process'

import { KNOWN_INTERACTION_EVENTS, InteractionEvent } from './constants'

export interface AccountConfig {
  nickname: string
  pds: string
  handle: string
  password: string
  signal: InteractionEvent | ''
  strategy: string
  preference: string
  sendAllInteractionSeen: boolean
}

function validateEnvConfig(envConfig: Record<string, string>): void {
  if (!envConfig.BOT_PDS || !envConfig.BOT_HANDLE || !envConfig.BOT_PASSWORD)
    throw new Error('Missing BOT_PDS, BOT_HANDLE, or BOT_PASSWORD')

  if (
    envConfig.BOT_SIGNAL &&
    !KNOWN_INTERACTION_EVENTS.includes(
      envConfig.BOT_SIGNAL as InteractionEvent,
    )
  )
    throw new Error(`Invalid BOT_SIGNAL="${envConfig.BOT_SIGNAL}"`)

  if (envConfig.BOT_SIGNAL && !envConfig.BOT_STRATEGY)
    throw new Error(
      `BOT_SIGNAL="${envConfig.BOT_SIGNAL}" requires BOT_STRATEGY`,
    )

  if (envConfig.BOT_STRATEGY && !envConfig.BOT_SIGNAL)
    throw new Error(
      `BOT_STRATEGY="${envConfig.BOT_STRATEGY}" requires BOT_SIGNAL`,
    )

  if (envConfig.BOT_STRATEGY?.startsWith('llm') && !envConfig.BOT_PREFERENCE)
    throw new Error(
      `BOT_STRATEGY="${envConfig.BOT_STRATEGY}" requires BOT_PREFERENCE`,
    )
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
    signal: (envConfig.BOT_SIGNAL as InteractionEvent) ?? '',
    strategy: envConfig.BOT_STRATEGY ?? '',
    preference: envConfig.BOT_PREFERENCE ?? '',
    sendAllInteractionSeen: envConfig.BOT_SEND_ALL_INTERACTIONSEEN === 'true',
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
