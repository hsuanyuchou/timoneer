import * as winston from 'winston'

import * as app from './lexicons/app'

export interface EnrichedInteraction
  extends app.bsky.feed.defs.$defs.Interaction {
  postIndex?: number
  reasoning?: string
  alignmentScore?: number
}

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

export function logFeed(
  handle: string,
  hydratedFeed: app.bsky.feed.getFeed.$OutputBody,
) {
  createLogger(`feed-${handle}.jsonl`).info({ hydratedFeed })
}

export function logPublicFeed(hydratedFeed: app.bsky.feed.getFeed.$OutputBody) {
  createLogger('feed-public.jsonl').info({ hydratedFeed })
}

export function logInteractions(
  handle: string,
  interactions: EnrichedInteraction[],
) {
  createLogger(`interaction-${handle}.jsonl`).info({ interactions })
}
