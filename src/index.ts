import { Client } from '@atproto/lex'
import { PasswordSession } from '@atproto/lex-password-session'
import * as dotenv from 'dotenv'
// import { CronJob } from 'cron'
import * as process from 'process'
import * as app from './lexicons/app'
import * as winston from 'winston'

dotenv.config()

function createLogger(filename: string) {
    return winston.createLogger({
        level: "info",
        format: winston.format.combine(
            winston.format.timestamp(),
            winston.format.json(),
        ),
        transports: [new winston.transports.File({ filename })],
    })
}

const logger_public = createLogger("feed-public.log")
const logger_authenticated = createLogger("feed-authenticated.log")

async function login() {
    const service = process.env.BOT_PDS!
    const identifier = process.env.BOT_HANDLE!
    const password = process.env.BOT_PASSWORD!

    const session = await PasswordSession.login({
        service,
        identifier,
        password,
    })
    const client = new Client(session)

    return client
}

async function getFeed(client: Client) {
    const feed = await client.call(app.bsky.feed.getFeed, {
        feed: 'at://did:plc:z72i7hdynmk6r22z27h6tvur/app.bsky.feed.generator/whats-hot',
        limit: 30
    })

    return feed
}

async function main() {
    const client_public = new Client('https://public.api.bsky.app')
    const feed_public = await getFeed(client_public)

    logger_public.info(feed_public)

    const client_authenticated = await login()
    const feed_authenticated = await getFeed(client_authenticated)

    logger_authenticated.info(feed_authenticated)

    // const scheduleExpression = '0 */3 * * *'
    // const job = new CronJob(scheduleExpression, () => makePost(session))
    // job.start()
}

main().catch(console.error)
