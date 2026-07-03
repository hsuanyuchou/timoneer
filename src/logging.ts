import * as winston from 'winston'

import * as app from './lexicons/app'
import { Score } from './constants'

export interface InteractionRecord
  extends app.bsky.feed.defs.$defs.Interaction {
  postIndex?: number
  score?: Score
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
  hydratedFeed: app.bsky.feed.getFeed.$OutputBody,
  handle: string,
) {
  getLogger(`feeds-${handle}.jsonl`).info({ hydratedFeed })
}

export function logInteractions(
  interactions: InteractionRecord[],
  handle: string,
) {
  getLogger(`interactions-${handle}.jsonl`).info({ interactions })
}

export function logLlmResponse(
  entry: Record<string, unknown>,
  prefCode: string,
) {
  getLogger(`llm-responses-${prefCode}.jsonl`).info(entry)
}
