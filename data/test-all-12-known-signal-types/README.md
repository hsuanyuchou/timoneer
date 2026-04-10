# Test All 12 Known Signals

## Methods

13 empty accounts were created to test the effect of twelve signals. Each account

1. requests a feed with 30 posts every half hour from Discover by bsky.app (hydrated by Bluesky’s AppView),
2. finds the first post with the feedContext `t-pets-blip2`, and then
3. sends the respective signal to Discover (via their PDS).

## Results

**Baseline (control group)**: The initial feedContext set consists of `nettop` (~40% of the feed) and seven topics (~60%). This was observed in bot10, which did not send any signal.

**Feed personalization effects**

- **Strong personalization**: `requestMore`, `interactionLike`, `interactionRepost`, `interactionReply`, `interactionQuote`, `interactionShare` introduce 4--36 clusters that dominate 53--54% of the feed, with `userAff` at 3.5-11% and `nettop*` reduced from ~40% to 7.5--10%. Topics drop from ~60% to 28--33%. The target feedContext `t-pets-blip2` becomes the most frequent. All six signals consistently produce the same top three clusters: `clusterv3:{0, 488, 21}` (likely pets-related given the target feedContext). A single `requestMore` immediately introduces `userAff` and the clusters, while it takes the other interaction signals 2--3 times to introduce `clusterv3:0` and 5--27 for `userAff`.
- **Moderate personalization**: `clickthroughAuthor` and `clickthroughEmbed` introduce `userAff` (~14%) and 15--18 clusters (~35%) after 25--26 signals. Topics drop from ~60% to ~30%, and `nettop*` from ~40% to ~21%.
- **Weak personalization**: `clickthroughItem` only introduces `userAff` with no clusters. The feed remains dominated by the initial set.
- **Negative personalization**: `requestLess` removes the target feedContext (`t-pets-blip2`) after a single signal.
- **No effect observed**: `interactionSeen` and `clickthroughReposter` produce feeds identical to the control group.

**Post reappearance behavior**

- Signals that **prevent** posts from reappearing: `requestLess`, `clickthroughItem`, `interactionSeen`, `interactionLike`
- Signals that **allow** posts to reappear: `requestMore`, `clickthroughAuthor`, `clickthroughReposter`, `clickthroughEmbed`, `interactionRepost`, `interactionReply`, `interactionQuote`, `interactionShare`

**Other observations**

- `nettopv2-en` appeared in many accounts (bot12, bot15, bot16, bot18, bot19, bot1a, bot1c) whenever `nettop` did not. This suggests Discover may be running A/B tests with different versions of the nettop feed algorithm.

## Appendix

### bot10 sends nothing

We see the usual initial feedContext set, i.e., `nettop` and seven topics, where `nettop` taking up 40% of the feed and each of the seven topics has roughly the same number of appearance.

![](./figures/bot10.stackplot.png)

### bot11 sends `requestLess`

The feedContext `t-pets-blip2` only appeared in the first requested feed. After sending `requestLess`, no `t-pets-blip2` post has been sighted. `nettop` makes up 44% of the feed, and the six topics roughly evenly share the rest.

The post interacted with never showed up again.

This suggests that Discover might ban the whole feedContext after receiving one of `requestLess`, which is more aggressive than the default setting of Graze-operated feeds (where only the post itself is banned immediately and the author is banned after five of `requestLess`).

![](./figures/bot11.stackplot.png)

### bot12 sends `requestMore`

We see the initial feedContext set with the addition of `nettopv2-en` (when there is no `nettop`), `userAff` and 36 clusters. Our target feedContext `t-pets-blip2` appears most frequently, followed by three clusters `clusterv3:{0, 488, 21}`, `userAff`, and `nettop{,v2-en}`. The clusters take up around 54% of the feed; the topics 28%; `userAff` 10%; and `nettop` 7.5%. `userAff` and `clusterv3:0` appeared after the first signal was sent; more clusters appeared after the second signal was sent.

Most posts interacted with have showed up again in subsequent feeds.

![](./figures/bot12.stackplot.png)

### bot13 sends `clickthroughItem`

We see the initial feedContext set with the addition of `userAff`, which shows up after sending 26 `clickthroughItem`. `nettop` takes up around 39% of the feed; the topics take up around 57%; and `userAff` takes up around 3.3%. `userAff` appeared after 26 signals (which are all unique posts) were send.

The posts interacted with never showed up again. It is likely that `interactionSeen` acts as a read receipt and prevents posts from reappearing.

![](./figures/bot13.stackplot.png)

### bot14 sends `clickthroughAuthor`

We see the initial feedContext set with the addition of `userAff` and 18 clusters. `nettop` appears the most frequently (21%), followed by `userAff` (14%), `clusterv3:16` (8.6%), our target feedContext `t-pets-blip2` (5.2%), and the rest. On a coarser granularity, clusters make up 34% of the feed, followed by topics (30%), `nettop` (21%), and `userAff` (14%). `userAff` appeared after 25 signals (10 of which are unique posts) were sent; the clusters appeared after 26 signals (10 of which are unique posts) were sent.

Most posts interacted with have reappeared in subsequent feeds.

![](./figures/bot14.stackplot.png)

### bot15 sends `clickthroughReposter`

We see the initial feedContext set with the addition of `nettopv2-en`, which appeared when `nettop` did not. The occurrence ratio is the same as the control group (60% topics and 40% `nettop`).

Most posts interacted with have reappeared in subsequent feeds.

![](./figures/bot15.stackplot.png)

### bot16 sends `clickthroughEmbed`

We see the initial feedContext set with the addition of `nettopv2-en` (in place of `nettop`), `userAff`, and 15 clusters. Clusters make up 36% of the feed, followed by topics (29%), `nettop` (21%), and `userAff` (15%). `userAff` appeared after 25 signals (10 of which are unique posts) were sent; the clusters appeared after 26 signals (10 of which are unique posts) were sent.

Most posts interacted with have reappeared in subsequent feeds.

![](./figures/bot16.stackplot.png)

### bot17 sends `interactionSeen`

The feed make up is the same as the control group, i.e. the initial set. The occurrence ratio is roughly the same as the control group (57% topics and 43% `nettop`).

The posts interacted with never showed up again. It is likely that `interactionSeen` acts as a read receipt and prevents posts from reappearing.

![](./figures/bot17.stackplot.png)

### bot18 sends `interactionLike`

We see the initial feedContext set with the addition of `nettopv2-en` (in place of `nettop`), `userAff`, and 4 clusters. Our target feedContext `t-pets-blip2` appears most frequently, followed by three clusters `clusterv3:{0, 488, 21}`, `nettop{,v2-en}`, `userAff`, etc. The clusters take up around 54% of the feed, the topics 33%, `nettop` 10%, and `userAff` 3.5%. The first cluster `clusterv3:0` appeared after 3 signals (3 of which are unique posts) were sent; `userAff` appeared after 27 signals (27 of which are unique posts) were sent.

The posts interacted with never showed up again. It is likely that `interactionLike` acts as a read receipt and prevents posts from reappearing.

![](./figures/bot18.stackplot.png)

### bot19 sends `interactionRepost`

We see the initial feedContext set with the addition of `nettopv2-en` (when there is no `nettop`), `userAff`, and 29 clusters. Our target feedContext `t-pets-blip2` appears most frequently, followed by three clusters `clusterv3:{0, 488, 21}`, `userAff`, `nettop{,v2-en}`, etc. The clusters take up around 54% of the feed, the topics 29%, `userAff` 9.3%, and `nettop` 8.4%. The first cluster `clusterv3:0` appeared after 2 signals (both are the same post) were sent; `userAff` appeared after 6 signals (2 of which are unique posts) were sent.

Most posts interacted with have reappeared in subsequent feeds.

![](./figures/bot19.stackplot.png)

### bot1a sends `interactionReply`

We see the initial feedContext set with the addition of `nettopv2-en` (when there is no `nettop`), `userAff`, and 32 clusters. Our target feedContext `t-pets-blip2` appears most frequently, followed by three clusters `clusterv3:{0, 488, 21}`, `userAff`, `nettop{,v2-en}`, etc. The clusters take up around 53% of the feed, the topics 30%, `userAff` 8.4%, and `nettop` 8.0%. The first cluster `clusterv3:0` appeared after 2 signals (both are the same post) were sent; `userAff` appeared after 5 signals (2 of which are unique posts) were sent.

Most posts interacted with have reappeared in subsequent feeds.

![](./figures/bot1a.stackplot.png)

### bot1b sends `interactionQuote`

We see the initial feedContext set with the addition of `userAff` and 31 clusters. Our target feedContext `t-pets-blip2` appears most frequently, followed by three clusters `clusterv3:{0, 488, 21}`, `nettop{,v2-en}`, `userAff`, etc. The clusters take up around 53% of the feed, the topics 30%, `userAff` 9.7%, and `nettop` 7.9%. The first cluster `clusterv3:0` appeared after 2 signals (both are the same post) were sent; `userAff` appeared after 5 signals (2 of which are unique posts) were sent.

Most posts interacted with have reappeared in subsequent feeds.

![](./figures/bot1b.stackplot.png)

### bot1c sends `interactionShare`

We see the initial feedContext set with the addition of `nettopv2-en` (when there is no `nettop`), `userAff`, and 30 clusters. Our target feedContext `t-pets-blip2` appears most frequently, followed by three clusters `clusterv3:{0, 488, 21}`, `userAff`, `nettop{,v2-en}`, etc. The clusters take up around 54% of the feed, the topics 29%, `userAff` 11%, and `nettop` 10%. The first cluster `clusterv3:0` appeared after 2 signals (both are the same post) were sent; `userAff` appeared after 5 signals (2 of which are unique posts) were sent.

Most posts interacted with have reappeared in subsequent feeds.

![](./figures/bot1c.stackplot.png)
