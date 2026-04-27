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

export const KNOWN_STRATEGIES = ['random', 'llm'] as const

export type Strategy = (typeof KNOWN_STRATEGIES)[number]

export const WHATS_HOT_URI =
  'at://did:plc:z72i7hdynmk6r22z27h6tvur/app.bsky.feed.generator/whats-hot'
