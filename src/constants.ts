export const KNOWN_SIGNALS = [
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
] as const

export type Signal = (typeof KNOWN_SIGNALS)[number]

export const SIGNAL_SEEN = 'app.bsky.feed.defs#interactionSeen'
export const SIGNAL_MORE = 'app.bsky.feed.defs#requestMore'
export const SIGNAL_LESS = 'app.bsky.feed.defs#requestLess'

// export const FEED_GENERATOR_URI =
//   'at://did:plc:fm45ownjqflehz4vcjvoqdqu/app.bsky.feed.generator/eno'
// export const FEED_GENERATOR_DID = 'did:web:eno.colab.duke.edu'

export const FEED_GENERATOR_URI =
  'at://did:plc:z72i7hdynmk6r22z27h6tvur/app.bsky.feed.generator/whats-hot'
export const FEED_GENERATOR_DID = 'did:web:discover.bsky.app'
