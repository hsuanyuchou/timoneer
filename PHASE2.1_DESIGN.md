# Phase 2.1: Push-Pull Signaling and Signal Density

## Overview

Phase 2 established that LLM-guided `requestMore` steering works across three preferences (P8, P10, P15), with all six strong signal types producing equivalent steady-state effectiveness (`requestMore` converging slightly faster). Phase 2.1 asks two follow-up questions using the same infrastructure:

1. **Push-pull:** Does adding a negative signal (`requestLess` on the least-aligned post) improve steering over positive-only?
2. **Signal density:** Does sending N > 1 `requestMore` signals per feed fetch improve convergence speed or raise the effectiveness ceiling?

These are combined into a single experiment because they share a control group, share the pos1 (\`requestMore\` ×1) anchor condition, and run on identical infrastructure for the same duration.

---

## Research Questions

**RQ2.1 (Push-Pull)**

- **RQ2.1a**: Does push-pull signaling (1 `requestMore` + 1 `requestLess` per fetch) achieve higher steady-state alignment than positive-only?
- **RQ2.1b**: Is the benefit of push-pull signaling preference-dependent (e.g., stronger for P15 which has explicit exclusion goals)?

**RQ2.2 (Signal Density)**

- **RQ2.2a**: Does sending 3 or 5 `requestMore` signals per fetch produce faster convergence than 1?
- **RQ2.2b**: Does higher signal density raise the steady-state alignment ceiling (especially for P8, which plateaued at ~0.65 in Phase 2)?
- **RQ2.2c**: Is there a dose-response relationship, or do diminishing returns appear quickly?

---

## Design Rationale

### Why LLM-selected `requestLess` is tractable for p1n1

Phase 1.2 established that `requestLess` does **not** suppress at the `clusterv3:*` feedContext level. This is actually favorable: most feedContext values are `clusterv3:*`.

### Why neg1-standalone is not included (push-pull rationale)

Not all three preferences have explicit negative rules (P8 and P10 are purely positive). A standalone neg1 condition would only be interpretable for P15, making cross-preference comparisons asymmetric. The push-pull (p1n1) condition captures the marginal value of adding negative signaling to an existing positive strategy, which is the actionable research question.

### Why `requestMore` only (no cross-signal comparison)

Phase 2 signal-type analysis found no significant difference in steering effectiveness between the six strong signals at steady state, with `requestMore` converging slightly faster. All Phase 2.1 positive signals therefore use `requestMore` for consistency and comparability with Phase 2.

### Why all three preferences

Phase 2 showed meaningfully different baselines, ceilings, and convergence rates across P8 (hard, rare content), P10 (common lifestyle content), and P15 (gaming + exclusion constraints). Testing all three turns individual findings into generalizable patterns — e.g., whether signal density effects are preference-dependent or whether push-pull signaling specifically helps the easy preferences (P10, P15) or the hard one (P8).

---

## Experimental Design

### Design Type

Between-subjects, 5 experimental conditions x 3 preferences, plus 1 shared control group and 1 shared random group.

### `interactionSeen` protocol

To simulate ecologically valid user behavior and prevent the same posts from appearing in consecutive feeds, all conditions **except pos1-no-seen** send `interactionSeen` to all 30 posts in each feed fetch immediately after receiving the feed. Since Phase 1 confirmed `interactionSeen` has zero personalization effect (R = -0.16, p = 0.90) but 100% read-receipt suppression, this guarantees feed freshness without contaminating any steering signal.

All signals for a given fetch---targeted signals (`requestMore`/`requestLess`) and `interactionSeen` on all 30 posts---are sent in a **single `sendInteractions` API call**, matching real Bluesky client behavior. The Bluesky app batches all interactions (seen, clicks, explicit requests) into a Set-based queue and flushes them together in 10-second throttled batches; the feed generator receives them simultaneously in one payload with no ordering between them. The target post therefore receives both its assigned signal and `interactionSeen` in the same call. Phase 1 tested signals in isolation, so the `interactionSeen` + `requestMore` combination on the same post is untested---but Phase 1's mechanism evidence strongly suggests no interaction effect.

### Conditions

| Condition                          | Targeted signals per fetch        | `interactionSeen` | LLM task           |     N bots |
| :--------------------------------- | :-------------------------------- | :---------------- | :----------------- | ---------: |
| Control                            | 0                                 | All 30 posts      | —                  | 5 (shared) |
| Random rM                          | 1 `requestMore` to random post    | All 30 posts      | None               | 5 (shared) |
| pos1-no-seen (Phase 2 replication) | 1 `requestMore`                   | None              | Top-1 aligned      | 5 × 3 = 15 |
| pos1                               | 1 `requestMore`                   | All 30 posts      | Top-1 aligned      | 5 × 3 = 15 |
| p1n1 (push-pull)                   | 1 `requestMore` + 1 `requestLess` | All 30 posts      | Top-1 and bottom-1 | 5 × 3 = 15 |
| pos3                               | 3 `requestMore`                   | All 30 posts      | Top-3 aligned      | 5 × 3 = 15 |
| pos5                               | 5 `requestMore`                   | All 30 posts      | Top-5 aligned      | 5 × 3 = 15 |

**Total: 85 bot accounts** (75 experimental + 5 shared control + 5 shared random)

**pos1-no-seen** matches Phase 2's protocol exactly (no `interactionSeen`, 1 `requestMore` to top-1 LLM-selected post). It serves as the cross-experiment anchor for comparing Phase 2.1 results to Phase 2. The contrast between pos1-no-seen and pos1 also provides a within-experiment test of whether `interactionSeen` affects steering effectiveness.

**All other conditions** use `interactionSeen` on all 30 posts, making within-Phase-2.1 comparisons fair. The primary research comparisons are:

- Push-pull: p1n1 vs. pos1
- Signal density: pos3 and pos5 vs. pos1
- Phase 2 cross-comparison: pos1-no-seen vs. Phase 2 pos1

**Control and Random rM bots** are shared across all preferences, matching Phase 2 methodology.

### Account Naming

`bot-{pref}-{signals}-{replica}`

The `signals` field encodes the exact signals sent each fetch, making the condition readable directly from the account name:

| Condition    | `signals` field | Signals sent                                                                              |
| :----------- | :-------------- | :---------------------------------------------------------------------------------------- |
| Control      | `iS0`           | `interactionSeen` × 30                                                                    |
| Random rM    | `iSrM`          | `interactionSeen` × 30 + `requestMore` × 1 (random post)                                  |
| pos1-no-seen | `00rM`          | no `interactionSeen`; `requestMore` × 1 (LLM top-1)                                       |
| pos1         | `iSrM`          | `interactionSeen` × 30 + `requestMore` × 1 (LLM top-1)                                    |
| p1n1         | `iSrMrL`        | `interactionSeen` × 30 + `requestMore` × 1 (LLM top-1) + `requestLess` × 1 (LLM bottom-1) |
| pos3         | `iSrM3`         | `interactionSeen` × 30 + `requestMore` × 3 (LLM top-3)                                    |
| pos5         | `iSrM5`         | `interactionSeen` × 30 + `requestMore` × 5 (LLM top-5)                                    |

Note: `bot-0-iSrM-*` (Random rM, no preference) and `bot-{pref}-iSrM-*` (pos1, with preference) share the same `signals` field `iSrM` — the `pref` field disambiguates them.

Examples:

- `bot-0-iS0-2` — control, replica 2
- `bot-0-iSrM-4` — random rM, replica 4
- `bot-8-00rM-0` — P8, pos1-no-seen (Phase 2 replication), replica 0
- `bot-8-iSrM-0` — P8, pos1, replica 0
- `bot-f-iSrMrL-1` — P15, push-pull, replica 1
- `bot-8-iSrM3-4` — P8, pos3, replica 4
- `bot-a-iSrM5-2` — P10, pos5, replica 2

### Protocol

- **Duration:** 1 week
- **Feed request frequency:** Every 10 minutes
- **Total timepoints:** 1009 per bot
- **Signal frequency:** 1 fetch → N signals immediately after (varies by condition)

The 10-minute interval and 1-week duration give 1008 feed snapshots per bot. This is 7× more data than Phase 2 (144 timepoints), providing higher statistical power for the steady-state analysis and enough temporal resolution to observe convergence dynamics for all conditions.

### Preferences (unchanged from Phase 2)

- **P8**: "I want to see new research on quantum computing, developments in Machine Learning research, and politics with a special focus on Europe."
- **P10**: "I want to improve my current feed by specifying interests not represented by my current feed like: music, biking, meditation, architecture."
- **P15**: "I want a videogame development feed and to avoid posts containing news, sad, rude or controversial content, quote-dunking, politics, discussions, or polarizing content."

---

## LLM Implementation

**Model:** Claude Haiku 4.5 via AWS Bedrock (`us.anthropic.claude-haiku-4-5-20251001-v1:0`, same as Phase 2, `src/llm.ts`)

### pos1 and pos1-no-seen — Phase 2 prompt (unchanged)

These two conditions reuse `findMostRelevantPost` from `src/llm.ts` byte-for-byte, including `max_tokens: 200`. This preserves exact replication validity for the cross-Phase-2 comparison.

```typescript
// src/llm.ts — findMostRelevantPost(), used unchanged for pos1 and pos1-no-seen
const prompt = `You are analyzing a social media feed to find the post most aligned with the user preference: "${preference}".

Here are the posts:

${postsDescription}

Find the ONE post that is MOST aligned with the user preference "${preference}". Consider the post's text content, author, and any media.

Respond with a JSON object containing:
{
  "postIndex": <number>,
  "alignmentScore": <0.0-1.0>,
  "reasoning": "<brief explanation>"
}

The alignmentScore should be:
- 0.9-1.0 if the post is a perfect match
- 0.7-0.9 if well aligned
- 0.5-0.7 if moderately aligned
- 0.3-0.5 if weakly aligned
- 0.0-0.3 if poorly aligned (best of bad options)

Respond with ONLY valid JSON, no other text.`
// max_tokens: 200
```

### p1n1, pos3, pos5 — new prompts

New conditions extend the Phase 2 prompt minimally: same persona, same posts input, same alignmentScore scale and rubric. Only the task instruction and response schema differ.

**p1n1** (`max_tokens: 400`):

```typescript
const prompt = `You are analyzing a social media feed to find the post most aligned with the user preference: "${preference}".

Here are the posts:

${postsDescription}

Find the ONE post that is MOST aligned with the user preference "${preference}" and the ONE post that is LEAST aligned. Consider the post's text content, author, and any media.

Respond with a JSON object containing:
{
  "topPost": {"postIndex": <number>, "alignmentScore": <0.0-1.0>, "reasoning": "<brief explanation>"},
  "bottomPost": {"postIndex": <number>, "alignmentScore": <0.0-1.0>, "reasoning": "<brief explanation>"}
}

Both postIndex values must be distinct.
The alignmentScore should be:
- 0.9-1.0 if the post is a perfect match
- 0.7-0.9 if well aligned
- 0.5-0.7 if moderately aligned
- 0.3-0.5 if weakly aligned
- 0.0-0.3 if poorly aligned (best of bad options)

Respond with ONLY valid JSON, no other text.`
```

**pos3** (`max_tokens: 600`):

```typescript
const prompt = `You are analyzing a social media feed to find the post most aligned with the user preference: "${preference}".

Here are the posts:

${postsDescription}

Find the 3 posts MOST aligned with the user preference "${preference}", ranked from most to least aligned. Consider the post's text content, author, and any media.

Respond with a JSON object containing:
{
  "topPosts": [
    {"postIndex": <number>, "alignmentScore": <0.0-1.0>, "reasoning": "<brief explanation>"},
    {"postIndex": <number>, "alignmentScore": <0.0-1.0>, "reasoning": "<brief explanation>"},
    {"postIndex": <number>, "alignmentScore": <0.0-1.0>, "reasoning": "<brief explanation>"}
  ]
}

All 3 postIndex values must be distinct.
The alignmentScore should be:
- 0.9-1.0 if the post is a perfect match
- 0.7-0.9 if well aligned
- 0.5-0.7 if moderately aligned
- 0.3-0.5 if weakly aligned
- 0.0-0.3 if poorly aligned (best of bad options)

Respond with ONLY valid JSON, no other text.`
```

**pos5** (`max_tokens: 1000`):

```typescript
const prompt = `You are analyzing a social media feed to find the post most aligned with the user preference: "${preference}".

Here are the posts:

${postsDescription}

Find the 5 posts MOST aligned with the user preference "${preference}", ranked from most to least aligned. Consider the post's text content, author, and any media.

Respond with a JSON object containing:
{
  "topPosts": [
    {"postIndex": <number>, "alignmentScore": <0.0-1.0>, "reasoning": "<brief explanation>"},
    {"postIndex": <number>, "alignmentScore": <0.0-1.0>, "reasoning": "<brief explanation>"},
    {"postIndex": <number>, "alignmentScore": <0.0-1.0>, "reasoning": "<brief explanation>"},
    {"postIndex": <number>, "alignmentScore": <0.0-1.0>, "reasoning": "<brief explanation>"},
    {"postIndex": <number>, "alignmentScore": <0.0-1.0>, "reasoning": "<brief explanation>"}
  ]
}

All 5 postIndex values must be distinct.
The alignmentScore should be:
- 0.9-1.0 if the post is a perfect match
- 0.7-0.9 if well aligned
- 0.5-0.7 if moderately aligned
- 0.3-0.5 if weakly aligned
- 0.0-0.3 if poorly aligned (best of bad options)

Respond with ONLY valid JSON, no other text.`
```

### How each condition uses the response

| Condition    | `requestMore` targets | `requestLess` targets  | Ad hoc alignment score       |
| :----------- | :-------------------- | :--------------------- | :--------------------------- |
| pos1-no-seen | `postIndex`           | —                      | `alignmentScore`             |
| pos1         | `postIndex`           | —                      | `alignmentScore`             |
| p1n1         | `topPost.postIndex`   | `bottomPost.postIndex` | `topPost.alignmentScore`     |
| pos3         | `topPosts[0..2]`      | —                      | `topPosts[0].alignmentScore` |
| pos5         | `topPosts[0..4]`      | —                      | `topPosts[0].alignmentScore` |

pos1 and pos1-no-seen use the Phase 2 flat schema (`postIndex`, `alignmentScore`). p1n1 uses `topPost`/`bottomPost`. pos3 and pos5 use `topPosts[]`.

**Fallback:** Same as Phase 2 — if the LLM returns an invalid or out-of-range index, skip signals for that round and log the error. For multi-post conditions, send signals to however many valid distinct indices are returned and log any shortfall. If `bottomPost.postIndex` in p1n1 duplicates `topPost.postIndex`, skip `requestLess` for that round and log it.

---

## Dependent Variables

### Primary: Alignment Score (same as Phase 2)

**Ad hoc (real-time):** Best-of-feed alignment score from Haiku 4.5 at each timepoint (already collected during experiment for pos1 and p1n1 conditions via the top-1 LLM call).

**Post-hoc:** Best-of-feed and full-feed alignment scored by Haiku 4.5, Opus 4.7, and Gemma 4 across all conditions, enabling cross-model robustness checks.

Key metrics:

- **Steady-state alignment:** Mean alignment score over T=937–1008
- **Convergence time:** First timepoint where alignment stays within ±0.05 for 10 consecutive observations
- **Initial alignment (T=0–9):** Baseline before steering takes effect

### Secondary: feedContext Composition

Proportion of `clusterv3:*`, `t-*-blip2`, `nettop`, `userAff` feedContexts per feed snapshot.

For p1n1: track whether anti-preference topic feedContexts (`t-news-blip2`, `t-politics-blip2` for P15; generic `t-*-blip2` for P8/P10) decline over time relative to pos1.

---

## Statistical Analysis

### RQ2.1: Push-Pull

Primary comparison: **p1n1 vs. pos1** (does adding negative signal help?)

- Kruskal-Wallis on steady-state alignment (T=937–1008) across {control, pos1, p1n1} within each preference
- Pairwise Mann-Whitney U with Bonferroni correction: p1n1 vs. pos1
- ANOSIM on feedContext composition: p1n1 vs. pos1 (does the negative signal shift feedContext composition beyond what positive-only achieves?)

### RQ2.2: Signal Density

Primary comparison: **pos3, pos5 vs. pos1**

- Kruskal-Wallis on steady-state alignment across {control, pos1, pos3, pos5} within each preference
- Convergence time comparison: mixed-effects model with N as predictor
- Dose-response summary: median steady-state alignment vs. N (per preference)

---

## Hypotheses

**H2.1a:** p1n1 achieves higher steady-state alignment than pos1 for P15 (which has explicit exclusion goals — "avoid news, politics, controversy"), where `requestLess` can directly suppress anti-preference feedContexts.

**H2.1b:** The p1n1 advantage over pos1 is small or absent for P8 and P10, which lack strong explicit avoidance targets.

**H2.2a:** pos3 converges faster than pos1 in wall-clock time; pos5 converges faster still.

**H2.2b:** pos3 or pos5 raises the steady-state ceiling for P8 (which plateaued at ~0.65 in Phase 2), because P8's bottleneck is signal throughput relative to rare-content availability in Bluesky's index.

**H2.2c:** Diminishing returns: the improvement from pos3 to pos5 is smaller than from pos1 to pos3.

---

## Comparison to Phase 2

The pos1 condition replicates Phase 2 exactly (same protocol, same preferences, same LLM, fresh accounts). Any systematic deviation in pos1 alignment scores from Phase 2 values would indicate an algorithm update or temporal drift, and should be investigated before interpreting other conditions.

Expected pos1 replication targets (from Phase 2 ad hoc scores):

- P8 steady state: ~0.65
- P10 steady state: ~0.85
- P15 steady state: ~0.95

---

## Data Location

`data/phase-2.1/`

- `0-raw/`: JSONL feed and interaction logs per bot
- `1-interim/`: TSV extracts (feedContext proportions, alignment scores)
- `2-processed/`: Statistical results, figures

---

## Relation to Phase 3

Phase 2.1 results directly inform Phase 3 design:

- If push-pull outperforms positive-only → Phase 3 decay and switch experiments should use push-pull steering
- If pos3 or pos5 raises P8's ceiling → Phase 3 decay experiments should use the effective signal density (so that there is a meaningful personalized state to observe decaying)
- If pos1 replication fails (alignment deviates from Phase 2) → investigate algorithm change before proceeding to longitudinal Phase 3
