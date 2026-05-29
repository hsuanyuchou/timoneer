# Algorithmic Auditing Methodologies: Comparative Analysis

This document analyzes auditing methodologies from four papers and recommends approaches for Timoneer.

---

## Papers Analyzed

1. **Yan & Wu (2026)** - Auditing Algorithmic Personalization in TikTok Comment Sections
2. **Liu, Wu & Resnick (2024)** - How to Train Your YouTube Recommender to Avoid Unwanted Videos
3. **Asplund et al. (2020)** - Auditing Race and Gender Discrimination in Online Housing Markets
4. **Boeker & Urman (2022)** - An Empirical Investigation of Personalization Factors on TikTok

---

## Methodology Comparison Table

| Dimension | Yan 2026 | Liu 2024 | Asplund 2020 | Boeker 2022 |
|-----------|----------|----------|--------------|-------------|
| **Platform** | TikTok | YouTube | Housing sites (multiple) | TikTok |
| **Focus** | Comment personalization | Recommender steering | Discrimination detection | Feed personalization |
| **Accounts** | 20 sock-puppets | 35 sock-puppet agents | 766 profiles (RQ1), 21k ads (RQ2) | Variable by scenario |
| **Training method** | Watch partisan videos | Watch topic videos ("stain") | Browse housing sites | Watch videos, use hashtags, follow |
| **Intervention** | None (observational) | "Scrubbing" strategies | None (observational) | Controlled factors |
| **Validation** | "Search then watch" | Survey with real users (300) | Gender/race verification | Cross-scenario comparison |
| **Duration** | April 15 - May 5, 2025 | 5 days per test run | Aug 2018 (browsing), Feb 2019 (ads) | 7-10 days per scenario |
| **Metrics** | ANOSIM, NDLD, ranking divergence | Stain percentage, VVR | ANOVA, pairwise t-tests | Feed difference, VVR, hashtag similarity |
| **Sample size** | 67 videos | 8,530 recommendations | 21,740 ads (RQ2) | Varies (27-75 minutes per run) |

---

## Detailed Methodology Breakdown

### 1. Yan & Wu (2026) - TikTok Comment Sections

#### Core Approach: Train-Validate-Evaluate Framework

**Training Phase:**
- Created 20 sock-puppet accounts
- Trained by watching 65 politically relevant videos
- Established profiles: 9 left-leaning, 8 right-leaning, 3 center
- Training based on YouTube political discussion dataset (Wu & Resnick 2021)

**Validation Phase:**
- "Search then watch" strategy
- Targeted prominent partisan accounts (MSNBC, Fox News)
- Confirmed political leaning established during training
- Used human annotation to validate account profiles

**Evaluation Phase:**
- Scraped top-level comments from 67 viral election-related videos
- Data collection: April 15 - May 5, 2025
- Analyzed comment ranking differences across partisan accounts

**Statistical Methods:**
- **ANOSIM (Analysis of Similarities)**: Measures between-group vs. within-group ranking dissimilarity
  - R ∈ [0, 1]: Higher values = stronger personalization
  - Uses permutation tests for significance
- **NDLD (Normalized Levenshtein Distance)**: Measures ranking divergence
- **Principal Component Analysis**: Identifies engagement vs. personalization factors
- **Spearman's rank correlation**: Analyzes relationship between variables

**Key Innovations:**
- Clear separation of training/validation/evaluation phases
- Quantitative metrics for measuring personalization strength
- Cluster analysis to understand heterogeneity

---

### 2. Liu, Wu & Resnick (2024) - YouTube Recommender Training

#### Core Approach: Stain-Scrub-Teardown Framework

**Phase Structure:**
```
Login → Watch (Stain) → Scrub → Watch (Validate) → Clear → Teardown
  P1      P2              P2        P3                      P3
```

**Stain Phase (Training):**
- Agents watch videos from assigned topic to establish preference
- "Stain video list" sampled from channel list of topic
- Duration: Until sufficient staining observed
- Purpose: Create algorithmic profile

**Scrub Phase (Intervention):**
- Test different user control mechanisms:
  - Click "Not interested" button
  - Click "Don't recommend channel"
  - Watch neutral videos (dilution strategy)
  - Delete/Dislike videos
  - No channel (control)
- Execute scrubbing strategy 40 times
- Measure stain removal effectiveness

**Teardown Phase (Evaluation):**
- Watch same neutral videos as control
- Measure residual stain in recommendations
- Compare with baseline (control group)

**Key Metrics:**
- **Stain percentage**: % of recommendations from stained topic
- **Video View Rate (VVR)**: % of video actually watched
- **Recommendation diversity**: Distribution across channels/topics

**Experimental Design:**
- 4 topics × 7 strategies × 5 agents = 140 experimental conditions
- Topics: AltRight, AntiLeft, PoliticalLeft, PoliticalRight
- Control group for each topic
- Total: 8,530 recommendations collected

**Validation:**
- Survey with 300 real users on Prolific
- Asked about awareness of control buttons
- Measured confidence in button effectiveness
- Found 44% knew about control features

**Key Findings:**
- Watching a topic increases stain by 38% (homepage) / 22% (videopage)
- Scrubbing reduces stain, but not to zero
- "Not interested" most effective (38% reduction)
- "Watch neutral" had minimal effect
- Effects vary by topic (Political Left most responsive)

---

### 3. Asplund et al. (2020) - Housing Market Discrimination

#### Core Approach: Dual-Audit Design (Browsing + Advertising)

**RQ1: Browsing Audit (User Perspective)**

**Profile Creation:**
- Created 766 sock-puppet profiles
- Variables manipulated:
  - **Race**: African American, Asian, Caucasian, Hispanic
  - **Gender**: Male, Female
- Based on top 100 common names per demographic (Census data)
- Profiles included realistic characteristics

**Site Selection:**
- Quantcast ratings to identify high-traffic sites
- Focused on sites with broad reach
- 4 demographics × 2 genders = 8 groups
- ~96 profiles per group

**Data Collection:**
- Profiles browsed housing-related content
- Three main categories:
  1. Homes for sale on Zillow, Realtor.com, Trulia
  2. Apartments on ForRent, Apartments.com
  3. National news homepages
- Collected ads served to each profile
- Recorded: search term, time, target URL, ad metadata

**Statistical Analysis:**
- Two-way ANOVA: Race × Gender effects
- Pairwise t-tests for specific comparisons
- Correlation analysis (ρ = 0.0509 between race and # of housing ads)
- Examined bias at p = 0.05 significance level

**RQ2: Advertising Audit (Advertiser Perspective)**

**Ad Categorization:**
- 21,740 ads collected from 766 profiles
- Manually categorized into:
  - Sale Listing, Rental Listing, Realtors, Rental Group
  - Foreclosure, Rent-to-Own, Listing Aggregator
  - Property Search Engine, Loans
- Inter-rater reliability: Cohen's κ = 0.648 - 0.854

**Ranking Analysis:**
- "Good neighborhood" vs. "bad neighborhood" rankings
- Based on US Dept of HUD Fair Market Rents
- Analyzed differential treatment across demographics

**Validation Methods:**
- **Gender validation**: Paired t-test on female-gendered ads
- **Race validation**: Could not use English language ads for Hispanic (incomplete)
- **Profile training**: Verified profiles maintained consistent demographic signals

**Key Findings:**
- Some correlation (ρ = 0.0509) between race and housing ad volume
- African American women saw 15-30% more ads than Caucasian users
- Rent-to-own ads disproportionately shown to African Americans
- Significant bias in ad targeting (p < 0.033 for some comparisons)

---

### 4. Boeker & Urman (2022) - TikTok Personalization Factors

#### Core Approach: Controlled Factor Experimentation

**Experimental Design:**
- 6 test scenarios testing different personalization factors
- Each scenario with corresponding control
- Factors tested:
  1. **Language**: English, German, French, Spanish
  2. **Location**: Different geographic settings
  3. **Follow feature**: Following vs. not following creators
  4. **Hashtag interactions**: Liking posts with specific hashtags
  5. **Video duration**: Short vs. long watch times
  6. **Combination tests**: Multiple factors together

**Sock-Puppet Setup:**
- "Virtual user" approach
- Automated browsing with Selenium
- No human accounts (fully synthetic)
- Fresh installations per test run

**Data Collection:**
- Duration: 7-10 days per scenario
- Watch time: 25%-50% of video length
- Collected per test run:
  - Feed composition (content creators)
  - Video metadata
  - Recommendation timestamps
  - User interaction logs

**Metrics:**

1. **Feed Difference per Test Run:**
   - Measures change in feed composition over time
   - Compares beginning vs. end state
   - Line plots showing temporal evolution

2. **Video View Rate (VVR):**
   - Percentage of video watched
   - Proxy for user engagement
   - Hypothesized to influence recommendations

3. **Hashtag Similarity:**
   - Measures content similarity using hashtag overlap
   - Cosine similarity between control and test scenarios
   - Indicates personalization strength

4. **Content Creator Distribution:**
   - Which creators appear in feeds
   - Frequency of appearance
   - Diversity vs. concentration

**Test Scenarios:**

**Scenario 12:** Active user (50% VVR, follow creators, like posts, comments)
- Result: More diverse feed, content creators followed appear more

**Scenario 13:** Active user watching only 25% of videos
- Result: Similar to scenario 12 but less pronounced

**Scenario 15:** Passive user (25% VVR, no interactions)
- Result: Minimal personalization, similar to control

**Scenario 21:** Language test (German posts)
- Result: Feed becomes dominated by German content

**Scenario 23:** Hashtag test (specific hashtag likes)
- Result: Posts with those hashtags increase in feed

**Scenario 35:** Follow feature + specific VVR patterns
- Result: Strong influence from followed creators

**Validation:**
- Cross-scenario consistency checks
- Comparison with control scenarios
- Statistical significance testing (though not fully reported)

**Key Findings:**
- Follow feature has strongest influence
- Language and location create strong boundaries
- VVR differences have marginal impact
- Content creator similarity (not just hashtags) matters
- Personalization varies by test scenario (heterogeneous effects)

---

## Comparative Methodological Insights

### A. Common Design Patterns

#### 1. Sock-Puppet Accounts
**All four papers use controlled accounts to simulate users**

| Paper | Account Type | Training Method | Profile Characteristics |
|-------|-------------|-----------------|------------------------|
| Yan 2026 | Human-operated | Watch partisan videos | Political leaning (L/R/C) |
| Liu 2024 | Human-operated | Watch topic videos | Topic preference (4 topics) |
| Asplund 2020 | Profile-only | Browse housing sites | Race + Gender |
| Boeker 2022 | Automated (Selenium) | Interact with content | Behavioral patterns |

**Key Insight:** Sock-puppets enable controlled comparison by isolating variables

---

#### 2. Training-Validation-Evaluation Framework
**Most papers use multi-phase approach:**

```
Phase 1: Training/Staining
└─ Establish user profile through controlled behavior

Phase 2: Validation (optional)
└─ Verify profile establishment

Phase 3: Evaluation/Measurement
└─ Collect data and measure algorithmic response
```

**Timoneer Parallel:**
- Phase 1 (Signal characterization) = Training + Evaluation
- Phase 2 (LLM steering) = Training + Intervention + Evaluation

---

#### 3. Control Groups
**All papers use control conditions:**

- **Yan 2026**: 3 center accounts (non-partisan)
- **Liu 2024**: "None" strategy (no scrubbing)
- **Asplund 2020**: Comparison across demographics
- **Boeker 2022**: Control scenario for each test

**Purpose:** Establish baseline to measure algorithmic effects

---

### B. Divergent Approaches

#### 1. Observational vs. Interventional

**Observational (Yan, Asplund):**
- Train profiles → Measure outcomes
- No manipulation during evaluation
- Asks: "Does personalization exist?"

**Interventional (Liu, Boeker):**
- Train profiles → Intervene → Measure outcomes
- Tests user control mechanisms
- Asks: "Can we change personalization?"

**Timoneer Position:**
- Phase 1: Observational (characterization)
- Phase 2: Interventional (steering with LLM)

---

#### 2. Human-Operated vs. Automated

**Human-Operated (Yan, Liu, Asplund):**
- Real human researchers operate accounts
- More realistic behavior
- Labor-intensive
- Limited scale

**Automated (Boeker):**
- Selenium/bot automation
- Scalable
- Less realistic
- Risk of detection

**Hybrid Approach:**
- Most studies combine human decision-making with automation
- Human: Account creation, strategy selection
- Automation: Repetitive tasks, data collection

---

#### 3. Statistical Rigor

**Quantitative Metrics:**
- **Yan 2026**: ANOSIM (R statistic), permutation tests, PCA
- **Liu 2024**: Stain percentage, Wilcoxon signed-rank tests
- **Asplund 2020**: ANOVA, pairwise t-tests, Cohen's kappa
- **Boeker 2022**: Feed difference, VVR, cosine similarity

**Sample Sizes:**
- **Yan**: 67 videos analyzed
- **Liu**: 8,530 recommendations
- **Asplund**: 21,740 ads
- **Boeker**: Variable by scenario

**Statistical Tests:**
- Parametric: ANOVA, t-tests (when normality holds)
- Non-parametric: ANOSIM, Wilcoxon, permutation tests
- Effect sizes: Cohen's d, correlation coefficients

---

### C. Platform-Specific Considerations

#### TikTok (Yan, Boeker)
- Short-form video
- Algorithm-driven (no search-based entry)
- High velocity (rapid feed updates)
- Challenge: "Black box" algorithm

#### YouTube (Liu)
- Long-form video
- Hybrid: search + recommendations
- User control features built-in
- Challenge: Algorithm constantly evolving

#### Housing Sites (Asplund)
- Multiple platforms
- Ad-based monetization
- Legal constraints (Fair Housing Act)
- Challenge: Cross-platform consistency

#### Bluesky (Timoneer)
- Open protocol (AT Protocol)
- Transparent interaction signals
- feedContext metadata
- **Advantage**: Can verify mechanisms directly

---

## Methodological Innovations by Paper

### Yan & Wu (2026)

**Innovation 1: ANOSIM for Personalization Measurement**
- Borrowed from ecology/biology literature
- Measures between-group vs. within-group dissimilarity
- Provides single scalar metric (R ∈ [0,1])
- Enables cross-study comparison

**Innovation 2: Heterogeneity Analysis**
- Cluster analysis to understand variation
- Identified 3 video clusters with different personalization patterns
- Recognizes personalization is not uniform

**Innovation 3: Exploratory Case Studies**
- When aggregate patterns unclear, dive into specific examples
- Manual analysis of individual videos
- Permutation tests for statistical validation

---

### Liu, Wu & Resnick (2024)

**Innovation 1: Scrubbing Strategy Framework**
- Systematic testing of user control mechanisms
- Comparative evaluation across strategies
- "Stain" metaphor for algorithmic profile

**Innovation 2: Real User Validation**
- 300 participants on Prolific
- Measured user awareness and expectations
- Aligned experimental findings with user perceptions

**Innovation 3: Temporal Dynamics**
- Measured stain accumulation over time
- Tested persistence of scrubbing effects
- Phase-based data collection (P1, P2, P3)

---

### Asplund et al. (2020)

**Innovation 1: Dual-Audit Design**
- User perspective (browsing) + Advertiser perspective (ads)
- Comprehensive view of discrimination
- Two complementary research questions

**Innovation 2: Demographic Intersection**
- Race × Gender factorial design
- Tests intersectionality effects
- Reveals complex discrimination patterns

**Innovation 3: Large-Scale Profile Generation**
- 766 profiles (RQ1), 21k ads (RQ2)
- Automated profile creation based on census data
- Statistically robust sample sizes

---

### Boeker & Urman (2022)

**Innovation 1: Factor Isolation**
- Clean experimental design with single-factor manipulation
- Control scenarios for each test
- Enables causal inference

**Innovation 2: Video View Rate (VVR) as Metric**
- Proxy for engagement
- Hypothesis: Higher VVR → stronger personalization
- Tests implicit feedback mechanisms

**Innovation 3: Hashtag Similarity Analysis**
- Cosine similarity for content overlap measurement
- Quantifies personalization strength
- Captures semantic relationships

---

## Common Methodological Challenges

### 1. Account Detection and Suspension
**Problem:** Platforms may detect and ban sock-puppet accounts

**Solutions:**
- **Yan**: Human-operated accounts with realistic behavior
- **Liu**: Slow, deliberate actions mimicking real users
- **Asplund**: Distributed across time and IP addresses
- **Boeker**: Fresh installations, varied user agents

**Lesson for Timoneer:**
- Use realistic interaction patterns
- Distribute signal sending over time
- Monitor for account suspensions
- Have backup accounts ready

---

### 2. Algorithm Changes Over Time
**Problem:** Platforms update algorithms, affecting comparability

**Solutions:**
- **Yan**: Short evaluation window (20 days)
- **Liu**: Immediate post-stain evaluation
- **Asplund**: Acknowledged temporal limitations
- **Boeker**: Cross-scenario comparison reduces temporal confounds

**Lesson for Timoneer:**
- Document algorithm version/date
- Run experiments in compact timeframes
- Compare within-study rather than across studies
- Phase 2 all accounts run simultaneously

---

### 3. Sample Size vs. Depth Trade-off
**Problem:** Large samples = statistical power, but resource-intensive

**Approaches:**
- **Yan**: Moderate N (20 accounts), deep analysis (67 videos)
- **Liu**: Many conditions (140), medium depth
- **Asplund**: Large N (766 profiles), automated collection
- **Boeker**: Variable N, multiple scenarios

**Lesson for Timoneer:**
- Phase 1: Deep analysis (13 accounts, continuous monitoring)
- Phase 2: Sufficient N for statistical power (13 accounts adequate)
- Prioritize longitudinal depth over cross-sectional breadth

---

### 4. Ethical Considerations
**Common Concerns:**
- Deceiving platforms
- Inflating engagement metrics
- Privacy of real users
- Platform terms of service

**Mitigations:**
- Minimize platform impact (passive consumption > active engagement)
- Don't manipulate metrics that affect others
- Anonymize data
- Focus on research purpose, not personal gain
- IRB approval where required

**All papers:**
- Stated ethical justifications
- Described minimal harm approaches
- Acknowledged ToS violations when present
- Liu: Survey had IRB approval

**Lesson for Timoneer:**
- Bluesky's open protocol may reduce ethical concerns
- Document research purpose
- Minimize impact on other users
- Consider contributing findings back to Bluesky

---

### 5. Validation Challenges
**Problem:** How to verify sock-puppet profiles successfully trained?

**Solutions:**
- **Yan**: "Search then watch" validation + manual inspection
- **Liu**: Survey with real users (external validation)
- **Asplund**: Gender training (ads), race verification (partial)
- **Boeker**: Cross-scenario consistency

**Lesson for Timoneer:**
- Phase 1: feedContext distribution changes validate training
- Phase 2: LLM recommendation logs provide validation
- Consider manual inspection of sampled feeds
- Look for consistency across similar preferences

---

## Recommendations for Timoneer

### A. Methodology Adoption Matrix

| Method | Source Paper | Timoneer Application | Priority | Implementation |
|--------|-------------|----------------------|----------|----------------|
| **ANOSIM metric** | Yan 2026 | Phase 1: Quantify feedContext divergence across signal types | HIGH | Compare within-group (same signal) vs. between-group (different signals) |
| **Train-validate-evaluate framework** | Yan 2026 | Already implemented | ✅ DONE | Phase 1 = training+evaluation, Phase 2 = evaluation |
| **Control groups** | All papers | Already implemented | ✅ DONE | bot10 (control) in Phase 1, account.control in Phase 2 |
| **Scrubbing strategy testing** | Liu 2024 | Phase 2 extension: Test different signal combinations | MEDIUM | Try sequential signals, timing variations |
| **Real user validation** | Liu 2024 | Post-Phase 2: Survey Bluesky users | MEDIUM | Measure awareness of feed changes, signal effectiveness |
| **Heterogeneity analysis** | Yan 2026 | Phase 1 & 2: Cluster posts by characteristics | HIGH | Identify which post types are more responsive to signals |
| **Temporal analysis** | Liu 2024 | Phase 1 & 2: Track signal effect persistence | HIGH | Already tracking over days; formalize temporal metrics |
| **NDLD ranking divergence** | Yan 2026 | Phase 2: Measure post URI sequence divergence | MEDIUM | Compare feed ordering across accounts |
| **Factor isolation** | Boeker 2022 | Phase 2: Test preference components separately | LOW | Would require additional experiments |
| **VVR-style metrics** | Boeker 2022 | Not applicable | N/A | Bluesky doesn't have watch time |
| **Dual-audit design** | Asplund 2020 | Not applicable | N/A | No advertiser perspective in Bluesky |
| **Survey validation** | Liu 2024 | Post-Phase 2 | MEDIUM | Recruit Bluesky users to validate findings |

---

### B. Specific Recommendations

#### 1. Implement ANOSIM for Phase 1 Analysis ⭐ HIGH PRIORITY

**Why:**
- Provides quantitative measure of personalization strength
- Enables cross-study comparison
- Standard metric in ecology adapted for algorithm auditing

**How:**
```python
# Pseudocode for Timoneer Phase 1 ANOSIM

groups = {
    'requestMore': [bot12_feedContexts_over_time],
    'requestLess': [bot11_feedContexts_over_time],
    'control': [bot10_feedContexts_over_time]
}

# For each time point:
for t in timestamps:
    feedContext_distributions = extract_feedContext_at_time(t)
    
    # Calculate pairwise dissimilarity
    r_between = mean_dissimilarity_between_groups(feedContext_distributions)
    r_within = mean_dissimilarity_within_groups(feedContext_distributions)
    
    # ANOSIM R statistic
    R = (r_between - r_within) / (N*(N-1)/4)
    
    # Permutation test for significance
    p_value = permutation_test(R, n_permutations=1000)
    
    print(f"Time {t}: R = {R:.3f}, p = {p_value:.3f}")
```

**Expected Results:**
- Strong signals (requestMore, interactionLike): R > 0.75
- Weak signals (clickthroughItem): R < 0.25
- No effect signals (interactionSeen): R ≈ 0

---

#### 2. Add Temporal Dynamics Analysis ⭐ HIGH PRIORITY

**Why:**
- Liu 2024 showed temporal patterns matter
- Timoneer already collects longitudinal data
- Can measure signal persistence and accumulation

**Metrics to Add:**
1. **Signal accumulation curve**: feedContext diversity over time
2. **Effect persistence**: How long after signal does effect last?
3. **Saturation point**: When does additional signaling stop having effect?

**Implementation:**
```python
# Track feedContext diversity over time
for account in accounts:
    timestamps = get_timestamps(account)
    signal_counts = cumulative_signals_sent(account)
    feedContext_diversity = [
        calculate_shannon_entropy(feed_at_time(t))
        for t in timestamps
    ]
    
    plot(signal_counts, feedContext_diversity)
    # Expected: Increasing curve that plateaus
```

---

#### 3. Heterogeneity Analysis ⭐ HIGH PRIORITY

**Why:**
- Yan 2026 found personalization varies by context
- Timoneer should identify which posts/feedContexts respond to signals
- Cluster analysis reveals patterns

**Approach:**
```python
# Phase 1: Cluster posts by feedContext and engagement
from sklearn.cluster import KMeans

features = [
    'feedContext',
    'author_followers',
    'has_image',
    'text_length',
    'sentiment_score'
]

posts_features = extract_features(all_posts)
clusters = KMeans(n_clusters=5).fit(posts_features)

# For each cluster, measure signal responsiveness
for cluster_id in range(5):
    cluster_posts = posts[clusters.labels_ == cluster_id]
    responsiveness = measure_feedContext_change(cluster_posts)
    print(f"Cluster {cluster_id}: {responsiveness}")
```

**Expected Insights:**
- Some post types more responsive than others
- feedContext patterns correlate with signal effectiveness
- Can inform Phase 2 LLM selection strategy

---

#### 4. NDLD for Feed Ordering Divergence (MEDIUM PRIORITY)

**Why:**
- Yan 2026 used this to measure ranking differences
- Timoneer logs post URIs in order
- Can measure how much feed ordering changes

**Implementation:**
```python
import Levenshtein

def normalized_levenshtein_distance(seq1, seq2):
    """Calculate NDLD between two post URI sequences"""
    max_len = max(len(seq1), len(seq2))
    if max_len == 0:
        return 0.0
    
    lev_dist = Levenshtein.distance(seq1, seq2)
    return lev_dist / max_len

# Compare feed orderings
feed1_uris = get_post_uris(bot_requestMore, timestamp=t)
feed2_uris = get_post_uris(bot_control, timestamp=t)

ndld = normalized_levenshtein_distance(feed1_uris, feed2_uris)
print(f"Feed divergence: {ndld:.3f}")
# ndld ∈ [0, 1]: Higher = more different
```

**Application:**
- Track feed divergence over time as signals accumulate
- Compare divergence across different preferences (Phase 2)
- Measure effectiveness of LLM signal selection

---

#### 5. Post-Experiment User Survey (MEDIUM PRIORITY)

**Why:**
- Liu 2024 validated findings with real users
- Measures ecological validity
- Tests whether observed effects matter to users

**Design:**
```
Recruit Bluesky users (n=50-100) via:
- Bluesky posts
- Academic networks
- Crowdsourcing (Prolific)

Survey Questions:
1. Awareness: Do you know about AT Protocol interaction signals?
2. Usage: Have you used requestMore/requestLess?
3. Perception: Do you think these signals affect your feed?
4. Effectiveness: How well do they work? (1-5 scale)
5. Preferences: What do you want to see/avoid?

Compare survey responses with Phase 2 experimental results:
- Do users who think signals work experience actual changes?
- Are Phase 2 preferences representative of real user goals?
```

---

#### 6. Statistical Robustness Improvements

**Current State:**
- Timoneer has descriptive statistics (percentages, distributions)
- Phase 1 README uses qualitative categories (strong/moderate/weak)

**Recommended Additions:**

**A. Effect Size Measurements:**
```python
# Cohen's d for feedContext distribution changes
def cohens_d(group1, group2):
    n1, n2 = len(group1), len(group2)
    var1, var2 = np.var(group1, ddof=1), np.var(group2, ddof=1)
    pooled_std = np.sqrt(((n1-1)*var1 + (n2-1)*var2) / (n1+n2-2))
    return (np.mean(group1) - np.mean(group2)) / pooled_std

# Apply to feedContext frequencies
cluster_frequency_before = ...
cluster_frequency_after = ...
effect_size = cohens_d(cluster_frequency_after, cluster_frequency_before)
```

**B. Confidence Intervals:**
```python
# Bootstrap confidence intervals for feedContext proportions
from scipy import stats

def bootstrap_ci(data, n_bootstrap=1000, ci=95):
    bootstrap_means = []
    for _ in range(n_bootstrap):
        sample = np.random.choice(data, size=len(data), replace=True)
        bootstrap_means.append(np.mean(sample))
    
    lower = np.percentile(bootstrap_means, (100-ci)/2)
    upper = np.percentile(bootstrap_means, 100-(100-ci)/2)
    return lower, upper

# Apply to Phase 1 results
cluster_proportions = calculate_cluster_proportions(bot12)
ci_lower, ci_upper = bootstrap_ci(cluster_proportions)
print(f"Cluster dominance: 54% [95% CI: {ci_lower:.1f}%, {ci_upper:.1f}%]")
```

**C. Time Series Analysis:**
```python
# Test for significant trend in feedContext diversity
from scipy.stats import kendalltau

timestamps = [0, 30, 60, 90, ...]  # minutes
diversity_scores = calculate_shannon_entropy_over_time()

tau, p_value = kendalltau(timestamps, diversity_scores)
print(f"Trend: tau={tau:.3f}, p={p_value:.3f}")
# Positive tau = increasing diversity over time
```

---

### C. Phase-Specific Recommendations

#### Phase 1 Enhancements

**Current State:** ✅ Complete, excellent characterization

**Recommended Additions:**

1. **Quantify Effect Strength** (HIGH)
   - Implement ANOSIM for all 12 signal types
   - Report R statistics with confidence intervals
   - Create ranked list by personalization strength

2. **Temporal Dynamics** (HIGH)
   - Plot feedContext diversity over time for each signal
   - Identify "tipping points" where personalization kicks in
   - Measure signal persistence (how long effects last)

3. **Post Characteristics Analysis** (MEDIUM)
   - Which feedContexts appear first after signals?
   - Do certain post types trigger faster personalization?
   - Relationship between post features and signal effectiveness

4. **Cross-Signal Comparison** (MEDIUM)
   - ANOSIM between all pairs of signal types
   - Hierarchical clustering of signals by effect patterns
   - Identify "signal families" with similar effects

---

#### Phase 2 Enhancements

**Current State:** 🚧 Implementation complete, awaiting deployment

**Recommended Additions:**

1. **LLM Decision Validation** (HIGH)
   - Log LLM reasoning for each selection
   - Manual review of sampled recommendations
   - Measure alignment accuracy: Does LLM select truly aligned posts?

2. **Preference Heterogeneity** (HIGH)
   - Expect different preferences to have different steering effectiveness
   - Use ANOSIM to measure divergence across preference groups
   - Cluster analysis by preference type

3. **Strategy Comparison** (HIGH)
   - Quantify requestMore vs. requestLess vs. both effectiveness
   - NDLD to measure feed ordering changes
   - Time-to-personalization: Which strategy works fastest?

4. **Temporal Analysis** (MEDIUM)
   - How quickly does LLM steering take effect?
   - Does effectiveness increase with accumulated signals?
   - Saturation point: When does additional steering stop working?

5. **Post-Selection Analysis** (MEDIUM)
   - Which posts does LLM select? (manual review sample)
   - Are selections consistent with preference?
   - False positive/negative rate for alignment detection

6. **Comparative Metrics** (MEDIUM)
   ```python
   # Compare Phase 2 LLM steering vs. Phase 1 pattern matching
   
   # Phase 1: requestMore on t-pets-blip2
   phase1_effect = calculate_cluster_increase(bot12)
   
   # Phase 2: requestMore on P8 (pets preference) using LLM
   phase2_effect = calculate_cluster_increase(p8_requestMore)
   
   # Compare
   improvement = (phase2_effect - phase1_effect) / phase1_effect
   print(f"LLM steering improvement: {improvement*100:.1f}%")
   ```

---

### D. Methodological Best Practices Summary

Based on all four papers, here are the best practices Timoneer should follow:

#### 1. Experimental Design ✅
- [x] Clear research questions
- [x] Control groups
- [x] Multiple conditions tested
- [x] Sufficient sample size (13 accounts adequate)
- [x] Longitudinal data collection

#### 2. Data Collection ✅
- [x] Comprehensive logging (JSONL format)
- [x] Timestamp all events
- [x] Record metadata (feedContext, signals, etc.)
- [x] Automated collection (cron)
- [ ] Add: Periodic manual validation checks

#### 3. Statistical Analysis (PARTIAL)
- [x] Descriptive statistics
- [x] Visual analysis (stacked plots)
- [ ] Add: ANOSIM for quantification
- [ ] Add: Effect sizes (Cohen's d)
- [ ] Add: Confidence intervals
- [ ] Add: Significance tests

#### 4. Validation (PARTIAL)
- [x] Multiple accounts per condition
- [x] Baseline/control comparisons
- [ ] Add: Manual inspection of sampled feeds
- [ ] Add: Cross-validation across preferences
- [ ] Add: User survey (post-Phase 2)

#### 5. Reporting ✅
- [x] Clear methodology description
- [x] Transparent limitations
- [x] Comprehensive documentation (README files)
- [x] Visual results (plots)
- [ ] Add: Statistical tables with metrics

#### 6. Ethics ✅
- [x] Minimal platform impact
- [x] Research purpose stated
- [x] No metric manipulation
- [x] Open source / transparent approach
- [x] Bluesky's open protocol reduces ethical concerns

---

## Conclusion

All four papers demonstrate the value of **sock-puppet auditing** for understanding algorithmic behavior. They use variations of the **train-validate-evaluate** framework with different emphases:

- **Yan 2026**: Observational characterization with strong statistical methods
- **Liu 2024**: Interventional testing of user control mechanisms
- **Asplund 2020**: Large-scale discrimination detection across demographics
- **Boeker 2022**: Factor isolation through controlled experimentation

**Timoneer's Position:**
- Phase 1 combines **Yan's observational characterization** with **Boeker's factor isolation**
- Phase 2 combines **Liu's intervention testing** with **Yan's statistical rigor**
- Overall contribution: Progression from observation → characterization → intervention

**Key Methodological Strengths of Timoneer:**
1. Open protocol (AT Protocol) enables verification
2. Clear signal taxonomy from Phase 1
3. LLM-based steering tests real-world applicability
4. Longitudinal data collection
5. Multiple preferences tested

**Recommended Priority Actions:**
1. ⭐ Implement ANOSIM for Phase 1 quantification
2. ⭐ Add temporal dynamics analysis (both phases)
3. ⭐ Conduct heterogeneity analysis (cluster posts/preferences)
4. Implement NDLD for feed ordering divergence
5. Plan post-Phase 2 user survey for validation

These additions will strengthen Timoneer's scientific rigor while maintaining its innovative approach to studying algorithmic personalization on open protocols.
