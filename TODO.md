# TODO

## [ ] Analyze Phase 2 data

- [on-going] Score all 30 posts × 2 epochs × 3 preferences using Opus
- [waiting for the former to end] Score all 30 posts × 2 epochs × 3 preferences using a open weight LLM
- [ ] replace best-of-feed plots with violin plots
- [ ] calculate post-level overlap with Jaccard distance (intra group / inter group) over time
- [ ] Statistical analysis:
  - Paired t-test: Δ alignment (T=144 - T=0) within each group
  - ANOVA/Kruskal-Wallis: Compare Δ across LLM-guided vs Random vs Control
  - Effect sizes (Cohen's d)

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
