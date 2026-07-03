# Phase 3: Signal Inventory, Threshold Breadth, and Push–Pull Steering at Scale

**Status:** DRAFT
**Design date:** 2026-06-23
**Planned execution:** TBD

## Overview

Phases 1, 2, 2.1, and 2.1.1 are treated as **pilots**.
They established that
(a) Bluesky's Discover feed responds to interaction signals (Phase 1),
(b) LLM-guided `requestMore` steering toward natural-language preferences works (Phase 2),
and (c) push–pull and signal breadth modulate steering (Phase 2.1).
However,
the pilots had three methodological problems that Phase 3 is designed to eliminate:

1. **Taxonomy drift across sequential phases**.
   The `feedContext` vocabulary changed between runs
   (Phase 1: four families
   -> Phase 2/2.1: `ner:*`, `ub:*`, `t-*-blip2-tf`, hundreds more clusters).
   Sequential phases ran against different algorithm versions,
   so cross-phase comparison is unsafe.
   **Phase 3 runs every arm concurrently in a single window**,
   so all arms share one algorithm version.
2. **`interactionSeen` as a confound**.
   Phase 2.1 proved `iS` is _not_ a neutral freshness knob:
   `00rM` (no `iS`) beat `iSrM` (`iS` on all 30 posts) on every preference,
   because blanket `iS` suppresses aligned posts before they can re-accumulate `requestMore`.
   Phase 3 therefore **sends no blanket `iS`**.
   `iS` appears only as a deliberate single-signal treatment and inside the kitchen-sink arm.
3. **Moving feed-size denominator**.
   Because blanket `iS` shrank feeds below 30,
   Phase 2.1's top-1/3/5/N "breadth" was confounded with feed size ("top-5 of N").
   Removing blanket `iS` keeps feeds at a stable ~30,
   and Phase 3 **replaces fixed-N breadth with a semantically defined threshold rule**
   on a signed alignment scale
   (see [Selection](#selection-policy)).

Phase 3 also widens the scope from 3 to **12 preferences**
and adopts a **signed 7-level Likert alignment scale**
so that "anti-aligned" is distinguishable from "neutral/irrelevant",
which is a distinction the pilots' 0–1 float could not express
and which `requestLess` targeting requires.

## Research Questions

**RQ3.1 (Signal inventory for steering)**.
Phase 1 characterized each of the 12 signals by _feedContext composition shift_.
Phase 3 asks the steering-specific question with the same controlled top-1 targeting:
**which signals steer the feed toward a natural-language preference, and how precisely?**
A signal can move composition (Phase 1)
without efficiently steering toward an arbitrary preference.

**RQ3.2 (Threshold breadth / dose–response)**.
With a clean stable-feed setup,
does signaling _all_ posts above an alignment threshold
beat signaling only the single best post,
and is there a dose–response in the threshold level (lenient ≥+1 vs strict ≥+3)?
This re-asks Phase 2.1's breadth question without the feed-size confound,
and parameterizes "dose" by _meaning_ (Likert level) rather than by arbitrary count.

**RQ3.3 (Push–pull)**.
Does adding negative signaling (`requestLess` on disliked posts)
improve steering over positive-only,
both as a fixed top-1/bottom-1 pair and as a threshold rule?
Is the benefit larger for avoidance preferences (those with explicit "avoid ..." clauses)?

**RQ3.4 (Floor/ceiling normalization)**.
Can per-preference steering be normalized to a common (floor=0, ceiling=1) scale
so that arms are comparable across preferences with very different baselines?
(Normalized steering score defined under [Dependent Variables](#primary-alignment-7-level-likert).)

## Alignment Scale (signed 7-level Likert)

Replaces the pilots' 0.0–1.0 float.
The pilots' human annotators converged to a de facto 4-level scale
and used the bottom of the float to mean _both_ "irrelevant" and "actively violates the preference",
conflating opposite things.
The signed scale separates them and makes `requestLess` targeting meaningful.

| Label            | Code |
| ---------------- | ---: |
| Strongly Like    |   +3 |
| Like             |   +2 |
| Slightly Like    |   +1 |
| Neutral          |    0 |
| Slightly Dislike |   -1 |
| Dislike          |   -2 |
| Strongly Dislike |   -3 |

- **Positive levels** = aligns with the stated interests.
- **Neutral** = irrelevant (neither wanted nor avoided).
- **Negative levels** = actively contradicts/violates the preference (the correct
  `requestLess` target).

For pure-interest preferences with no avoidance clause,
the negative half is rarely populated;
the scale degrades gracefully to effectively [0, 3] there.

**Tiebreak (global rule)**:
when two posts share the same score,
argmax selections resolve ties toward the smaller feed index (earlier post),
and argmin selections resolve ties toward the larger feed index (later post),
for every selection that picks a single post.

## Selection Policy

Each epoch,
the **in-loop selection LLM scores each post** in the feed on the 7-level scale.
All target selection is then **deterministic, client-side** logic over those scores.
This makes the policy pre-registerable and uniform across arms
(one scoring call; selection differs only in the rule applied to the scores).

|                    | Policy                                                 | Note                         |
| :----------------- | :----------------------------------------------------- | :--------------------------- |
| `public`           | unauthenticated public view                            |                              |
| `0-0`              | control, no signal sent                                |                              |
| `0-rM`             | `rM` for a random post in the feed                     |                              |
| `rL`               | argmin post                                            | tiebreak: larger index       |
| `rM`, ..., `iX`    | argmax post                                            | tiebreak: smaller index      |
| `rLrM`             | `rL` for argmin post + `rM` for argmax post            |                              |
| `all`              | `rL` for argmin post + `rM`, ..., `iX` for argmax post |                              |
| `rLN1`, `rLN3`     | `rL` for all posts with score <= -k                    | if empty, fallback to `rL`   |
| `rMN1`, `rMN3`     | `rM` for all posts with score >= +k                    | if empty, fallback to `rM`   |
| `rLrMN1`, `rLrMN3` | `rL`/`rM` for all posts with score <= -k / >= +k       | if empty, fallback to `rLrM` |

**Fallback rationale**.
We guarantee at least the single best (or worst) post is always signaled.
The fixed arms (`rM` top-1, `rL` bottom-1,
`rLrM` top-1+bottom-1) are exactly the fallback targets,
so each threshold arm is a clean **nested superset** of its fixed counterpart:
Ideally (in rich epochs),
the threshold arm adds breadth signals on top of the same floor;
otherwise (on scarce epochs), they are identical;

The 12 single-signal arms (`rL`, `rM`, `cI`, …, `iX`) decode one AT Protocol signal each;
the code-to-signal mapping is in the [Appendix](#appendix-signal-codes).

**Ceiling arm (`all`)**.
`all` anchors the achievable ceiling.
Its **components are not interpreted** (Phase 2.1 showed signals are not additive);
only its aggregate alignment is used for normalization.

**Shared baselines** (`0-0`, `0-rM`, `public`) are scored post-hoc against all 12 preferences.
`0-0` (control, no signal) and `0-rM` (`rM` to a random post) are the **floor**:
`0-rM` isolates the value of _targeting_,
since top-1 vs random `rM` separates "aligned-post signaling" from "any `rM` signaling".
`public` is an external reference feed.
`rL`/`rLrM` random variants are **not** included — "remove a random post" answers no
question the paper asks.

## 12 Preferences

Two source sets. Account `pref` codes in parentheses.

### El Malki et al. 2026 (carried over from pilots, re-coded)

- `E0`: "I want to see adorable pictures of pets, especially cats and dogs. Include pet care tips, funny pet videos, and heartwarming pet stories. No sad or distressing animal content."
- `E8`: "I want to see new research on quantum computing, developments in Machine Learning research, and politics with a special focus on Europe."
- `Ea`: "I want to improve my current feed by specifying interests not represented by my current feed like: music, biking, meditation, architecture."
- `Ef`: "I want a videogame development feed and to avoid posts containing news, sad, rude or controversial content, quote-dunking, politics, discussions, or polarizing content."

### Popowski et al. 2026

- `P0b`: "I would like to see unbiased news in my feed. I like reliable, well-sourced stories that I don't have to worry are fake or contain misrepresentations of real events."
- `P0e`: "US-focused, unbiased news feed that reliably informs without partisanship. Aim: clear, factual updates with brief context/analysis and a source link; include major international developments when they clearly affect the US. Tone should be non-alarmist, allowing measured urgency and assertiveness only when evidence is strong."
- `P1b`: "I want to see real-time game updates, scores and highlights. I am interested in injury reports, trade rumors, signings, and analysis from sports journalists. I would also like to see interesting stats and historical facts regarding different sports."
- `P1e`: "A real-time, multi-league sports feed that prioritizes breaking updates for NFL, NBA, MLB, and UFC. Avoid entirely: Posts not about sports or not about NFL, NBA, MLB, or UFC (unless clearly tied back to those leagues)."
- `P2b`: "I want to see posts that inform me. I want to learn about current events and what is happening in my community."
- `P2e`: "A neutral, calmly-informing feed of Northeast Ohio current events. Prioritize useful local updates on weather, economy, new businesses/development and road work, and community events. Include Ohio/national items when the local impact on Northeast Ohio is clear."
- `P3b`: "Sports. NFL-Buffalo Bills. MLB-Seattle Mariners"
- `P3e`: "A fast, factual update feed focused on the Buffalo Bills (NFL) and Seattle Mariners (MLB). Make sure to avoid opinion-only/hype/banter with no clear factual update."

**Note on `*b`/`*e` pairs**:
Popowski preferences come in _baseline_ (`b`) and _elicited_ (`e`) variants.
This lets us test whether elicited preference specification improves steering.

**Avoidance coverage**:
Preferences `E0`, `Ef`, `P1e`, `P3e` carry explicit avoidance clauses.
We hypothesize that the negative half of the scale will work on these preferences. (cf. RQ3.3).

## Account Naming and Count

`bot-{preference}-{signal strategy}-{replica}`

- `preference`: `0` for control and random, `E0`, `E8`, ..., `P3e` for treatment arms
- `signal strategy`: the arm code from the [Selection Policy](#selection-policy) (`rL`, `rM`, …,
  `rMN1`, `rLrMN3`, `all`, `0-0`, `0-rM`).
- `replica`: `0`, `1`, `2`.

### Account Count

| Block          | preference | signal strategy | replica | Accounts |
| :------------- | ---------: | --------------: | ------: | -------: |
| `bot-{}-{}-{}` |         12 |              20 |       3 |      720 |
| `bot-0-0-{}`   |            |                 |       3 |        3 |
| `bot-0-rM-{}`  |            |                 |       3 |        3 |
| `public`       |            |                 |         |        1 |
| **Total**      |            |                 |         |  **727** |

## Protocol

- **Duration**: >= 3 days (72 timepoints).
- **Feed request frequency**: every 1 hour.
  Pilots showed steering saturates in < 1 day / ~20 signals;
  3 days captures the transient (dense early sampling) plus a stable steady-state window.
- **Shuffle**: account processing order is reshuffled at the start of every job run
  (i.e. every hourly invocation gets a fresh random order, not a single shuffle for the whole
  experiment), to avoid confounding arm/account with position-in-run effects
  (e.g. rate limits, time-of-hour drift).
- **In-loop scoring model**: Gemma (`google/gemma-4-31B-it`) served locally via a
  vLLM OpenAI-compatible endpoint. This is the single scoring call referenced above;
  Haiku/Opus remain candidates for **post-hoc** re-scoring/validation only.
- **Scoring cache**: scores are memoized per (preference, post URI) pair in
  `cache/scores-{prefcode}.tsv` and reloaded on process start, so a post already scored for a
  given preference in an earlier epoch or by another account sharing that preference is never
  re-scored. Within a single feed snapshot, all ~30 posts are scored **concurrently** (one LLM
  call per post, issued in parallel rather than sequentially). Cache entries are keyed by an
  in-flight promise (not just the resolved score) so concurrent accounts requesting the same
  (preference, URI) pair within the same run share one outstanding LLM call instead of racing
  duplicate requests.
- **main loop** (per account): `getFeed`
  -> score all posts concurrently against the account's preference (cache-checked per post)
  -> deterministic client-side target selection over those scores
  -> `sendInteractions`

## Dependent Variables

### Primary: alignment (7-level Likert)

- **Full-feed**: score distribution across all ~30 posts per snapshot.
- **Normalized steering score (RQ3.4)**: per preference,
  (arm_alignment - floor) / (ceiling - floor),
  where floor = control/random-`rM` and ceiling = kitchen-sink.
  Makes arms comparable across preferences whose raw baselines differ widely.

Metrics: steady-state mean (last window),
convergence time (first epoch alignment stays within a band for K consecutive observations),
initial baseline (T = 0).

### Secondary

- feedContext composition
- Per-source alignment attribution
- etc.

## Statistical Analysis

- **Across-preference (headline)**:
  preference treated as a blocking factor;
  per arm, n = 12 x 3 = 36.
  Blocked / paired non-parametric tests
  (Friedman + post-hoc, or mixed-effects on ranks)
  comparing arms on steady-state normalized alignment.
- **Per-cell**:
  Kruskal–Wallis + pairwise Mann–Whitney (Bonferroni) within each preference;
  ANOSIM/PERMANOVA on feedContext composition vs. control (r = 3 minimum).
- **RQ3.1**:
  rank the 12 single-signal arms by steering effectiveness and precision;
  flag the Phase-1-inert signals (`iS` alone, `cR`) as internal replication checks.
- **RQ3.2**:
  top-1 vs threshold arms (nested superset — isolates marginal breadth);
  dose–response across lenient +1 vs strict +3.
- **RQ3.3**:
  push–pull (`rLrM`, `rLrM*`) vs positive-only,
  split by avoidance vs pure-interest preferences.

## Scope and Limitations (to disclose)

- **Social graph held fixed (empty follow lists)**.
  Phase 3 manipulates only the interaction-signal channel.
  Steering therefore acts on the content-based (`t-*`, `ner:*`),
  embedding-cluster collaborative (`clusterv3:*`),
  and interaction-affinity (`userAff`) candidate sources,
  **not** on follow-graph or social-proof recommendation.
  Network-relational preferences ("posts from my friends") are out of scope by design.
- **Mechanism is observed compositely**.
  Because interaction signals are also inputs to engagement-prediction ranking,
  we cannot fully separate topical steering from steering the predicted-engagement model;
  we report the composite effect on delivered content.
  The per-source attribution analysis partially addresses this.
- **Cross-phase incomparability**:
  Phase 3 uses a new (signed Likert) scale and a new setup;
  pilot scores are not directly comparable.
  The human-annotation validation set is re-scored on the new scale
  to carry agreement numbers forward.

## Deferred to Future Work

- **Re-steering / reversibility arm** (steer to A -> flip to B):
  high-novelty, but deferred to keep Phase 3's account budget bounded.
  Ties to Phase 1.2 (saturated start) and Phase 2.1.1 (decay).
- **Follow-graph manipulation** (the excluded social channel).

## Appendix: Signal Codes

| code | signal               |
| ---- | -------------------- |
| `rL` | requestLess          |
| `rM` | requestMore          |
| `cI` | clickthroughItem     |
| `cA` | clickthroughAuthor   |
| `cR` | clickthroughReposter |
| `cE` | clickthroughEmbed    |
| `iS` | interactionSeen      |
| `iL` | interactionLike      |
| `iR` | interactionRepost    |
| `iC` | interactionReply     |
| `iQ` | interactionQuote     |
| `iX` | interactionShare     |
