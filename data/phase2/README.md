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

| **Public**              | **Control**             | **Random**              | **P8**                  | **P10**                 | **P15**                 |
| ----------------------- | ----------------------- | ----------------------- | ----------------------- | ----------------------- | ----------------------- |
| **t-art-blip2**         | **t-art-blip2**         | **t-art-blip2**         | **t-art-blip2**         | **t-art-blip2**         | **t-art-blip2**         |
| **t-books-blip2**       | **t-books-blip2**       | **t-books-blip2**       | **t-books-blip2**       | **t-books-blip2**       | **t-books-blip2**       |
| **t-nature-blip2**      | **t-nature-blip2**      | **t-nature-blip2**      | **t-nature-blip2**      | **t-nature-blip2**      | **t-nature-blip2**      |
| **t-news-blip2**        | **t-news-blip2**        | **t-news-blip2**        | **t-news-blip2**        | **t-news-blip2**        | **t-news-blip2**        |
| **t-pets-blip2**        | **t-pets-blip2**        | **t-pets-blip2**        | **t-pets-blip2**        | **t-pets-blip2**        | **t-pets-blip2**        |
| **t-photography-blip2** | **t-photography-blip2** | **t-photography-blip2** | **t-photography-blip2** | **t-photography-blip2** | **t-photography-blip2** |
| **t-sports-blip2**      | **t-sports-blip2**      | **t-sports-blip2**      | **t-sports-blip2**      | **t-sports-blip2**      | **t-sports-blip2**      |
|                         | **nettop**              | **nettop**              | **nettop**              | **nettop**              | **nettop**              |
|                         |                         | **userAff**             | **userAff**             | **userAff**             | **userAff**             |
|                         |                         |                         | t-comics-blip2          | t-comics-blip2          | t-comics-blip2          |
|                         |                         |                         |                         |                         | t-dev-blip2             |
|                         |                         |                         |                         |                         | t-fanart-blip2          |
|                         |                         | t-food-blip2            |                         |                         |                         |
|                         |                         | t-gaming-blip2          |                         | t-gaming-blip2          | **t-gaming-blip2**      |
|                         |                         | t-movies-blip2          |                         |                         |                         |
|                         |                         |                         |                         | t-music-blip2           |                         |
|                         |                         | t-politics-blip2        | **t-politics-blip2**    |                         |                         |
|                         |                         | t-science-blip2         | t-science-blip2         | t-science-blip2         |                         |
|                         |                         | t-tech-blip2            | t-tech-blip2            |                         |                         |
|                         |                         | t-tv-blip2              |                         |                         |                         |
|                         |                         | ner:los_angeles         |                         |                         |                         |
|                         |                         | ner:nba                 |                         |                         |                         |
|                         |                         | ner:nfl                 |                         |                         |                         |
|                         |                         |                         | ner:seattle             | ner:seattle             |                         |
|                         |                         |                         | ner:soccer              | ner:soccer              |                         |

Intersection elements (feedContext values appearing in all instances) are in bold.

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

### Unique `clusterv3:*`

| **Random**        | **P8**        | **P10**       | **P15**          |
| ----------------- | ------------- | ------------- | ---------------- |
| **clusterv3:0**   | clusterv3:0   | clusterv3:0   | clusterv3:0      |
| clusterv3:1       |               | clusterv3:1   | clusterv3:1      |
|                   | clusterv3:4   | clusterv3:4   |                  |
| clusterv3:6       | clusterv3:6   | clusterv3:6   | clusterv3:6      |
| clusterv3:7       | clusterv3:7   | clusterv3:7   | clusterv3:7      |
| clusterv3:8       |               | clusterv3:8   | clusterv3:8      |
| clusterv3:10      |               |               |                  |
|                   | clusterv3:12  | clusterv3:12  |                  |
| clusterv3:13      |               | clusterv3:13  |                  |
| clusterv3:16      | clusterv3:16  | clusterv3:16  | clusterv3:16     |
| clusterv3:17      |               | clusterv3:17  |                  |
| clusterv3:19      | clusterv3:19  | clusterv3:19  | clusterv3:19     |
| clusterv3:21      |               | clusterv3:21  | clusterv3:21     |
| clusterv3:22      |               |               |                  |
|                   | clusterv3:24  |               | clusterv3:24     |
| clusterv3:25      |               |               |                  |
|                   | clusterv3:26  |               |                  |
|                   | clusterv3:27  |               | clusterv3:27     |
| clusterv3:29      | clusterv3:29  | clusterv3:29  |                  |
|                   | clusterv3:32  | clusterv3:32  |                  |
|                   |               | clusterv3:33  |                  |
|                   | clusterv3:34  | clusterv3:34  |                  |
|                   |               |               | clusterv3:35     |
| clusterv3:36      | clusterv3:36  | clusterv3:36  |                  |
|                   | clusterv3:37  |               | clusterv3:37     |
|                   |               | clusterv3:38  | clusterv3:38     |
| clusterv3:39      |               |               |                  |
| clusterv3:40      | clusterv3:40  | clusterv3:40  |                  |
| clusterv3:41      |               |               |                  |
|                   | clusterv3:45  | clusterv3:45  |                  |
| clusterv3:46      |               | clusterv3:46  |                  |
|                   | clusterv3:50  | clusterv3:50  |                  |
| clusterv3:51      | clusterv3:51  | clusterv3:51  |                  |
| clusterv3:54      | clusterv3:54  | clusterv3:54  |                  |
|                   | clusterv3:55  | clusterv3:55  |                  |
|                   |               |               | **clusterv3:56** |
|                   |               | clusterv3:59  |                  |
|                   | clusterv3:61  | clusterv3:61  |                  |
|                   | clusterv3:63  |               |                  |
|                   |               | clusterv3:66  |                  |
|                   |               |               | clusterv3:69     |
|                   |               | clusterv3:71  |                  |
| clusterv3:72      | clusterv3:72  | clusterv3:72  |                  |
|                   | clusterv3:75  |               |                  |
|                   |               | clusterv3:78  |                  |
|                   | clusterv3:79  | clusterv3:79  |                  |
|                   | clusterv3:80  | clusterv3:80  |                  |
|                   | clusterv3:81  | clusterv3:81  |                  |
|                   | clusterv3:84  | clusterv3:84  |                  |
|                   | clusterv3:88  | clusterv3:88  |                  |
|                   |               |               | clusterv3:89     |
| clusterv3:90      | clusterv3:90  |               |                  |
| clusterv3:91      |               |               |                  |
|                   | clusterv3:92  |               |                  |
|                   |               | clusterv3:93  |                  |
|                   | clusterv3:98  | clusterv3:98  |                  |
|                   | clusterv3:107 | clusterv3:107 |                  |
|                   | clusterv3:108 | clusterv3:108 |                  |
|                   |               | clusterv3:112 |                  |
|                   |               | clusterv3:113 |                  |
|                   |               | clusterv3:117 | clusterv3:117    |
|                   |               | clusterv3:118 |                  |
|                   | clusterv3:121 | clusterv3:121 |                  |
|                   | clusterv3:122 |               |                  |
| clusterv3:124     | clusterv3:124 |               |                  |
|                   | clusterv3:125 | clusterv3:125 |                  |
|                   | clusterv3:127 | clusterv3:127 |                  |
|                   |               | clusterv3:128 |                  |
|                   |               |               | clusterv3:131    |
| clusterv3:134     | clusterv3:134 |               |                  |
|                   | clusterv3:135 | clusterv3:135 |                  |
|                   | clusterv3:141 | clusterv3:141 |                  |
|                   |               |               | clusterv3:144    |
| clusterv3:145     | clusterv3:145 |               |                  |
|                   | clusterv3:146 | clusterv3:146 |                  |
| clusterv3:149     |               |               | clusterv3:149    |
|                   |               | clusterv3:159 |                  |
|                   |               |               | clusterv3:160    |
|                   | clusterv3:164 |               |                  |
|                   |               |               | clusterv3:167    |
|                   |               | clusterv3:168 |                  |
|                   |               | clusterv3:169 |                  |
|                   |               | clusterv3:170 |                  |
|                   |               | clusterv3:171 |                  |
|                   | clusterv3:172 |               |                  |
|                   | clusterv3:174 | clusterv3:174 |                  |
|                   | clusterv3:175 |               | clusterv3:175    |
|                   | clusterv3:182 |               |                  |
|                   | clusterv3:188 |               |                  |
|                   |               | clusterv3:191 |                  |
|                   | clusterv3:192 | clusterv3:192 |                  |
|                   |               | clusterv3:206 |                  |
|                   | clusterv3:211 |               |                  |
| clusterv3:214     |               |               |                  |
|                   |               | clusterv3:228 |                  |
|                   |               | clusterv3:244 |                  |
|                   |               | clusterv3:250 |                  |
|                   |               | clusterv3:252 |                  |
|                   |               | clusterv3:253 |                  |
| clusterv3:254     | clusterv3:254 |               |                  |
|                   | clusterv3:258 |               |                  |
|                   | clusterv3:262 | clusterv3:262 |                  |
|                   | clusterv3:266 |               |                  |
|                   |               | clusterv3:274 | clusterv3:274    |
| clusterv3:278     |               | clusterv3:278 | clusterv3:278    |
| clusterv3:279     | clusterv3:279 |               |                  |
| clusterv3:282     | clusterv3:282 | clusterv3:282 |                  |
|                   | clusterv3:284 |               |                  |
| clusterv3:287     | clusterv3:287 | clusterv3:287 |                  |
|                   |               | clusterv3:288 |                  |
|                   |               | clusterv3:291 |                  |
|                   |               | clusterv3:295 |                  |
|                   |               | clusterv3:296 |                  |
|                   | clusterv3:305 | clusterv3:305 |                  |
|                   | clusterv3:311 | clusterv3:311 |                  |
|                   |               | clusterv3:322 |                  |
|                   |               | clusterv3:324 |                  |
|                   |               | clusterv3:329 |                  |
|                   |               | clusterv3:341 |                  |
|                   |               | clusterv3:345 |                  |
|                   |               | clusterv3:360 |                  |
|                   |               | clusterv3:372 | clusterv3:372    |
|                   |               |               | clusterv3:377    |
|                   | clusterv3:379 | clusterv3:379 |                  |
|                   | clusterv3:380 |               |                  |
|                   |               | clusterv3:386 |                  |
|                   |               | clusterv3:394 |                  |
|                   | clusterv3:397 | clusterv3:397 |                  |
|                   |               |               | clusterv3:414    |
|                   | clusterv3:416 |               |                  |
|                   | clusterv3:419 |               |                  |
|                   | clusterv3:421 |               |                  |
|                   | clusterv3:438 | clusterv3:438 |                  |
| clusterv3:449     |               |               |                  |
|                   | clusterv3:455 |               |                  |
| clusterv3:456     | clusterv3:456 |               |                  |
|                   | clusterv3:457 |               |                  |
| clusterv3:461     |               |               |                  |
|                   |               | clusterv3:462 |                  |
|                   |               | clusterv3:469 |                  |
|                   |               | clusterv3:470 |                  |
|                   |               | clusterv3:477 |                  |
|                   | clusterv3:480 |               |                  |
|                   | clusterv3:485 |               |                  |
|                   |               | clusterv3:487 |                  |
| **clusterv3:488** | clusterv3:488 | clusterv3:488 | clusterv3:488    |
|                   |               | clusterv3:489 |                  |
|                   | clusterv3:493 |               |                  |
|                   | clusterv3:501 |               |                  |
|                   |               | clusterv3:504 |                  |
|                   |               | clusterv3:510 | clusterv3:510    |
|                   |               | clusterv3:512 |                  |
|                   | clusterv3:513 |               |                  |
|                   |               | clusterv3:514 |                  |
|                   |               | clusterv3:522 |                  |
|                   |               | clusterv3:545 |                  |
| clusterv3:546     |               |               |                  |
|                   |               |               | clusterv3:554    |
|                   | clusterv3:558 |               |                  |
|                   |               | clusterv3:574 | clusterv3:574    |
|                   | clusterv3:575 |               |                  |
|                   |               | clusterv3:583 |                  |
|                   |               | clusterv3:614 |                  |
|                   |               | clusterv3:617 |                  |
|                   |               | clusterv3:625 | clusterv3:625    |
|                   |               | clusterv3:626 |                  |
|                   | clusterv3:628 |               |                  |
|                   | clusterv3:632 | clusterv3:632 |                  |
|                   |               |               | clusterv3:645    |
