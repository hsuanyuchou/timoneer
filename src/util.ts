import * as app from './lexicons/app'

export function findTargetPost(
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
