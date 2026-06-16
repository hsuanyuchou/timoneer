# Phase 2: LLM-Guided Preference Steering

## Research Questions

**RQ2: Can LLM-based systems successfully steer Bluesky feeds toward diverse user preferences using strong personalization signals?**

- **RQ2a**: Does LLM-guided target selection successfully steer feeds toward target preferences (measured by feedContext composition and LLM-as-a-judge)?
- **RQ2b**: How many signals/time steps are required for feeds to converge to preference-aligned state?
- **RQ2c**: Once converged, what is the stability of the personalized state (variance in feedContext composition)?

**RQ3: Do different strong personalization signals produce similar steering effectiveness?**

- **RQ3a**: Is there a significant difference in steering effectiveness between the 6 strong signal types identified in Phase 1?
- **RQ3b**: Which signal type(s) converge fastest?
- **RQ3c**: Do different signals produce different steady-state effectiveness levels?

**RQ4: How does preference type affect steering effectiveness?**

- **RQ4a**: Are certain preference types easier to steer toward than others?
- **RQ4b**: Do different preferences require different convergence times?
- **RQ4c**: How does preference complexity (simple topic vs. complex constraints) affect effectiveness?

**RQ5: Does LLM-guided targeting improve steering over random signaling?**

- **RQ5a**: Do LLM-guided bots achieve higher cluster proportions than random `requestMore` baseline?
- **RQ5b**: Does LLM-guided targeting converge faster than random signaling?
- **RQ5c**: Is the benefit of LLM guidance consistent across all 3 preferences?

## Experimental Design

### Design Type

Between-subjects design with two independent variables:

1. **6 Signal Types**: `requestMore`, `interactionLike`, `interactionRepost`, `interactionReply`, `interactionQuote`, and `interactionShare`
2. **3 User Preferences**: P8, P10, and P15 (El Malki et al. 2026)
   - **P8** (positive, technical): "I want to see new research on quantum computing, developments in Machine Learning research, and politics with a special focus on Europe."
   - **P10** (positive, multi-topic): "I want to improve my current feed by specifying interests not represented by my current feed like: music, biking, meditation, architecture."
   - **P15** (mixed, complex): "I want a videogame development feed and to avoid posts containing news, sad, rude or controversial content, quote-dunking, politics, discussions, or polarizing content."

**Rationale for selection:**

- **Complexity gradient**: Moderate (P10: multi-topic) → Moderate-High (P8: technical) → Complex (P15: positive + constraints)
- **Topic structure**: P8 (3 related topics), P10 (4 diverse topics), P15 (1 topic + many exclusions)
- **Commonality spectrum**: P8 (rare technical content) → P10 (moderate lifestyle content) → P15 (moderate gaming content)
- **Steering challenges**: P8 tests rare content discovery, P10 tests multi-interest balancing, P15 tests constraint satisfaction
- **Domain diversity**: Academia/Tech (P8), Lifestyle (P10), Gaming (P15)
- **All positive-compatible**: Each has clear positive target(s) suitable for `requestMore` and strong signals
- **Reproducibility**: Published preferences from peer-reviewed work
- **Ecological validity**: Real user preferences from Bonsai user study

### Sample Size

**Total accounts**: **100 bot accounts**

- **Experimental bots (LLM-guided)**: 6 signal types × 3 preferences × 5 replicates = 90 bots
- **Random baseline bots**: 5 bots (send `requestMore` to random posts, no LLM)
- **Control bots**: 5 bots (no signals, no preference assignment)

**Rationale for n=5 replicates per condition:**

- Consistent with Phase 1 methodology
- Adequate statistical power for permutation tests (ANOSIM, Kruskal-Wallis)
- Buffer against account failures
- Enables detection of medium effect sizes (d ≥ 0.5) with α=0.05, power=0.80

**Rationale for control groups:**

**Control (no signal):**

- Control bots send no signals → all see identical default Discover feed
- No need for separate controls per preference (operationally identical)
- During analysis, evaluate each control bot's feeds against all 3 preferences
- Result: n=5 baseline measurements per preference without redundant accounts

**Random `requestMore` baseline:**

- Tests whether LLM-guided targeting is better than random signaling
- Random bots send `requestMore` to randomly selected posts (uniform distribution)
- No LLM calls, no preference targeting
- Provides upper bound for "signaling without intent"
- Result: n=5 baseline for "does targeting matter?"

### Protocol

**Duration**: 24 hours (144 feed snapshots per bot)

- Rationale: Phase 1.1 validated that compressed timelines replicate Phase 1 findings
- 24 hours provides same signal count (144) as Phase 1.1
- More practical timeline (can span overnight)
- Lower infrastructure load vs 5-minute intervals

**Feed request frequency**: Every 10 minutes

- 6 requests per hour
- 144 total feed snapshots per bot
- 3× faster than Phase 1 (30-min intervals)

**Signal sending frequency**: 1 signal per feed request (1:1 ratio)

- LLM judges all 30 posts in each feed
- Selects most preference-aligned post
- Sends assigned signal type to that post
- 144 total signals per bot

**Target selection method**: LLM-based (`findPostsByStrategy()` with `strategy='requestMore'`)

- LLM: Claude Haiku 4.5 via AWS Bedrock (already implemented in `src/llm.ts`)
- Input: 30-post feed + user preference text
- Output:
  - Post index (which post to signal)
  - Alignment score (0.0-1.0): How well the selected post aligns with the preference
  - Reasoning (brief explanation)
- Fallback: If LLM fails (error, invalid response), skip signal for that round

**Account initialization**:

- All accounts created within 24-hour window
- No pre-warming period (accounts start fresh)
- Rationale: Phase 1 showed 1 control-like observation has negligible impact

**Randomization procedure**: Block randomization

- Ensures exactly 5 bots per (signal type × preference) condition
- Random assignment of bot IDs to conditions
- Random baseline bots: Uniform random selection across 30 posts per feed
- Implementation: Generate 100 account configs programmatically

### Control and Baseline Protocols

**Control (no signal):**

- Fetch feeds on same schedule (10-min intervals)
- No signals sent (no `BOT_SIGNAL` configured)
- No preference assigned (no `BOT_PREFERENCE` configured)
- No LLM evaluation

**Random `requestMore` baseline:**

- Fetch feeds on same schedule (10-min intervals)
- Send `requestMore` to a uniformly random post (index 0-29) from each feed
- No preference assigned (no `BOT_PREFERENCE` configured)
- No LLM evaluation

## Dependent Variables

### Primary DV: FeedContext Composition (Steering Effectiveness)

**Definition**: Proportion of posts belonging to preference-aligned feedContexts

**Measurement (same as Phase 1)**:

1. For each feed snapshot, extract feedContext for all 30 posts
2. Compute proportion of each feedContext type
3. Primary metrics:
   - **Cluster proportion**: % of posts with `clusterv3:*` feedContext
   - **Target feedContext emergence**: Does preference-specific content appear?
   - **Topic/nettop proportion**: Do generic topics decrease (as in Phase 1)?

**Statistical tests**:

- **Signal vs. control (within preference)**: ANOSIM with Bray-Curtis dissimilarity, comparing feedContext distributions
- **Between signal types (within preference)**: Kruskal-Wallis on cluster proportion at steady-state
- **Temporal dynamics**: Compute R(t) at each timepoint t=1,2,...,144
- **Convergence time**: First timepoint where R(t) reaches 90% of steady-state value

**Optional: LLM-based validation**:

- Query an LLM: "Does this post align with preference X?"
- Compare LLM judgments vs. feedContext-based classification
- Purpose: Validate that feedContext analysis captures semantic alignment

### Secondary DVs

**DV2: Convergence time**

- First timepoint where cluster proportion stays within ±5% for 10 consecutive observations
- Test: Kruskal-Wallis across signal types

**DV3: Stability**

- Standard deviation of cluster proportion during steady-state period (t=72-144)

**DV4: LLM alignment scores**

- Average alignment score over time (0.0-1.0 per signal sent)
- Metrics: Initial (t=1-10) vs. Final (t=130-144) alignment
- Test: Correlation with cluster proportion (Pearson)

## Implementation

### Account Configuration

**Naming convention**: `bot-{preference}-{signal}-{replica}`

Examples:

- `bot-0-0-2` = control, replica 2
- `bot-0-rM-4` = random baseline, replica 4
- `bot-8-rM-0` = P8, requestMore, replica 0
- `bot-a-iL-3` = P10, interactionLike, replica 3
- `bot-f-iX-3` = P10, interactionShare, replica 3

**Signal abbreviations**

`0`: control
`rM`: `requestMore`
`iL`: `interactionLike`
`iR`: `interactionRepost`
`iC`: `interactionReply`
`iQ`: `interactionQuote`
`iX`: `interactionShare`

### Analysis Pipeline

1. **Extract feedContext proportions** from feed logs (TSV)
2. **Compute ANOSIM R(t)** per preference group
3. **Analyze cluster proportion, convergence time, stability**
4. **Extract alignment scores** from interaction logs
5. **Visualize**: feedContext over time, signal comparisons, R(t) trajectories
