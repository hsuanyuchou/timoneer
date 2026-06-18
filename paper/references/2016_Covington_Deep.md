# Covington et al. 2016. Deep neural networks for YouTube recommendations. _RecSys_.

## Overview

This paper describes YouTube's recommendation system architecture, which uses deep neural networks to improve upon prior matrix factorization approaches. It establishes the two-stage funnel model (candidate generation + ranking) and demonstrates how engagement signals---particularly implicit signals like watch completion and watch time---can be collected and used as training targets to optimize personalized recommendations.

## Pipeline Architecture

1. **Candidate Generation**: a deep collaborative filtering network trained with extreme multiclass classification (softmax over all videos in vocabulary).
   - Input:
     - ($10^6$) Video corpus
     - User's YouTube activity history
       - watch history (video IDs)
       - search history (query tokens)
       - demographics
   - Output:
     - ($10^2$) Video candidates
2. **Ranking**: Takes the hundreds of candidates plus rich feature descriptions of the video and user; assigns a ranking score to each candidate using a second deep neural network trained to predict expected watch time; returns ranked list to user (typically top ~10 shown on homepage).
   - Input:
     - ($10^2$) Video candidates from Step 1 and other sources
     - Video features
     - User features
   - Output:
     - ($10$) Video candidates

## User Signals

- Signals used for training:
  - Video watch completion (most important)
  - Video watch time (continuous positive label for ranking stage)
  - User search history (tokenized into unigrams/bigrams)
  - User demographics (geographic region, device, gender, age, logged-in state)
- At serving time:
  - Impression history (whether user was recently shown this video but did not click) is used to introduce "churn" in recommendations and prevent repetition.
- signals mentioned but not used:
  - Thumbs up/down and in-product surveys are too sparse

## Positioning

- **Covington et al. (2016)** establishes the foundational two-stage funnel (candidate generation -> ranking) and shows how deep learning outperforms matrix factorization for learning user/video embeddings from implicit watch signals.
- **Zhao et al. (2019)** extends this by replacing the single ranking objective with a multi-task framework that jointly optimizes multiple signal types (clicks, watches, likes, dismissals).
- **Liu et al. (2023)** applies the multi-task framework to immersive short-form feeds where clicks disappear entirely, requiring a richer and sparser signal set.

## Relevance to Timoneer

- **Signals as the primary steering mechanism:** Covington et al. demonstrate empirically that engagement signals (watches, watch time) are the primary input to the recommendation model---this validates Timoneer's core premise that signals sent by bot accounts will steer the feed.
- **Implicit vs. explicit signals:** The paper's preference for implicit signals over explicit signals because of abundance establishes that signal frequency and availability shape what platforms optimize for, not just signal intent.
- **Training label determines ranking objective:** The observation that the choice of training label (watch time vs. click probability) dramatically affects ranking behavior implies that Timoneer's experiments with different signal types will reveal what Bluesky's feed generator treats as its loss function.
- **Feature interaction via depth:** The paper shows that adding network depth improves performance by capturing nonlinear interactions between features, suggesting that Bluesky may combine multiple signal types in nonlinear ways, not as simple weighted sums.
- **Time-dependent effects:** The "example age" feature demonstrates that engagement signals are time-sensitive (videos have higher watch probability immediately after upload). This suggests Timoneer's time-series analysis of signal effects (convergence rate, steady-state alignment) is the right methodological approach.
