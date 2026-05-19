# TODO

- [currently] scoring Phase 2 (Epoch 0 and 144; 101 instances; against P8, 10, and 15) using Gemma 4
- [ ] if Gemma results are close to the other two models, score all 144 epochs using Gemma
- [ ] (1) Test the saturation hypothesis:
      Draw ECDF curves at time points before T=144 to
      see if full-feed alignment was still improving or had
      plateaued. If plateaued, it would reject the hypothesis.
      Otherwise, we will conduct longer experiments until it
      plateaues.
- [ ] (2) Analyze alignment vs. rank correlation:
      Measure whether higher-aligned posts appear earlier in
      feeds.
- [ ] (3) Analyze alignment vs. feedContext relationship:
      Determine which feedContext values correlate
      with high alignment scores.

## [ ] Analyze Phase 2 data

- [ ] calculate post-level overlap with Jaccard distance (intra group / inter group) over time
- [ ] Statistical analysis:
  - Paired t-test: Δ alignment (T=144 - T=0) within each group
  - ANOVA/Kruskal-Wallis: Compare Δ across LLM-guided vs Random vs Control
  - Effect sizes (Cohen's d)
- [ ] RQ 2.2: Did signal types affect steering effectiveness?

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
