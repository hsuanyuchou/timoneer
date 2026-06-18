# Zhao et al. 2019. Recommending What Video to Watch Next: A Multitask Ranking System. _RecSys_.

## Overview

This paper describes YouTube's production ranking system for "up next" recommendations. It establishes two foundational facts: (1) platforms collect a taxonomy of behavioral signals and treat each as a separate optimization target, and (2) those signals are the causal training inputs that drive ranking---meaning controlled signal injection directly changes what the model learns.

## Signal Taxonomy

YouTube collects two categories of implicit behavioral signals from user logs:

- **Engagement signals:** clicks, watches
- **Satisfaction signals:** likes, dismissals, ratings

The distinction matters: a user can click (engagement) without liking (satisfaction).

## How Signals Feed Into Ranking

Each signal type becomes a separate prediction task; task predictions are combined via weighted multiplication into a final ranking score. Weights are manually configured to balance user engagements and user satisfactions.

**Signals are causal inputs:** Zhao establishes that implicit behavioral signals are the training labels that directly determine future rankings — not passive logs, but the mechanism by which the model updates. This is the foundational premise Timoneer depends on: controlled signal injection changes what the model learns, which changes what gets ranked.

## Positioning

- **Covington et al. 2016** established the two-stage pipeline (candidate generation -> ranking) and implicit watch time as the primary signal. Zhao extends this by replacing the single-objective ranking with a multi-signal, multi-task framework.
- **Liu et al. 2023** applies Zhao's multi-task framework to short-form immersive feeds (YouTube Shorts), where signal sparsity and sequential presentation introduce additional complications.

## Relevance to Timoneer

- Confirms that platforms operationalize behavioral signals as the direct input to ranking---Timoneer's bot-driven signal injection targets exactly this input layer.
- Confirms that implicit behavioral signals are the causal training inputs that determine ranking---the foundational premise Timoneer depends on.
- The engagement/satisfaction distinction maps onto Timoneer's signal taxonomy: `requestMore`/`interactionLike` are satisfaction-class signals; `interactionSeen` is engagement-class. Their differential effects in Phase 1 are consistent with platforms weighting these categories differently.
