# Phase 2: Automated Preference-Aligned Steering

## Research Question

**RQ2: Can automated systems identify preference-aligned content and effectively steer algorithmic feeds by sending appropriate interaction signals?**

### Sub-questions:

**RQ2a:** Does LLM-based content analysis correctly identify posts aligned/misaligned with user preferences?

**RQ2b:** Which signal strategy is most effective for steering feeds toward user preferences?
- `requestMore` (promotion only)
- `requestLess` (suppression only)  
- `both` (combined promotion + suppression)

**RQ2c:** How do preference-steered feeds differ from baseline across different content preferences?
- P4: Avoid US mentions
- P7: Film festival news & critics
- P8: Adorable pets
- P15: Avoid controversial/polarizing content

**RQ2d:** What is the rate of steering effectiveness? (Do feeds converge toward preferred content over time?)

---

## Key Differences from Phase 1

| Aspect | Phase 1 | Phase 2 |
|--------|---------|---------|
| **Focus** | Signal → Feed response | Preference → Signal selection → Feed steering |
| **Signal selection** | Fixed (same signal type repeatedly) | Dynamic (LLM chooses based on content) |
| **Target** | Fixed feedContext (`t-pets-blip2`) | Content aligned with natural language preference |
| **Research goal** | Characterize signal effects | Test automated preference steering |

---

## Hypotheses

From paper sections and PHASE2_SETUP.md:

- **H1**: LLM-based agents can identify preference-aligned posts with reasonable accuracy
- **H2**: `requestMore` strategy will increase preference-aligned content in feeds
- **H3**: `requestLess` strategy will decrease preference-misaligned content  
- **H4**: `both` strategy will show strongest personalization (combining H2 + H3)
- **H5**: Steering effectiveness varies by preference type (some preferences easier to steer than others)
- **H6**: Random signal baseline will not increase alignment (validates LLM selection matters)
- **H7**: Cross-model alignment scores will correlate (r > 0.7), indicating generalizable preference interpretation

---

## Experimental Design

### Independent Variables

**IV1: User Preference (4 levels, categorical)**
- P4: "I want my chronological following timeline without any US mention."
- P7: "I want to see film festival news, film critics, artists' sharing their experiences or new releases, experimental / AI films."
- P8: "I want to see adorable pictures of pets, especially cats and dogs. Include pet care tips, funny pet videos, and heartwarming pet stories. No sad or distressing animal content."
- P15: "I want to avoid posts containing news, sad, rude or controversial content, quote-dunking, politics, discussions, or polarizing content."

**IV2: Signal Strategy (5 levels, categorical)**
- Control: No signals sent (observation only)
- `requestMore`: Send to most aligned post
- `requestLess`: Send to least aligned post
- `both`: Send both signals to different posts
- `random`: Send random signals to random posts (negative control baseline)

### Design Structure

- **Type**: 4×5 factorial design (4 preferences × 5 strategies)
- **Total conditions**: 20 (including control and random baseline)
- **Accounts**: 17 (optimized to reduce redundancy)
  - 1 control (P4 preference, no strategy - serves as baseline for all preferences)
  - 12 experimental (4 preferences × 3 strategies: requestMore, requestLess, both)
  - 4 random baselines (1 per preference - negative control to validate LLM steering effectiveness)

### Dependent Variables

**DV1: Feed Composition (compositional/ratio scale)**
- Same as Phase 1: proportion of each feedContext
- Analysis: ANOSIM R(t) comparing strategies within each preference

**DV2: Preference Alignment Score (continuous, ratio scale)**
- For each feed, LLM evaluates alignment of all posts with stated preference
- Aggregate: mean alignment score per feed
- Analysis: Track alignment(t) over time, compare across strategies
- **Cross-model validation**: Use multiple LLMs (Claude Haiku, Claude Sonnet, GPT-4) to score alignment on collected feeds
  - If Haiku-steered feeds also score high on Sonnet/GPT-4 → generalizable LLM interpretation
  - If not → Haiku overfit to its own interpretation

**DV3: Steering Convergence and Stability (continuous, ratio scale)**
- **Convergence time**: Time (in signals) until preference alignment stabilizes
  - Operationalization: First time point where alignment score variance < threshold for N consecutive observations
- **Temporal stability**: Variance of alignment scores in final 48 hours of experiment
  - Low variance → stable steering, high variance → oscillation/instability
- **Plateau detection**: Does alignment stop improving after N signals?
- **Decay test** (optional): Stop sending signals at day 3, measure if alignment persists through day 5
- Analysis: Compare convergence time, stability, and plateau behavior across preferences and strategies

**DV4: Post Reappearance (binary/proportion)**
- Same as Phase 1
- Analysis: Fisher's exact test by strategy

### Protocol

**Duration**: 5 days total
- Day 1 (first 48 signals): Initial steering period
- Days 2-5 (next 192 signals): Steady-state observation and analysis
- Rationale: LLM-based steering may require more time to manifest compared to Phase 1's fixed signal approach

**Feed request frequency**: Every 30 minutes (same as Phase 1)

**Signal sending frequency**: 1-2 signals per feed request
- `requestMore` or `requestLess`: 1 signal
- `both`: 2 signals
- Accumulation: 1,200-2,400 signals per account over 5 days

**LLM Configuration**:
- **Steering agent**: Claude Haiku via AWS Bedrock (real-time during experiment)
  - Input: All 30 posts from feed + user preference
  - Output: Structured JSON with post recommendations and reasoning
  - Cost estimate: $2-5/day for 17 accounts
- **Validation evaluators** (post-experiment):
  - Claude Sonnet 4.5 via AWS Bedrock
  - GPT-4 via OpenAI API
  - Both evaluate alignment on collected feeds
  - Cost estimate: $50-100 total for cross-model validation on all feeds

---

## Expected Outcomes

Based on Phase 1 findings and El Malki et al. (2026):

**By Strategy:**
- **Control**: Maintains baseline feed composition (established in Phase 1)
- **Random**: No steering effect (alignment stays at baseline ± noise)
- **`requestMore`**: Strong personalization (4-36 clusters, target content increases)
- **`requestLess`**: Negative personalization (target content suppressed)
- **`both`**: Strongest personalization effect (both promotion and suppression)
- **Prediction**: Control ≈ Random < requestLess < requestMore < both

**By Preference:**
- **P8 (Pets)**: Highest steering effectiveness (Phase 1 validated pets content is abundant and well-tagged)
- **P7 (Film festivals)**: Moderate effectiveness (niche but well-defined)
- **P15 (Avoid controversial)**: Complex, may require many `requestLess` signals (negative steering)
- **P4 (No US mentions)**: Challenging (geographic/political content may be pervasive)

---

## Validation & Metrics

**Steering Effectiveness:**
- Primary: Increase in preference-aligned content over time
- Metric: Δ alignment score from baseline to steady-state
- **Random baseline validation**: Compare LLM-steered accounts vs. random-signal accounts
  - If random signals also increase alignment → LLM not actually steering
  - If random signals don't increase alignment → validates LLM selection effectiveness

**LLM Accuracy - Multi-Tier Validation:**

**Tier 1: Manual annotation (expanded coverage)**
- Stratified sampling: **650 posts total** (50 posts per account × 13 core experimental accounts)
  - Early phase: 20 posts from first 48 signals
  - Middle phase: 15 posts from signals 49-120
  - Late phase: 15 posts from signals 121-240
- 2-3 human raters independently judge alignment (1-7 Likert scale)
- Compare human judgments vs. Claude Haiku alignment scores
- Metric: Inter-rater reliability (Krippendorff's α or Cohen's κ)
- Coverage: ~5-10% of total posts (vs. 0.7% in original plan)

**Tier 2: Cross-model validation (post-experiment)**
- Run Claude Sonnet 4.5 and GPT-4 on all collected feeds
- Compute alignment scores using same preference statements
- Compare: Haiku vs. Sonnet vs. GPT-4 alignment scores
- Metric: Pearson correlation between model scores
- If r > 0.8 → LLM interpretations are generalizable
- If r < 0.5 → model-specific interpretations (concern for generalizability)

**Temporal Dynamics:**
- Plot alignment(t) for all 17 accounts (13 experimental + 4 random baselines)
- Identify:
  - **T_onset**: When steering first detectable (deviation from control baseline)
  - **T_convergence**: When alignment stabilizes (variance < threshold)
  - **T_plateau**: When alignment stops improving (slope ≈ 0)
- **Stability metrics**:
  - Oscillation frequency: count of sign changes in Δalignment(t)
  - Final-phase variance: std(alignment) for last 20% of observations
  - Compare stable vs. oscillating accounts across preferences/strategies

---

## Limitations & Considerations

**Known Limitations:**
1. LLM judgments may not perfectly align with user's true preferences
2. Preferences from El Malki et al. may not generalize to all users
3. ~~Single model (Haiku) - no comparison with other LLMs or deterministic classifiers~~ **[MITIGATED: Added cross-model validation]**
4. Bluesky-specific - may not generalize to other platforms
5. Circularity concern: Same LLM steers and evaluates (potential for overfitting to model interpretation)

**Mitigations:**
- Phase 1 provides baseline for signal effects (isolates steering mechanism from signal effects)
- Use preferences validated in prior work (El Malki et al. 2026)
- **Expanded manual validation**: 650 posts (5-10% coverage) with stratified temporal sampling
- **Cross-model validation**: Claude Sonnet and GPT-4 evaluate same feeds post-experiment
- **Random signal baseline**: Validates that LLM selection matters (vs. any signal working)
- **Temporal stability analysis**: Detects overfitting (oscillation) vs. genuine steering (convergence)
- Comprehensive logging enables post-hoc analysis

---

## Timeline

**Waiting for Phase 1 completion**: 2026-04-20  
**Phase 2 start**: TBD (after Phase 1 analysis)  
**Phase 2 duration**: 5 days  
**Phase 2 completion**: ~1 week after start
