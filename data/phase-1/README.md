# Phase 1: Signal Response Characterization

**Experiment Date:** April 17–24, 2026  
**Duration:** 7 days (337 timepoints, 30-minute intervals)  
**Sample:** 65 bot accounts (5 replicates per signal type) + 1 public observer  
**Total Signals:** 337 per bot, 22242 total

## Research Questions

### RQ1.1: Do signals work?

> Do AT Protocol interaction signals produce statistically significant changes in Bluesky Discover feed composition?

#### Qualitative Analysis

- **Observable changes:** Emergence of new feedContext types (userAff, clusters), shifts in proportions

#### Quantitative Analysis

- **Bray-Curtis dissimilarity**: per feedContext
- <!-- [ ] TODO: **Bray-Curtis dissimilarity**: per feedContext category -->
- <!-- [ ] TODO: **Jaccard distance**: Interaction over union -->
- **ANOSIM R statistic**: Measures dissimilarity between signal group and control group (-1 to 1, where R ≈ 1 = complete separation)
- **PERMANOVA F statistic**: Ratio of between-group to within-group variance in multivariate space
- <!-- [ ] TODO: **PERMDISP (beta dispersion test) statistic** -->
- **Statistical significance:** Permutation tests (9999 permutations) for p-values

<!-- [ ] TODO: visualize: a table showing the cumulative (T=0 to T=336) ANOSIM R (p), PERMANOVA F (p) of each signal type -->

### RQ1.2: How do signals work?

> What are the mechanisms by which signals alter feed composition?

#### 1.2.1 Read Signal Behavior (Post Reappearance)

**Analysis:** For each interacted post, does it reappear in subsequent feeds?

- **Suppression signals:** Posts never reappear (act as "read receipts")
<!-- [ ] TODO: visualize: list the signals -->
- **Amplification signals:** Posts frequently reappear (89-98% reappearance rates)
<!-- [ ] TODO: visualize: list the signals -->

#### 1.2.2 Signal-Induced feedContext Patterns

**Number of unique feedContext categories**

- **Public baseline:** 7 topic types (t-\*-blip2)
- **Authenticated control:** 7 topics + nettop
- **After signaling:**
  - negative: 6t
  <!-- [ ] TODO: visualize: list the signals -->
  - none: 7t + nettop
  <!-- [ ] TODO: visualize: list the signals -->
  - weak: 7t + nettop + userAff
  <!-- [ ] TODO: visualize: list the signals -->
  - strong: 7t + nettop + userAff + clusters
  <!-- [ ] TODO: visualize: list the signals and number of unique clusters count-->

<!-- [ ] TODO: visualize: a table showing the cumulative (T=0 to T=336) ANOSIM R (p), PERMANOVA F (p) of each signal type -->

**Temporal Metrics:**

- **time (after how many signals) to first**
  - time to first userAff
  - time to first cluster
  - time to first feedContext-lost
- **TTP** (Time To Plateau): When ANOSIM R / feedContext set size stabilizes (stops increasing / saturates)

- <!-- [ ] TODO: visualize: a table showing the above values -->
- `figures/anosim-temporal-cumulative.png` (Phase 1, 336 timepoints)
- `figures/permanova-temporal-cumulative.png` (Phase 1, 336 timepoints)
- `figures/stackplot-{signal}.png`: feedContext composition over time (13 figures)

### RQ1.3: How fast do signals work?

> What is the temporal trajectory of signal-induced personalization?

#### Phase 1 vs Phase 1.1 Comparison

**Phase 1:** 30-minute intervals, 7 days (336 signals)  
**Phase 1.1:** 5-minute intervals, 12 hours (144 signals)

**Comparison Metrics:**

For the Temporal Metrics used in RQ1.2, same signal count, or same wall-clock time for phase 1 and phase 1.1?
