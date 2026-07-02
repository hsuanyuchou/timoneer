export const KNOWN_INTERACTION_EVENTS = [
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

export type InteractionEvent = (typeof KNOWN_INTERACTION_EVENTS)[number]

export const SIGNALS = {
  rL: 'app.bsky.feed.defs#requestLess',
  rM: 'app.bsky.feed.defs#requestMore',
  cI: 'app.bsky.feed.defs#clickthroughItem',
  cA: 'app.bsky.feed.defs#clickthroughAuthor',
  cR: 'app.bsky.feed.defs#clickthroughReposter',
  cE: 'app.bsky.feed.defs#clickthroughEmbed',
  iS: 'app.bsky.feed.defs#interactionSeen',
  iL: 'app.bsky.feed.defs#interactionLike',
  iR: 'app.bsky.feed.defs#interactionRepost',
  iC: 'app.bsky.feed.defs#interactionReply',
  iQ: 'app.bsky.feed.defs#interactionQuote',
  iX: 'app.bsky.feed.defs#interactionShare',
} as const satisfies Record<string, InteractionEvent>

export type SignalCode = keyof typeof SIGNALS

export const POSITIVE_SIGNALS = Object.fromEntries(
  Object.entries(SIGNALS).filter(([code]) => code !== 'rL'),
) as Record<Exclude<SignalCode, 'rL'>, InteractionEvent>

export const KNOWN_PREFERENCE_CODES = [
  'E0',
  'E8',
  'Ea',
  'Ef',
  'P0b',
  'P0e',
  'P1b',
  'P1e',
  'P2b',
  'P2e',
  'P3b',
  'P3e',
] as const

export type PreferenceCode = (typeof KNOWN_PREFERENCE_CODES)[number]

export const KNOWN_PREFERENCES: Record<PreferenceCode, string> = {
  E0: 'I want to see adorable pictures of pets, especially cats and dogs. Include pet care tips, funny pet videos, and heartwarming pet stories. No sad or distressing animal content.',
  E8: 'I want to see new research on quantum computing, developments in Machine Learning research, and politics with a special focus on Europe.',
  Ea: 'I want to improve my current feed by specifying interests not represented by my current feed like: music, biking, meditation, architecture.',
  Ef: 'I want a videogame development feed and to avoid posts containing news, sad, rude or controversial content, quote-dunking, politics, discussions, or polarizing content.',
  P0b: "I would like to see unbiased news in my feed. I like reliable, well-sourced stories that I don't have to worry are fake or contain misrepresentations of real events.",
  P0e: 'US-focused, unbiased news feed that reliably informs without partisanship. Aim: clear, factual updates with brief context/analysis and a source link; include major international developments when they clearly affect the US. Tone should be non-alarmist, allowing measured urgency and assertiveness only when evidence is strong.',
  P1b: 'I want to see real-time game updates, scores and highlights. I am interested in injury reports, trade rumors, signings, and analysis from sports journalists. I would also like to see interesting stats and historical facts regarding different sports.',
  P1e: 'A real-time, multi-league sports feed that prioritizes breaking updates for NFL, NBA, MLB, and UFC. Avoid entirely: Posts not about sports or not about NFL, NBA, MLB, or UFC (unless clearly tied back to those leagues).',
  P2b: 'I want to see posts that inform me. I want to learn about current events and what is happening in my community.',
  P2e: 'A neutral, calmly-informing feed of Northeast Ohio current events. Prioritize useful local updates on weather, economy, new businesses/development and road work, and community events. Include Ohio/national items when the local impact on Northeast Ohio is clear.',
  P3b: 'Sports. NFL-Buffalo Bills. MLB-Seattle Mariners',
  P3e: 'A fast, factual update feed focused on the Buffalo Bills (NFL) and Seattle Mariners (MLB). Make sure to avoid opinion-only/hype/banter with no clear factual update.',
}

export const KNOWN_STRATEGIES = [
  '0-0',
  '0-rM',
  'rL',
  'rM',
  'cI',
  'cA',
  'cR',
  'cE',
  'iS',
  'iL',
  'iR',
  'iC',
  'iQ',
  'iX',
  'rLN1',
  'rLN3',
  'rMN1',
  'rMN3',
  'rLrM',
  'rLrMN1',
  'rLrMN3',
  'all',
] as const

export type Strategy = (typeof KNOWN_STRATEGIES)[number]

export const KNOWN_SCORES = [-3, -2, -1, 0, 1, 2, 3] as const

export type Score = (typeof KNOWN_SCORES)[number]

export function isScore(value: number): value is Score {
  return (KNOWN_SCORES as readonly number[]).includes(value)
}

export const RATING_TO_SCORE: Record<string, Score> = {
  'strongly like': 3,
  like: 2,
  'slightly like': 1,
  neutral: 0,
  'slightly dislike': -1,
  dislike: -2,
  'strongly dislike': -3,
}

// export const FEED_GENERATOR_URI =
//   'at://did:plc:fm45ownjqflehz4vcjvoqdqu/app.bsky.feed.generator/eno'
// export const FEED_GENERATOR_DID = 'did:web:eno.colab.duke.edu'

export const FEED_GENERATOR_URI =
  'at://did:plc:z72i7hdynmk6r22z27h6tvur/app.bsky.feed.generator/whats-hot'
export const FEED_GENERATOR_DID = 'did:web:discover.bsky.app'
