import {
  InteractionEvent,
  SIGNALS,
  POSITIVE_SIGNALS,
  Strategy,
  Score,
} from './constants'

export interface SelectedTarget {
  postIndex: number
  event: InteractionEvent
}

function findLastArgmin(scores: Score[]): number {
  let worst = 0
  for (let i = 1; i < scores.length; i++) {
    if (scores[i]! <= scores[worst]!) worst = i
  }
  return worst
}

function findFirstArgmax(scores: Score[]): number {
  let best = 0
  for (let i = 1; i < scores.length; i++) {
    if (scores[i]! > scores[best]!) best = i
  }
  return best
}

function indicesAtLeast(scores: Score[], threshold: number): number[] {
  return scores.flatMap((score, index) => (score >= threshold ? [index] : []))
}

function indicesAtMost(scores: Score[], threshold: number): number[] {
  return scores.flatMap((score, index) => (score <= threshold ? [index] : []))
}

export function selectTargetsFromScores(
  strategy: Strategy,
  scores: Score[],
): SelectedTarget[] {
  if (strategy === 'rL') {
    return [{ postIndex: findLastArgmin(scores), event: SIGNALS.rL }]
  }

  if (strategy in POSITIVE_SIGNALS) {
    return [
      {
        postIndex: findFirstArgmax(scores),
        event: SIGNALS[strategy as keyof typeof POSITIVE_SIGNALS],
      },
    ]
  }

  if (strategy === 'rLrM') {
    return [
      { postIndex: findLastArgmin(scores), event: SIGNALS.rL },
      { postIndex: findFirstArgmax(scores), event: SIGNALS.rM },
    ]
  }

  if (strategy === 'all') {
    const topIndex = findFirstArgmax(scores)
    const bottomIndex = findLastArgmin(scores)
    return [
      { postIndex: bottomIndex, event: SIGNALS.rL },
      ...Object.values(POSITIVE_SIGNALS).map((event) => ({
        postIndex: topIndex,
        event,
      })),
    ]
  }

  if (strategy === 'rLN1' || strategy === 'rLN3') {
    const threshold = strategy === 'rLN1' ? -1 : -3
    const indices = indicesAtMost(scores, threshold)
    const postIndices = indices.length > 0 ? indices : [findLastArgmin(scores)]
    return postIndices.map((postIndex) => ({ postIndex, event: SIGNALS.rL }))
  }

  if (strategy === 'rMN1' || strategy === 'rMN3') {
    const threshold = strategy === 'rMN1' ? 1 : 3
    const indices = indicesAtLeast(scores, threshold)
    const postIndices = indices.length > 0 ? indices : [findFirstArgmax(scores)]
    return postIndices.map((postIndex) => ({ postIndex, event: SIGNALS.rM }))
  }

  if (strategy === 'rLrMN1' || strategy === 'rLrMN3') {
    const k = strategy === 'rLrMN1' ? 1 : 3
    const lessIndices = indicesAtMost(scores, -k)
    const moreIndices = indicesAtLeast(scores, k)
    const lessPostIndices =
      lessIndices.length > 0 ? lessIndices : [findLastArgmin(scores)]
    const morePostIndices =
      moreIndices.length > 0 ? moreIndices : [findFirstArgmax(scores)]
    return [
      ...lessPostIndices.map((postIndex) => ({ postIndex, event: SIGNALS.rL })),
      ...morePostIndices.map((postIndex) => ({ postIndex, event: SIGNALS.rM })),
    ]
  }

  throw new Error(
    `selectTargetsFromScores does not support strategy "${strategy}"`,
  )
}
