# Instagram Algorithm Summary

Instagram does not use a single algorithm---it runs **separate ranking systems** for each surface: Feed, Stories, Explore, Reels, and Search. Each is tuned to a different user intent, but all share a common structure: they generate predicted probabilities over a set of user actions, then rank content by a weighted sum of those predictions.

---

## Interaction Signals Collected

### Active preference signals (explicit user actions)

| Signal                        | Notes                                                          |
| ----------------------------- | -------------------------------------------------------------- |
| **Like**                      | Core engagement signal across all surfaces                     |
| **Comment**                   | Weighted more heavily than likes in Feed                       |
| **Share / Reshare**           | High-weight signal; indicates strong endorsement               |
| **Save**                      | Explicitly weighted more heavily than passive views            |
| **Profile tap**               | Tapping an author's profile photo; strong interest signal      |
| **Audio page tap**            | Reels context                                                  |
| **Favorites / Close Friends** | Explicit curation tool; boosted ranking for those accounts     |
| **"Not Interested"**          | Explicit negative feedback; suppresses similar content         |
| **Survey response**           | In-app "is this post worth your time?" used as training signal |
| **Report**                    | Flagging policy violations; feeds into suppression             |

### Passive behavioral signals (implicit, no explicit action required)

| Signal                              | Notes                                                                       |
| ----------------------------------- | --------------------------------------------------------------------------- |
| **Time spent on a post**            | One of the five most-weighted signals                                       |
| **Video watch-through rate**        | Whether user completes a Reel or skips; key Reels signal                    |
| **Story viewing frequency**         | How often a user watches stories from a given account                       |
| **Content format engagement**       | Implicit preference for photos vs. videos vs. Reels                         |
| **Device type**                     | Phone vs. web access; used as a contextual signal                           |
| **Post timing**                     | Recency of the post relative to user activity windows                       |
| **Cross-account interest patterns** | If users who like Account A also tend to follow Account B (used in Explore) |

---

## How Signals Are Weighted and Used

- Instagram generates **roughly a dozen predicted outcomes** per post, then combines them with learned weights.
- **Saves and shares** are weighted more heavily than likes or views, reflecting stronger intent.
- For **Explore and Reels**, post **popularity signals** (how many people liked/commented/shared _quickly_) dominate, because the system is ranking content from accounts you don't follow.
- For **Feed and Stories**, signals about your **specific history with that account** (DMs, past likes, interaction frequency) matter most.

---

## Inconsistencies / Notes

1. **Saves**: The "Control Your Feed" article lists the top-5 signals as time spent, comments, likes, shares, and profile taps — saves are absent. The other two articles explicitly name saves as a heavily weighted signal. This may reflect a change in weighting over time, or simplification for a general audience.
2. **"Not Interested"**: Articles 2 and 3 treat it as a meaningful signal; article 1 only briefly mentions it as a control tool without describing its algorithmic weight.
3. **Survey signals**: Only article 3 mentions the "is this worth your time?" survey as a direct training input.

The most technically precise source is article 3 ("Instagram Ranking Explained"), which covers all surfaces including Search.

---

## References

- Adam Mosseri. 2023-05-31. https://about.instagram.com/blog/announcements/instagram-ranking-explained/
- Instagram. 2022-08-30. https://about.instagram.com/blog/tips-and-tricks/control-your-instagram-feed
- Adam Mosseri. 2021-06-08. https://about.instagram.com/blog/announcements/shedding-more-light-on-how-instagram-works
