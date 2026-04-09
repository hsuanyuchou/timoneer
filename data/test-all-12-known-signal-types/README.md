# Test All 12 Known Signals

## Methods

13 empty accounts were created to test the effect of twelve signals. Each account

1. requests a feed with 30 posts every half hour from Discover by bsky.app (hydrated by Bluesky’s AppView),
2. finds the first post with the feedContext `t-pets-blip2`, and then
3. sends the respective signal to Discover (via their PDS).

## Results

### bot10 sends nothing

![](./figures/bot10.stackplot.png)

### bot11 sends `requestLess`

![](./figures/bot11.stackplot.png)

### bot12 sends `requestMore`

![](./figures/bot12.stackplot.png)

### bot13 sends `clickthroughItem`

![](./figures/bot13.stackplot.png)

### bot14 sends `clickthroughAuthor`

![](./figures/bot14.stackplot.png)

### bot15 sends `clickthroughReposter`

![](./figures/bot15.stackplot.png)

### bot16 sends `clickthroughEmbed`

![](./figures/bot16.stackplot.png)

### bot17 sends `interactionSeen`

![](./figures/bot17.stackplot.png)

### bot18 sends `interactionLike`

![](./figures/bot18.stackplot.png)

### bot19 sends `interactionRepost`

![](./figures/bot19.stackplot.png)

### bot1a sends `interactionReply`

![](./figures/bot1a.stackplot.png)

### bot1b sends `interactionQuote`

![](./figures/bot1b.stackplot.png)

### bot1c sends `interactionShare`

![](./figures/bot1c.stackplot.png)
