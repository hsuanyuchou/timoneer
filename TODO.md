# TODO

- [ ] analyze Phase 2.1 full-feed scores
  - [ ] write up observations and implications in README.md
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
  - [ ] RQ2.3b — how does the distribution of N per fetch evolve as the feed personalizes?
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
