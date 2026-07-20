# Human Annotation Design for LLM Alignment Score Validation (Phase 3)

## Goal

Validate the Phase 3 in-loop alignment scoring
by comparing it to human judgments
on the same signed 7-level Likert scale used by the selection LLM.
The goal is to establish that
using LLMs to judge whether a post is aligned with a preference is methodologically sound.

This is the Phase 3 counterpart to Phase 2's `data/annotate/` tool.
It is kept as a separate copy (`data/annotate-phase3/`) rather than an in-place upgrade,
since Phase 2's design and data remain a valid historical artifact.

## 600 Annotation Items

**12 preferences** (from `data/phase3/DESIGN.md`),
each contributing **50 posts**:
25 drawn from that preference's **in-group**
(posts actually surfaced/targeted by an arm running under that preference)
and 25 from the **out-group**
(posts associated with other preferences/control---plausibly off-topic or contradicting).

12 × 50 = **600 annotation items** total.
Unlike Phase 2,
this is **not** a full cross of posts × preferences.
Each post is judged against exactly the one preference it was sampled for.

Posts are identified by AT URI (`at://did:.../app.bsky.feed.post/rkey`).

The post sample is drawn from Phase 3's raw logs
(see [Sample Generation](#sample-generation)) via `sample-annotation-set.py`.

## 12 Preferences

Preference codes and text are copied verbatim from `data/phase3/DESIGN.md`
(12 Preferences): `E0, E8, Ea, Ef, P0b, P0e, P1b, P1e, P2b, P2e, P3b, P3e`.

## Scoring Scale (signed 7-level Likert)

Matches the in-loop selection LLM's scale exactly
(see `data/phase3/DESIGN.md` #Alignment Scale),
replacing Phase 2's continuous 0--1 float:

| Code | Rating           |
| ---: | ---------------- |
|   +3 | Strongly Like    |
|   +2 | Like             |
|   +1 | Slightly Like    |
|    0 | Neutral          |
|   -1 | Slightly Dislike |
|   -2 | Dislike          |
|   -3 | Strongly Dislike |

- **Positive** = aligns with the stated interests.
- **Neutral** = irrelevant (neither wanted nor avoided).
- **Negative** = actively contradicts/violates the preference.

Scores are recorded as one of the 7 integers `{-3, ..., 3}`
via a group of 7 radio buttons (one per level),
colored to match `SCORE_COLORS` in `data/phase3/scripts/constants.py`
for visual consistency with the analysis pipeline's plots.
Arrow keys move the selection by exactly 1 level per press;
number keys `1`--`7` jump directly to a level.

## Annotation Interface

Unchanged from Phase 2's design:
a local single-page HTML app renders each post
as a full embedded Bluesky-style card (images, videos, link previews)
built from the AppView/PDS post record,
so the annotator sees exactly what a real Bluesky user would see.
The current preference text is shown at the top of every item.
No LLM scores or reasoning are shown during annotation.
After submission,
the app advances to the next item and saves the score to `localStorage`,
downloadable as `annotations.jsonl`.

## Annotation Procedure

1. Read the preference shown at the top of the screen.
2. Read and view the rendered post (text, images, video thumbnails, link previews).
3. Select one of the 7 rating options
   (a legend explains what each label means)
   that reflects how well this post matches (or violates) the preference.
4. Confirm the score. The app records it and advances.

If the post fails to render
(e.g. the author deleted or restricted it, or it's otherwise unavailable),
use the **"Post not showing / removed"** button (keyboard: `U`)
instead of guessing a score.
This records the item with `score: null, unavailable: true` and advances,
so unavailable posts are excluded from agreement statistics rather than silently scored.

**Do not consult LLM scores or reasoning before recording your score.**
After annotation is complete,
LLM reasoning can be reviewed for calibration purposes.

## Double-Coding and Sample-Size Rationale

Both annotators score the **full 600-item set** (full overlap),
giving 1200 total annotation records,
so inter-rater reliability (weighted kappa / ICC on the ordinal scale)
can be computed both overall and per preference.

**Why 50 items/preference (600 pooled) is enough**:
for a weighted-kappa IRR estimate on an ordinal scale with 2 raters,
standard sample-size guidance (Cicchetti 1981; Donner & Eliasziw 1992) suggests
n>=100 pooled gives a reasonably tight kappa CI (roughly ±0.1--0.15);
n~=50 is a practical floor for a directional estimate but with a wider CI.
With 600 items pooled across all 12 preferences,
the **overall/pooled kappa**
(the headline number supporting "LLM scoring is sound")
will have a tight CI.
The **per-preference kappa** (n=50 each) will be noisier
and should be reported with its CI
rather than treated as a precise per-preference estimate.
This matches the stated goal:
validate the methodology broadly across the preference space,
not characterize human--LLM agreement in depth for any single preference.

## Presentation Order

Simpler than Phase 2's 5-group Latin square,
because each post now appears only once in the whole set (no full cross),
so the anchoring risk that the Latin square guarded against
(re-scoring the same post under a second preference)
is no longer a designed-in feature of the item set:

1. Group the 600 rows into 12 blocks by preference.
2. Shuffle the block order (seeded).
3. Shuffle items within each block independently (seeded).
4. Present blocks back-to-back in that order.

This still avoids the trivial failure mode
(e.g., seeing all 50 items of one preference in a fixed order)
without multi-level interleaving machinery.
Session state (shuffle results, progress) is persisted in `localStorage` on every advance
and reloaded automatically on page load,
exactly as in Phase 2.

## Input Format

A TSV with an explicit header and three columns:

```
uri	preference	group
at://...	E8	in
at://...	E8	out
...
```

`group` (`in` / `out`) records the sampling stratum
for later analysis of in- vs out-group score distributions.
It is **not shown to the annotator** and is **not written into `annotations.jsonl`**,
Join back to this input file on `(uri, preference)` if `group` is needed downstream.

## Sample Generation

A PEP 723 Python script,
`sample-annotation-set.py`,
draws the 25-in/25-out posts per preference from Phase 3's raw logs (`data/phase3/0-raw/`),
using a fixed seed for reproducibility.

**Single fixed epoch, not a steady-state window.**
Although Phase 3 was designed to run 3 days but has continued well past that (>16 days as of this writing),
the sample is drawn from a **single epoch**
-- line 73 of each `feeds-bot3-*.jsonl` file, i.e. epoch 72 (2026-07-06T08:55Z, Day 3)
-- rather than a later steady-state window.
Human--LLM scoring agreement is a per-post judgment call
and is not expected to depend on whether the feed composition has reached steady state;
steady state is a property of *which posts accumulate in a feed over time*,
not of *how well the LLM scores any given post*.
A single epoch is therefore sufficient and keeps the sample simple.
The epoch is configurable via `--line` if a different one is needed later.

For each preference,
"in-group" = the union of posts appearing in that epoch's feed snapshot
across every account (any arm/replica) running under that preference;
"out-group" = posts appearing in that epoch for any other preference
or the shared control/random-`rM` accounts.
25 posts are sampled from each pool per preference (seeded, reproducible).

## Output Format

Each submitted annotation is appended to `annotations.jsonl`:

```json
{
  "uri": "at://did:.../app.bsky.feed.post/rkey",
  "preference": "E8",
  "block": 3,
  "score": 2,
  "durationMs": 4321,
  "timestamp": "2026-07-19T14:32:00.000Z"
}
```

- `score` is an integer in `[-3, 3]` (was a float in `[0, 1]` in Phase 2),
  or `null` if the annotator marked the post unavailable.
- `unavailable: true` is present (score `null`)
  when the annotator used the "Post not showing / removed" button
  because the post could not be viewed
  (e.g. deleted or restricted by the author).
  Omitted otherwise.
  Exclude these rows from agreement statistics
  rather than treating `null` as a score of 0/Neutral.
- `block` is the 1-indexed position of this item's preference-block
  in the session's shuffled block order (informational; not the preference code).
- No `group` field (see [Input Format](#input-format) above for why).
- `durationMs` is the elapsed time
  from when the item was displayed to when the score was submitted,
  for post-hoc detection of anomalous annotations
  and analysis of whether harder-to-judge items take longer.

The file can be joined with the LLM score files,
and with the input sampling TSV (for `group`), on `(uri, preference)`.
