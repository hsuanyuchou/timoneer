import * as fs from 'fs'

import {
  KNOWN_PREFERENCE_CODES,
  PreferenceCode,
  Score,
  isScore,
} from './constants'

const CACHE_DIR = 'cache'

function cachePath(prefcode: PreferenceCode): string {
  return `${CACHE_DIR}/scores-${prefcode}.tsv`
}

export class ScoreCaches {
  private caches: Map<PreferenceCode, Map<string, Score>>

  constructor(map: Map<PreferenceCode, Map<string, Score>>) {
    this.caches = map
  }

  get(prefcode: PreferenceCode, uri: string): Score | undefined {
    return this.caches.get(prefcode)?.get(uri)
  }

  set(prefcode: PreferenceCode, uri: string, score: Score): void {
    this.caches.get(prefcode)!.set(uri, score)
    fs.appendFileSync(cachePath(prefcode), `${uri}\t${score}\n`)
  }
}

function loadCacheFromFile(prefcode: PreferenceCode): Map<string, Score> {
  const cache = new Map<string, Score>()
  const path = cachePath(prefcode)

  if (!fs.existsSync(path)) return cache

  for (const line of fs.readFileSync(path, 'utf-8').split('\n')) {
    if (!line.trim()) continue

    const [uri, scoreStr] = line.split('\t')
    const score = Number(scoreStr)

    if (!uri || !isScore(score)) {
      console.warn(`[WARN] Skipping bad cache line in ${path}: ${line}`)
      continue
    }

    cache.set(uri, score)
  }

  return cache
}

export function loadCaches(): ScoreCaches {
  fs.mkdirSync(CACHE_DIR, { recursive: true })

  const caches = new Map<PreferenceCode, Map<string, Score>>()

  for (const prefcode of KNOWN_PREFERENCE_CODES) {
    caches.set(prefcode, loadCacheFromFile(prefcode))
  }

  return new ScoreCaches(caches)
}
