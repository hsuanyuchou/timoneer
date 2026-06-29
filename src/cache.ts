export type Score = -3 | -2 | -1 | 0 | 1 | 2 | 3

export interface CacheEntry {
  uri: string
  score: Score
}
