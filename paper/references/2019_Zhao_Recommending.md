# Zhao et al. 2019. Recommending What Video to Watch Next: A Multitask Ranking System. _RecSys_.

## Overview

This paper describes YouTube's production ranking system for "up next" recommendations. It establishs two foundational facts: (1) YouTube collect a taxonomy of behavioral signals and treat each as a separate optimization target, and (2) YouTube's own rankings bias future training data, creating a feedback loop that makes signal injection empirically detectable.

## Signal Taxonomy

YouTube collects two categories of implicit behavioral signals from user logs:

- **Engagement signals:** clicks, watches
- **Satisfaction signals:** likes, dismissals, ratings

The distinction matters: a user can click (engagement) without liking (satisfaction).

## How Signals Feed Into Ranking

Each signal type becomes a separate prediction task; task predictions are combined via weighted multiplication into a final ranking score. Weights are manually manually configured to balance user engagements and user satisfactions.

**Signals are causal inputs:** Zhao establishes that implicit behavioral signals are the training labels that directly determine future rankings — not passive logs, but the mechanism by which the model updates. This is the foundational premise Timoneer depends on: controlled signal injection changes what the model learns, which changes what gets ranked.
