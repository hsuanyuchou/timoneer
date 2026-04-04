# 2026-04-02T21-00Z_test-how-4-signal-types-changes-feed-makeup

## Methods

Five empty accounts were created to test the effect of four signals (namely `requestMore`, `clickthroughItem`, `interactionSeen`, and `interactionLike`). Each account

1. requests a feed with 30 posts every half hour from Discover by bsky.app (hydrated by Bluesky’s AppView),
2. finds the first post with the feedContext `t-pets-blip2`, and then
3. sends the respective signal to Discover (via their PDS).

## Results

We found that the feeds provided to accounts sending either `requestMore` or `interactionLike` differ from the one received by the control account. They received significantly more posts with feedContext `t-pets-blip2`. Additionally, we observed new values of feedContext, including `userAff` and `clusterv3:{0, 29, 72, 282, 287, 488}`. On the other hand, there is no significant change for the feeds received by the other accounts.

### control group (bot0)

Most posts have feedContext `nettop`. The others are the seven topics.

![](./plots/stacked-area-plot.bot0.png)

### sending `requestMore` (bot1)

Feed makeup changes immediately. The feed received after sending the first ever `requestMore`, a new feedContext `clusterv3:0` appeared. After sending three signals, feedContext `userAff` appeared. Ten other feedContexts with the format `clusterv3:*` appeared afterwards. The feedContexts received the most are `t-pets-blip2`, `clusterv3:0`, `nettop`, and `userAff`.

![](./plots/stacked-area-plot.bot1.png)

| feedContext seen for the first time             | after sending ? signals | timestamp |
| ----------------------------------------------- | ----------------------- | --------- |
| `nettop`, `t-*-blip2`                           | 0                       | 09:00Z    |
| `clusterv3:0`                                   | 1                       | 09:30Z    |
| `userAff`, `clusterv3:51`                       | 3                       | 10:30Z    |
| `clusterv3:282`                                 | 5                       | 11:30Z    |
| `clusterv3:61`, `clusterv3:72`, `clusterv3:488` | 6                       | 12:00Z    |
| `clusterv3:287`, `clusterv3:29`                 | 7                       | 18:00Z    |
| `clusterv3:79`                                  | 9                       | 19:00Z    |
| `clusterv3:8`                                   | 11                      | 20:00Z    |
| `clusterv3:6`                                   | 13                      | 21:00Z    |

### sending `clickthroughItem` (bot2)

Similar to the control group.

![](./plots/stacked-area-plot.bot2.png)

### sending `interactionSeen` (bot3)

Similar to the control group.

![](./plots/stacked-area-plot.bot3.png)

### sending `interactionLike` (bot4)

Different from the account sending `requestMore`, the change after sending `interactionLike` was more subtle. The new feedContext `clusterv3:0` only appeared after sending 6 signals; no other cluster appeared; neither did `userAff` appear. The feedContexts received the most are `nettop`, `t-pets-blip2`, `clusterv3:0`.

![](./plots/stacked-area-plot.bot4.png)

## Appendix

### old test account created on 2026-03-16 (eno)

We used this account to test our script sending signals to feed service providers.

![](./plots/stacked-area-plot.eno.png)
