# Phase 1

## Research Questions

RQ1: How do the 12 Bluesky-defined interaction signals affect the Bluesky Discover feed?

- RQ1a: Which interaction signals cause statistically significant changes in feed composition compared to control?
- RQ1b: What is the magnitude/strength of personalization for each signal type?
- RQ1c: Can signals be grouped into families based on similar effects on feed composition?
- RQ1d: Do certain signals prevent post reappearance (act as implicit "read receipts")?
- RQ1e: Do signals within the same family (e.g., strong personalization signals) produce significantly different distributions of feedContext types (clusters, topics, userAff, nettop)?

## Hypotheses (Based on Pilot Data)

- H1: Strong signals (requestMore, interactionLike, interactionRepost, interactionReply, interactionQuote, interactionShare) will produce feeds with:
  - Significantly different feedContext distributions from control
  - Higher cluster-based feedContext proportion
  - Presence of userAff feedContext
- H2: No-effect signals (interactionSeen, clickthroughReposter) will produce feeds indistinguishable from control
- H3: Negative signal (requestLess) will eliminate target feedContext from feeds

## Experimental Design

- **Design type**: Between-subjects, completely randomized design (CRD)
- **Total sample**: 65 bot accounts (13 signal types × 5 replicates per signal type) + 1 public observer
- **Rationale for 5 replicates per signal**:
  - Exceeds technical minimum for ANOSIM (n≥3) to ensure adequate statistical power
  - Meets minimum for the Kruskal-Wallis Test [ref](https://library.virginia.edu/data/articles/getting-started-with-the-kruskal-wallis-test)
  - Provides buffer against account failures (if 1-2 fail, still have n=3-4)
  - Enables precise p-values via permutation testing (more permutations possible)
  - Negligible ecosystem impact (<0.001% of Bluesky userbase)

### Protocol

**Duration**: 7 days total

- 337 signals per bot (48 per day \* 7 and 1)
- Rationale: While pilot showed most signals converge in ~12 hours (25 signals), the weak signal (`clickthroughItem`) requires extended observation to reach statistical significance (first significant at T=58, ~29 hours). Extended duration to 7 days ensures complete characterization of all signal types, including slow-onset effects.
- **All data analyzed**: ANOSIM computed at each time step t (1-336) to observe temporal dynamics
  - Shows personalization emergence: when does R(t) first increase?
  - Shows convergence: when does R(t) plateau?
  - No arbitrary warm-up exclusion - full temporal trajectory analyzed

**Feed request frequency**: Every 30 minutes

- Aligns with Bonsai (El Malki et al. 2026) feed update frequency
- Provides sufficient temporal resolution to observe feed changes without excessive API load
- 48 requests per day per bot
- 337 total feed snapshots per bot over 7 days

**Signal sending frequency**: 1 signal per feed request (1:1 ratio)

- Send signal immediately after each feed fetch
- 48 signals per day per bot
- 336 total signals per bot over 7 days
- Accumulation: 1,680 signals per signal type across 5 bots over 7 days

**Error handling and fallback behavior**:

- **Feed request failures**: Log error and continue to next scheduled round
  - Rationale: Pilot ran successfully without retry logic; 30-minute intervals provide natural recovery time
  - Generic error catch block handles transient failures gracefully
- **No target post found**: Throws error, caught by error handler, logged and skipped
  - Implementation uses existing error handling (try-catch at main loop level)
  - Pilot data shows target feedContext (`t-pets-blip2`) consistently available in Discover feed
  - If failures occur frequently during experiment, can add explicit "no target" logging post-hoc

**Pre-experiment account warm-up**:

- Bot accounts made 1 feed request before signal functionality was debugged (`.env` quoting issue with `#` character)
- No interaction signals were sent during warm-up period
- Impact: Negligible (<0.7% of 144 total observations per bot)
- Accounts effectively behaved as control during warm-up
- Decision: Continue with existing accounts rather than create fresh ones
- Rationale: Pilot showed personalization requires 2-3 signals to manifest; 1 control-like observations will not affect steady-state analysis

**Signal targeting criterion**: First pets-related post

- Target: First post matching `feedContext` value `t-pets-blip2`
- Fallback: If no `t-pets-*` in feed, skip signal for that refresh (log as "no target")
- Rationale:
  - **Project alignment**: Core goal is preference steering; pets = pseudo user preference
  - **Pilot validation**: Target feedContext became dominant (demonstrates steering mechanism)
  - **Ecological validity**: Mimics consistent user preference, not contradictory random signaling
  - **Steady-state assurance**: Pilot showed convergence with targeted strategy (12 hrs / 25 signals)
  - **Interpretability**: Provides secondary validation ("Did pets content increase?")
  - **Phase continuity**: Phase 2 uses pets as one preference; Phase 1 establishes baseline
- Alternative rejected: Random post selection
  - May never reach steady state (contradictory signals)
  - Doesn't align with preference steering research goals
  - Uninterpretable if no effect (signal ineffective vs. contradictory signals?)

**Randomization procedure**: Block randomization

- Ensures exactly 5 bots per signal type
- Random assignment of bot IDs to signal types
- No stratification (bots are functionally identical)

**Public baseline control**:

- 1 unauthenticated "public observer" fetches "What's Hot" on same schedule (every 30 min, 3 days)
- Provides time-matched baseline to distinguish personalization effects from temporal content drift
- No signals sent (no authentication possible)
- Allows comparison: authenticated-no-signal (control group) vs. unauthenticated (public)
- **Verified deterministic**: Simultaneous requests from 3 locations returned identical post URIs (2026-04-16)
  - No geographic routing variation
  - No per-request A/B testing at post selection level
  - Therefore n=1 is sufficient

### Independent Variable (nominal/categorical): 13 feedback signal types

- control (does not send signal)
- `requestLess`
- `requestMore`
- `clickthroughItem`
- `clickthroughAuthor`
- `clickthroughReposter`
- `clickthroughEmbed`
- `interactionSeen`
- `interactionLike`
- `interactionRepost`
- `interactionReply`
- `interactionQuote`
- `interactionShare`

### Dependent Variables (DVs)

#### DV1: proportion of each `feedContext` in a feed (compositional/ratio scale, not normally distributed)

- Type: Compositional data (proportions that sum to 1.0)
- Scale: Continuous ratio scale, constrained to [0, 1] per component
  - Ratio scale because true zero exists (0 = complete absence)
  - Ratios are meaningful (0.40 is exactly twice 0.20)
- Distribution: NOT normally distributed
  - Bounded at 0 and 1
  - Compositional constraint (sum = 1)
  - Often zero-inflated (many feedContexts may be absent)
  - Right-skewed for rare contexts

**Statistical Test**: ANOSIM (Analysis of Similarities) with Bray-Curtis dissimilarity

- Appropriate for: compositional data, multivariate, non-normal
- R statistic range: [-1, 1], where R ≈ 1 indicates strong dissimilarity between groups
- Significance via permutation testing (assumption-free)
- **Temporal analysis**: Compute R(t) at each time step t = 1, 2, ..., 144
  - Creates time series showing personalization emergence and convergence
  - Can identify time-to-effect for each signal type
  - Example metrics: T_onset (when R > 0.3), T_convergence (when R plateaus), R_max

**Additional test for RQ1e (within-family distribution differences)**:

- Aggregate feedContext into 4 coarse categories: clusters (`clusterv3:*`), topics (`t-*`), `userAff`, nettop (`nettop*`)
- For each bot, compute proportion of each category (4D compositional vector)
- Compare distributions within signal families using pairwise ANOSIM or PERMANOVA
  - Example: Do `requestMore` vs `interactionLike` produce significantly different cluster/topic/userAff/nettop ratios?
- Multiple comparison correction: Bonferroni or FDR (False Discovery Rate)

Example measurement:
Feed snapshot at time t:
{
"nettop": 0.40, # 12/30 posts
"t-pets-blip2": 0.07, # 2/30 posts
"clusterv3:0": 0.13, # 4/30 posts
"clusterv3:488": 0.10, # 3/30 posts
"userAff": 0.03, # 1/30 post
...
}

#### DV2: Post Reappearance (Binary/Proportion)

For each interacted post, did it reappear in subsequent feeds?

Nature:

- Type: Binary categorical (per post), aggregated as proportion (per signal type)
- Scale: Nominal (0 = no reappearance, 1 = reappearance)
- Distribution: Binomial
  - Parameter π = probability of reappearance
  - NOT normal (only two values)

**Statistical Test**: Fisher's exact test

- Appropriate for 13×2 contingency table (signal type × reappearance)
- Preferred over Chi-square due to potential sparse cells (some signals may have 0% reappearance)
- Pilot showed clear binary pattern: 0% vs >90% reappearance rates
- Test provides formal quantification for publication, though effect size is self-evident

Example:
Post A (interactionLike sent): reappeared? No (0)
Post B (interactionLike sent): reappeared? No (0)
Post C (requestMore sent): reappeared? Yes (1)

Aggregation level:
For each signal type:
proportion_reappeared = n_reappeared / n_total_posts_signaled

Then compare proportions across signal types using 13×2 contingency table

### Secondary DVs (Optional - For Deeper Characterization)

These DVs are **not necessary** to answer RQ1 but can provide richer explanations of _how_ signals change feeds.

#### DV3 (Optional): Author Diversity

**Operationalization**: Shannon diversity index of author DIDs per feed

- Measures: Are feeds showing more/fewer unique authors?
- Type: Continuous ratio scale
- Distribution: Non-normal (bounded, right-skewed)
- **Statistical Test**: Kruskal-Wallis H test (non-parametric ANOVA)

**Relevance to RQ1**: Helps explain whether personalization diversifies or concentrates author exposure.

#### DV4 (Optional): Unique Post Count

**Operationalization**: Number of unique post URIs across steady-state window (days 3-7)

- Measures: Feed novelty vs. repetition
- Type: Count data (discrete, non-negative)
- Distribution: Poisson or overdispersed
- **Statistical Test**: Poisson regression or negative binomial regression

**Relevance to RQ1**: Clarifies whether signals cause feed "churn" (new posts) or "stagnation" (same posts recycled).

#### DV5 (Optional): Content Category Distribution

**Operationalization**: Requires manual coding or LLM classification of posts into categories (pets, news, politics, etc.)

- Measures: Semantic composition of feeds
- Type: Compositional data (like DV1)
- **Statistical Test**: ANOSIM or PERMANOVA (same as DV1)

**Relevance to RQ1**: Provides semantic interpretation beyond metadata (feedContext) to actual content themes.

**Recommendation**: Start with DV1 and DV2 only. Add secondary DVs if:

- DV1 shows significant effects but mechanism unclear
- Reviewers request deeper content analysis
- Resources allow post-hoc coding

## Potential Confounds & Controls

### 1. Account Age Effect

Issue: Newer accounts may get different feeds than older accounts

Control:

- Create all 65 accounts within a 24-hour window
- Let all accounts "mature" for 24 hours before starting experiment
- Record account creation timestamp

Analysis: Include account age as covariate if needed

### 2. Temporal Effects

Issue: Algorithm may change during study; time-of-day effects

Control:

- Run all 65 bots simultaneously (same feeds at same times)
- Randomize account assignment to signal types
- Collect timestamp for every feed
- Monitor Bluesky for algorithm updates during study

Analysis:

- Check for time-of-day effects (compare morning vs evening feeds)
- Use "time block" as random effect in mixed models if needed

### 3. Post Characteristics

Issue: Different target posts may have different effects

Control (if possible):

- Matched design: All bots in same replicate group signal THE SAME posts
  - Replicate 1 bots: All signal post A at time 1, post B at time 2, etc.
  - Replicate 2 bots: All signal post C at time 1, post D at time 2, etc.
- Requires synchronization and post ID sharing

Alternative (simpler):

- Independent selection: Each bot selects own target posts
- Log characteristics of target posts (author, engagement, etc.)
- Control for post characteristics in analysis if needed

Recommendation: Independent (simpler, more realistic)

### 4. Network Effects

Issue: If bots accidentally interact (unlikely but possible)

Control:

- Bots only observe, don't post/follow/engage beyond signals
- Don't have bots follow each other
- Use different PDS servers if possible (distribute accounts)

### 5. Detection/Suspension

Issue: Bluesky may detect and ban sock-puppet accounts

Mitigation:

- Realistic account profiles (bio, avatar)
- Stagger account creation (not all at once)
- Human-like behavior patterns (slight timing variation)
- Monitor for suspensions; have backup accounts ready
