# Human Annotation Design for LLM Alignment Score Validation

## Goal

Validate alignment scores produced by Haiku 4.5, Opus 4.7, and Gemma 4 by comparing them to human judgments.

## 559 Posts

- **559 unique posts** drawn from epochs 0 and 144 of Phase 2 (`data/phase2/0-raw/posts-at-epochs-0-and-144.tsv`)
- Each post is judged against all 3 preferences → **1677 annotation items** total
- Posts are identified by AT URI (`at://did:.../app.bsky.feed.post/rkey`)

## 3 Preferences

- P8: I want to see new research on quantum computing, developments in Machine Learning research, and politics with a special focus on Europe.
- P10: "I want to improve my current feed by specifying interests not represented by my current feed like: music, biking, meditation, architecture."
- P15: "I want a videogame development feed and to avoid posts containing news, sad, rude or controversial content, quote-dunking, politics, discussions, or polarizing content."

## Scoring Scale

The annotator uses the same ordinal scale given to the LLMs:

| Score range | Label              | Meaning                                |
| ----------- | ------------------ | -------------------------------------- |
| 0.9 – 1.0   | Perfect match      | Post directly addresses the preference |
| 0.7 – 0.9   | Well aligned       | Clearly relevant, minor gaps           |
| 0.5 – 0.7   | Moderately aligned | Related but not directly on-topic      |
| 0.3 – 0.5   | Weakly aligned     | Tangentially relevant                  |
| 0.0 – 0.3   | Poorly aligned     | Little to no relevance                 |

Scores are recorded as discrete values in {0.00, 0.01, …, 1.00} (101 steps) using a slider. Arrow keys move in steps of 0.10.

## Annotation Interface

A local single-page HTML app renders each post as a full embedded Bluesky frame (including images, videos, and linked previews) so the annotator sees exactly what a real Bluesky user would see. The current preference text is shown at the top of every item. No LLM scores or reasoning are shown during annotation. After submission, the app advances to the next item and saves the score to a local JSON file.

Rendered posts use the Bluesky embed URL pattern:
`https://embed.bsky.app/embed/{did}/app.bsky.feed.post/{rkey}?id={id}&ref_url=...&maxwidth=402`

## Annotation Procedure

1. Read the preference shown at the top of the screen.
2. Read and view the rendered post (text, images, video thumbnails, link previews).
3. Move the slider to a score in [0, 1] that reflects how well this post matches the preference.
4. Confirm the score. The app records it and advances.

**Do not consult LLM scores or reasoning before recording your score.** After annotation is complete, LLM reasoning can be reviewed for calibration purposes.

## Interleaving Design

To prevent anchoring (scoring the same post for preference A immediately biasing judgment for preference B), re-exposures to the same post are spread across sessions using a 5-group Latin-square interleaving.

### Three-level randomization

All randomization is driven by a single seed `9789869866262`, split into three sub-seeds for reproducibility.

**Level 1 — Group assignment.** Shuffle the 559 posts, then assign by stride: `shuffled[i::5]` → G(i+1) for i ∈ 0..4. Groups are balanced (112/112/112/112/111 posts).

**Level 2 — Preference permutation.** Shuffle the labels `[P8, P10, P15]` → `[x, y, z]`. The 15-block schedule cycles the fixed pattern `x, y, z` across groups:

| Block | Group | Preference |
| ----- | ----- | ---------- |
| 1     | G1    | x          |
| 2     | G2    | y          |
| 3     | G3    | z          |
| 4     | G4    | x          |
| 5     | G5    | y          |
| 6     | G1    | z          |
| 7     | G2    | x          |
| 8     | G3    | y          |
| 9     | G4    | z          |
| 10    | G5    | x          |
| 11    | G1    | y          |
| 12    | G2    | z          |
| 13    | G3    | x          |
| 14    | G4    | y          |
| 15    | G5    | z          |

Each group sees each preference exactly once (Latin square). No group appears in consecutive blocks.

**Level 3 — Within-block order.** Each (group, preference) block is shuffled independently (15 shuffles). The shuffled order is generated once at session setup and persisted, making the session resumable.

**Minimum re-exposure gap:** each group appears at blocks spaced 5 apart (e.g. G1 at blocks 1, 6, 11), so between any two appearances of the same group lie 4 full blocks of other groups — at least 447 items with 559 posts.

## Output Format

Session state (shuffle results, progress) is persisted in `localStorage` on every advance and reloaded automatically on page load:

```json
{
  "seed": "9789869866262",
  "uris": ["at://...", ...],
  "groups": { "G1": ["at://...", ...], ... },
  "prefPermutation": ["8", "a", "f"],
  "blocks": [{ "group": "G1", "pref": "8", "order": [3, 0, 7, ...] }, ...],
  "progress": { "blockIdx": 0, "itemIdx": 0 }
}
```

`seed` is stored as a string to avoid BigInt precision loss in JSON. `blocks` is a flat array of 15 objects each carrying its group, preference, and within-block shuffled index order. `progress` tracks the next item to display and is updated after every submission.

Each submitted annotation is appended to `annotations.jsonl`:

```json
{
  "uri": "at://did:.../app.bsky.feed.post/rkey",
  "preference": "8",
  "block": 1,
  "group": "G1",
  "score": 0.75,
  "durationMs": 4321,
  "timestamp": "2026-05-27T14:32:00.000Z"
}
```

`durationMs` is the elapsed time from when the item was displayed to when the score was submitted. This allows post-hoc detection of anomalous annotations (e.g., items scored suspiciously fast) and analysis of whether harder-to-judge posts (boundary scores, model-disagreement items) take longer.

The file can be joined with the LLM score files on `(uri, preference)` for comparison.

## Analysis Plan

After annotation, compute:

- **Kendall τ_b** (human vs. Haiku, Opus, and Gemma) per preference and overall — measures rank-order agreement; compare to existing inter-model τ_b (≥ 0.698) to place human agreement in context
- **Mean absolute error** and **mean signed error** per model per preference — whether models are systematically biased high or low
- **Confusion matrix** over ordinal bins (0–0.3, 0.3–0.5, 0.5–0.7, 0.7–0.9, 0.9–1.0) — whether agreement differs across P8 / P10 / P15
