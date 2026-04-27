# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Timoneer is a research toolkit for studying personalization of algorithmic feeds on Bluesky. It runs controlled experiments by orchestrating bot accounts to project specific user preferences to feed generators through interaction signals, then logs feed responses for systematic analysis.

## Prerequisites

- Node.js v24.14.1 or later
- pnpm v10.32.1 or later
- `@atproto/lex` v2.6.4: CLI tool for managing Lexicon schemas: `pnpm install -g @atproto/lex`

## Development Commands

**Install dependencies:**

```bash
pnpm install --prod
```

**Run the bot:**

```bash
pnpm start
```

This executes `ts-node --ignoreDiagnostics 2345 src/index.ts`, which ignores TypeScript diagnostic code 2345 during execution.

**Format code:**

```bash
pnpm exec prettier --write .
```

The repository uses Prettier with Tailwind plugin for consistent code formatting.

**Scheduled executions:**

The bot is designed to run via cron. Example crontab entry:

```crontab
PATH=/your/path/here
*/30 * * * * cd /path/to/timoneer && pnpm start >> "./cron.log" 2>&1
```

Ensure the cron service is running (e.g., `systemctl status cronie` on systemd systems).

**Manage Lexicon schemas:**

The project uses `@atproto/lex` CLI to fetch ATProto Lexicon schemas and generate TypeScript validators. To add or update lexicons:

```bash
# Install a specific lexicon schema
lex install app.bsky.feed.getFeed

# Generate TypeScript files from lexicons
lex build --importExt ""
```

The `--importExt ""` option generates extension-less import statements (required for ts-node compatibility).

**Note on TypeScript diagnostics:** The generated lexicon files trigger TypeScript diagnostic code 2345 errors during execution. This is suppressed in the `pnpm start` command using `--ignoreDiagnostics 2345`. This appears to be an active bug with the generated validators.

## Configuration

Account credentials are stored in `.env.account.*` files (e.g., `.env.account.alice`, `.env.account.bot0`). The bot automatically discovers and loads all `.env.account.*` files at runtime via `loadAccountConfigs()`.

**Required fields:**

- `BOT_PDS`: PDS server URL (e.g., `https://bsky.social`)
- `BOT_HANDLE`: Account handle (e.g., `alice.bsky.social`)
- `BOT_PASSWORD`: Account password
- `BOT_SIGNAL`: (Optional) Interaction signal to send (e.g., `app.bsky.feed.defs#requestMore`). If no `BOT_SIGNAL` is configured, it is the control group and no signal is sent.

## Architecture

**Core flow:**

1. Load all account configs from `.env.account.*` files
2. Fetch public Discover feed (unauthenticated)
3. For each account:
   - Login via password session
   - Fetch personalized Discover feed
   - Log feed data to `feed-{handle}.jsonl`
   - Select target post(s) and send signals:
     - **Phase 1** (if `BOT_SIGNAL` is set):
       - Finds first post matching hardcoded `feedContext` pattern
       - Sends the configured signal
     - **Control** (no `BOT_SIGNAL` configured):
       - No signals sent, observation only
   - Log interaction(s) to `interaction-{handle}.jsonl`

**Key modules:**

- `src/api.ts`: ATProto operations: `login()`, `getFeed()`, `sendInteraction()`
- `src/config.ts`: Account loading, `SignalStrategy` type definition, and Winston logger creation
- `src/constants.ts`: Known interaction signals and feed URIs
- `src/util.ts`: Post selection functions:
  - `findTargetPost()`: Locate posts by feedContext pattern matching
- `src/index.ts`: Main orchestration loop
- `src/lexicons/`: ATProto lexicon TypeScript type definitions (auto-generated from `lexicons.json`)

**Interaction signals:**
All known signals are defined in `KNOWN_SIGNALS` constant. These include:

- Feed preference signals: `requestLess`, `requestMore`
- Clickthrough signals: `clickthroughItem`, `clickthroughAuthor`, `clickthroughReposter`, `clickthroughEmbed`
- Interaction signals: `interactionSeen`, `interactionLike`, `interactionRepost`, `interactionReply`, `interactionQuote`, `interactionShare`

**Feed URI:**
The bot fetches from `WHATS_HOT_URI` (Bluesky's Discover feed). To test with different feeds, modify this constant.

**Logging:**

- All feed and interaction data is logged as JSONL (JSON Lines)
- Logs use Winston with timestamps and are appended to files
- Feed logs: `feed-{handle}.jsonl` or `feed-public.jsonl`
- Interaction logs: `interaction-{handle}.jsonl`

## Experimental Phases

### Phase 1: Signal Response Characterization

**Objective:** Characterize how Bluesky's Discover feed responds to each of the 12 known AT Protocol interaction signals.

**Research Questions:**

- RQ1: How do the 12 Bluesky-defined interaction signals affect the Bluesky Discover feed?
  - RQ1a: Which signals cause statistically significant changes in feed composition?
  - RQ1b: What is the magnitude/strength of personalization for each signal type?
  - RQ1c: Can signals be grouped into families based on similar effects?
  - RQ1d: Do certain signals prevent post reappearance (act as implicit "read receipts")?

**Experimental Design:**

- **Type:** Between-subjects, completely randomized design (CRD)
- **Sample:** 65 bot accounts (13 signal types × 5 replicates per signal type) + 1 public observer
- **Duration:** 7 days (337 feed snapshots per bot)
- **Feed frequency:** Every 30 minutes (48 requests per day)
- **Signal frequency:** 1 signal per feed request (1:1 ratio, 48 signals per day, 337 total signals)
- **Signal targeting:** First pets-related post (`feedContext` = `t-pets-blip2`)
- **Randomization:** Block randomization ensuring exactly 5 bots per signal type
- **Public baseline:** 1 unauthenticated observer fetches "What's Hot" on same schedule (verified deterministic)

**Rationale for 5 replicates:**

- Exceeds technical minimum for ANOSIM (n≥3) for adequate statistical power
- Meets minimum for Kruskal-Wallis Test
- Provides buffer against account failures (if 1-2 fail, still have n=3-4)
- Enables precise p-values via permutation testing
- Negligible ecosystem impact (<0.001% of Bluesky userbase)

**Signal types (13 total):**

- Control (no signal)
- `requestLess`, `requestMore`
- `clickthroughItem`, `clickthroughAuthor`, `clickthroughReposter`, `clickthroughEmbed`
- `interactionSeen`, `interactionLike`, `interactionRepost`, `interactionReply`, `interactionQuote`, `interactionShare`

**Dependent Variables:**

- **DV1:** Proportion of each `feedContext` in a feed (compositional/ratio scale)
  - Type: Compositional data (proportions sum to 1.0)
  - Distribution: NOT normally distributed (bounded, zero-inflated, right-skewed)
  - **Statistical test:** ANOSIM with Bray-Curtis dissimilarity
  - **Temporal analysis:** Compute R(t) at each time step t = 1, 2, ..., 144
    - Shows personalization emergence (when does R(t) first increase?)
    - Shows convergence (when does R(t) plateau?)
    - Full temporal trajectory analyzed (no arbitrary warm-up exclusion)

- **DV2:** Post Reappearance (binary/proportion)
  - For each interacted post, did it reappear in subsequent feeds?
  - Type: Binary categorical (per post), aggregated as proportion (per signal type)
  - Distribution: Binomial
  - **Statistical test:** Fisher's exact test on 13×2 contingency table

**Secondary DVs (optional, not necessary for RQ1):**

- DV3: Author diversity (Shannon diversity index)
- DV4: Unique post count (feed novelty vs. repetition)
- DV5: Content category distribution (requires manual coding/LLM classification)

**Hypotheses (based on pilot data):**

- H1: Strong signals (`requestMore`, `interactionLike`, `interactionRepost`, `interactionReply`, `interactionQuote`, `interactionShare`) produce feeds with significantly different feedContext distributions, higher cluster-based feedContext proportion, and presence of userAff feedContext
- H2: No-effect signals (`interactionSeen`, `clickthroughReposter`) produce feeds indistinguishable from control
- H3: Negative signal (`requestLess`) eliminates target feedContext from feeds

**Error handling:**

- Feed request failures: Log error and continue to next scheduled round (30-minute intervals provide natural recovery time)
- No target post found: Throws error, caught by handler, logged and skipped

**Design rationale:**

- **Targeted signaling:** Always signals first pets-related post (not random)
  - Aligns with project goal (preference steering)
  - Pilot validation: Target feedContext became dominant
  - Ecological validity: Mimics consistent user preference
  - Ensures steady-state convergence (pilot showed 12 hrs / 25 signals)
- Alternative rejected: Random post selection (may never reach steady state due to contradictory signals)

**Complete design details:** See `PHASE1_DESIGN.md`

**Results:** See `data/2026-04-17T03-43Z_test-all-12-known-signal-types/README.md` for pilot findings and `data/phase-1/results.md` for full analysis:

- 10 of 12 signals produce statistically significant feed composition changes (p ≤ 0.01)
- 6 signals produce strong personalization (R = 1.00, F > 100) with cluster-dominated feeds (53-54%)
- `requestLess` eliminates target feedContext completely (100% consistency, n=5)
- 2 signals have no observable effect: `clickthroughReposter`, `interactionSeen`

### Phase 1.1: Accelerated Convergence Test

**Objective:** Replicate Phase 1 findings with high-frequency signaling over a compressed timeline, testing whether personalization effects are robust to signal frequency.

**Research Questions:**

- Primary RQ: Can Phase 1 personalization effects be replicated with high-frequency signaling over a compressed timeline?
- RQ1.1a: Do strong personalization signals converge faster with 5-minute intervals vs. 30-minute intervals?
- RQ1.1b: Does `clickthroughItem` reach complete separation (R=1.00) with faster signaling?
- RQ1.1c: Are Phase 1 steady-state feedContext compositions replicable with n=3 replicas?
- RQ1.1d: What is the temporal trajectory of R(t) under high-frequency signaling?
- RQ1.1e: Do no-effect signals remain no-effect under high-frequency signaling?

**Experimental Design:**

- **Type:** Between-subjects, completely randomized design (CRD)
- **Sample:** 39 bot accounts (13 signal types × 3 replicates) + 1 public observer
- **Duration:** 12 hours (144 feed snapshots per bot)
- **Feed frequency:** Every 5 minutes (vs. 30 minutes in Phase 1)
- **Signal frequency:** 1 signal per feed request (144 signals total, same as Phase 1)
- **Signal targeting:** First pets-related post (`feedContext = t-pets-blip2`)
- **Randomization:** Block randomization ensuring exactly 3 bots per signal type
- **Replica IDs:** 10, 11, 12 (to avoid conflicts with Phase 1 accounts using 0-4)

**Key differences from Phase 1:**

- **6× faster signaling:** 5-min intervals compress 3-day timeline into 12 hours
- **Smaller sample:** n=3 per signal (vs. n=5) for rapid validation
- **Same signal count:** 144 signals per bot enables direct comparison of steady-state compositions
- **All signals included:** Tests whether no-effect signals remain no-effect under high-frequency signaling

**Hypotheses:**

- H1.1a: Strong signals reach R=1.00 with cluster-dominated feeds, replicating Phase 1
- H1.1b: Moderate signals reach R=1.00 (may require full 12 hours)
- H1.1c: `clickthroughItem` may show stronger effect (R > 0.64) with faster signaling
- H1.1d: `requestLess` eliminates target feedContext immediately (R=1.00, 0 appearances)
- H1.1e: Convergence occurs faster in wall-clock time but similar in signal count
- H1.1f: No-effect signals remain indistinguishable from control (R ≈ 0, p > 0.05)

**Complete design details:** See `PHASE1.1_DESIGN.md`

**Data location:** `data/phase-1.1/`

## Data Directory

The `data/` directory contains experimental results:

**Timestamped pilot experiments:** `data/YYYY-MM-DDTHH-MMZ_description/`

- Each experiment directory includes feed and interaction JSONL logs
- README.md describing methods and results
- Plots visualizing feed composition over time
- Notable experiments:
  - `2026-04-02T21-00Z_test-how-4-signal-types-changes-feed-makeup/`: Early 4-signal test
  - `2026-04-07T22-29Z_add-llm-classifier-in-place-of-feedContext-matching/`: LLM integration test
  - `2026-04-17T03-43Z_test-all-12-known-signal-types/`: Pilot study with 13 bots (1 per signal type)

**Phase 1 Analysis:** `data/phase-1/`

- Complete analysis pipeline for Phase 1 experiments (65 bots + 1 public observer)
- **Main entry point:** Run `cd data/phase-1 && ./analyze.sh` for automated analysis from raw JSONL to publication-ready results
- Pipeline stages: `0-raw/` (JSONL logs) → `1-interim/` (TSV extracts) → `2-processed/` (statistical results + figures)
- See `results.md` for full analysis and `README.md` for pipeline documentation

**Phase 1.1 Analysis:** `data/phase-1.1/`

- Accelerated convergence test (39 bots + 1 public observer)
- Analysis pipeline adapted from Phase 1
- Account creation and configuration scripts provided

## Development Best Practices

**Code style - Guard clauses over nested if-else:**

Always prefer guard clauses (early returns) over nested if-else blocks for better readability:

```typescript
// ❌ Avoid: Nested if-else
if (condition1) {
  if (condition2) {
    if (condition3) {
      // happy path deeply nested
    } else {
      throw new Error('condition3 failed')
    }
  } else {
    throw new Error('condition2 failed')
  }
} else {
  throw new Error('condition1 failed')
}

// ✅ Prefer: Guard clauses
if (!condition1) {
  throw new Error('condition1 failed')
}
if (!condition2) {
  throw new Error('condition2 failed')
}
if (!condition3) {
  throw new Error('condition3 failed')
}
// happy path at base indentation level
```

**Benefits:**
- Reduces indentation levels
- Makes error conditions explicit and visible
- Happy path remains at consistent indentation
- Easier to add/remove conditions without refactoring

**Python scripts:**

All Python scripts for data analysis must use the following shebang and PEP 723 metadata block:

```python
#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
```

Add required dependencies to the `dependencies` array (e.g., `dependencies = ["pandas", "matplotlib"]`). The `uv run` shebang makes scripts directly executable and automatically handles dependency installation.

**Shell scripts:**
After writing or modifying bash scripts, always run `shellcheck` to catch common issues:

```bash
shellcheck script.sh
```

Fix all warnings and errors before committing. Use `|| true` to suppress SC2312 warnings for safe command substitutions.

**Parsing TSV files with empty fields:**

Bash `read` with `IFS=$'\t'` does **not** handle empty TSV fields correctly - it collapses consecutive tabs and misaligns columns. Instead, use `awk` to extract fields by position:

```bash
# ❌ Avoid: bash read collapses empty fields
while IFS=$'\t' read -r col1 col2 col3 col4 col5; do
  # If col3 is empty in TSV, col4 gets col3's value, col5 gets col4's value
done < file.tsv

# ✅ Prefer: awk preserves empty fields
while IFS= read -r line; do
  col1=$(echo "$line" | awk -F'\t' '{print $1}')
  col2=$(echo "$line" | awk -F'\t' '{print $2}')
  col3=$(echo "$line" | awk -F'\t' '{print $3}')  # Correctly empty if TSV field is empty
  col4=$(echo "$line" | awk -F'\t' '{print $4}')
  col5=$(echo "$line" | awk -F'\t' '{print $5}')
  # ... process columns
done < file.tsv
```

This ensures empty TSV fields remain empty in bash variables, preserving column alignment.

**LaTeX/paper editing:**

**IMPORTANT:** When the user asks to write, edit, or review paper content, ALWAYS remind them to run `/paper-context` first if they haven't already used it in the current conversation. This skill loads all Phase documentation and current paper sections to ensure terminology consistency and full context awareness.

The `paper/` directory contains the research paper manuscript titled "Steering Algorithms With User Intent". After editing TeX files, rebuild the PDF to check for errors:

```bash
cd paper
make clean
make all
# Or just: make
```

Check the build output for warnings and undefined citations. The Makefile runs `pdflatex` + `bibtex` + `pdflatex` + `pdflatex` to ensure all references are resolved.

**Paper structure:**

- `main.tex`: Main document (ACM format, anonymous submission)
- `sec_introduction.tex`: Introduction with motivation and contributions
- `sec_background.tex`: Related work
- `sec_methods.tex`: Methodology overview
- `sec_methods_phase1.tex`: Phase 1 methods
- `sec_results.tex`: Results overview
- `sec_results_phase0.tex`: Phase 0 preliminary results
- `sec_results_phase1.tex`: Phase 1 results
- `sec_results_phase2.tex`: Phase 2 results (placeholder)
- `sec_discussion.tex`: Discussion and implications
- `sec_ethics.tex`: Ethical considerations
- `sec_conclusion.tex`: Conclusion
- `tab_signal_anosim_permanova.tex`: ANOSIM/PERMANOVA results table
- `zotero.bib`: Bibliography (managed with Zotero)
- `references/`: Reference materials
- `notes/`: Working notes and drafts
