# Phase 1: Signal Response Characterization

**Experiment Date:** April 17–24, 2026  
**Duration:** 7 days (337 timepoints, 30-minute intervals)  
**Sample:** 65 bot accounts (5 replicates per signal type) + 1 public observer  
**Total Signals:** 337 per bot, 22242 total

## Methods

### How to measure the difference between two feeds?

#### level of analysis

- post (URI)
- `feedContext`
- `feedContext` category

#### dissimilarity measures

- Jaccard distance
- Bray--Curtis dissimilarity
- Jensen--Shannon distance

### How to test whether the grouping is statistically significant?

- ANOSIM R statistic + permutation test (p-values)
- PERMANOVA pseudo-F statistic + permutation test (p-values)
- PERMDISP (beta dispersion test) statistic?

## RQ1: Can a user personalize their feed from Discover by sending interaction signals?

Yes.
We observed that
comparing to the control group where posts in consecutive feeds might overlap,
posts interacted with four signal types
(namely `requestLess`, `clickthroughItem`, `interactionSeen`, and `interactionLike`)
by an account
do not reappear in future feeds requested by the same account.
Moreover,
we observed changes in `feedContext` values
in all groups except for `clickthroughReposter` and `interactionSeen`.

We use the ANOSIM test and the PERMANOVA test
to establish the statistical significance of feed differences
between each signal group and the control group.
We quantify the dissimilarity in `feedContext` composition using Bray--Curtis dissimilarity
and access statistical significance via permutation tests.
We conducted 9999 random permutations to provide the p-value precision of 0.0001.

| Signal               |     R |     p |       F |     p |
| :------------------- | ----: | ----: | ------: | ----: |
| requestLess          |  1.00 | .0086 |  171.11 | .0086 |
| requestMore          |  1.00 | .0086 |  205.33 | .0052 |
| clickthroughItem     |  1.00 | .0086 |  151.95 | .0086 |
| clickthroughAuthor   |  1.00 | .0086 | 1261.11 | .0086 |
| clickthroughReposter | -0.13 | .7662 |    0.69 | .6442 |
| clickthroughEmbed    |  1.00 | .0086 | 1684.52 | .0086 |
| interactionSeen      | -0.16 | .9030 |    0.44 | .8882 |
| interactionLike      |  1.00 | .0086 | 4669.62 | .0086 |
| interactionRepost    |  1.00 | .0086 | 1119.14 | .0086 |
| interactionReply     |  1.00 | .0086 |  768.46 | .0086 |
| interactionQuote     |  1.00 | .0086 |  585.33 | .0086 |
| interactionShare     |  1.00 | .0086 |  332.25 | .0086 |

### 1.1 Read receipts (post-level)

For each bot, we check whether each interacted post ever reappears in any subsequent feed request by that same bot.

|                        | unique posts interacted | reappeared count |  reappear %  |
| ---------------------- | :---------------------: | :--------------: | :----------: |
| **`requestLess`**      |          1--1           |       0--0       |  0.00--0.00  |
| `requestMore`          |         88--95          |      85--91      | 96.59--97.83 |
| **`clickthroughItem`** |        274--287         |       0--0       |  0.00--0.00  |
| `clickthroughAuthor`   |         75--87          |      58--68      | 75.32--80.49 |
| `clickthroughReposter` |         73--75          |      61--64      | 82.43--86.30 |
| `clickthroughEmbed`    |         77--85          |      62--64      | 74.70--80.52 |
| **`interactionSeen`**  |        303--313         |       0--0       |  0.00--0.00  |
| **`interactionLike`**  |        335--337         |       0--0       |  0.00--0.00  |
| `interactionRepost`    |         90--95          |      84--89      | 92.63--95.65 |
| `interactionReply`     |         86--107         |     82--103      | 92.63--97.80 |
| `interactionQuote`     |         93--96          |      85--90      | 90.43--94.74 |
| `interactionShare`     |         91--100         |      86--96      | 91.49--96.97 |

source: `2-processed/reappearance-bot-{signal}-{replica}.tsv`

The following four signal types cause interacted posts to never reappear in any of the future feeds:

- `requestLess`
- `clickthroughItem`
- `interactionSeen`
- `interactionLike`

- [ ] TODO: check if `rL` at feedContext values other than `t-pets-blip2` also has 0% reappearance rate.

### 1.2 feedContext Patterns (feedContext-level)

#### 1.2.1 Steady-state analysis

| signal group             | t-\*-blip2 | nettop | userAff | clusterv3:\* |
| :----------------------- | ---------: | -----: | ------: | -----------: |
| Public (unauthenticated) |          7 |      0 |       0 |            0 |
| Control (authenticated)  |          7 |      1 |       0 |            0 |
| requestLess              |          6 |      1 |       0 |            0 |
| requestMore              |          7 |      1 |       1 |           23 |
| clickthroughItem         |          7 |      1 |       1 |           18 |
| clickthroughAuthor       |          7 |      1 |       1 |           19 |
| clickthroughReposter     |          7 |      1 |       0 |            0 |
| clickthroughEmbed        |          7 |      1 |       1 |           17 |
| interactionSeen          |          7 |      1 |       0 |            0 |
| interactionLike          |          7 |      1 |       1 |            7 |
| interactionRepost        |          7 |      1 |       1 |           31 |
| interactionReply         |          7 |      1 |       1 |           32 |
| interactionQuote         |          7 |      1 |       1 |           38 |
| interactionShare         |          7 |      1 |       1 |           35 |

#### 1.2.2 Temporal Analysis

##### Time to first `feedContext` (hours)

| Signal               | `userAff`  | `clusterv3:*` |
| :------------------- | :--------: | :-----------: |
| requestLess          |    N/A     |      N/A      |
| requestMore          |  0.5--1.5  |   0.5--1.0    |
| clickthroughItem     | 23.5--46.5 |  73.5--111.0  |
| clickthroughAuthor   |  2.0--3.5  |   2.0--3.5    |
| clickthroughReposter |    N/A     |      N/A      |
| clickthroughEmbed    |  2.5--4.0  |   2.5--4.0    |
| interactionSeen      |    N/A     |      N/A      |
| interactionLike      | 23.5--23.5 |   2.5--3.0    |
| interactionRepost    |  1.5--2.0  |   1.0--1.5    |
| interactionReply     |  2.0--2.0  | $\approx$ 1.0 |
| interactionQuote     |  1.5--2.0  |   1.0--1.5    |
| interactionShare     |  2.0--2.0  | $\approx$ 1.0 |

<!-- [ ] TODO: mark the time on a figure, perhaps stack plot, with log scale x-axis -->

##### Time To Plateau

- time to last new feedContext (inconclusive)
- When ANOSIM R / feedContext set size stabilizes (stops increasing / saturates)

|                                                                                    |                     ANOSIM                      |                     PERMANOVA                      |
| ---------------------------------------------------------------------------------- | :---------------------------------------------: | :------------------------------------------------: |
| Snapshot $d(\text{treatment}_{t}, \text{control}_{t})$                             |  ![](./3-figures/anosim-temporal-snapshot.png)  |  ![](./3-figures/permanova-temporal-snapshot.png)  |
| Cumulative $d(\bigcup_{0}^{t}{\text{treatment}}, \bigcup_{0}^{t}{\text{control}})$ | ![](./3-figures/anosim-temporal-cumulative.png) | ![](./3-figures/permanova-temporal-cumulative.png) |

### RQ1.3: How fast do signals work?

> What is the temporal trajectory of signal-induced personalization?

#### Phase 1 vs Phase 1.1 Comparison

**Phase 1:** 30-minute intervals, 7 days (336 signals)  
**Phase 1.1:** 5-minute intervals, 12 hours (144 signals)

**Comparison Metrics:**

For the Temporal Metrics used in RQ1.2, same signal count, or same wall-clock time for phase 1 and phase 1.1?

## Appendix

### Self-overlap of feeds, $J(F_{s_i}[t], F_{s_i}[t-\Delta t])$

| Signal Group $s$ |                  Public                  |                  Control                  |                requestLess                 |                requestMore                 |              clickthroughItem              |             clickthroughAuthor             |            clickthroughReposter            |             clickthroughEmbed              |              interactionSeen               |              interactionLike               |             interactionRepost              |              interactionReply              |              interactionQuote              |              interactionShare              |
| ---------------- | :--------------------------------------: | :---------------------------------------: | :----------------------------------------: | :----------------------------------------: | :----------------------------------------: | :----------------------------------------: | :----------------------------------------: | :----------------------------------------: | :----------------------------------------: | :----------------------------------------: | :----------------------------------------: | :----------------------------------------: | :----------------------------------------: | :----------------------------------------: |
| $(t, J)$         | ![](./3-figures/jaccard-self-public.png) | ![](./3-figures/jaccard-self-bot-0-0.png) | ![](./3-figures/jaccard-self-bot-rL-0.png) | ![](./3-figures/jaccard-self-bot-rM-0.png) | ![](./3-figures/jaccard-self-bot-cI-0.png) | ![](./3-figures/jaccard-self-bot-cA-0.png) | ![](./3-figures/jaccard-self-bot-cR-0.png) | ![](./3-figures/jaccard-self-bot-cE-0.png) | ![](./3-figures/jaccard-self-bot-iS-0.png) | ![](./3-figures/jaccard-self-bot-iL-0.png) | ![](./3-figures/jaccard-self-bot-iR-0.png) | ![](./3-figures/jaccard-self-bot-iC-0.png) | ![](./3-figures/jaccard-self-bot-iQ-0.png) | ![](./3-figures/jaccard-self-bot-iX-0.png) |

| Time lag $\Delta t$ |                            1                            |                            4                            |                            16                            |                            64                            |
| ------------------- | :-----------------------------------------------------: | :-----------------------------------------------------: | :------------------------------------------------------: | :------------------------------------------------------: |
| $(s, J)$            | ![](./3-figures/jaccard-violin-self-overlap-delta1.png) | ![](./3-figures/jaccard-violin-self-overlap-delta4.png) | ![](./3-figures/jaccard-violin-self-overlap-delta16.png) | ![](./3-figures/jaccard-violin-self-overlap-delta64.png) |

![](./3-figures/jaccard-self-overlap-v-lag.png)

**Observations**.
Self-overlap of feeds at $\Delta t = 1$ ranges between 0.320 and 0.454.
For all signal groups, the degree of self-overlap decreases as $\Delta t$ increases.

### Post-level Feed Overlap

| Signal               |               Within-Group Overlap                |               Between-Group Overlap                |
| -------------------- | :-----------------------------------------------: | :------------------------------------------------: |
|                      | ![](./3-figures/jaccard-violin-within-groups.png) | ![](./3-figures/jaccard-violin-between-groups.png) |
| Control              |    ![](./3-figures/jaccard-within-group-0.png)    |                                                    |
| requestLess          |   ![](./3-figures/jaccard-within-group-rL.png)    |  ![](./3-figures/jaccard-between-rL-control.png)   |
| requestMore          |   ![](./3-figures/jaccard-within-group-rM.png)    |  ![](./3-figures/jaccard-between-rM-control.png)   |
| clickthroughItem     |   ![](./3-figures/jaccard-within-group-cI.png)    |  ![](./3-figures/jaccard-between-cI-control.png)   |
| clickthroughAuthor   |   ![](./3-figures/jaccard-within-group-cA.png)    |  ![](./3-figures/jaccard-between-cA-control.png)   |
| clickthroughReposter |   ![](./3-figures/jaccard-within-group-cR.png)    |  ![](./3-figures/jaccard-between-cR-control.png)   |
| clickthroughEmbed    |   ![](./3-figures/jaccard-within-group-cE.png)    |  ![](./3-figures/jaccard-between-cE-control.png)   |
| interactionSeen      |   ![](./3-figures/jaccard-within-group-iS.png)    |  ![](./3-figures/jaccard-between-iS-control.png)   |
| interactionLike      |   ![](./3-figures/jaccard-within-group-iL.png)    |  ![](./3-figures/jaccard-between-iL-control.png)   |
| interactionRepost    |   ![](./3-figures/jaccard-within-group-iR.png)    |  ![](./3-figures/jaccard-between-iR-control.png)   |
| interactionReply     |   ![](./3-figures/jaccard-within-group-iC.png)    |  ![](./3-figures/jaccard-between-iC-control.png)   |
| interactionQuote     |   ![](./3-figures/jaccard-within-group-iQ.png)    |  ![](./3-figures/jaccard-between-iQ-control.png)   |
| interactionShare     |   ![](./3-figures/jaccard-within-group-iX.png)    |  ![](./3-figures/jaccard-between-iX-control.png)   |

### Ratio of `feedContext` categories in feeds

| Signal                   |                Public                 |               Null               |            requestLess            |            requestMore            |         clickthroughItem          |        clickthroughAuthor         |       clickthroughReposter        |         clickthroughEmbed         |          interactionSeen          |          interactionLike          |         interactionRepost         |         interactionReply          |         interactionQuote          |         interactionShare          |
| ------------------------ | :-----------------------------------: | :------------------------------: | :-------------------------------: | :-------------------------------: | :-------------------------------: | :-------------------------------: | :-------------------------------: | :-------------------------------: | :-------------------------------: | :-------------------------------: | :-------------------------------: | :-------------------------------: | :-------------------------------: | :-------------------------------: |
| `feedContext` Categories | ![](./3-figures/stackplot-public.png) | ![](./3-figures/stackplot-0.png) | ![](./3-figures/stackplot-rL.png) | ![](./3-figures/stackplot-rM.png) | ![](./3-figures/stackplot-cI.png) | ![](./3-figures/stackplot-cA.png) | ![](./3-figures/stackplot-cR.png) | ![](./3-figures/stackplot-cE.png) | ![](./3-figures/stackplot-iS.png) | ![](./3-figures/stackplot-iL.png) | ![](./3-figures/stackplot-iR.png) | ![](./3-figures/stackplot-iC.png) | ![](./3-figures/stackplot-iQ.png) | ![](./3-figures/stackplot-iX.png) |
