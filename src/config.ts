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

export interface AccountConfig {
  nickname: string
  pds: string
  handle: string
  password: string
  signal?: string | undefined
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
