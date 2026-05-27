# TODO

- [ ] Verify the papers mentioned by Claude when asked about whether ICWSM is suitable for this work
- [ ] Validate alignment scores with human annotators

## Writing

- [ ] paper/background.tex
- [ ] Justify alignment score [0, 1] scale choice in the Methods section
- [ ] Draw a figure showing the Timoneer data pipeline

## Analyses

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
