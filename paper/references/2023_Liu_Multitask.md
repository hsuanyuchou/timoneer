# Liu et al. 2023. Multitask Ranking System for Immersive Feed and No More Clicks: A Case Study of Short-Form Video Recommendation. _CIKM_.

## Overview

This paper extends Zhao et al.'s multi-task ranking framework to short-form video (SFV) immersive feeds, where a single video occupies the full screen and there are no explicit clicks. For the BRW, its value is in establishing that the signal-driven ranking model holds even when the interaction paradigm shifts: behavioral signals beyond clicks (e.g., watches, loops, likes, shares, comments)remain the causal training inputs that drive ranking.

## Signal Taxonomy

In immersive feeds, there are no clicks; all signals are implicit behavioral logs:

- **Dense signals**: watches
- **Sparse signals**: likes, shares, comments

The dense/sparse distinction matters: sparse signals require 50--100x upweighting during training to have measurable influence on ranking, otherwise dense signals dominate. This shows that the relationship between signal frequency and signal influence on ranking is not one-to-one. Platforms must actively calibrate which signals steer the feed.

## How Signals Feed Into Ranking

The same causal chain as Covington and Zhao holds: signals are collected as implicit logs -> each signal type becomes a separate prediction task -> task predictions are combined via weighted multiplication into a final ranking score.

The key addition for SFV: because there are no clicks to anchor position, a new form of position bias emerges---**watch trail bias**, where videos watched earlier in a session inflate engagement signals for subsequent videos. The platform must correct for this to isolate true signal utility from presentation order effects.

## Positioning

- **Covington et al. 2016** established the two-stage pipeline and implicit watch time as the primary signal.
- **Zhao et al. 2019** extended this with multi-task learning over engagement and satisfaction signals, and introduced position bias correction.
- **Liu et al. 2023** applies both to immersive SFV feeds where clicks disappear entirely, showing the framework generalizes to richer, sparser signal sets and a different interaction paradigm---the one closest to Bluesky's Discover feed.

## Relevance to Timoneer

- Establishes that the signal -> ranking causal chain holds in no-click, immersive feed contexts — the same interaction paradigm as Bluesky's Discover feed.
- The dense/sparse distinction maps onto Timoneer's Phase 1 findings: signals with high natural frequency (`interactionSeen`) produced no effect, while lower-frequency but higher-intent signals (`requestMore`, `interactionLike`) produced strong effects — consistent with platforms needing to calibrate signal influence by type.
