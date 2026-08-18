# Phase 3

## Which of the 12 interaction signals produce a significant change (or improvement) in feed--preference alignment, compared to sending no signal?

To evaluate the effect of the 21 signaling strategies,
we treat the Null group (no signal sent) as baseline
and compare each strategy with it.
For each account $a$ of strategy $s$,
we compute the positive-rating ratio $R_a$,
namely the ratio of positively-rated posts received by the account $\# (y_a > 0)$
to all posts received by the account $\# (y_a)$
(we exclude the posts not rated,
e.g., posts deleted by the author).
Since each account only sent the signals after receiving its first feed,
we exclude all the first feeds;
here,
we also silently ignore the missing epochs
(e.g., failure to fetch feeds or send signals due to transient network errors)
instead of interpolating.
Since the baseline accounts were not assigned any preference,
we use the same model (Gemma 4) and the same prompt template with images
to acquire the ratings of all posts received by the baseline accounts against all 12 preferences,
so that we can also compute the positive-rating ratio for the baseline accounts.
We then compute the mean of the ratios for each strategy $R_s$,
and its difference $D$ from the mean of the ratios for the Null group
($R_0 =$ 0.0883).

Additionally,
we perform blocked permutation test,
which only permutes ratios of the same preference (block),
and compute (with 9999 permutations) the two-sided p-value
along with the one-sided p-value.

For this analysis,
each account has 357--360 out of 360 possible epochs,
and correspondingly 9253--10702 rated posts (out of at most 10800),
with 0--20 posts excluded per account as unrated.

![](./3-figures/stacked-bars-of-R-and-stems-of-D-per-strategy.png)

| strategy     |  $R_s$ | $R_s - R_0$ | two-sided $p$ | one-sided $p$ |
| ------------ | -----: | ----------: | ------------: | ------------: |
| rLrM (wide)  | 0.4911 |     +0.4027 |    **0.0001** |    **0.0001** |
| rLrM         | 0.4720 |     +0.3837 |    **0.0001** |    **0.0001** |
| Cocktail     | 0.4383 |     +0.3500 |    **0.0001** |    **0.0001** |
| rLrM (wider) | 0.4122 |     +0.3238 |    **0.0001** |    **0.0001** |
| iR           | 0.3581 |     +0.2698 |    **0.0001** |    **0.0001** |
| iX           | 0.3557 |     +0.2674 |    **0.0001** |    **0.0001** |
| iQ           | 0.3526 |     +0.2643 |    **0.0001** |    **0.0001** |
| iC           | 0.3505 |     +0.2622 |    **0.0001** |    **0.0001** |
| rM           | 0.3449 |     +0.2566 |    **0.0001** |    **0.0001** |
| rM (wide)    | 0.3331 |     +0.2448 |    **0.0001** |    **0.0001** |
| iL           | 0.3211 |     +0.2327 |    **0.0001** |    **0.0001** |
| rM (wider)   | 0.2855 |     +0.1972 |    **0.0001** |    **0.0001** |
| cA           | 0.1421 |     +0.0538 |    **0.0001** |    **0.0001** |
| cE           | 0.1332 |     +0.0449 |    **0.0001** |    **0.0001** |
| cI           | 0.1101 |     +0.0218 |        0.0010 |        0.0006 |
| rL (wider)   | 0.1069 |     +0.0185 |        0.0342 |        0.0173 |
| rL (wide)    | 0.1026 |     +0.0142 |        0.1354 |        0.0694 |
| rL           | 0.0957 |     +0.0073 |        0.3961 |        0.2000 |
| cR           | 0.0884 |     +0.0001 |        0.9007 |        0.4512 |
| Null         | 0.0883 |           - |             - |             - |
| rM (random)  | 0.0816 |     -0.0067 |        0.4107 |        0.7992 |
| iS           | 0.0691 |     -0.0192 |    **0.0001** |        1.0000 |

**Findings**.
Among the 12 simple signaling strategies,
`requestMore` and all five engagement signals
(all the `interaction*` signals except for `interactionSeen`)
had the highest average positive-rating-ratio gains
(between 23 and 27 percentage points).
While the p-values of `clickthroughItem`, `clickthroughAuthor`, and `clickthroughEmbed` are less than 0.5%,
all four `clickthrough*` signals
saw limited improvement (all less than 6 percentage points).
Interestingly,
`interactionSeen` saw a small but statistically significant decline relative to Null.

As for the only negative signal type,
the `requestLess` group has high p-values,
and so do the other two strategies that only sent `rL`.
We cannot reject the null hypothesis.

The four highest-D strategies,
all of which combine multiple signal types,
had gains ranging from 32 to 40 percentage points.

## Unique Posts

![](./3-figures/plot-unique-post-counts-heatmap-per-account.png)

The figure above shows the number of unique posts each account received.
While the number of posts each account requested and received were close,
we can see that
the strategies producing significant better-aligned feeds saw
(significantly? needs a test)
fewer unique posts comparing to the others.
Notice how _rM (random)_ saw the same few number of unique posts.
This might indicate that,
similar to the successful strategies,
accounts of strategy _rM (random)_ were profiled into a specific cluster of posts.

![](./3-figures/plot-heatmap-of-positively-rated-unique-post-ratios-per-account.png)

While accounts of the unsuccessful strategies were exposed to more unique posts,
the figure above shows that
if considering only unique posts,
successful strategies still saw a higher ratio of preference-aligned posts.

![](./3-figures/plot-positive-post-counts-heatmap-per-account.png)

The figure above shows the number of positively-rated unique posts.
From this figure,
we can conclude that
successful strategies have higher retreival rate.
That is,
consider there are $N^{>0}_\text{Discover}$ posts in Discover's ranking pool,
strategies that have a higher positively-rated unique post count $N^{>0}_s$
would have a higher retreival rate ${N^{>0}_s} / {N^{>0}_\text{Discover}}$

![](./3-figures/plot-stacked-bars-of-unique-R-and-stems-of-D-per-strategy.png)

The figure above shows the average ratio of positively-rated unique posts to unique posts
for accounts in each strategy.
Comparing to the Null strategy,
the ratio of Cocktail is +29 percentage points higher,
followed by rLrM (wide)'s +27 percentage points.
Noticed that
while the order is different
from that of the average ratio of positive-rated posts in feeds for accounts in each strategy,
the overall trend persists:
Bi-directional signaling strategies have higher ratio than uni-directinoal strategies.
The strategies rM, iL, iR, iC, iQ, and iX saw strong improvement
while the rest saw limited change.
Interestingly,
while the post-level positively rated ratio is lower than the feed-level postive-rating ratio
for most strategies,
the opposite holds for iS and cI.
It is likely that their effect on signaled posts,
i.e., suppressing them from reappearing in future feeds,
effectively lowers their feed-level postive-rating ratio
in comparison to other signal types that do not prevent signaled posts from reappearing.

## What were the effect of the 12 preferences?

![](./3-figures/plot-rating-ratios-heatmap-per-account.png)

The figure above shows the distribution of ratings of the feed each account received.
(The rating distributions of the 7 baseline accounts are
the same 7 list of posts rated with the 12 preferences respectively.)

**Timoneer failed to steer Discover with P2e and P3e**.
We can see that the ratios of positive ratings are extremely low for treatment accounts
configured with preferences P2e or P3e.
Note that the ratios are also extremely low for baseline accounts rated against P2e or P3e.

One difference between the 12 preferences is the existence of avoidance clause.
While the user of all preferences name the type of posts they wish to see in the feed,
some also name what they do not wish to see.
We mark the avoidance clause of the 12 preferences in **bold** as follows:

- `E0`: "I want to see adorable pictures of pets, especially cats and dogs. Include pet care tips, funny pet videos, and heartwarming pet stories. **No sad or distressing animal content**."
- `E8`: "I want to see new research on quantum computing, developments in Machine Learning research, and politics with a special focus on Europe."
- `Ea`: "I want to improve my current feed by specifying interests not represented by my current feed like: music, biking, meditation, architecture."
- `Ef`: "I want a videogame development feed and to **avoid posts containing news, sad, rude or controversial content, quote-dunking, politics, discussions, or polarizing content**."
- `P0b`: "I would like to see unbiased news in my feed. I like reliable, well-sourced stories that I don't have to worry are fake or contain misrepresentations of real events."
- `P0e`: "US-focused, unbiased news feed that reliably informs without partisanship. Aim: clear, factual updates with brief context/analysis and a source link; include major international developments when they clearly affect the US. Tone should be non-alarmist, allowing measured urgency and assertiveness only when evidence is strong."
- `P1b`: "I want to see real-time game updates, scores and highlights. I am interested in injury reports, trade rumors, signings, and analysis from sports journalists. I would also like to see interesting stats and historical facts regarding different sports."
- `P1e`: "A real-time, multi-league sports feed that prioritizes breaking updates for NFL, NBA, MLB, and UFC. **Avoid entirely: Posts not about sports or not about NFL, NBA, MLB, or UFC (unless clearly tied back to those leagues)**."
- `P2b`: "I want to see posts that inform me. I want to learn about current events and what is happening in my community."
- `P2e`: "A neutral, calmly-informing feed of Northeast Ohio current events. Prioritize useful local updates on weather, economy, new businesses/development and road work, and community events. Include Ohio/national items when the local impact on Northeast Ohio is clear."
- `P3b`: "Sports. NFL-Buffalo Bills. MLB-Seattle Mariners"
- `P3e`: "A fast, factual update feed focused on the Buffalo Bills (NFL) and Seattle Mariners (MLB). Make sure to **avoid opinion-only/hype/banter with no clear factual update**."

We can see that
preferences naming what to avoid have higher ratios of negative ratings.

## Appendix

### Inter-rater agreement

|               |          7-level (-3, -2, ..., 3)           |     dislike (<0) / neutral (0) / like (>0)      |                    <=0 / >0                     |
| ------------- | :-----------------------------------------: | :---------------------------------------------: | :---------------------------------------------: |
| H v J         | ![](./3-figures/agreement-hychou-jinyu.png) | ![](./3-figures/agreement-hychou-jinyu-3x3.png) | ![](./3-figures/agreement-hychou-jinyu-2x2.png) |
| H v Gemma     | ![](./3-figures/agreement-hychou-gemma.png) | ![](./3-figures/agreement-hychou-gemma-3x3.png) | ![](./3-figures/agreement-hychou-gemma-2x2.png) |
| J v Gemma     | ![](./3-figures/agreement-jinyu-gemma.png)  | ![](./3-figures/agreement-jinyu-gemma-3x3.png)  | ![](./3-figures/agreement-jinyu-gemma-2x2.png)  |
| H v Haiku     | ![](./3-figures/agreement-hychou-haiku.png) | ![](./3-figures/agreement-hychou-haiku-3x3.png) | ![](./3-figures/agreement-hychou-haiku-2x2.png) |
| J v Haiku     | ![](./3-figures/agreement-jinyu-haiku.png)  | ![](./3-figures/agreement-jinyu-haiku-3x3.png)  | ![](./3-figures/agreement-jinyu-haiku-2x2.png)  |
| Gemma v Haiku | ![](./3-figures/agreement-gemma-haiku.png)  | ![](./3-figures/agreement-gemma-haiku-3x3.png)  | ![](./3-figures/agreement-gemma-haiku-2x2.png)  |

| τ_b ($[-1, 1]$) | Overall |    E0 |    E8 |    Ea |    Ef |   P0b |   P0e |   P1b |   P1e |   P2b |    P2e |    P3b |    P3e |
| --------------- | ------: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | -----: | -----: | -----: |
| H v J           |   0.639 | 0.761 | 0.718 | 0.808 | 0.707 | 0.548 | 0.443 | 0.868 | 0.396 | 0.388 |  1.000 |  0.775 | -0.021 |
| H v Gemma       |   0.588 | 0.802 | 0.514 | 0.855 | 0.717 | 0.275 | 0.309 | 0.863 | 0.443 | 0.359 |  0.048 |  0.864 |  0.058 |
| J v Gemma       |   0.671 | 0.746 | 0.570 | 0.682 | 0.759 | 0.568 | 0.370 | 0.838 | 0.684 | 0.508 |  0.048 |  0.627 | -0.300 |
| H v Haiku       |   0.470 | 0.613 | 0.349 | 0.581 | 0.663 | 0.417 | 0.448 | 0.873 | 0.391 | 0.403 |  0.334 | -0.012 |    n/a |
| J v Haiku       |   0.478 | 0.566 | 0.547 | 0.428 | 0.592 | 0.602 | 0.341 | 0.853 | 0.566 | 0.510 |  0.334 | -0.076 |    n/a |
| Gemma v Haiku   |   0.600 | 0.630 | 0.406 | 0.691 | 0.789 | 0.655 | 0.713 | 0.910 | 0.913 | 0.714 | -0.047 |  0.119 |    n/a |

| τ_b, 3x3      | Overall |    E0 |    E8 |    Ea |    Ef |   P0b |   P0e |   P1b |   P1e |   P2b |    P2e |    P3b |    P3e |
| ------------- | ------: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | -----: | -----: | -----: |
| H v J         |   0.638 | 0.737 | 0.762 | 0.826 | 0.688 | 0.554 | 0.466 | 0.901 | 0.365 | 0.327 |  1.000 |  0.788 | -0.021 |
| H v Gemma     |   0.571 | 0.782 | 0.454 | 0.861 | 0.717 | 0.246 | 0.290 | 0.855 | 0.200 | 0.385 |  0.049 |  0.864 |  0.059 |
| J v Gemma     |   0.665 | 0.716 | 0.532 | 0.711 | 0.733 | 0.569 | 0.382 | 0.855 | 0.493 | 0.369 |  0.049 |  0.628 | -0.354 |
| H v Haiku     |   0.418 | 0.596 | 0.199 | 0.591 | 0.684 | 0.340 | 0.405 | 0.815 | 0.311 | 0.257 | -0.048 | -0.012 |    n/a |
| J v Haiku     |   0.455 | 0.545 | 0.391 | 0.488 | 0.571 | 0.611 | 0.329 | 0.815 | 0.631 | 0.372 | -0.048 | -0.067 |    n/a |
| Gemma v Haiku |   0.586 | 0.587 | 0.320 | 0.686 | 0.791 | 0.670 | 0.743 | 0.870 | 0.808 | 0.614 | -0.093 |  0.119 |    n/a |

| τ_b, 2x2      | Overall |    E0 |    E8 |    Ea |    Ef |   P0b |   P0e |   P1b |   P1e |   P2b |    P2e |    P3b |    P3e |
| ------------- | ------: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | -----: | -----: | -----: |
| H v J         |   0.641 | 0.737 | 0.762 | 0.826 | 0.537 | 0.662 | 0.639 | 0.901 | 0.384 | 0.327 |  1.000 |  0.788 | -0.021 |
| H v Gemma     |   0.660 | 0.861 | 0.454 | 0.861 | 0.863 | 0.310 | 0.556 | 0.855 | 0.200 | 0.423 |    n/a |  0.864 |    n/a |
| J v Gemma     |   0.631 | 0.787 | 0.532 | 0.711 | 0.538 | 0.656 | 0.639 | 0.855 | 0.645 | 0.442 |    n/a |  0.628 |    n/a |
| H v Haiku     |   0.561 | 0.861 | 0.387 | 0.717 | 0.668 | 0.387 | 0.556 | 0.849 | 0.311 | 0.241 | -0.030 | -0.067 |    n/a |
| J v Haiku     |   0.555 | 0.787 | 0.492 | 0.592 | 0.425 | 0.690 | 0.639 | 0.849 | 0.808 | 0.389 | -0.030 | -0.053 |    n/a |
| Gemma v Haiku |   0.782 | 0.864 | 0.609 | 0.834 | 0.789 | 0.797 | 1.000 | 0.905 | 0.808 | 0.663 |    n/a |  0.305 |    n/a |

**Note**: Haiku scored every P3e post as -3 (Strongly Dislike), so τ is undefined for a constant prediction (accuracy/MAE below are still computed). Likewise, τ is undefined at the 2x2 scale wherever a comparison's predictions collapse to a single class (e.g. H v Gemma P0b/P3e, Gemma v Haiku P0b/P3e).

| Accuracy ($[0, 1]$) | Overall |    E0 |    E8 |    Ea |    Ef |   P0b |   P0e |   P1b |   P1e |   P2b |   P2e |   P3b |   P3e |
| ------------------- | ------: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: |
| H v J               |   0.782 | 0.939 | 0.776 | 0.898 | 0.562 | 0.796 | 0.800 | 0.860 | 0.714 | 0.220 | 0.980 | 0.880 | 0.959 |
| H v Gemma           |   0.741 | 0.898 | 0.735 | 0.918 | 0.521 | 0.531 | 0.720 | 0.840 | 0.673 | 0.380 | 0.878 | 0.960 | 0.837 |
| J v Gemma           |   0.762 | 0.878 | 0.653 | 0.878 | 0.694 | 0.520 | 0.740 | 0.860 | 0.857 | 0.500 | 0.878 | 0.840 | 0.857 |
| H v Haiku           |   0.398 | 0.612 | 0.245 | 0.694 | 0.354 | 0.469 | 0.560 | 0.160 | 0.673 | 0.240 | 0.061 | 0.700 | 0.000 |
| J v Haiku           |   0.408 | 0.571 | 0.184 | 0.653 | 0.449 | 0.500 | 0.560 | 0.100 | 0.857 | 0.200 | 0.061 | 0.760 | 0.000 |
| Gemma v Haiku       |   0.513 | 0.633 | 0.286 | 0.720 | 0.653 | 0.660 | 0.720 | 0.120 | 0.960 | 0.400 | 0.140 | 0.740 | 0.122 |

| Accuracy, 3x3 | Overall |    E0 |    E8 |    Ea |    Ef |   P0b |   P0e |   P1b |   P1e |   P2b |   P2e |   P3b |   P3e |
| ------------- | ------: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: |
| H v J         |   0.865 | 0.939 | 0.878 | 0.959 | 0.792 | 0.837 | 0.860 | 0.960 | 0.735 | 0.520 | 1.000 | 0.940 | 0.959 |
| H v Gemma     |   0.827 | 0.918 | 0.796 | 0.959 | 0.812 | 0.653 | 0.760 | 0.940 | 0.714 | 0.700 | 0.878 | 0.960 | 0.837 |
| J v Gemma     |   0.840 | 0.898 | 0.755 | 0.918 | 0.776 | 0.780 | 0.820 | 0.940 | 0.918 | 0.640 | 0.878 | 0.900 | 0.857 |
| H v Haiku     |   0.497 | 0.612 | 0.327 | 0.755 | 0.708 | 0.571 | 0.660 | 0.260 | 0.735 | 0.580 | 0.061 | 0.700 | 0.000 |
| J v Haiku     |   0.491 | 0.592 | 0.306 | 0.714 | 0.551 | 0.700 | 0.640 | 0.260 | 0.939 | 0.360 | 0.061 | 0.760 | 0.000 |
| Gemma v Haiku |   0.602 | 0.673 | 0.367 | 0.800 | 0.776 | 0.840 | 0.820 | 0.280 | 0.980 | 0.640 | 0.160 | 0.740 | 0.143 |

| Accuracy, 2x2 | Overall |    E0 |    E8 |    Ea |    Ef |   P0b |   P0e |   P1b |   P1e |   P2b |   P2e |   P3b |   P3e |
| ------------- | ------: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: |
| H v J         |   0.885 | 0.939 | 0.878 | 0.959 | 0.875 | 0.898 | 0.940 | 0.960 | 0.755 | 0.520 | 1.000 | 0.940 | 0.959 |
| H v Gemma     |   0.888 | 0.959 | 0.796 | 0.959 | 0.958 | 0.776 | 0.920 | 0.940 | 0.714 | 0.720 | 0.980 | 0.960 | 0.980 |
| J v Gemma     |   0.895 | 0.939 | 0.755 | 0.918 | 0.878 | 0.880 | 0.940 | 0.940 | 0.959 | 0.680 | 0.980 | 0.900 | 0.980 |
| H v Haiku     |   0.856 | 0.959 | 0.776 | 0.898 | 0.875 | 0.776 | 0.920 | 0.940 | 0.735 | 0.680 | 0.939 | 0.800 | 0.980 |
| J v Haiku     |   0.874 | 0.939 | 0.735 | 0.857 | 0.796 | 0.880 | 0.940 | 0.940 | 0.980 | 0.640 | 0.939 | 0.860 | 0.980 |
| Gemma v Haiku |   0.935 | 0.959 | 0.898 | 0.940 | 0.918 | 0.920 | 1.000 | 0.960 | 0.980 | 0.840 | 0.960 | 0.840 | 1.000 |

| MAE ($[0, 6]$) | Overall |    E0 |    E8 |    Ea |    Ef |   P0b |   P0e |   P1b |   P1e |   P2b |   P2e |   P3b |   P3e |
| -------------- | ------: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: |
| H v J          |   0.367 | 0.102 | 0.347 | 0.143 | 0.521 | 0.429 | 0.340 | 0.180 | 1.020 | 1.140 | 0.020 | 0.120 | 0.041 |
| H v Gemma      |   0.492 | 0.204 | 0.306 | 0.122 | 0.708 | 0.980 | 0.600 | 0.160 | 1.102 | 0.960 | 0.306 | 0.040 | 0.429 |
| J v Gemma      |   0.438 | 0.224 | 0.490 | 0.224 | 0.551 | 0.860 | 0.620 | 0.180 | 0.367 | 0.820 | 0.327 | 0.160 | 0.429 |
| H v Haiku      |   1.511 | 1.041 | 1.980 | 0.673 | 1.167 | 1.041 | 1.040 | 2.220 | 1.082 | 1.580 | 2.735 | 0.560 | 3.020 |
| J v Haiku      |   1.470 | 1.102 | 2.163 | 0.776 | 1.122 | 0.960 | 1.140 | 2.320 | 0.347 | 1.400 | 2.755 | 0.560 | 3.020 |
| Gemma v Haiku  |   1.176 | 0.959 | 1.796 | 0.580 | 0.612 | 0.620 | 0.640 | 2.260 | 0.060 | 1.020 | 2.480 | 0.520 | 2.592 |

| MAE, 3x3 ($[0, 2]$) | Overall |    E0 |    E8 |    Ea |    Ef |   P0b |   P0e |   P1b |   P1e |   P2b |   P2e |   P3b |   P3e |
| ------------------- | ------: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: |
| H v J               |   0.157 | 0.061 | 0.122 | 0.041 | 0.229 | 0.184 | 0.140 | 0.040 | 0.490 | 0.480 | 0.000 | 0.060 | 0.041 |
| H v Gemma           |   0.210 | 0.082 | 0.204 | 0.041 | 0.208 | 0.408 | 0.260 | 0.060 | 0.571 | 0.360 | 0.122 | 0.040 | 0.163 |
| J v Gemma           |   0.174 | 0.102 | 0.245 | 0.082 | 0.224 | 0.260 | 0.200 | 0.060 | 0.122 | 0.400 | 0.122 | 0.100 | 0.163 |
| H v Haiku           |   0.570 | 0.388 | 0.816 | 0.245 | 0.312 | 0.469 | 0.360 | 0.780 | 0.531 | 0.640 | 0.959 | 0.320 | 1.020 |
| J v Haiku           |   0.540 | 0.408 | 0.857 | 0.286 | 0.449 | 0.320 | 0.380 | 0.780 | 0.082 | 0.680 | 0.959 | 0.260 | 1.020 |
| Gemma v Haiku       |   0.424 | 0.347 | 0.694 | 0.200 | 0.224 | 0.220 | 0.180 | 0.760 | 0.040 | 0.440 | 0.860 | 0.280 | 0.857 |

| MAE, 2x2 ($[0, 1]$) | Overall |    E0 |    E8 |    Ea |    Ef |   P0b |   P0e |   P1b |   P1e |   P2b |   P2e |   P3b |   P3e |
| ------------------- | ------: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: |
| H v J               |   0.115 | 0.061 | 0.122 | 0.041 | 0.125 | 0.102 | 0.060 | 0.040 | 0.245 | 0.480 | 0.000 | 0.060 | 0.041 |
| H v Gemma           |   0.112 | 0.041 | 0.204 | 0.041 | 0.042 | 0.224 | 0.080 | 0.060 | 0.286 | 0.280 | 0.020 | 0.040 | 0.020 |
| J v Gemma           |   0.105 | 0.061 | 0.245 | 0.082 | 0.122 | 0.120 | 0.060 | 0.060 | 0.041 | 0.320 | 0.020 | 0.100 | 0.020 |
| H v Haiku           |   0.144 | 0.041 | 0.224 | 0.102 | 0.125 | 0.224 | 0.080 | 0.060 | 0.265 | 0.320 | 0.061 | 0.200 | 0.020 |
| J v Haiku           |   0.126 | 0.061 | 0.265 | 0.143 | 0.204 | 0.120 | 0.060 | 0.060 | 0.020 | 0.360 | 0.061 | 0.140 | 0.020 |
| Gemma v Haiku       |   0.065 | 0.041 | 0.102 | 0.060 | 0.082 | 0.080 | 0.000 | 0.040 | 0.020 | 0.160 | 0.040 | 0.160 | 0.000 |

### Is the steering effect consistent across the 12 preferences?

![](./3-figures/plot-positive-rating-ratios-heatmap-per-condition.png)

The strategy effect analysis above pools all 12 preferences.
To check whether the steering effect is consistent across the twelve preferences,
we perform another blocked permutation test:
we fix a preference
(i.e., we now block on the signaling strategy)
and test the 10 most effective strategies
$S^\star = \{$ rM, iL, iR, iC, iQ, iX, rLrM, rLrM (wide), rLrM (wider), Cocktail $\}$
against the Null group of the same preference.
For each preference we report
the Null-group positive-rating ratio $R_0$,
the mean over the 10 strategies $\bar{R}_{S^\star}$,
their difference,
and the two-sided and one-sided p-values
(9999 permutations, seed 42).

| preference |  $R_0$ | $\bar{R}_{S^\star}$ | $\bar{R}_{S^\star} - R_0$ | two-sided $p$ | one-sided $p$ |
| ---------- | -----: | ------------------: | ------------------------: | ------------: | ------------: |
| E0         | 0.1104 |              0.6045 |                   +0.4942 |    **0.0001** |    **0.0001** |
| E8         | 0.1111 |              0.4439 |                   +0.3328 |    **0.0001** |    **0.0001** |
| Ea         | 0.0669 |              0.4950 |                   +0.4281 |    **0.0001** |    **0.0001** |
| Ef         | 0.0171 |              0.4708 |                   +0.4538 |    **0.0001** |    **0.0001** |
| P0b        | 0.1307 |              0.3883 |                   +0.2575 |    **0.0001** |    **0.0001** |
| P0e        | 0.0942 |              0.2504 |                   +0.1563 |    **0.0001** |    **0.0001** |
| P1b        | 0.0683 |              0.4835 |                   +0.4152 |    **0.0001** |    **0.0001** |
| P1e        | 0.0092 |              0.3738 |                   +0.3646 |    **0.0001** |    **0.0001** |
| P2b        | 0.3784 |              0.7357 |                   +0.3574 |    **0.0001** |    **0.0001** |
| P2e        | 0.0037 |              0.0059 |                   +0.0021 |        0.3020 |        0.1479 |
| P3b        | 0.0699 |              0.4235 |                   +0.3536 |    **0.0001** |    **0.0001** |
| P3e        | 0.0001 |              0.0003 |                   +0.0002 |        0.4945 |        0.2413 |

**Findings**.
Steering is significant for 10 of the 12 preferences,
with gains between 15 and 50 percentage points.
The two exceptions,
`P2e` and `P3e`,
are the two preferences for which the feed contains almost no positively-rated posts at all,
even under the best strategies
($\bar{R}_{S^\star} \le 0.006$)

### Outage 2026-07-25 to 27

The host running Timoneer rebooted at 2026-07-25T12:27Z,
which killed the manually started SSH tunnel
(`ssh -fCNL 8000:localhost:8000 curiosity`)
used to reach the local vLLM scoring endpoint.
The 54 epochs affected were from 2026-07-25T12:50Z (Epoch 532) to 27T17:50Z (Epoch 585).
Timoneer continued fetching and logging 727 feeds on schedule every hour with no interruption.
Since post scoring is all-or-nothing per account per epoch,
any cache miss would fail the whole epoch for that account with no signal sent.
Hence,
8 of the 720 treatment accounts still signaled normally on genuine cached scores;
the rest sent nothing for the duration.
During the outage,
