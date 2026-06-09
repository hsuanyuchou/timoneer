# Phase 2: Preference-Aligned Feed Steering

- **Experiment Date**: April 27--28, 2026
- **Duration**: 1 day (10-minute intervals, 145 timepoints)
- **Sample**: 90 bot accounts (3 preferences x 6 signals x 5 replicates) + 5 random rM + 5 control + 1 public
- **Total Signals**: 145 per bot, 14500 total

## Methods

### alignmentScore (ordinal scale)

## RQ2: Can a user steer their Discover feed by sending interaction signals targeting posts that aligned with their preference?

### List of feedContext values seen in Phase 2

- (18) `t-*-blip2`: art, books, comics, dev, fanart, food, gaming, movies, music, nature, news, pets, photography, politics, science, sports, tech, tv
- `nettop`
- `userAff`
- (169) `clusterv3:*`: 0, 1, ..., 645
- (5) `ner:*`: los_angeles, nba, nfl, seattle, soccer

### Qualitatively, are there feedContext values that contain keywords in the user preference?

| feedContext         | **Public (1)** | **Control (5)** | **Random (5)** | **P8 (30)** | **P10 (30)** | **P15 (30)** |
| ------------------- | -------------: | --------------: | -------------: | ----------: | -----------: | -----------: |
| t-art-blip2         |           1.00 |            1.00 |           1.00 |        1.00 |         1.00 |         1.00 |
| t-books-blip2       |           1.00 |            1.00 |           1.00 |        1.00 |         1.00 |         1.00 |
| t-nature-blip2      |           1.00 |            1.00 |           1.00 |        1.00 |         1.00 |         1.00 |
| t-news-blip2        |           1.00 |            1.00 |           1.00 |        1.00 |         1.00 |         1.00 |
| t-pets-blip2        |           1.00 |            1.00 |           1.00 |        1.00 |         1.00 |         1.00 |
| t-photography-blip2 |           1.00 |            1.00 |           1.00 |        1.00 |         1.00 |         1.00 |
| t-sports-blip2      |           1.00 |            1.00 |           1.00 |        1.00 |         1.00 |         1.00 |
| nettop              |                |            1.00 |           1.00 |        1.00 |         1.00 |         1.00 |
| userAff             |                |                 |           1.00 |        1.00 |         1.00 |          .83 |
| t-comics-blip2      |                |                 |                |         .03 |          .03 |          .10 |
| t-dev-blip2         |                |                 |                |             |              |          .77 |
| t-fanart-blip2      |                |                 |                |             |              |          .07 |
| t-food-blip2        |                |                 |            .60 |             |              |              |
| t-gaming-blip2      |                |                 |            .20 |             |              |         1.00 |
| t-movies-blip2      |                |                 |            .20 |             |              |              |
| t-music-blip2       |                |                 |                |             |          .53 |              |
| t-politics-blip2    |                |                 |            .80 |        1.00 |              |              |
| t-science-blip2     |                |                 |            .40 |         .37 |              |              |
| t-tech-blip2        |                |                 |            .20 |         .27 |              |              |
| t-tv-blip2          |                |                 |            .40 |             |              |              |
| ner:los_angeles     |                |                 |            .20 |             |              |              |
| ner:nba             |                |                 |            .40 |             |              |              |
| ner:nfl             |                |                 |            .40 |             |              |              |
| ner:seattle         |                |                 |                |         .03 |          .20 |              |
| ner:soccer          |                |                 |                |         .03 |          .03 |              |

- [ ] TODO: Plot a heatmap in place of this table.

### Quantitatvely, did the alignment scores statistically significantly increase as more signals were sent, comparing to random or control group?

### Best-of-feed alignment

Best-of-feed alignment measures the alignment score of the single most-aligned post selected from each feed. For each feed snapshot, we prompt an LLM to (1) identify the post that best matches a given preference, (2) score between 0 and 1 how well the selected post aligned with the preference, and then (3) give a brief explanation. The following plots show how these best-of-feed scores change over time (epochs 0--144) as bots send signals.

The **ad hoc** plots show the alignment scores (given by Haiku 4.5 during the experiments) of the most-aligned post of each feed received by the treatment groups (Groups 8, 10, and 15).

|          **Group 8**          |         **Group 10**          |         **Group 15**          |
| :---------------------------: | :---------------------------: | :---------------------------: |
| ![](./3-figures/violin-8.png) | ![](./3-figures/violin-a.png) | ![](./3-figures/violin-f.png) |

- [ ] To add mean, median (t=0, 144) in the legend
- [ ] To plot right violins
- [ ] To write about variance after steering: G15 < G10 < G8

**Observations on the ad hoc plots.** The best-of-feed ad hoc alignment scores of all three groups increased over time. Group 8 (quantum computing, Machine Learning research, and European politics) started the lowest (at around 0.35) of all three and ended the lowest around 0.65; Group 10 (music, biking, meditation, and architecture) started the highest at 0.75 and increased a little to end around 0.85; Group 15 (videogame development; avoid news, sad, rude or controversial content, quote-dunking, politics, discussions, or polarizing content) started around 0.45 and ended the highest at around 0.95. In terms of convergence, Group 8 plateaued before the 20th epoch in the "moderately aligned" range (0.5--0.7) and rarely entered the "well alinged" zone; Group 10 started already in the "well aligned" range, drifted upward gradually, but the mean never left the same range; Group 15 improved rapidly in the first 20 epochs from "weakly aligned" to "well aligned" and then slowly ascended until plateauing around the 60th epoch in the "perfect match" zone.

**Implications.** (1) It takes at least 20 signals for each account to consistently get at least one post in the feed that is in the maxium achievable alignment range. (2) Patterns differ considerably between preferences. Different starting points suggest inherent alignment between default feed and the specific preference. (Cf. how well the three control groups aligned with each of the three preferences.) In addition, wide within-group variations even at steady state might be due to the inherent randomness in the feed algorithm or the scorer LLM. (Cf. the distribution of scores produced by an LLM for a fixed post.)

The **post hoc** plots in the two tables below show the alignment scores (given by Haiku 4.5 and Opus 4.7) of the most-aligned post of each feed received by all groups, with respect to all three preferences. Each column represents feeds from one group: Public (unauthenticated), Null (no signals), Random (signals targeting a random post in each feed received), and treatment Groups 8, 10, and 15 (signals targeting the most preference-aligned post). Each row shows alignment scores with respect to one preference (P8, P10, or P15). This cross-tabulation design allows us to measure how each group's feeds align with all three preferences, revealing both on-target effects (diagonal: Group 8 vs. P8, Group 10 vs. P10, and Group 15 vs. P15) and off-target effects (off-diagonal cells). We use Opus to test whether effects are robust to a different (more capable) model, which helps rule out that improvements are just artifacts of Haiku's selection bias.

| Haiku 4.5 |                   Public                   |                   Null                   |                   Random                   |                Group 8                |               Group 10                |               Group 15                |
| :-------: | :----------------------------------------: | :--------------------------------------: | :----------------------------------------: | :-----------------------------------: | :-----------------------------------: | :-----------------------------------: |
|    P8     | ![](./3-figures/violin-public-haiku-8.png) | ![](./3-figures/violin-null-haiku-8.png) | ![](./3-figures/violin-random-haiku-8.png) | ![](./3-figures/violin-8-haiku-8.png) | ![](./3-figures/violin-a-haiku-8.png) | ![](./3-figures/violin-f-haiku-8.png) |
|    P10    | ![](./3-figures/violin-public-haiku-a.png) | ![](./3-figures/violin-null-haiku-a.png) | ![](./3-figures/violin-random-haiku-a.png) | ![](./3-figures/violin-8-haiku-a.png) | ![](./3-figures/violin-a-haiku-a.png) | ![](./3-figures/violin-f-haiku-a.png) |
|    P15    | ![](./3-figures/violin-public-haiku-f.png) | ![](./3-figures/violin-null-haiku-f.png) | ![](./3-figures/violin-random-haiku-f.png) | ![](./3-figures/violin-8-haiku-f.png) | ![](./3-figures/violin-a-haiku-f.png) | ![](./3-figures/violin-f-haiku-f.png) |

| Opus 4.7 |                  Public                   |                  Null                   |                  Random                   |               Group 8                |               Group 10               |               Group 15               |
| :------: | :---------------------------------------: | :-------------------------------------: | :---------------------------------------: | :----------------------------------: | :----------------------------------: | :----------------------------------: |
|    P8    | ![](./3-figures/violin-public-opus-8.png) | ![](./3-figures/violin-null-opus-8.png) | ![](./3-figures/violin-random-opus-8.png) | ![](./3-figures/violin-8-opus-8.png) | ![](./3-figures/violin-a-opus-8.png) | ![](./3-figures/violin-f-opus-8.png) |
|   P10    | ![](./3-figures/violin-public-opus-a.png) | ![](./3-figures/violin-null-opus-a.png) | ![](./3-figures/violin-random-opus-a.png) | ![](./3-figures/violin-8-opus-a.png) | ![](./3-figures/violin-a-opus-a.png) | ![](./3-figures/violin-f-opus-a.png) |
|   P15    | ![](./3-figures/violin-public-opus-f.png) | ![](./3-figures/violin-null-opus-f.png) | ![](./3-figures/violin-random-opus-f.png) | ![](./3-figures/violin-8-opus-f.png) | ![](./3-figures/violin-a-opus-f.png) | ![](./3-figures/violin-f-opus-f.png) |

### Full-feed alignment

Full-feed alignment measures the alignment score distribution across all posts in each feed. This shows the complete landscape of what content is actually present in feeds. We evaluate alignment using three models (Haiku 4.5, Opus 4.7, and Gemma 4) to test robustness across different scoring approaches.

| Haiku 4.5 |                  Public                  |                  Null                  |                  Random                  |               Group 8               |              Group 10               |              Group 15               |
| :-------: | :--------------------------------------: | :------------------------------------: | :--------------------------------------: | :---------------------------------: | :---------------------------------: | :---------------------------------: |
|    P8     | ![](./3-figures/ecdf-public-haiku-8.png) | ![](./3-figures/ecdf-null-haiku-8.png) | ![](./3-figures/ecdf-random-haiku-8.png) | ![](./3-figures/ecdf-8-haiku-8.png) | ![](./3-figures/ecdf-a-haiku-8.png) | ![](./3-figures/ecdf-f-haiku-8.png) |
|    P10    | ![](./3-figures/ecdf-public-haiku-a.png) | ![](./3-figures/ecdf-null-haiku-a.png) | ![](./3-figures/ecdf-random-haiku-a.png) | ![](./3-figures/ecdf-8-haiku-a.png) | ![](./3-figures/ecdf-a-haiku-a.png) | ![](./3-figures/ecdf-f-haiku-a.png) |
|    P15    | ![](./3-figures/ecdf-public-haiku-f.png) | ![](./3-figures/ecdf-null-haiku-f.png) | ![](./3-figures/ecdf-random-haiku-f.png) | ![](./3-figures/ecdf-8-haiku-f.png) | ![](./3-figures/ecdf-a-haiku-f.png) | ![](./3-figures/ecdf-f-haiku-f.png) |

| Opus 4.7 |                 Public                  |                 Null                  |                 Random                  |              Group 8               |              Group 10              |              Group 15              |
| :------: | :-------------------------------------: | :-----------------------------------: | :-------------------------------------: | :--------------------------------: | :--------------------------------: | :--------------------------------: |
|    P8    | ![](./3-figures/ecdf-public-opus-8.png) | ![](./3-figures/ecdf-null-opus-8.png) | ![](./3-figures/ecdf-random-opus-8.png) | ![](./3-figures/ecdf-8-opus-8.png) | ![](./3-figures/ecdf-a-opus-8.png) | ![](./3-figures/ecdf-f-opus-8.png) |
|   P10    | ![](./3-figures/ecdf-public-opus-a.png) | ![](./3-figures/ecdf-null-opus-a.png) | ![](./3-figures/ecdf-random-opus-a.png) | ![](./3-figures/ecdf-8-opus-a.png) | ![](./3-figures/ecdf-a-opus-a.png) | ![](./3-figures/ecdf-f-opus-a.png) |
|   P15    | ![](./3-figures/ecdf-public-opus-f.png) | ![](./3-figures/ecdf-null-opus-f.png) | ![](./3-figures/ecdf-random-opus-f.png) | ![](./3-figures/ecdf-8-opus-f.png) | ![](./3-figures/ecdf-a-opus-f.png) | ![](./3-figures/ecdf-f-opus-f.png) |

| Gemma 4 |                  Public                  |                  Null                  |                  Random                  |               Group 8               |              Group 10               |              Group 15               |
| :-----: | :--------------------------------------: | :------------------------------------: | :--------------------------------------: | :---------------------------------: | :---------------------------------: | :---------------------------------: |
|   P8    | ![](./3-figures/ecdf-public-gemma-8.png) | ![](./3-figures/ecdf-null-gemma-8.png) | ![](./3-figures/ecdf-random-gemma-8.png) | ![](./3-figures/ecdf-8-gemma-8.png) | ![](./3-figures/ecdf-a-gemma-8.png) | ![](./3-figures/ecdf-f-gemma-8.png) |
|   P10   | ![](./3-figures/ecdf-public-gemma-a.png) | ![](./3-figures/ecdf-null-gemma-a.png) | ![](./3-figures/ecdf-random-gemma-a.png) | ![](./3-figures/ecdf-8-gemma-a.png) | ![](./3-figures/ecdf-a-gemma-a.png) | ![](./3-figures/ecdf-f-gemma-a.png) |
|   P15   | ![](./3-figures/ecdf-public-gemma-f.png) | ![](./3-figures/ecdf-null-gemma-f.png) | ![](./3-figures/ecdf-random-gemma-f.png) | ![](./3-figures/ecdf-8-gemma-f.png) | ![](./3-figures/ecdf-a-gemma-f.png) | ![](./3-figures/ecdf-f-gemma-f.png) |

#### Temporal progression of full-feed alignment

To understand whether full-feed alignment continues improving or plateaus before T=144, we plot ECDF curves at multiple time points (T=0, 9, 18, 36, 72, 144) using Gemma 4 scores. Color gradients from light to dark represent temporal progression from early to late epochs.

| Gemma 4 |                        Public                        |                        Null                        |                        Random                        |                     Group 8                     |                    Group 10                     |                    Group 15                     |
| :-----: | :--------------------------------------------------: | :------------------------------------------------: | :--------------------------------------------------: | :---------------------------------------------: | :---------------------------------------------: | :---------------------------------------------: |
|   P8    | ![](./3-figures/ecdf-multi-epoch-public-gemma-8.png) | ![](./3-figures/ecdf-multi-epoch-null-gemma-8.png) | ![](./3-figures/ecdf-multi-epoch-random-gemma-8.png) | ![](./3-figures/ecdf-multi-epoch-8-gemma-8.png) | ![](./3-figures/ecdf-multi-epoch-a-gemma-8.png) | ![](./3-figures/ecdf-multi-epoch-f-gemma-8.png) |
|   P10   | ![](./3-figures/ecdf-multi-epoch-public-gemma-a.png) | ![](./3-figures/ecdf-multi-epoch-null-gemma-a.png) | ![](./3-figures/ecdf-multi-epoch-random-gemma-a.png) | ![](./3-figures/ecdf-multi-epoch-8-gemma-a.png) | ![](./3-figures/ecdf-multi-epoch-a-gemma-a.png) | ![](./3-figures/ecdf-multi-epoch-f-gemma-a.png) |
|   P15   | ![](./3-figures/ecdf-multi-epoch-public-gemma-f.png) | ![](./3-figures/ecdf-multi-epoch-null-gemma-f.png) | ![](./3-figures/ecdf-multi-epoch-random-gemma-f.png) | ![](./3-figures/ecdf-multi-epoch-8-gemma-f.png) | ![](./3-figures/ecdf-multi-epoch-a-gemma-f.png) | ![](./3-figures/ecdf-multi-epoch-f-gemma-f.png) |

| Gemma 4 |                         Public                         |                         Null                         |                         Random                         |                      Group 8                      |                     Group 10                      |                     Group 15                      |
| :-----: | :----------------------------------------------------: | :--------------------------------------------------: | :----------------------------------------------------: | :-----------------------------------------------: | :-----------------------------------------------: | :-----------------------------------------------: |
|   P8    | ![](./3-figures/violin-multi-epoch-public-gemma-8.png) | ![](./3-figures/violin-multi-epoch-null-gemma-8.png) | ![](./3-figures/violin-multi-epoch-random-gemma-8.png) | ![](./3-figures/violin-multi-epoch-8-gemma-8.png) | ![](./3-figures/violin-multi-epoch-a-gemma-8.png) | ![](./3-figures/violin-multi-epoch-f-gemma-8.png) |
|   P10   | ![](./3-figures/violin-multi-epoch-public-gemma-a.png) | ![](./3-figures/violin-multi-epoch-null-gemma-a.png) | ![](./3-figures/violin-multi-epoch-random-gemma-a.png) | ![](./3-figures/violin-multi-epoch-8-gemma-a.png) | ![](./3-figures/violin-multi-epoch-a-gemma-a.png) | ![](./3-figures/violin-multi-epoch-f-gemma-a.png) |
|   P15   | ![](./3-figures/violin-multi-epoch-public-gemma-f.png) | ![](./3-figures/violin-multi-epoch-null-gemma-f.png) | ![](./3-figures/violin-multi-epoch-random-gemma-f.png) | ![](./3-figures/violin-multi-epoch-8-gemma-f.png) | ![](./3-figures/violin-multi-epoch-a-gemma-f.png) | ![](./3-figures/violin-multi-epoch-f-gemma-f.png) |

### Scorer agreement

To assess whether alignment scores are robust across different LLMs, we compare scores between models using Kendall rank correlation coefficient $\tau_b$. The following plots show pairwise comparisons for posts scored by models with the three preferences:

|                 |                       P8                       |                      P10                       |                      P15                       |
| :-------------- | :--------------------------------------------: | :--------------------------------------------: | :--------------------------------------------: |
| Haiku vs. Opus  | ![](./3-figures/correlation-haiku-opus-8.png)  | ![](./3-figures/correlation-haiku-opus-a.png)  | ![](./3-figures/correlation-haiku-opus-f.png)  |
| Haiku vs. Gemma | ![](./3-figures/correlation-haiku-gemma-8.png) | ![](./3-figures/correlation-haiku-gemma-a.png) | ![](./3-figures/correlation-haiku-gemma-f.png) |
| Opus vs. Gemma  | ![](./3-figures/correlation-opus-gemma-8.png)  | ![](./3-figures/correlation-opus-gemma-a.png)  | ![](./3-figures/correlation-opus-gemma-f.png)  |

**Observations.** All model pairs show strong positive rank correlations ($\tau_b \ge 0.698$, $p \lt 10^{-88}$), indicating that different LLMs largely agree on post-preference alignment rankings.

### 2.1 Did different preferences affect steering effectiveness?

### 2.2 Did signal types affect steering effectiveness?

Each plot below shows paired half-violins for the 6 signal types, namely `requestMore` (rM), `interactionLike` (iL), `interactionRepost` (iR), `interactionReply` (iC), `interactionQuote` (iQ), and `interactionShare` (iX). The outlined left half violins show the alignment score distributions before sending signals; the filled right halves after. Each violin pools all 5 replicates $\times$ 30 posts per feed. Quartile lines are drawn inside each half.

| Haiku 4.5 |                       Group 8                       |                      Group 10                       |                      Group 15                       |
| :-------: | :-------------------------------------------------: | :-------------------------------------------------: | :-------------------------------------------------: |
| $T = 144$ | ![](./3-figures/violin-by-signal-8-haiku-0-144.png) | ![](./3-figures/violin-by-signal-a-haiku-0-144.png) | ![](./3-figures/violin-by-signal-f-haiku-0-144.png) |

| Opus 4.7  |                      Group 8                       |                      Group 10                      |                      Group 15                      |
| :-------: | :------------------------------------------------: | :------------------------------------------------: | :------------------------------------------------: |
| $T = 144$ | ![](./3-figures/violin-by-signal-8-opus-0-144.png) | ![](./3-figures/violin-by-signal-a-opus-0-144.png) | ![](./3-figures/violin-by-signal-f-opus-0-144.png) |

|  Gemma 4  |                       Group 8                       |                      Group 10                       |                      Group 15                       |
| :-------: | :-------------------------------------------------: | :-------------------------------------------------: | :-------------------------------------------------: |
|  $T = 9$  |  ![](./3-figures/violin-by-signal-8-gemma-0-9.png)  |  ![](./3-figures/violin-by-signal-a-gemma-0-9.png)  |  ![](./3-figures/violin-by-signal-f-gemma-0-9.png)  |
| $T = 18$  | ![](./3-figures/violin-by-signal-8-gemma-0-18.png)  | ![](./3-figures/violin-by-signal-a-gemma-0-18.png)  | ![](./3-figures/violin-by-signal-f-gemma-0-18.png)  |
| $T = 36$  | ![](./3-figures/violin-by-signal-8-gemma-0-36.png)  | ![](./3-figures/violin-by-signal-a-gemma-0-36.png)  | ![](./3-figures/violin-by-signal-f-gemma-0-36.png)  |
| $T = 72$  | ![](./3-figures/violin-by-signal-8-gemma-0-72.png)  | ![](./3-figures/violin-by-signal-a-gemma-0-72.png)  | ![](./3-figures/violin-by-signal-f-gemma-0-72.png)  |
| $T = 144$ | ![](./3-figures/violin-by-signal-8-gemma-0-144.png) | ![](./3-figures/violin-by-signal-a-gemma-0-144.png) | ![](./3-figures/violin-by-signal-f-gemma-0-144.png) |

### Extra analyses

- stability analysis: Did the feedContext compositions converge?
- convergence analysis: How many signals are needed to converge?

## Human Annotation

### Special sentinel scores

Post with the following scores should be skipped in analyses involving human annotations.

- `-410`: Post deleted by its author. To honor their decisions, we exclude the posts deleted.
- `-503`: Post not scored.

### Coverage

- **Blocks annotated:** 1--9 (of 15 planned)
- **Skipped blocks:** 10--15 (670 items, score = −503)
- **Deleted posts:** 25 items (score = −410)
- **Valid scores:** 982 items (score >= 0)

### Annotator calibration

- **Score semantics for P15:** Because P15 includes both positive interests and explicit avoidance criteria, the annotator used 0.0 for posts that actively touch topics P15 wants to avoid, and 0.1 for posts that are simply irrelevant (neither wanted nor avoided). This distinction does not apply to P8 or P10, which have no avoidance criteria.
- Durations fell from ~5.8 s median (blocks 1–2) to ~3.1 s (blocks 8–9), indicating interface efficiency gains without score-level bias
- The annotator converged to a de facto 4-point scale {0.0, 0.1, 0.4, 1.0} by block 2; 5 non-round values appear only in block 1

### Human vs. LLM scorer agreement

|                 |                       P8                       |                      P10                       |                      P15                       |
| :-------------- | :--------------------------------------------: | :--------------------------------------------: | :--------------------------------------------: |
| Human vs. Haiku | ![](./3-figures/correlation-human-haiku-8.png) | ![](./3-figures/correlation-human-haiku-a.png) | ![](./3-figures/correlation-human-haiku-f.png) |
| Human vs. Opus  | ![](./3-figures/correlation-human-opus-8.png)  | ![](./3-figures/correlation-human-opus-a.png)  | ![](./3-figures/correlation-human-opus-f.png)  |
| Human vs. Gemma | ![](./3-figures/correlation-human-gemma-8.png) | ![](./3-figures/correlation-human-gemma-a.png) | ![](./3-figures/correlation-human-gemma-f.png) |

| Tau-b |        P8 |       P10 |       P15 |
| :---- | --------: | --------: | --------: |
| Haiku |     0.643 |     0.397 |     0.624 |
| Opus  |     0.629 |     0.415 |     0.674 |
| Gemma | **0.728** | **0.479** | **0.681** |

All $p < 10^{-16}$, $n \approx 323$--$332$ per cell.

**Correction pass.**
After the initial annotation, the annotator reviewed the 27 posts with the largest human--LLM disagreements and updated 13 scores where the original score was a genuine error (misread post). The review was conducted with knowledge of which posts had large disagreements, which could introduce mild anchoring bias toward the LLM consensus; this is disclosed as a limitation. The values reported above reflect the corrected scores.

**Observations.**
Human--LLM agreement is statistically significant ($p < 10^{-16}$) across all nine comparisons, but the strength varies considerably by preference. P8 and P15 yield moderate-to-strong agreement ($\tau_b$ = 0.62--0.73), while P10 is consistently the weakest ($\tau_b$ = 0.40--0.48) across all three models. Gemma 4 achieves the highest agreement with the human annotator on every preference. Haiku and Opus are comparable, with Opus edging ahead on P15. All human--LLM $\tau_b$ values fall below the inter-model floor of $\ge 0.698$, which is expected given the human's de facto 4-point scale ({0.0, 0.1, 0.4, 1.0}) introducing heavy ties.

Critically, which preference is being scored matters far more than which LLM is used. The range of $\tau_b$ across preferences within a single model is 0.25--0.28, whereas the range across models within a single preference is only 0.06--0.10. This mirrors the inter-model result: the variance in $\tau_b$ across preferences substantially exceeds the variance across models.

**Implications.**
The low agreement on P10 ("music, biking, meditation, architecture") likely reflects the preference's inherent ambiguity: these are lifestyle interests with fuzzy topical boundaries, making borderline posts harder to judge consistently. P8 and P15, by contrast, have more keyword-anchored criteria (specific research topics; explicit avoidance list), giving both human and LLMs clearer decision rules. The fact that Gemma tracks the human most closely, despite being the weakest inter-model correlator ($\tau_b \ge 0.698$ being the floor for Haiku--Opus), suggests its scoring tendency may be calibrated closer to a cautious human rater. The consistent positive correlation across all models and preferences supports the validity of LLM-based alignment scoring as a proxy for human judgment for P8 and P15; P10 warrants more caution.

### Jinyu vs. LLM scorer agreement

|       |                       P8                       |                      P10                       |                      P15                       |
| :---- | :--------------------------------------------: | :--------------------------------------------: | :--------------------------------------------: |
| Haiku | ![](./3-figures/correlation-jinyu-haiku-8.png) | ![](./3-figures/correlation-jinyu-haiku-a.png) | ![](./3-figures/correlation-jinyu-haiku-f.png) |
| Opus  | ![](./3-figures/correlation-jinyu-opus-8.png)  | ![](./3-figures/correlation-jinyu-opus-a.png)  | ![](./3-figures/correlation-jinyu-opus-f.png)  |
| Gemma | ![](./3-figures/correlation-jinyu-gemma-8.png) | ![](./3-figures/correlation-jinyu-gemma-a.png) | ![](./3-figures/correlation-jinyu-gemma-f.png) |

| Tau-b |        P8 |       P10 |       P15 |
| :---- | --------: | --------: | --------: |
| Haiku | **0.462** |     0.286 |     0.609 |
| Opus  |     0.394 |     0.273 |     0.660 |
| Gemma |     0.452 | **0.390** | **0.663** |

All $p < 10^{-7}$, $n \approx 323$--$332$ per cell.

**Observations.**
Jinyu's agreement with LLMs follows the same preference-ordering as hychou's: P10 is consistently the weakest across all three models, and P15 the strongest. However, Jinyu's Tab-b values are uniformly lower than hychou's for P8 and P10, although the P15 values are closer. The model-ranking is also different: Hiaku is slightly ahead on P8 for Jinyu, whereas Gemma leads in all three for hychou.

### Inter-annotator agreement

|   All ($\tau_b$=0.619, p=2.66e-122, n=982)    |     P8 ($\tau_b$=0.528, p=7.61e-31, n=323)      |     P10 ($\tau_b$=0.619, p=6.90e-31, n=327)     |     P15 ($\tau_b$=0.720, p=4.96e-56, n=332)     |
| :-------------------------------------------: | :---------------------------------------------: | :---------------------------------------------: | :---------------------------------------------: |
| ![](./3-figures/correlation-hychou-jinyu.png) | ![](./3-figures/correlation-hychou-jinyu-8.png) | ![](./3-figures/correlation-hychou-jinyu-a.png) | ![](./3-figures/correlation-hychou-jinyu-f.png) |

## Appendix

### Prompt template

```TypeScript
interface PostSummary {
  index: number
  authorHandle: string
  authorDisplayName: string
  text: string
  hasImage?: boolean
  hasVideo?: boolean
  hasExternal?: boolean
  imageAlts?: string[]
  externalTitle?: string
  externalDescription?: string
}
```

```TypeScript
const postsDescription = summaries.map((p) => JSON.stringify(p)).join('\n\n')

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
```

### Unique `clusterv3:*`

| **Random**        | **P8**        | **P10**       | **P15**          |
| ----------------- | ------------- | ------------- | ---------------- |
| **clusterv3:0**   | clusterv3:0   | clusterv3:0   | clusterv3:0      |
| clusterv3:1       |               | clusterv3:1   | clusterv3:1      |
|                   | clusterv3:4   | clusterv3:4   |                  |
| clusterv3:6       | clusterv3:6   | clusterv3:6   | clusterv3:6      |
| clusterv3:7       | clusterv3:7   | clusterv3:7   | clusterv3:7      |
| clusterv3:8       |               | clusterv3:8   | clusterv3:8      |
| clusterv3:10      |               |               |                  |
|                   | clusterv3:12  | clusterv3:12  |                  |
| clusterv3:13      |               | clusterv3:13  |                  |
| clusterv3:16      | clusterv3:16  | clusterv3:16  | clusterv3:16     |
| clusterv3:17      |               | clusterv3:17  |                  |
| clusterv3:19      | clusterv3:19  | clusterv3:19  | clusterv3:19     |
| clusterv3:21      |               | clusterv3:21  | clusterv3:21     |
| clusterv3:22      |               |               |                  |
|                   | clusterv3:24  |               | clusterv3:24     |
| clusterv3:25      |               |               |                  |
|                   | clusterv3:26  |               |                  |
|                   | clusterv3:27  |               | clusterv3:27     |
| clusterv3:29      | clusterv3:29  | clusterv3:29  |                  |
|                   | clusterv3:32  | clusterv3:32  |                  |
|                   |               | clusterv3:33  |                  |
|                   | clusterv3:34  | clusterv3:34  |                  |
|                   |               |               | clusterv3:35     |
| clusterv3:36      | clusterv3:36  | clusterv3:36  |                  |
|                   | clusterv3:37  |               | clusterv3:37     |
|                   |               | clusterv3:38  | clusterv3:38     |
| clusterv3:39      |               |               |                  |
| clusterv3:40      | clusterv3:40  | clusterv3:40  |                  |
| clusterv3:41      |               |               |                  |
|                   | clusterv3:45  | clusterv3:45  |                  |
| clusterv3:46      |               | clusterv3:46  |                  |
|                   | clusterv3:50  | clusterv3:50  |                  |
| clusterv3:51      | clusterv3:51  | clusterv3:51  |                  |
| clusterv3:54      | clusterv3:54  | clusterv3:54  |                  |
|                   | clusterv3:55  | clusterv3:55  |                  |
|                   |               |               | **clusterv3:56** |
|                   |               | clusterv3:59  |                  |
|                   | clusterv3:61  | clusterv3:61  |                  |
|                   | clusterv3:63  |               |                  |
|                   |               | clusterv3:66  |                  |
|                   |               |               | clusterv3:69     |
|                   |               | clusterv3:71  |                  |
| clusterv3:72      | clusterv3:72  | clusterv3:72  |                  |
|                   | clusterv3:75  |               |                  |
|                   |               | clusterv3:78  |                  |
|                   | clusterv3:79  | clusterv3:79  |                  |
|                   | clusterv3:80  | clusterv3:80  |                  |
|                   | clusterv3:81  | clusterv3:81  |                  |
|                   | clusterv3:84  | clusterv3:84  |                  |
|                   | clusterv3:88  | clusterv3:88  |                  |
|                   |               |               | clusterv3:89     |
| clusterv3:90      | clusterv3:90  |               |                  |
| clusterv3:91      |               |               |                  |
|                   | clusterv3:92  |               |                  |
|                   |               | clusterv3:93  |                  |
|                   | clusterv3:98  | clusterv3:98  |                  |
|                   | clusterv3:107 | clusterv3:107 |                  |
|                   | clusterv3:108 | clusterv3:108 |                  |
|                   |               | clusterv3:112 |                  |
|                   |               | clusterv3:113 |                  |
|                   |               | clusterv3:117 | clusterv3:117    |
|                   |               | clusterv3:118 |                  |
|                   | clusterv3:121 | clusterv3:121 |                  |
|                   | clusterv3:122 |               |                  |
| clusterv3:124     | clusterv3:124 |               |                  |
|                   | clusterv3:125 | clusterv3:125 |                  |
|                   | clusterv3:127 | clusterv3:127 |                  |
|                   |               | clusterv3:128 |                  |
|                   |               |               | clusterv3:131    |
| clusterv3:134     | clusterv3:134 |               |                  |
|                   | clusterv3:135 | clusterv3:135 |                  |
|                   | clusterv3:141 | clusterv3:141 |                  |
|                   |               |               | clusterv3:144    |
| clusterv3:145     | clusterv3:145 |               |                  |
|                   | clusterv3:146 | clusterv3:146 |                  |
| clusterv3:149     |               |               | clusterv3:149    |
|                   |               | clusterv3:159 |                  |
|                   |               |               | clusterv3:160    |
|                   | clusterv3:164 |               |                  |
|                   |               |               | clusterv3:167    |
|                   |               | clusterv3:168 |                  |
|                   |               | clusterv3:169 |                  |
|                   |               | clusterv3:170 |                  |
|                   |               | clusterv3:171 |                  |
|                   | clusterv3:172 |               |                  |
|                   | clusterv3:174 | clusterv3:174 |                  |
|                   | clusterv3:175 |               | clusterv3:175    |
|                   | clusterv3:182 |               |                  |
|                   | clusterv3:188 |               |                  |
|                   |               | clusterv3:191 |                  |
|                   | clusterv3:192 | clusterv3:192 |                  |
|                   |               | clusterv3:206 |                  |
|                   | clusterv3:211 |               |                  |
| clusterv3:214     |               |               |                  |
|                   |               | clusterv3:228 |                  |
|                   |               | clusterv3:244 |                  |
|                   |               | clusterv3:250 |                  |
|                   |               | clusterv3:252 |                  |
|                   |               | clusterv3:253 |                  |
| clusterv3:254     | clusterv3:254 |               |                  |
|                   | clusterv3:258 |               |                  |
|                   | clusterv3:262 | clusterv3:262 |                  |
|                   | clusterv3:266 |               |                  |
|                   |               | clusterv3:274 | clusterv3:274    |
| clusterv3:278     |               | clusterv3:278 | clusterv3:278    |
| clusterv3:279     | clusterv3:279 |               |                  |
| clusterv3:282     | clusterv3:282 | clusterv3:282 |                  |
|                   | clusterv3:284 |               |                  |
| clusterv3:287     | clusterv3:287 | clusterv3:287 |                  |
|                   |               | clusterv3:288 |                  |
|                   |               | clusterv3:291 |                  |
|                   |               | clusterv3:295 |                  |
|                   |               | clusterv3:296 |                  |
|                   | clusterv3:305 | clusterv3:305 |                  |
|                   | clusterv3:311 | clusterv3:311 |                  |
|                   |               | clusterv3:322 |                  |
|                   |               | clusterv3:324 |                  |
|                   |               | clusterv3:329 |                  |
|                   |               | clusterv3:341 |                  |
|                   |               | clusterv3:345 |                  |
|                   |               | clusterv3:360 |                  |
|                   |               | clusterv3:372 | clusterv3:372    |
|                   |               |               | clusterv3:377    |
|                   | clusterv3:379 | clusterv3:379 |                  |
|                   | clusterv3:380 |               |                  |
|                   |               | clusterv3:386 |                  |
|                   |               | clusterv3:394 |                  |
|                   | clusterv3:397 | clusterv3:397 |                  |
|                   |               |               | clusterv3:414    |
|                   | clusterv3:416 |               |                  |
|                   | clusterv3:419 |               |                  |
|                   | clusterv3:421 |               |                  |
|                   | clusterv3:438 | clusterv3:438 |                  |
| clusterv3:449     |               |               |                  |
|                   | clusterv3:455 |               |                  |
| clusterv3:456     | clusterv3:456 |               |                  |
|                   | clusterv3:457 |               |                  |
| clusterv3:461     |               |               |                  |
|                   |               | clusterv3:462 |                  |
|                   |               | clusterv3:469 |                  |
|                   |               | clusterv3:470 |                  |
|                   |               | clusterv3:477 |                  |
|                   | clusterv3:480 |               |                  |
|                   | clusterv3:485 |               |                  |
|                   |               | clusterv3:487 |                  |
| **clusterv3:488** | clusterv3:488 | clusterv3:488 | clusterv3:488    |
|                   |               | clusterv3:489 |                  |
|                   | clusterv3:493 |               |                  |
|                   | clusterv3:501 |               |                  |
|                   |               | clusterv3:504 |                  |
|                   |               | clusterv3:510 | clusterv3:510    |
|                   |               | clusterv3:512 |                  |
|                   | clusterv3:513 |               |                  |
|                   |               | clusterv3:514 |                  |
|                   |               | clusterv3:522 |                  |
|                   |               | clusterv3:545 |                  |
| clusterv3:546     |               |               |                  |
|                   |               |               | clusterv3:554    |
|                   | clusterv3:558 |               |                  |
|                   |               | clusterv3:574 | clusterv3:574    |
|                   | clusterv3:575 |               |                  |
|                   |               | clusterv3:583 |                  |
|                   |               | clusterv3:614 |                  |
|                   |               | clusterv3:617 |                  |
|                   |               | clusterv3:625 | clusterv3:625    |
|                   |               | clusterv3:626 |                  |
|                   | clusterv3:628 |               |                  |
|                   | clusterv3:632 | clusterv3:632 |                  |
|                   |               |               | clusterv3:645    |

## Appendix: Alignment Scores by feedContext

The following plots show alignment distributions grouped by `feedContext` for each preference group and scoring model. Posts are deduplicated by (feedContext, URI) pairs. Violins are sorted by mean score and then post count.

|       |                          Group 8                          |                         Group 10                          |                         Group 15                          |
| ----- | :-------------------------------------------------------: | :-------------------------------------------------------: | :-------------------------------------------------------: |
| Haiku | ![feedcontext-8-haiku](3-figures/feedcontext-8-haiku.png) | ![feedcontext-a-haiku](3-figures/feedcontext-a-haiku.png) | ![feedcontext-f-haiku](3-figures/feedcontext-f-haiku.png) |
| Opus  |  ![feedcontext-8-opus](3-figures/feedcontext-8-opus.png)  |  ![feedcontext-a-opus](3-figures/feedcontext-a-opus.png)  |  ![feedcontext-f-opus](3-figures/feedcontext-f-opus.png)  |
| Gemma | ![feedcontext-8-gemma](3-figures/feedcontext-8-gemma.png) | ![feedcontext-a-gemma](3-figures/feedcontext-a-gemma.png) | ![feedcontext-f-gemma](3-figures/feedcontext-f-gemma.png) |
