import * as winston from 'winston'

import * as app from './lexicons/app'

export interface EnrichedInteraction
  extends app.bsky.feed.defs.$defs.Interaction {
  postIndex?: number
  reasoning?: string
  alignmentScore?: number
}

export function getLogger(filename: string) {
  if (winston.loggers.has(filename)) {
    return winston.loggers.get(filename)
  }

  return winston.loggers.add(filename, {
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
  getLogger(`feeds-${handle}.jsonl`).info({ hydratedFeed })
}

export function logPublicFeed(hydratedFeed: app.bsky.feed.getFeed.$OutputBody) {
  getLogger('feeds-public.jsonl').info({ hydratedFeed })
}

export function logInteractions(
  handle: string,
  interactions: EnrichedInteraction[],
) {
  getLogger(`interactions-${handle}.jsonl`).info({ interactions })
}

export function logLlmResponse(handle: string, entry: Record<string, unknown>) {
  getLogger(`llm-responses-${handle}.jsonl`).info(entry)
}
