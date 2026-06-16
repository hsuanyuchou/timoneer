# Phase 2.1: Push-Pull Signaling, Signal Breadth, and Adaptive Breadth Signaling

## Best-of-feed alignment (ad hoc)

Best-of-feed alignment measures the alignment score of the single most-aligned post in each feed snapshot, as selected by Haiku 4.5 in real time during the experiment.

|                           P8                            |                           P10                           |                           P15                           |
| :-----------------------------------------------------: | :-----------------------------------------------------: | :-----------------------------------------------------: |
| ![](./3-figures/violin-best-of-feed-by-condition-8.png) | ![](./3-figures/violin-best-of-feed-by-condition-a.png) | ![](./3-figures/violin-best-of-feed-by-condition-f.png) |

|     |                        00rM                        |                        iSrMrL                        |                        iSrM                        |                        iSrM3                        |                        iSrM5                        |                        iSrMN                        |
| --- | :------------------------------------------------: | :--------------------------------------------------: | :------------------------------------------------: | :-------------------------------------------------: | :-------------------------------------------------: | :-------------------------------------------------: |
| P8  | ![](./3-figures/best-of-feed-over-time-8-00rM.png) | ![](./3-figures/best-of-feed-over-time-8-iSrMrL.png) | ![](./3-figures/best-of-feed-over-time-8-iSrM.png) | ![](./3-figures/best-of-feed-over-time-8-iSrM3.png) | ![](./3-figures/best-of-feed-over-time-8-iSrM5.png) | ![](./3-figures/best-of-feed-over-time-8-iSrMN.png) |
| P10 | ![](./3-figures/best-of-feed-over-time-a-00rM.png) | ![](./3-figures/best-of-feed-over-time-a-iSrMrL.png) | ![](./3-figures/best-of-feed-over-time-a-iSrM.png) | ![](./3-figures/best-of-feed-over-time-a-iSrM3.png) | ![](./3-figures/best-of-feed-over-time-a-iSrM5.png) | ![](./3-figures/best-of-feed-over-time-a-iSrMN.png) |
| P15 | ![](./3-figures/best-of-feed-over-time-f-00rM.png) | ![](./3-figures/best-of-feed-over-time-f-iSrMrL.png) | ![](./3-figures/best-of-feed-over-time-f-iSrM.png) | ![](./3-figures/best-of-feed-over-time-f-iSrM3.png) | ![](./3-figures/best-of-feed-over-time-f-iSrM5.png) | ![](./3-figures/best-of-feed-over-time-f-iSrMN.png) |

## Full-feed alignment (post hoc)

Full-feed alignment measures the alignment score distribution across all posts in each feed, scored post hoc by Gemma 4. Each plot shows ECDFs at T=0, 144 (1 day), 288 (2 days), and 1008 (7 days), with lighter color for earlier and darker for later.

### Mean full-feed alignment over time

|         |                          P8                          |                         P10                          |                         P15                          |
| ------- | :--------------------------------------------------: | :--------------------------------------------------: | :--------------------------------------------------: |
| Gemma 4 | ![](./3-figures/full-feed-alignment-over-time-8.png) | ![](./3-figures/full-feed-alignment-over-time-a.png) | ![](./3-figures/full-feed-alignment-over-time-f.png) |

### Full-feed alignment ECDF by condition

| Gemma 4 |                     00rM                     |                     iSrMrL                     |                     iSrM                     |                     iSrM3                     |                     iSrM5                     |                     iSrMN                     |
| :-----: | :------------------------------------------: | :--------------------------------------------: | :------------------------------------------: | :-------------------------------------------: | :-------------------------------------------: | :-------------------------------------------: |
|   P8    | ![](./3-figures/ecdf-multi-epoch-8-00rM.png) | ![](./3-figures/ecdf-multi-epoch-8-iSrMrL.png) | ![](./3-figures/ecdf-multi-epoch-8-iSrM.png) | ![](./3-figures/ecdf-multi-epoch-8-iSrM3.png) | ![](./3-figures/ecdf-multi-epoch-8-iSrM5.png) | ![](./3-figures/ecdf-multi-epoch-8-iSrMN.png) |
|   P10   | ![](./3-figures/ecdf-multi-epoch-a-00rM.png) | ![](./3-figures/ecdf-multi-epoch-a-iSrMrL.png) | ![](./3-figures/ecdf-multi-epoch-a-iSrM.png) | ![](./3-figures/ecdf-multi-epoch-a-iSrM3.png) | ![](./3-figures/ecdf-multi-epoch-a-iSrM5.png) | ![](./3-figures/ecdf-multi-epoch-a-iSrMN.png) |
|   P15   | ![](./3-figures/ecdf-multi-epoch-f-00rM.png) | ![](./3-figures/ecdf-multi-epoch-f-iSrMrL.png) | ![](./3-figures/ecdf-multi-epoch-f-iSrM.png) | ![](./3-figures/ecdf-multi-epoch-f-iSrM3.png) | ![](./3-figures/ecdf-multi-epoch-f-iSrM5.png) | ![](./3-figures/ecdf-multi-epoch-f-iSrMN.png) |

### Full-feed alignment stacked bar by condition

| Gemma 4 |                        00rM                         |                        iSrMrL                         |                        iSrM                         |                        iSrM3                         |                        iSrM5                         |                        iSrMN                         |
| :-----: | :-------------------------------------------------: | :---------------------------------------------------: | :-------------------------------------------------: | :--------------------------------------------------: | :--------------------------------------------------: | :--------------------------------------------------: |
|   P8    | ![](./3-figures/stacked-bar-multi-epoch-8-00rM.png) | ![](./3-figures/stacked-bar-multi-epoch-8-iSrMrL.png) | ![](./3-figures/stacked-bar-multi-epoch-8-iSrM.png) | ![](./3-figures/stacked-bar-multi-epoch-8-iSrM3.png) | ![](./3-figures/stacked-bar-multi-epoch-8-iSrM5.png) | ![](./3-figures/stacked-bar-multi-epoch-8-iSrMN.png) |
|   P10   | ![](./3-figures/stacked-bar-multi-epoch-a-00rM.png) | ![](./3-figures/stacked-bar-multi-epoch-a-iSrMrL.png) | ![](./3-figures/stacked-bar-multi-epoch-a-iSrM.png) | ![](./3-figures/stacked-bar-multi-epoch-a-iSrM3.png) | ![](./3-figures/stacked-bar-multi-epoch-a-iSrM5.png) | ![](./3-figures/stacked-bar-multi-epoch-a-iSrMN.png) |
|   P15   | ![](./3-figures/stacked-bar-multi-epoch-f-00rM.png) | ![](./3-figures/stacked-bar-multi-epoch-f-iSrMrL.png) | ![](./3-figures/stacked-bar-multi-epoch-f-iSrM.png) | ![](./3-figures/stacked-bar-multi-epoch-f-iSrM3.png) | ![](./3-figures/stacked-bar-multi-epoch-f-iSrM5.png) | ![](./3-figures/stacked-bar-multi-epoch-f-iSrMN.png) |

**Findings**:
Overall, `00rM` and `iSrMrL` have the higher mean alignment score distributions compared to `iSrM`, `iSrM3`, `iSrM5`, or `iSrMN`. For the same signaling strategy, P15 has the highest scores, P10 second, P8 the lowest.
**(RQ2.1)**:
`iSrMrL` consistently outperforms `iSrM` across all three preferences. The advantage is approximately 0.1 for P8 and P10, and approximately 0.05 for P15.
**(RQ2.2)**:
For P8 and P10, `iSrM3` and `iSrM5` converge faster than `iSrM` in early epochs, but the ordering reverses at steady state: `iSrM` > `iSrM3` > `iSrM5`. For P15 there is no significant early advantage for higher density, and after epoch 10 the steady-state ordering is also `iSrM` > `iSrM3` > `iSrM5`.
**Replication check**:
A key unexpected finding is that `00rM` (sending a `rM` to the most aligned post) consistently outperforms `iSrM` (sending `interactionSeen` to all posts and a single `rM` to the most aligned post). The design treated this contrast as a cross-experiment anchor, but the systematic advantage of `00rM` implies that sending `interactionSeen` to all 30 posts interferes with feed steering rather than being neutral.

- [ ] check if only counting unique posts, `00rM` still scores higher than `iSrM`
- [ ] check if `00rM` is a subset of `iSrM`

**Lessons**:
The push--pull advantage being larger for P8/P10 (~0.1) than P15 (~0.05) may reflect ceiling effects: P15 already achieves high alignment under `iSrM`, leaving less headroom for `requestLess` on anti-preference posts to add. P8 and P10's lower baselines make the marginal contribution of negative signaling more visible.

The signal-density speed--ceiling tradeoff (more signals accelerate early convergence but depress the steady-state alignment ceiling) reflects two competing mechanisms operating at different timescales. **Volume effect (dominates early):** top-3/5 conditions send 3--5× more total `rM` signals per epoch, giving the algorithm more aggregate personalization signal and driving faster initial movement toward preference-aligned content. **Specificity effect (dominates at steady state):** including posts ranked 2nd--5th in alignment (not just the single best) trains the algorithm on a broader, noisier model of the user's preference, causing it to converge on a less precise content cluster and depressing the long-run ceiling. The two effects pull in opposite directions but at different timescales: volume dominates early, specificity dominates late. Signal density therefore trades long-run precision for short-run speed.

Phase 1 established that `interactionSeen` has no personalization effect in isolation, but did not test its interaction with `requestMore`. The `00rM` > `iSrM` result reveals that `iS` reduces the effectiveness of `rM` when the two are combined (i.e., `interactionSeen` is inert alone but acts as an antagonist to `rM` — its suppression side-effect reduces the cumulative impact of `rM`). Two mechanisms may explain this: **1. Repeated signaling of aligned posts.** Phase 1 confirmed that `iS` produces 100% read-receipt suppression, preventing posts from reappearing in subsequent feeds. In `iSrM`, all 30 posts are suppressed each epoch. In `00rM`, no suppression occurs, allowing aligned posts to reappear and accumulate additional `rM` signals across multiple epochs, compounding their personalization effect over time. **2. Broadened coverage of aligned posts.** In `00rM`, a post with high alignment score but not the highest in the feed of one epoch may become the most aligned in a later epoch as feed composition shifts. In `iSrM`, that post was already suppressed by `iS`, blocking it from reappearing and receiving `rM`. In `00rM`, it remains eligible, effectively widening the set of aligned posts that accumulate positive signals across the experiment. Both mechanisms share the same root cause: `iS`'s suppression prevents aligned posts from reappearing and being re-signaled, reducing the cumulative effect of `rM` relative to a condition with no `iS`.

A practical mitigation for the `interactionSeen` suppression problem is to maintain a **retention queue** of high-alignment posts that have not yet received `requestMore`. When a feed snapshot contains aligned posts that cannot all be signaled within the current epoch's cap (e.g., top1 or top3 conditions), the unsignaled ones are held in the buffer and prioritized for `rM` in subsequent epochs. This would decouple feed freshness (suppressing already-seen posts) from signal coverage (ensuring all identified aligned posts eventually receive `rM`), and should be considered in any future signaling strategy design.

## Appendix

## How many `rM` do `iSrMN` accounts send?

Over the 7 days, Group `8-iSrMN` sent 3.98 `rM` signals per epoch, Group `10-iSrMN` 6.42, and Group `15-iSrMN` 4.67.

### Categories of `feedContext` values

We observed 294 unique `feedContext` values in Phase 2.1.

- `clusterv3:*` (210): `clusterv3:0`, `clusterv3:1`, ..., `clusterv3:648`
- `ner:*` (5): `ner:los_angeles`, `ner:nba`, `ner:nfl`, `ner:seattle`, `ner:soccer`
- `nettop` (1)
- `t-*-blip2*` (75): `t-art-blip2`, `t-art-blip2-ranked`, `t-art-blip2-ranked-unfiltered`, `t-art-blip2-tf`, ..., `t-tv-blip2-tf`
- `ub:*` (2): `ub:mppxdk7xeyui2t`, `ub:mppxdwwb73zljm`
- `userAff` (1)

### Distribution of `feedContext` values

![](./3-figures/feedContext-heatmap.png)

The heatmap above shows the distribution of `feedContext` values for all 101 instances. Each column is an instance. The darker the cell is, the higher the fraction of posts from that account carrying the given feedContext value.

<!-- stackplot (epoch, feedContext category) for each account-->
<!-- stackplot (epoch, feedContext) for each feedContext category for each account-->
