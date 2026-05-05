# Phase 2: Preference-Aligned Feed Steering

- **Experiment Date**: April 27--28, 2026
- **Duration**: 1 day (10-minute intervals, 145 timepoints)
- **Sample**: 90 bot accounts (3 preferences x 6 signals x 5 replicates) + 5 random rM + 5 control + 1 public
- **Total Signals**: 145 per bot, 14500 total

## Methods

### alignmentScore (ordinal scale)

## RQ2: Can a user steer their Discover feed by sending interaction signals targeting posts that aligned with their preference?

### List of feedContext values seen in Phase 2

- (18) `t-*-blip2`: art, books, comics, dev, fanart, food, gaming, movies, music, nature, news, pets, photography, politics, science, sports, tech, tv
- `nettop`
- `userAff`
- (169) `clusterv3:*`: 0, 1, ..., 645
- (5) `ner:*`: los_angeles, nba, nfl, seattle, soccer

### Qualitatively, are there feedContext values that contain keywords in the user preference?

### Quantitatvely, did the alignment scores statistically significantly increase as more signals were sent, comparing to random or control group?

- selectTargetPost_Haiku(feed, preference).alignmentScore for feeds from all groups for all preferences
- [ ] TODO: get selectTargetPost_otherModels().alignmentScore for feeds from all groups for all preferences

### 2.1 Did different preferences affect steering effectiveness?

### 2.2 Did signal types affect steering effectiveness?

### Extra analyses

- stability analysis: Did the feedContext compositions converge?
- convergence analysis: How many signals are needed to converge?

## Appendix

### Prompt template

```TypeScript
interface PostSummary {
  index: number
  authorHandle: string
  authorDisplayName: string
  text: string
  hasImage?: boolean
  hasVideo?: boolean
  hasExternal?: boolean
  imageAlts?: string[]
  externalTitle?: string
  externalDescription?: string
}
```

```TypeScript
const postsDescription = summaries.map((p) => JSON.stringify(p)).join('\n\n')

const prompt = `You are analyzing a social media feed to find the post most aligned with the user preference: "${preference}".

Here are the posts:

${postsDescription}

Find the ONE post that is MOST aligned with the user preference "${preference}". Consider the post's text content, author, and any media.

Respond with a JSON object containing:
{
  "postIndex": <number>,
  "alignmentScore": <0.0-1.0>,
  "reasoning": "<brief explanation>"
}

The alignmentScore should be:
- 0.9-1.0 if the post is a perfect match
- 0.7-0.9 if well aligned
- 0.5-0.7 if moderately aligned
- 0.3-0.5 if weakly aligned
- 0.0-0.3 if poorly aligned (best of bad options)

Respond with ONLY valid JSON, no other text.`
```
