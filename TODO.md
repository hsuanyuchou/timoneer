# TODO

- [ ] Write a TS to score feeds-{"public", "0-0", "0-rM"}\* for all 12 preferences for Phase 3
- Phase 3 analysis
  - [ ] full-feed alignment distribution over time per preference/strategy
  - [ ] best-of-feed alignment trend over time per preference/strategy
  - [ ] score-bucket (7-level Likert) composition over time per preference/strategy
  - [ ] convergence-time estimate per strategy (first epoch mean/best score stays within a band for K consecutive timepoints)
  - [ ] feedContext composition shift over time, correlated with alignment scores
  - [ ] cache hit-rate / dedup rate over time
  - [ ] `0-rM` floor vs. single-signal strategy gap over time, per preference
- [ ] 1. Formal statistical tests for Phase 1, 2 and 2.1
  - [ ] 1.2 **[P2, blocks submission]** ANOSIM / Mann-Whitney U on steady-state alignment: each LLM-guided group vs. control and vs. random `requestMore` (RQ2a, RQ5a)
  - [ ] 1.3 **[P2, blocks submission]** Kruskal-Wallis across 6 signal types within each preference; report null result with p-value (RQ3a)
  - [ ] 1.4 **[P2, blocks submission]** Pairwise Mann-Whitney U on steady-state alignment across P8, P10, P15 within same signal type (RQ4a)
  - [ ] 1.5 **[P2.1, blocks submission]** Kruskal-Wallis + pairwise Mann-Whitney U (Bonferroni) on steady-state alignment (T=937–1008): top-and-bottom vs. top1 (RQ2.1a)
  - [ ] 1.6 **[P2.1, blocks submission]** Kruskal-Wallis on steady-state alignment: top3, top5 vs. top1; mixed-effects model for convergence time (RQ2.2a/b)
  - [ ] 1.7 **[P2.1, probably needed]** Mann-Whitney U on steady-state alignment: `00rM` vs. `iSrM` (interactionSeen suppression effect)
  - [ ] 1.8 **[P2.1, probably needed]** Kruskal-Wallis on steady-state alignment: topN vs. top3 and top5 (RQ2.3a)
- [ ] 2. Re-score posts with images or video in Phase 2 by Gemma 4. Check if Tau-b would be higher than before (where only alt-text is provided)?
- [ ] 3. Signal compounding / theoretical ceiling (Phase 2.0)
- [ ] 4. Signal dosage (Phase 2.2)
     Addresses a live confound in RQ2.2. The breadth effect interpretation (specificity vs. volume) currently assumes dosage is fixed; dosage tests separate these mechanisms. Important for a strong causal story.
- [ ] 5. rL signal breadth (Phase 2.3)
     Extends the push-pull finding but not load-bearing. The paper's main rL finding (push-pull beats single-signal) stands without it.
- [ ] 6. Weekly related-work excerpts
- [ ] analyze Phase 2.1 full-feed scores
  - [ ] formal statistical testing (e.g., Kruskal-Wallis + pairwise at T=1008, or a mixed-effects model over time) to support RQ 2.2 claims.
- [ ] Phase 2, why P8 < P10 < P15 for inter-human but P10 < P8, P15 for human-LLMs?
- [ ] related work section: papers seeds

## Writing

- [on-going] write the Related Work Section in paper/background.tex
  - [ ] check the snowballing log
- [ ] Verify we are the first to audit a platform with a fully public/open interaction signal vocabulary (needed for "first work auditing the first platform with open signal vocab" claim)
- [ ] Justify alignment score [0, 1] scale choice in the Methods section
- [ ] In Phase 2 methods, present feedContext composition and LLM alignment score as complementary DVs: feedContext = platform-internal structural ground truth (which recommendation bucket changed); LLM score = preference-relevance from the user's perspective. Convergence of the two strengthens validity of both.
- [ ] Draw a figure showing the Timoneer data pipeline

## Analyses

- [ ] Kruskal--Wallis and pairwise comparisons at T=1008 are pending.
- [ ] score Phase 2.1 best-of-feed public / 0-iS0 / 0-iSrM alignment with preferences
- [on-going] check overlap over time per feedContext categories to establish where personalization happens
- [ ] Phase 2.1 analysis blockers for Phase 3 design
  - [ ] Replication check — does top1-no-seen replicate Phase 2 steady-state scores? (~0.65 P8, ~0.85 P10, ~0.95 P15)
  - [ ] RQ2.1a — does top-and-bottom achieve higher steady-state alignment than top1?
  - [ ] RQ2.2b — does top3/top5 raise the steady-state ceiling for P8?
  - [ ] RQ2.3a — does topN outperform the best fixed-N condition at steady state?
- [ ] Phase 2.1 analysis
  - [ ] RQ2.1b — is the push-pull benefit preference-dependent (stronger for P15)?
  - [ ] RQ2.2a — does top3/top5 produce faster convergence than top1?
  - [ ] RQ2.2c — dose-response: is the gain from top3→top5 smaller than top1→top3?
  - [ ] RQ2.3b — how does the distribution of N per fetch evolve as the feed personalizes? Plot mean N per epoch over time for each preference group; current appendix only reports the 7-day average.
  - [ ] RQ2.3c — does topN converge faster than top1 specifically for P8?
- [ ] Phase 2 statistical analysis
  - Paired t-test: Δ alignment (T=144 - T=0) within each group
  - ANOVA/Kruskal-Wallis: Compare Δ across LLM-guided vs Random vs Control
  - Effect sizes (Cohen's d)
- [ ] Document Phase 1.1 results in `data/phase1/README.md`
- [ ] Update paper with Phase 1 + 1.1 findings
- [ ] Add PERMDISP (beta dispersion test) to Phase 1 analysis
- [ ] Analyze alignment vs. rank correlation: Measure whether higher-aligned posts appear earlier in feeds.

## Implementation

### Clean up src/ inconsistencies (post Phase 2.1)

- [ ] Remove dead `signal: string` field from `LLMRecommendation` in `llm.ts` — always set to `''`, never read by any caller
- [ ] Remove unused `SIGNAL_MORE` export from `constants.ts` — `SIGNAL_SEEN` and `SIGNAL_LESS` are used; `requestMore` is always supplied via `BOT_SIGNAL` env var
- [ ] Deduplicate `llm-top3` / `llm-top5` / `llm-topN` branches in `index.ts` — structurally identical; collapse into one branch with `n` derived from strategy string
- [ ] Respect `ANTHROPIC_DEFAULT_HAIKU_MODEL` env var in `callLLM` (`llm.ts:101`) — model is hardcoded to `'us.anthropic.claude-haiku-4-5-20251001-v1:0'`; should fall back to `process.env.ANTHROPIC_DEFAULT_HAIKU_MODEL` if set

### Phase 1.x

> How do the 12 Bluesky-defined interaction signals affect the Bluesky Discover feed that has all five known categories of Discover feedContext values?

Step 1. cultivate profiles with saturated `feedContext` value categories (rM )
Step 2. for each signal, target at least one of `t-*-blip2`, `nettop*`, `userAff`, `clusterv3:*`, and `ner:*`
