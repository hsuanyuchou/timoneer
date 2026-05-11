# TODO

## [ ] Analyze Phase 2 data

- [ ] Score all 30 posts × 2 epochs × 3 preferences using Haiku
  - Total: 101 bots × 2 epochs × 30 posts × 3 preferences = 18,180 calls
- [ ] Compute feed-level metrics per bot:
  - Mean/median alignment score (primary)
  - Standard deviation (feed coherence)
- [ ] Statistical analysis:
  - Paired t-test: Δ alignment (T=144 - T=0) within each group
  - ANOVA/Kruskal-Wallis: Compare Δ across LLM-guided vs Random vs Control
  - Effect sizes (Cohen's d)
- [ ] Visualizations:
  - Violin plots: Alignment distribution at T=0 vs T=144 for each group
  - Box plots: Δ mean alignment by group (P8/P10/P15/Random/Control)
  - Heatmap: feedContext presence across groups (from README line 52)

**Phase B: Optional (Convergence dynamics, Cost: +$15)**

- [ ] Add T=72 (midpoint) scoring to show temporal trajectory
- [ ] Plot mean alignment over time (T=0, T=72, T=144)
- [ ] Compute convergence time: When does Δ plateau?

**Phase C: Validation (Cost: free, uses local LLM)**

- [ ] Run open-weight LLM (Llama 3.1 70B or Qwen 2.5 72B) on subset
- [ ] Validate results are model-agnostic

**Documentation updates:**

- [ ] Update README with example prompts (not just code templates)
- [ ] Justify alignment score [0, 1] scale choice in methods

## [ ] Analyze Phase 1.1

- [ ] Document Phase 1.1 results in `data/phase1/README.md`
- [ ] Update paper with Phase 1 + 1.1 findings

## [ ] Write paper/background.tex

## [ ] Build a browser extension

## [ ] Add PERMDISP (beta dispersion test) to Phase 1 analysis

## [ ] Implement Phase 1.2

> How do the 12 Bluesky-defined interaction signals affect the Bluesky Discover feed that has all five known categories of Discover feedContext values?

Step 1. cultivate profiles with saturated `feedContext` value categories (rM )
Step 2. for each signal, target at least one of `t-*-blip2`, `nettop*`, `userAff`, `clusterv3:*`, and `ner:*`

## [ ] Think of other ways to do statistical tests that does not depend on Discover-provided feedContext

## [ ] Draw a figure showing the Timoneer data pipeline
