import * as dotenv from 'dotenv'
import * as fs from 'fs'
import * as path from 'path'
import * as process from 'process'
import * as winston from 'winston'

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

export type SignalStrategy = 'requestLess' | 'requestMore' | 'both'

export interface AccountConfig {
  nickname: string
  pds: string
  handle: string
  password: string
  signal?: string | undefined
  signalStrategy?: SignalStrategy
  preference?: string | undefined
}

export function loadAccountConfigs(
  pattern: string = '.env.account',
): AccountConfig[] {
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
          preference: envConfig.BOT_PREFERENCE,
          signalStrategy: envConfig.BOT_SIGNAL_STRATEGY as SignalStrategy,
        })
      } else {
        console.warn(
          `⚠️ Skipping ${file}: Missing required variables (BOT_PDS, BOT_HANDLE, BOT_PASSWORD)`,
        )
      }
    })
  } catch (error) {
    console.error('❌ Error loading account configurations:', error)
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
