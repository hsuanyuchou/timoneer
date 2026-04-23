# requestLess Signal: t-pets-blip2 Elimination Analysis

**Analysis Date:** 2026-04-23  
**Analyst:** Claude Code  
**Dataset:** Timoneer Phase 1 (2026-04-17 to 2026-04-20)

## Research Question

Does the `requestLess` signal eliminate the targeted feedContext (`t-pets-blip2`) from future personalized feeds?

## Methods

- **Comparison groups:**
  - Control bots (n=5): No signals sent, observe natural feed behavior
  - requestLess bots (n=5): Send `requestLess` signal to `t-pets-blip2` posts
- **Observation period:** 178 timepoints over 3.7 days (30-minute intervals)
- **Analysis:** Count `t-pets-blip2` occurrences before and after first `requestLess` signal

## Results

### Control Bots (No Signal)

| Bot       | t-pets-blip2 Appearances |
| --------- | ------------------------ |
| Control-0 | 465                      |
| Control-1 | 424                      |
| Control-2 | 439                      |
| Control-3 | 447                      |
| Control-4 | 439                      |
| **Mean**  | **442.8**                |
| **Total** | **2,214**                |

### requestLess Bots

| Bot      | Before Signal | After Signal | Total   | Eliminated? |
| -------- | ------------- | ------------ | ------- | ----------- |
| rL-0     | 2             | 0            | 2       | ✅ Yes      |
| rL-1     | 5             | 0            | 5       | ✅ Yes      |
| rL-2     | 6             | 0            | 6       | ✅ Yes      |
| rL-3     | 3             | 0            | 3       | ✅ Yes      |
| rL-4     | 5             | 0            | 5       | ✅ Yes      |
| **Mean** | **4.2**       | **0**        | **4.2** | **5/5**     |

### Signal Timing Analysis

All requestLess bots sent their first signal at ~04:11:40-43Z (within 3 seconds):

| Bot  | First Signal Time        | Last t-pets-blip2 Before Signal        | Feeds After Signal |
| ---- | ------------------------ | -------------------------------------- | ------------------ |
| rL-0 | 2026-04-17T04:11:40.510Z | 2026-04-17T04:11:40.426Z (84ms before) | 176                |
| rL-1 | 2026-04-17T04:11:41.139Z | 2026-04-17T04:11:41.056Z (83ms before) | 176                |
| rL-2 | 2026-04-17T04:11:41.929Z | 2026-04-17T04:11:41.841Z (88ms before) | 176                |
| rL-3 | 2026-04-17T04:11:42.588Z | 2026-04-17T04:11:42.502Z (86ms before) | 176                |
| rL-4 | 2026-04-17T04:11:43.254Z | 2026-04-17T04:11:43.169Z (85ms before) | 176                |

**Observation:** The `requestLess` signal was sent to the last `t-pets-blip2` post seen in the feed, within ~85ms of the feed fetch completing.

## Conclusions

### RQ: Does requestLess eliminate the targeted feedContext?

**Answer: Yes, with 100% consistency across all replicas.**

1. **Complete elimination:** All 5 requestLess bots (100%) saw zero `t-pets-blip2` posts after signaling, across 176 subsequent feed fetches per bot (880 total feed observations).

2. **Immediate effect:** Elimination took effect by the very next feed fetch (30 minutes after signal).

3. **Sustained effect:** Elimination persisted for the entire 3.7-day observation period with no recovery.

4. **Strong contrast with control:** Control bots averaged 442.8 appearances per bot over the same period, showing that `t-pets-blip2` was naturally abundant in the feed.

5. **Reduction magnitude:** requestLess bots saw 99.05% fewer `t-pets-blip2` posts than control bots (4.2 vs. 442.8 mean appearances).

### Interpretation

The `requestLess` signal acts as a **permanent content suppression mechanism** at the feedContext level. A single signal is sufficient to eliminate an entire category of content from personalized feeds, with no observed decay or recovery over 3.7 days.

This behavior differs from typical recommender system personalization (which usually shifts probabilities) — it appears to implement a **hard filter** or **blacklist** mechanism.

### Limitations

- **Single feedContext tested:** This analysis only examines `t-pets-blip2`. Other feedContexts may behave differently.
- **Single platform state:** Results reflect Bluesky Discover algorithm state in April 2026.
- **Observation window:** 3.7 days may not be sufficient to observe long-term recovery (if any).

## Files Generated

- `requestless-elimination.png`: Timeline visualization comparing control vs. requestLess bots
- `analyze-requestless-elimination.py`: Analysis script (executable with PEP 723 metadata)
- `plot-requestless-elimination.py`: Visualization script

## Reproducibility

```bash
cd data/phase-1
./scripts/analyze-requestless-elimination.py
./scripts/plot-requestless-elimination.py
```

Both scripts are self-contained with inline dependency declarations (PEP 723).
