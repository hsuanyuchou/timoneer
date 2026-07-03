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
  private caches: Map<PreferenceCode, Map<string, Promise<Score>>>

  constructor(map: Map<PreferenceCode, Map<string, Promise<Score>>>) {
    this.caches = map
  }

  async getOrCompute(
    prefcode: PreferenceCode,
    uri: string,
    compute: () => Promise<Score>,
  ): Promise<Score> {
    const cache = this.caches.get(prefcode)!
    const cached = cache.get(uri)
    if (cached !== undefined) {
      console.debug(`[DEBUG] Cache HIT for ${uri} (${prefcode})`)
      return cached
    }

    console.debug(`[DEBUG] Cache MISS for ${uri} (${prefcode}), scoring...`)

    const scoring = compute().then((score) => {
      fs.appendFileSync(cachePath(prefcode), `${uri}\t${score}\n`)
      console.debug(`[DEBUG] Scored ${uri} for ${prefcode}: ${score}`)
      return score
    })

    cache.set(uri, scoring)
    scoring.catch(() => cache.delete(uri))

    return scoring
  }
}

function loadCacheFromFile(
  prefcode: PreferenceCode,
): Map<string, Promise<Score>> {
  const cache = new Map<string, Promise<Score>>()
  const path = cachePath(prefcode)

  if (!fs.existsSync(path)) return cache

  for (const line of fs.readFileSync(path, 'utf-8').split('\n')) {
    if (!line.trim()) continue

    const [uri, scoreStr] = line.split('\t')
    const score = Number(scoreStr)

    if (!uri || !isScore(score)) {
      console.warn(`[WARN] Bad cache line in ${path}, skipping line ${line}`)
      continue
    }

    cache.set(uri, Promise.resolve(score))
  }

  return cache
}

export function loadCaches(): ScoreCaches {
  fs.mkdirSync(CACHE_DIR, { recursive: true })

  const caches = new Map<PreferenceCode, Map<string, Promise<Score>>>()

  for (const prefcode of KNOWN_PREFERENCE_CODES) {
    caches.set(prefcode, loadCacheFromFile(prefcode))
  }

  return new ScoreCaches(caches)
}
