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

- [ ] stability analysis: Did the feedContext compositions converge?
- [ ] convergence analysis: How many signals are needed to converge?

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

### Inter-LLM agreement

To assess whether alignment scores are robust across different LLMs, we compare scores between models using Kendall rank correlation coefficient $\tau_b$. The following plots show pairwise comparisons for posts scored by models with the three preferences:

| Tau-b (all $p < 10^{-52}$) |                                                       P8 |                                                   P10 |                                                     P15 |
| :------------------------- | -------------------------------------------------------: | ----------------------------------------------------: | ------------------------------------------------------: |
| Haiku vs. Opus             |        [0.742](./3-figures/correlation-haiku-opus-8.png) | [**0.761**](./3-figures/correlation-haiku-opus-a.png) |     [_0.806_](./3-figures/correlation-haiku-opus-f.png) |
| Haiku vs. Gemma            | [_**0.794**_](./3-figures/correlation-haiku-gemma-8.png) |    [0.698](./3-figures/correlation-haiku-gemma-a.png) |      [0.767](./3-figures/correlation-haiku-gemma-f.png) |
| Haiku vs. Gemma (MM)       |    [0.736](./3-figures/correlation-haiku-gemma-mm-8.png) | [0.546](./3-figures/correlation-haiku-gemma-mm-a.png) |   [0.699](./3-figures/correlation-haiku-gemma-mm-f.png) |
| Opus vs. Gemma             |        [0.719](./3-figures/correlation-opus-gemma-8.png) |     [0.731](./3-figures/correlation-opus-gemma-a.png) | [_**0.827**_](./3-figures/correlation-opus-gemma-f.png) |
| Opus vs. Gemma (MM)        |     [0.713](./3-figures/correlation-opus-gemma-mm-8.png) |  [0.610](./3-figures/correlation-opus-gemma-mm-a.png) |    [0.762](./3-figures/correlation-opus-gemma-mm-f.png) |
| Gemma vs. Gemma (MM)       |    [0.861](./3-figures/correlation-gemma-gemma-mm-8.png) | [0.704](./3-figures/correlation-gemma-gemma-mm-a.png) |   [0.827](./3-figures/correlation-gemma-gemma-mm-f.png) |

**Findings**. All text-only model pairs show strong positive rank correlations ($\tau_b \ge 0.698$), indicating that different LLMs largely agree on post-preference alignment rankings. Adding images to Gemma (the **MM** rows; see [Multimodal scoring](#multimodal-scoring-does-seeing-images-help)) systematically _lowers_ its agreement with the text-only models (Haiku vs. Gemma MM < Haiku vs. Gemma, and likewise for Opus, on every preference), even though Gemma's multimodal scores remain closest to its own text-only scores (Gemma vs. Gemma MM $\ge 0.704$). In other words, the images move Gemma's judgments away from the text-only LLM consensus.

### Human--LLM agreement

**Human Annotation Protocol**.
Two human annotaters independently annotated posts sampled from all feeds collected in the 0th and the 1440 epochs. We excluded posts that were deleted by their authors before human annotation.

**Correction pass.**
After the initial annotation, Annotator H reviewed the 27 posts with the largest human--LLM disagreements and updated 13 scores where the original score was a genuine error (misread post). The review was conducted with knowledge of which posts had large disagreements, which could introduce mild anchoring bias toward the LLM consensus; this is disclosed as a limitation. The values reported reflect the corrected scores.

**Findings**.
Durations for Annotater H fell from ~5.8 s median (blocks 1–2) to ~3.1 s (blocks 8–9), indicating interface efficiency gains without score-level bias.
Annotater H converged to a de facto 4-point scale {0.0, 0.1, 0.4, 1.0} by block 2; 5 non-round values appear only in block 1.

**Note from Annotater H**: P15 includes both positive interests and explicit avoidance criteria. Annotater H used 0.0 for posts that actively touch topics P15 wants to avoid, and 0.1 for posts that are simply irrelevant (neither wanted nor avoided).

| Tau-b (all $p < 10^{-16}$) |                                                           P8 |                                                        P10 |                                                        P15 |
| :------------------------- | -----------------------------------------------------------: | ---------------------------------------------------------: | ---------------------------------------------------------: |
| H vs. Haiku                |        [_0.643_](./3-figures/correlation-hychou-haiku-8.png) |        [0.397](./3-figures/correlation-hychou-haiku-a.png) |        [0.624](./3-figures/correlation-hychou-haiku-f.png) |
| H vs. Opus                 |           [0.629](./3-figures/correlation-hychou-opus-8.png) |         [0.415](./3-figures/correlation-hychou-opus-a.png) |       [_0.674_](./3-figures/correlation-hychou-opus-f.png) |
| H vs. Gemma                |          [0.728](./3-figures/correlation-hychou-gemma-8.png) |        [0.479](./3-figures/correlation-hychou-gemma-a.png) |        [0.681](./3-figures/correlation-hychou-gemma-f.png) |
| **H vs. Gemma (MM)**       | [_**0.799**_](./3-figures/correlation-hychou-gemma-mm-8.png) | [**0.537**](./3-figures/correlation-hychou-gemma-mm-a.png) | [**0.736**](./3-figures/correlation-hychou-gemma-mm-f.png) |

| Tau-b (all $p < 10^{-7}$) |                                                        P8 |                                                         P10 |                                                       _P15_ |
| :------------------------ | --------------------------------------------------------: | ----------------------------------------------------------: | ----------------------------------------------------------: |
| J vs. Haiku               |    [**0.462**](./3-figures/correlation-jinyu-haiku-8.png) |          [0.286](./3-figures/correlation-jinyu-haiku-a.png) |        [_0.609_](./3-figures/correlation-jinyu-haiku-f.png) |
| J vs. Opus                |         [0.394](./3-figures/correlation-jinyu-opus-8.png) |           [0.273](./3-figures/correlation-jinyu-opus-a.png) |         [_0.660_](./3-figures/correlation-jinyu-opus-f.png) |
| J vs. Gemma               |        [0.452](./3-figures/correlation-jinyu-gemma-8.png) |          [0.390](./3-figures/correlation-jinyu-gemma-a.png) |          [0.663](./3-figures/correlation-jinyu-gemma-f.png) |
| **J vs. Gemma (MM)**      | [**0.520**](./3-figures/correlation-jinyu-gemma-mm-8.png) | [_**0.409**_](./3-figures/correlation-jinyu-gemma-mm-a.png) | [_**0.718**_](./3-figures/correlation-jinyu-gemma-mm-f.png) |

**Findings**.
The **Gemma (MM)** rows use multimodal scoring and are discussed separately in [Multimodal scoring](#multimodal-scoring-does-seeing-images-help); the observations here concern the three text-only scorers (Haiku, Opus, Gemma).

Annotater H's agreement with LLMs varies considerably by preference. P8 and P15 yield moderate-to-strong agreement (0.624--0.728), while P10 is consistently the weakest (0.397--0.479) across all three text-only models. Gemma 4 achieves the highest agreement with Annotator H on every preference. Haiku and Opus are comparable, with Opus leading slightly on P15.

Annotater J's agreement with LLMs, like Annotater H's, has P10 being consistently the weakest across all three models. However, while the two annotators agree closely on P15, Annotator J's τ_b values are consistently lower than H's on P8 and P10. The model-ranking is also different: Haiku is slightly ahead on P8 for Annotater J, whereas Gemma leads in all three for Annotater H.

In summary, the preference being scored matters far more than which LLM is used. The range of $\tau_b$ across preferences within a single model is 0.246--0.259 for H and 0.273--0.387 for J, whereas the range across models within a single preference is only 0.057--0.099 for H and 0.054--0.117 for J.

**Lessons**.
The low agreement on P10 ("music, biking, meditation, architecture") likely reflects the preference's inherent ambiguity: these are lifestyle interests with fuzzy topical boundaries, making borderline posts harder to judge consistently. P8 and P15, by contrast, have more keyword-anchored criteria (specific research topics; explicit avoidance list), giving both human and LLMs clearer decision rules. The fact that Gemma tracks the human most closely suggests its scoring tendency may be calibrated closer to a cautious human rater. The consistent positive correlation across all models and preferences supports the validity of LLM-based alignment scoring as a proxy for human judgment for P8 and P15; P10 warrants more caution.

### Inter-annotator agreement

|       |                        All                        |                         P8                          |                         P10                         |                         _P15_                         |
| ----- | :-----------------------------------------------: | :-------------------------------------------------: | :-------------------------------------------------: | :---------------------------------------------------: |
| Tau-b | [0.619](./3-figures/correlation-hychou-jinyu.png) | [0.528](./3-figures/correlation-hychou-jinyu-8.png) | [0.619](./3-figures/correlation-hychou-jinyu-a.png) | [_0.720_](./3-figures/correlation-hychou-jinyu-f.png) |
| p     |                     2.66e-122                     |                      7.61e-31                       |                      6.90e-31                       |                       4.96e-56                        |
| n     |                        982                        |                         323                         |                         327                         |                          332                          |

### Multimodal scoring: does seeing images help?

Initially,
only text-based data about posts were provided to LLMs in the prompts.
In addition to the handle and display name of authors
and the text part of posts,
we included alt texts of images for posts with images
and titles and descriptions of websites for posts with links.
Human annotaters,
in contrast,
saw the fully rendered posts.
Observing a consistent ordering emerging across the agreements:
inter-LLM agreement ($\tau_b \approx 0.698$--$0.827$) >
inter-annotator agreement ($\tau_b \approx 0.528$--$0.720$) >
human--LLM agreement ($\tau_b \approx 0.273$--$0.728$),
we hypothesized that part of the human--LLM gap is the missing visual channel:
if the gap is driven by information the human sees and the LLM does not,
then giving the LLM the images should move its scores toward the humans'.

To test this hypothesis,
we re-scored every post collected at epochs 0 and 144 with Gemma,
placing the images of each post before the usual text-only prompt.
Of the 559 posts,
485 (87%) carry at least one image;
the remaining 74 are media-free
and receive identical text input under both pipelines.
(Re-running those 74 confirms Gemma is only mildly nondeterministic:
scores are identical on 71--74 of 74 per preference,
with the differences all being $\pm 0.1$;
reasonings are paraphrased but substantively unchanged.)

- [ ] TODO: count the embed types (image, video, external, record, recordWithMedia) of the 559 posts.

**Human--Gemma agreement rises in every cell when images are added.**
The table below restates the human-vs-Gemma rows from above with the text-only baseline,
the all-posts multimodal score.

|       $\tau_b$        |                          P8 |                         P10 |                         P15 |
| :-------------------: | --------------------------: | --------------------------: | --------------------------: |
| Annotater H vs. Gemma | 0.728 -> **0.799** (+0.071) | 0.479 -> **0.537** (+0.058) | 0.681 -> **0.736** (+0.055) |
| Annotater J vs. Gemma | 0.452 -> **0.520** (+0.068) | 0.390 -> **0.409** (+0.019) | 0.663 -> **0.718** (+0.055) |

**Findings**.
Adding images raised human--Gemma $\tau_b$ on all six (annotater x preference) pairs.
For Annotater H,
the gains are +0.071 (P8), +0.058 (P10), and +0.055 (P15);
for Annotater J,
+0.068, +0.019, and +0.055.
Notably,
for Annotater H the multimodal scorer now reaches $\tau_b = 0.799$ on P8 and $0.736$ on P15,
both exceeding inter-annotator agreement (H--J: 0.528 on P8, 0.720 on P15),
partially inverting the original ordering in which human--LLM agreement was the weakest of the three.
P10 remains the hardest preference for every scorer,
but even there multimodal scoring closes part of the gap.

**Lessons**.
The image channel accounts for a meaningful share of the human--LLM gap:
a multimodal scorer that sees what the annotater sees agrees with the annotater better.
On the keyword-anchored preferences (P8, P15),
its agreement with a human can match or exceed that between two humans.
This strengthens the case for LLM-based alignment scoring as a human proxy,
provided the scorer is given the same modalities the human had.
Consistent with the inter-LLM table,
the images move Gemma _away_ from the text-only LLM consensus
while moving it _toward_ the humans.
The residual weakness on P10 is therefore
attributable to the preference's inherent topical ambiguity
rather than to a missing modality.

### Alignment Scores by feedContext

The following plots show alignment distributions grouped by `feedContext` for each preference group and scoring model. Posts are deduplicated by (feedContext, URI) pairs. Violins are sorted by mean score and then post count.

|       |                          Group 8                          |                         Group 10                          |                         Group 15                          |
| ----- | :-------------------------------------------------------: | :-------------------------------------------------------: | :-------------------------------------------------------: |
| Haiku | ![feedcontext-8-haiku](3-figures/feedcontext-8-haiku.png) | ![feedcontext-a-haiku](3-figures/feedcontext-a-haiku.png) | ![feedcontext-f-haiku](3-figures/feedcontext-f-haiku.png) |
| Opus  |  ![feedcontext-8-opus](3-figures/feedcontext-8-opus.png)  |  ![feedcontext-a-opus](3-figures/feedcontext-a-opus.png)  |  ![feedcontext-f-opus](3-figures/feedcontext-f-opus.png)  |
| Gemma | ![feedcontext-8-gemma](3-figures/feedcontext-8-gemma.png) | ![feedcontext-a-gemma](3-figures/feedcontext-a-gemma.png) | ![feedcontext-f-gemma](3-figures/feedcontext-f-gemma.png) |

### Distribution of feedContext values

![](./3-figures/heatmap-feedContext.png)
