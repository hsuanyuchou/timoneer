import { Client } from '@atproto/lex'
import { PasswordSession } from '@atproto/lex-password-session'
import * as dotenv from 'dotenv'
// import { CronJob } from 'cron'
import * as process from 'process'
import * as app from './lexicons/app'

dotenv.config()

async function login() {
    const service = process.env.BOT_PDS!
    const identifier = process.env.BOT_HANDLE!
    const password = process.env.BOT_PASSWORD!

    const session = await PasswordSession.login({
        service,
        identifier,
        password,
    })

    return session
}

async function makePost(session: PasswordSession) {
    const client = new Client(session)

    const feed = await client.call(app.bsky.feed.getFeed, {
        feed: 'at://did:plc:z72i7hdynmk6r22z27h6tvur/app.bsky.feed.generator/whats-hot',
        limit: 30
    })

    console.log(JSON.stringify(feed))
}

async function main() {
    const session = await login()

    await makePost(session)

    // const scheduleExpression = '0 */3 * * *'
    // const job = new CronJob(scheduleExpression, () => makePost(session))
    // job.start()
}

main().catch(console.error)
