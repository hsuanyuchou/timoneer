import * as fs from 'fs'

import { KNOWN_PREFERENCE_CODES, Score, isScore } from './constants'

export interface CacheEntry {
  uri: string
  score: Score
}

function loadCacheFile(prefcode: string): Map<string, Score> {
  const cache = new Map<string, Score>()
  const path = `cache/scores-${prefcode}.tsv`

  if (!fs.existsSync(path)) return cache

  for (const line of fs.readFileSync(path, 'utf-8').split('\n')) {
    if (!line.trim()) continue

    const [uri, scoreStr] = line.split('\t')
    const score = Number(scoreStr)

    if (!uri || !isScore(score)) {
      console.warn(`WARNING Skipping bad cache line in ${path}: ${line}`)
      continue
    }

    cache.set(uri, score)
  }

  return cache
}

export class ScoreCache {
  private cache: Map<string, Map<string, Score>>

  constructor(cache: Map<string, Map<string, Score>>) {
    this.cache = cache
  }
}

export function loadCache(): ScoreCache {
  const cache = new Map<string, Map<string, Score>>()

  for (const prefcode of KNOWN_PREFERENCE_CODES) {
    cache.set(prefcode, loadCacheFile(prefcode))
  }

  return new ScoreCache(cache)
}
