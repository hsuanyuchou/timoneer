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
