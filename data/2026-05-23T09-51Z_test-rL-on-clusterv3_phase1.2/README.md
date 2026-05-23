# Phase 1.2: Ruling out that `requestLess` suppresses at the `feedContext` level

## Manual experiment

I manually tested whether `requestLess` eliminates an entire `feedContext` category from the feed, or only suppresses individual posts. I chose `clusterv3:244` as the target, fetched feeds repeatedly, and sent `requestLess` signals targeting posts with that feedContext after each fetch.

### Observations

| Epoch | Time (UTC) | `clusterv3:244` posts | Signal sent after this feed             |
| ----: | :--------: | :-------------------: | --------------------------------------- |
|     1 |  09:46:12  |        4 / 29         | requestMore on clusterv3:88 (unrelated) |
|     2 |  09:49:03  |        2 / 29         | **requestLess on clusterv3:244** (1st)  |
|     3 |  09:49:40  |        1 / 30         | **requestLess on clusterv3:244** (2nd)  |
|     4 |  09:50:10  |        2 / 30         | **requestLess on clusterv3:244** (3rd)  |
|     5 |  09:50:51  |        1 / 30         | interactionSeen on t-art-blip2-ranked   |
|     6 |  09:51:07  |        2 / 30         | interactionSeen on clusterv3:0          |

After three consecutive `requestLess` signals targeting `clusterv3:244`, the feedContext count bounces between 1 and 2 and never drops to zero.

### Interpretation

The signal type `requestLess` does not suppress `clusterv3:*` feedContexts at the category level. The fluctuation (1, 2, 1, 2) is consistent with natural feed variance rather than systematic suppression. This rules out the strongest version of the blacklist hypothesis---that `requestLess` eliminates any feedContext type indiscriminately.

Compare: in Phase 1, five replicas all showed `t-pets-blip2` dropping to zero within a few signals and never reappearing, which looked like category-level elimination.

## Remaining open question

Is the Phase 1 `t-pets-blip2` elimination effect specific to **topic feedContexts** (`t-*-blip2`), or was it something particular about `t-pets-blip2`?
