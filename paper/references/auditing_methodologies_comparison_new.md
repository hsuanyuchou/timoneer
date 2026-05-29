# Auditing Methodologies Comparison: Algorithm Recommendation Systems

## Overview Table

| Paper | Platform | Methodology | User Preference Determination | Recommendation Alignment Measurement | Scale | Duration |
|-------|----------|-------------|-------------------------------|-------------------------------------|-------|----------|
| Ibrahim et al. (2025) | TikTok | Sock puppet | Partisan content seeding (30 videos) | Party-aligned recommendation % | 323 experiments | 5 months |
| Yan et al. (2026) | TikTok | Sock puppet | Watch partisan content | ANOSIM, NDLD on comment rankings | 20 accounts | 30 days |
| Liu et al. (2024) | YouTube | Sock puppet | "Stain" with extreme content | SERP-MS misinformation score | 140 accounts | 4 months |
| Asplund et al. (2020) | Facebook | Sock puppet | Profile training (race/gender) | Ad delivery ratio, property ranking | 1,260 trials | 3 weeks |
| Boeker et al. (2022) | TikTok | Sock puppet | Political orientation labeling | Jaccard Index, Gini coefficient | 120 accounts | 6 months |
| Ye et al. (2025) | Twitter/X | Sock puppet | Partisan account follows | Weighted occurrence, Gini coefficient | 120 accounts | 64 days |
| Bandy (2021) | Twitter | Sock puppet | Network centrality selection | Source diversity, topic diversity | 8 archetypes | 6 months |
| Tomlein et al. (2021) | YouTube | Sock puppet | Filter bubble creation | RBO ranking similarity | 10 accounts | 3 days |
| Haroon et al. (2023) | YouTube | Sock puppet | Watch conspiracy videos | Congeniality metric, extremity score | 100,000 accounts | 15 months |
| Hosseinmardi et al. (2024) | YouTube | Sock puppet (counterfactual) | Replicate real user watch history | User preference metric ψ^pref | 3,000 bots | N/A |
| Chen et al. (2023) | YouTube | Observational | Survey + watch history | Manual labeling (alternative/mainstream) | 1,181 users | 14 months |
| Eslami et al. (2016) | Facebook | Interview + probe | Self-reported expectations | Qualitative mismatch analysis | 40 users | N/A |
| Liu et al. (2025) | Mastodon | Interview | Semi-structured interviews | Qualitative preference themes | 21 users | N/A |
| Le et al. (2019) | Google News | Sock puppet | URL browsing patterns | Normalized Score personalization | 100 accounts | 3 weeks |
| Vombatkere et al. (2024) | TikTok | Sock puppet | Feature-based seeding | Feature label frequency analysis | 72 experiments | 5 days |
| Juneja et al. (2023) | YouTube | Crowdsourced observational | Self-reported preferences | ML classifier (SVM, 0.91 accuracy) | 99 users | 4 months |
| Chung et al. (2016) | Mobile news | Field study | Social network + browsing | Naïve Bayesian classifier accuracy | 157 users | 4 weeks |
| Kim et al. (2026) | TikTok | Observational + interview | Budget allocation (stated) | Engagement tracking (revealed) | 20 users | 2 weeks |
| Li et al. (2025) | WeChat/Weibo | Interview | Semi-structured interviews | Qualitative three-way categorization | 34 users | N/A |
| De Toni et al. (2025) | Kuaishou | Observational | Implicit feedback logs | Conformal risk control (probabilistic) | 117K users | N/A |
| Hong et al. (2025) | Instagram | Interview + diary | Semi-structured + 7-day diary | Qualitative category taxonomy | 28 users | 1 week |
| Srba et al. (2023) | YouTube | Sock puppet | Misinformation promotion seeding | SERP-MS, debunking video appearance | 50 runs | 3-5 days |
| Sun et al. (2021) | YouTube | Sock puppet + observational | Watch history seeding | Filter bubble score (related video clustering) | 50 users + 10 bots | 12 months |
| **Timoneer (this work)** | **Bluesky** | **Sock puppet (LLM-based)** | **LLM alignment scoring + explicit signals** | **feedContext distribution, post reappearance** | **13 accounts** | **3-5 days** |

## Methodology Categories

### 1. Sock Puppet Auditing (Automated Bot Accounts)
**Papers:** Ibrahim, Yan, Liu (2024), Asplund, Boeker, Ye, Bandy, Tomlein, Haroon, Hosseinmardi, Le, Vombatkere, Srba, Sun (partial), **Timoneer**

**Common approach:**
- Create fresh accounts with controlled characteristics
- Seed accounts with preference-indicating behavior
- Observe algorithmic responses over time
- Compare across conditions (experimental vs. control)

**Variations:**
- **Scale:** 8 accounts (Bandy) to 100,000 accounts (Haroon)
- **Seeding method:** 
  - Watch history (Ibrahim, Yan, Liu, Srba)
  - Profile characteristics (Asplund)
  - Account follows (Ye, Bandy)
  - URL browsing (Le)
  - Feature-based signals (Vombatkere)
  - **LLM-based selection (Timoneer)** ← unique
- **Duration:** 3 days (Tomlein) to 15 months (Haroon)

### 2. Observational Studies with Real Users
**Papers:** Chen, Juneja, Chung, Kim, De Toni, Sun (partial)

**Common approach:**
- Recruit real platform users
- Collect watch history or engagement logs
- Survey self-reported preferences
- Compare stated vs. revealed preferences

**Variations:**
- **Data access:** Browser extension (Chen, Juneja), official API (De Toni), mobile app (Chung, Kim)
- **Preference elicitation:** Surveys, budget allocation, engagement tracking
- **Scale:** 20 users (Kim) to 117,000 users (De Toni)

### 3. Interview-Based Qualitative Research
**Papers:** Eslami, Liu (2025), Li, Hong

**Common approach:**
- Semi-structured interviews
- Elicit folk theories and mental models
- Identify gaps between user expectations and algorithmic behavior
- Qualitative coding of themes

**Variations:**
- **Probes:** FeedVis seamful design (Eslami), 7-day diary (Hong)
- **Focus:** Folk theories (Eslami, Li), preference articulation (Liu), feedback mechanisms (Hong)
- **Sample size:** 21 users (Liu) to 40 users (Eslami)

### 4. Hybrid Approaches
**Papers:** Sun (observational + sock puppet), Kim (observational + interview), Hosseinmardi (counterfactual bot replicating real users)

**Key insight:** Combining methods provides complementary strengths:
- Real user data provides ecological validity
- Sock puppets enable controlled experiments
- Interviews uncover causal mechanisms
- Counterfactual bots isolate algorithmic effects from user behavior

## User Preference Determination Methods

### Explicit Signals (Platform-Provided Features)
1. **"Not Interested" button** (Hong 2025, Instagram)
   - Three content categories: problematic, discomforting, unrewarding
   
2. **"Dislike" / "Unlike" / Report buttons** (Li 2025, Chinese platforms)
   - Users distinguish intentional vs. unintentional implicit feedback
   
3. **AT Protocol interaction signals** (Timoneer, Bluesky)
   - `app.bsky.feed.defs#requestMore` / `requestLess`
   - Explicit preference expression to feed generators
   - **Unique:** Only study testing these signals

### Implicit Signals (Inferred from Behavior)
1. **Watch time / view duration** (Ibrahim, Yan, Liu 2024, Vombatkere, Srba)
   - TikTok/YouTube: Completing videos signals interest
   
2. **Likes, shares, comments** (Ibrahim, Boeker, Ye)
   - Engagement metrics as preference proxies
   
3. **Follows / subscriptions** (Chen, Ye, Bandy)
   - Social network signals
   - Chen: 60.8% of alternative channel exposure comes from subscriptions
   
4. **Click-through behavior** (Asplund, Le, Chung)
   - Ad clicks, URL browsing patterns
   
5. **Feature-based implicit signals** (Vombatkere 2024)
   - 7 features: genre, production quality, audio, etc.
   - Tests which features drive exploitation vs. exploration

### Intentional Implicit Signals (Li 2025's Three-Way Categorization)
- **Explicit:** "Dislike" button, "Not Interested"
- **Intentional implicit:** Strategic engagement (watch to completion to signal interest)
- **Unintentional implicit:** Passive behavior (pause, scroll speed)

**Key insight:** Users strategically use implicit signals because explicit mechanisms are inadequate.

### Stated Preferences (Survey/Interview)
1. **Budget allocation** (Kim 2026)
   - Users allocate hypothetical time to content categories
   - Gap between stated and revealed preferences: 23.8% mismatch
   
2. **Self-reported preferences** (Chen, Juneja, Liu 2025)
   - Survey responses, interviews
   - Chen: "I want to see alternative news"
   - Liu: "I prefer chronological but want help when overwhelmed"
   
3. **LLM-based preference alignment** (Timoneer)
   - User provides natural language preference statement
   - Claude Haiku scores post alignment to preference
   - **Unique:** Only study using LLM to interpret user preferences

### Profile Characteristics (Demographic Seeding)
1. **Race/gender** (Asplund 2020, Facebook housing ads)
   - Profile photos and names signal demographics
   - Measures discriminatory ad targeting
   
2. **Political orientation** (Ibrahim, Yan, Boeker, Ye, Le, Sun)
   - Partisan content seeding
   - Establishes left/right/balanced/neutral archetypes

## Recommendation Alignment Measurement

### 1. Percentage Metrics (Simple Alignment Counts)
- **Party-aligned recommendation %** (Ibrahim 2025)
  - Republican-seeded: 64.2% aligned content
  - Democratic-seeded: 52.1% aligned content
  - Asymmetry score: +11.8% Republican skew
  
- **Weighted occurrence** (Ye 2025)
  - Accounts for both frequency and position in feed
  - Gini coefficient for exposure inequality
  
- **Congeniality metric** (Haroon 2023)
  - % of recommendations matching user's ideological leaning
  - Extremity score for radicalization tracking

### 2. Ranking Similarity Metrics
- **ANOSIM (Analysis of Similarities)** (Yan 2026)
  - R-statistic: 0.69 (strong divergence between left/right comment rankings)
  
- **NDLD (Normalized Discounted Levenshtein Distance)** (Yan 2026)
  - Measures ranking order differences
  - Higher values = more personalization
  
- **RBO (Rank-Biased Overlap)** (Tomlein 2021)
  - Similarity between baseline and treatment rankings
  - Values near 0 indicate bubble burst
  
- **Jaccard Index** (Boeker 2022)
  - Set intersection / union
  - Measures feed overlap between accounts

### 3. Misinformation/Quality Scoring
- **SERP-MS (Search Engine Results Page Misinformation Score)** (Liu 2024, Srba 2023)
  - Proportion of misinformation in top N results
  - SERP-MS = (# misinformation URLs) / (total URLs)
  
- **Normalized Score** (Le 2019)
  - Personalization degree: (max_i=1..n |ri - r̄|) / r̄
  - r̄ = average rank across all accounts
  
- **ML classifier** (Juneja 2023)
  - SVM trained on Media Bias/Fact Check labels
  - 0.91 accuracy for misinformation detection

### 4. Diversity Metrics
- **Source diversity** (Bandy 2021)
  - Number of unique news sources in feed
  
- **Topic diversity** (Bandy 2021)
  - Shannon entropy across content categories
  
- **Alternative vs. mainstream ratio** (Chen 2023)
  - Manual labeling of channel types
  - Measures exposure to diverse viewpoints

### 5. Filter Bubble Metrics
- **Filter bubble score** (Sun 2021)
  - Clustering coefficient of related video graphs
  - Higher values = stronger echo chambers
  
- **Amplification ratio** (Boeker 2022)
  - (Recommendation rate) / (baseline rate)
  - Measures algorithmic amplification of specific content

### 6. Qualitative Misalignment Analysis
- **Folk theory accuracy** (Eslami 2016)
  - 62.5% unaware of News Feed curation
  - Gap between mental model and actual algorithm
  
- **Preference articulation challenges** (Liu 2025)
  - Users can't fully specify preferences in advance
  - Context-dependent, evolving preferences
  
- **Content category taxonomy** (Hong 2025)
  - Problematic (harmful), discomforting (emotional distress), unrewarding (boring)
  - Maps why users signal "Not Interested"

### 7. Probabilistic Guarantees (Conformal Risk Control)
- **Conformal prediction** (De Toni 2025)
  - Provides probabilistic upper bound on unwanted content exposure
  - E.g., "With 95% probability, <5% of feed will be unwanted"
  - **Unique:** Only paper providing formal statistical guarantees

### 8. Counterfactual Decomposition
- **User preference metric ψ^pref** (Hosseinmardi 2024)
  - Isolates algorithmic contribution vs. user self-selection
  - Replicates real user watch history, measures algorithmic divergence
  - **Unique:** Only paper decomposing causality between user and algorithm

### 9. Timoneer's Novel Metrics
- **feedContext distribution tracking**
  - Monitors how AT Protocol context labels shift over time
  - Example: `t-pets-blip2` dominance increases from 3% to 53%
  
- **Post reappearance behavior**
  - Checks whether interacted posts reappear in subsequent feeds
  - 4 signals (requestMore, interactionLike, interactionRepost, interactionReply) prevent reappearance
  
- **LLM alignment reasoning**
  - Claude Haiku provides natural language explanation for post selection
  - Logs reasoning in interaction JSONL: "This post features a cute dog photo with care tips."

## Temporal Analysis Approaches

### Short-Term (3-7 days)
- **Tomlein et al. (2021):** 3 days, tests immediate bubble bursting effects
- **Srba et al. (2023):** 3-5 days, misinformation bubble creation
- **Vombatkere et al. (2024):** 5 days, exploitation vs. exploration patterns
- **Timoneer:** 3-5 days with 30-minute refresh intervals

**Pattern:** Short experiments test immediate algorithmic response to signals

### Medium-Term (weeks to months)
- **Ibrahim et al. (2025):** 5 months (July-Nov 2024), tracks partisan skew intensification
- **Liu et al. (2024):** 4 months, tests scrubbing strategy persistence
- **Boeker et al. (2022):** 6 months, long-term filter bubble stability
- **Ye et al. (2025):** 64 days, election period tracking

**Pattern:** Medium-term studies capture temporal evolution (e.g., election intensification)

### Long-Term (6+ months)
- **Haroon et al. (2023):** 15 months, longitudinal radicalization tracking
- **Chen et al. (2023):** 14 months, subscription impact over time
- **Sun et al. (2021):** 12 months, filter bubble formation and persistence

**Pattern:** Long-term studies assess cumulative effects and persistence

## Scale Comparison

### Small-Scale (< 50 accounts)
- **Bandy (2021):** 8 archetypes (network centrality)
- **Tomlein et al. (2021):** 10 accounts
- **Timoneer:** 13 accounts (1 control + 12 experimental)
- **Yan et al. (2026):** 20 accounts
- **Eslami et al. (2016):** 40 users

**Advantage:** Deep qualitative analysis, tight control

### Medium-Scale (50-500 accounts)
- **Srba et al. (2023):** 50 runs
- **Sun et al. (2021):** 50 users + 10 bots
- **Juneja et al. (2023):** 99 users
- **Boeker et al. (2022):** 120 accounts
- **Ye et al. (2025):** 120 accounts
- **Liu et al. (2024):** 140 accounts
- **Ibrahim et al. (2025):** 323 experiments

**Advantage:** Statistical power with manageable complexity

### Large-Scale (1,000+ accounts)
- **Chen et al. (2023):** 1,181 users
- **Hosseinmardi et al. (2024):** 3,000 bots
- **Haroon et al. (2023):** 100,000 accounts
- **De Toni et al. (2025):** 117,000 users

**Advantage:** Population-level inference, subgroup analysis

## Platform Coverage

### Short-Form Video (TikTok)
- Ibrahim, Yan, Boeker, Vombatkere, Kim
- **Key challenge:** Opaque proprietary algorithm
- **Common method:** Sock puppet with watch time signals

### Long-Form Video (YouTube)
- Liu (2024), Tomlein, Haroon, Hosseinmardi, Chen, Juneja, Srba, Sun
- **Key signal:** Watch history, subscriptions
- **Common metric:** Misinformation scoring, filter bubble analysis

### Microblogging (Twitter/X, Mastodon, Bluesky)
- Ye (Twitter/X), Liu (2025, Mastodon), **Timoneer (Bluesky)**
- **Key difference:** Text-based, social network structure
- **Timoneer unique:** Only Bluesky study, only study testing AT Protocol signals

### Other Platforms
- Asplund (Facebook), Eslami (Facebook), Hong (Instagram), Li (WeChat/Weibo), Le (Google News), De Toni (Kuaishou), Chung (mobile news)

## Methodological Innovations

### 1. Counterfactual Bot Methodology (Hosseinmardi 2024)
- **Innovation:** Replicates real user watch history to isolate algorithmic contribution
- **Impact:** Decomposes causality between user preferences and algorithmic effects

### 2. Conformal Risk Control (De Toni 2025)
- **Innovation:** Provides probabilistic guarantees on unwanted content exposure
- **Impact:** First formal statistical approach to algorithmic auditing

### 3. Network Centrality Archetype Selection (Bandy 2021)
- **Innovation:** Uses eigenvector centrality to select representative sock puppet archetypes
- **Impact:** Maximizes diversity with minimal accounts (8 vs. 100+)

### 4. Feature-Based Labeling (Vombatkere 2024)
- **Innovation:** Decomposes content into 7 features to isolate what drives personalization
- **Impact:** Moves beyond coarse political labels to granular content attributes

### 5. Stain-and-Scrub Methodology (Liu 2024)
- **Innovation:** Tests 6 strategies to remove unwanted content from recommendations
- **Impact:** Identifies "watch debunking to completion" as most effective scrubbing strategy

### 6. LLM-Based Preference Alignment (Timoneer)
- **Innovation:** Uses Claude Haiku to score post alignment to natural language preferences
- **Impact:** Automates content analysis at scale, enables personalized auditing

### 7. Explicit AT Protocol Signals (Timoneer)
- **Innovation:** Tests Bluesky's explicit requestMore/requestLess signals
- **Impact:** First study evaluating federated social media personalization via explicit user agency

## Timoneer's Unique Position in the Landscape

### What makes Timoneer different:

1. **Platform:** Only Bluesky study
   - Federated architecture vs. centralized platforms
   - Open-source feed generators vs. opaque algorithms
   
2. **Signal type:** Only study testing AT Protocol explicit signals
   - `app.bsky.feed.defs#requestMore` / `requestLess`
   - All other studies use implicit signals (watch time, likes) or legacy explicit features ("Not Interested")
   
3. **Preference representation:** LLM-based alignment scoring
   - Natural language preference statements
   - Claude Haiku analyzes posts and selects aligned content
   - Provides reasoning for each selection
   
4. **Methodology:** Combines sock puppet auditing with LLM post selection
   - Phase 1: Pattern-based signal testing (establishes baseline)
   - Phase 2: LLM-based preference steering (tests user agency)
   
5. **Metrics:** Novel feedContext distribution tracking
   - AT Protocol context labels (`t-pets-blip2`, `t-news-blip7`, etc.)
   - Monitors how explicit context labels shift in response to signals
   - No other study tracks context labels (unique to AT Protocol)
   
6. **Transparency:** Algorithm inspection via open-source code
   - Can audit Bluesky feed generator implementations
   - Can trace exactly how signals affect ranking logic
   - Contrast to black-box audits (TikTok, YouTube)

### Where Timoneer fits:

**Closest methodological relatives:**
- **Ibrahim et al. (2025):** Sock puppet auditing, controlled seeding, temporal tracking
- **Vombatkere et al. (2024):** Short-duration experiments (3-5 days)
- **Hosseinmardi et al. (2024):** Isolating algorithmic effects from user behavior
- **Liu et al. (2024):** Testing strategies to steer recommendations

**Key differentiators:**
- **Explicit signals:** Timoneer tests explicit requestMore/requestLess (vs. implicit watch time)
- **LLM integration:** Automated preference-aligned post selection (vs. manual seeding)
- **Open algorithm:** Can inspect feed generator source code (vs. black-box auditing)
- **Federated platform:** Tests decentralized architecture (vs. centralized platforms)

## Recommendations for Future Algorithm Auditing Research

### 1. Test Explicit User Agency Mechanisms
- Most studies focus on implicit signals (watch time, likes)
- Few studies test explicit features ("Not Interested," AT Protocol signals)
- **Gap:** Need more research on whether explicit signals provide meaningful user control

### 2. Integrate LLMs for Automated Content Analysis
- Manual labeling scales poorly (Ibrahim: hand-labeled videos, κ = 0.82)
- ML classifiers require training data (Juneja: SVM, 0.91 accuracy)
- **Opportunity:** LLMs can analyze content at scale with natural language reasoning

### 3. Audit Open-Source Algorithms
- Most audits treat algorithms as black boxes
- Bluesky, Mastodon enable direct algorithm inspection
- **Opportunity:** Combine behavioral audits with code analysis for deeper causal understanding

### 4. Study Federated/Decentralized Platforms
- 23/24 papers audit centralized platforms
- Only Liu (2025) and Timoneer study decentralized platforms
- **Gap:** Need understanding of how federation affects algorithmic bias and user agency

### 5. Longitudinal Studies Beyond Election Periods
- Many political audits focus on election periods (Ibrahim, Ye, Sun)
- **Gap:** Do partisan asymmetries persist post-election? How do filters evolve over years?

### 6. Formal Statistical Guarantees
- Most audits provide point estimates or correlational findings
- De Toni (2025) provides conformal risk control bounds
- **Opportunity:** Develop probabilistic frameworks for algorithmic fairness

### 7. Causal Decomposition Methods
- Hosseinmardi (2024) decomposes user vs. algorithm contributions
- **Gap:** Most studies conflate user self-selection with algorithmic amplification

### 8. Cross-Platform Comparative Audits
- Most studies focus on single platform
- **Opportunity:** Run parallel experiments (e.g., Timoneer on Bluesky, Twitter, Threads) to compare architectures

### 9. Test Alignment Between Stated and Revealed Preferences
- Kim (2026) finds 23.8% mismatch
- Liu (2025) finds context-dependent preferences
- **Gap:** How should algorithms handle preference inconsistencies?

### 10. Evaluate User Mental Models
- Eslami (2016): 62.5% unaware of curation
- Hong (2025): Users misunderstand "Not Interested" scope
- **Gap:** Do users understand how their signals affect algorithms?

---

## Summary

This comparison reveals a maturing field with diverse methodologies:
- **Sock puppet auditing** dominates (17/24 papers), enabling controlled experiments
- **Implicit signals** (watch time, likes) are most studied; explicit signals (requestMore/requestLess) are under-explored
- **Alignment measurement** ranges from simple percentage metrics to formal probabilistic guarantees
- **Scale** varies 1,000x (8 accounts to 100,000 accounts) depending on research goals
- **Platform coverage** heavily tilts toward YouTube/TikTok; federated platforms (Bluesky, Mastodon) are understudied

**Timoneer's contribution:** First systematic audit of Bluesky's explicit AT Protocol signals, using LLM-based preference alignment to test whether users can steer federated feeds. This fills gaps in explicit user agency, open algorithm auditing, and decentralized platform personalization.
