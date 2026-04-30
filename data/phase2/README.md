# Phase 2: Preference-Aligned Feed Steering

**Experiment Date:** April 27--28, 2026
**Duration:** 1 day (10-minute intervals, 145 timepoints)
**Sample:** 90 bot accounts (3 preferences x 6 signals x 5 replicates) + 5 random rM + 5 control
**Total Signals:** 145 per bot, 14500 total

## RQ2: Can a user steer their Discover feed by sending interaction signals targeting posts that aligned with their preference?

Qualitatively, are there feedContext values that contain keywords in the user preference?
Quantitatvely, did the alignment scores statistically significantly increase as more signals were sent, comparing to random or control group?

- [ ] TODO: get selectTargetPost_Haiku(feed, preference).alignmentScore for feeds from all groups for all preferences
- [ ] TODO: get selectTargetPost_otherModels().alignmentScore for feeds from all groups for all preferences

### 2.1 Did different preferences affect steering effectiveness?

### 2.2 Did signal types affect steering effectiveness?

### Extra analyses

- stability analysis: Did the feedContext compositions converge?
- convergence analysis: How many signals are needed to converge?
