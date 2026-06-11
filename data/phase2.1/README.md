# Phase 2.1: Push-Pull Signaling, Signal Density, and Adaptive Signaling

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
