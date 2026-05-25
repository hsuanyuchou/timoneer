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

**Run post-hoc scoring scripts:**

```bash
# Score individual posts against a preference (P8=8, P10=a, P15=f)
ts-node --ignoreDiagnostics 2345 scripts/score-posts-with-haiku.ts --preference 8 data/phase2/0-raw/posts.tsv
ts-node --ignoreDiagnostics 2345 scripts/score-posts-with-opus.ts --preference a data/phase2/0-raw/posts.tsv

# Score full feeds (find best-aligned post per feed snapshot)
ts-node --ignoreDiagnostics 2345 scripts/score-feeds-with-haiku.ts --preference f data/phase2/0-raw/feed-bot.jsonl
ts-node --ignoreDiagnostics 2345 scripts/score-feeds-with-opus.ts --preference 8 data/phase2/0-raw/feed-bot.jsonl

# Shell wrappers to score all bots in batch
./scripts/score-all-with-haiku.sh
./scripts/score-all-with-opus.sh
./scripts/score-posts-with-gemma.sh
```

## Configuration

Account credentials are stored in `.env.account.*` files (e.g., `.env.account.alice`, `.env.account.bot0`). The bot automatically discovers and loads all `.env.account.*` files at runtime via `loadAccountConfigs()`.

**Required fields:**

- `BOT_PDS`: PDS server URL (e.g., `https://bsky.social`)
- `BOT_HANDLE`: Account handle (e.g., `alice.bsky.social`)
- `BOT_PASSWORD`: Account password

**Optional fields:**

- `BOT_SIGNAL`: Interaction signal to send (e.g., `app.bsky.feed.defs#requestMore`). Required if `BOT_STRATEGY` is set; if neither is set, the account is in the control group.
- `BOT_STRATEGY`: Post selection strategy. Must be set if `BOT_SIGNAL` is set. Values:
  - Any `feedContext` string (e.g., `t-pets-blip2`): target first post with that feedContext
  - `random`: send signal to a uniformly random post
  - `llm`: use LLM to pick the single best-aligned post
  - `llm-top3`, `llm-top5`: use LLM to pick 3 or 5 best-aligned posts
  - `llm-topN`: use LLM to pick all recommended posts (adaptive N)
  - `llm-top-and-bottom`: use LLM for top-1 (`BOT_SIGNAL`) and bottom-1 (`requestLess`)
- `BOT_PREFERENCE`: Natural language preference description. Required for any `llm-*` strategy.
- `BOT_SEND_ALL_INTERACTIONSEEN`: Set to `true` to send `interactionSeen` to all 30 feed posts before targeted signals (simulates read receipts for feed freshness).

**LLM credentials** are stored in `.env.aws.anthropic`:

- `AWS_BEARER_TOKEN_BEDROCK`: AWS Bedrock bearer token
- `CLAUDE_CODE_USE_BEDROCK`: Set to `true` to use Bedrock
- `AWS_REGION`: AWS region (e.g., `us-east-1`)
- `ANTHROPIC_DEFAULT_HAIKU_MODEL`, `ANTHROPIC_DEFAULT_SONNET_MODEL`, `ANTHROPIC_DEFAULT_OPUS_MODEL`: Model ID overrides

## Architecture

**Core flow:**

1. Load all account configs from `.env.account.*` files
2. Fetch public Discover feed (unauthenticated) and log to `feed-public.jsonl`
3. For each account:
   - Login via password session
   - Fetch personalized Discover feed (30 posts) and log to `feed-{handle}.jsonl`
   - If `sendAllInteractionSeen`: queue `interactionSeen` for all 30 posts
   - Based on strategy, select target post(s) and queue targeted signal(s)
   - Send all queued interactions in a single `sendInteractions` API call
   - Log interactions to `interaction-{handle}.jsonl`

**Key modules:**

- `src/index.ts`: Main orchestration loop; `fetchPrivateFeed()` dispatches by strategy
- `src/api.ts`: ATProto operations: `login()`, `getFeed()`, `sendInteractions()`
- `src/config.ts`: Account loading via `loadAccountConfigs()`, AWS credential loading via `loadAwsCredentials()`, `AccountConfig` interface
- `src/constants.ts`: `KNOWN_SIGNALS`, `WHATS_HOT_URI` / `FEED_GENERATOR_URI`, `FEED_GENERATOR_DID`
- `src/selection.ts`: Post selection functions:
  - `selectTargetByFeedContext()`: match first post by feedContext string
  - `selectTargetAtRandom()`: uniform random selection
  - `selectTargetByLLM()`: single best-aligned post via LLM
  - `selectTopNTargetsByLLM()`: top-N aligned posts via LLM
  - `selectTopAndBottomTargetsByLLM()`: best and worst aligned posts via LLM
- `src/llm.ts`: LLM API calls via AWS Bedrock (Claude Haiku 4.5): `findTopPostByPreference()`, `findTopNPostsByPreference()`, `findTopAndBottomPostsByPreference()`
- `src/prompts.ts`: LLM prompt templates: `promptForTop()`, `promptForTops()`, `promptForTopN()`, `promptForTopAndBottom()`
- `src/logging.ts`: Winston-based JSONL loggers: `logFeed()`, `logPublicFeed()`, `logInteractions()`, `createLogger()`
- `src/lexicons/`: ATProto lexicon TypeScript type definitions (auto-generated from `lexicons.json`)

**scripts/ directory (post-hoc analysis):**
- `scripts/score-posts-with-{haiku,opus}.ts`: Score individual posts from a TSV against a preference; outputs to `data/phase2/0-raw-extra/scores-{pref}-{model}.jsonl`. Resumable (skips already-scored URIs).
- `scripts/score-feeds-with-{haiku,opus}.ts`: Score full feed snapshots from JSONL by finding the best-aligned post per snapshot; outputs to `data/phase2/0-raw-extra/interaction-{handle}-{pref}-{model}.jsonl`.
- `scripts/score-posts-with-gemma.ts`: Same as haiku variant but using Gemma via OpenAI-compatible API.

**Interaction signals:**
All known signals are defined in `KNOWN_SIGNALS` constant. These include:

- Feed preference signals: `requestLess`, `requestMore`
- Clickthrough signals: `clickthroughItem`, `clickthroughAuthor`, `clickthroughReposter`, `clickthroughEmbed`
- Interaction signals: `interactionSeen`, `interactionLike`, `interactionRepost`, `interactionReply`, `interactionQuote`, `interactionShare`

**Feed URI:**
The bot fetches from `WHATS_HOT_URI` (Bluesky's Discover feed). To test with different feeds, modify `FEED_GENERATOR_URI` and `FEED_GENERATOR_DID` in `src/constants.ts`.

**Logging:**

- All feed and interaction data is logged as JSONL (JSON Lines) using Winston
- Feed logs: `feed-{handle}.jsonl` or `feed-public.jsonl`
- Interaction logs: `interaction-{handle}.jsonl`

## Experimental Phases

### Phase 1: Signal Response Characterization

**Objective:** Characterize how Bluesky's Discover feed responds to each of the 12 known AT Protocol interaction signals.

**Design:** 65 bot accounts (13 signal types × 5 replicates) + 1 public observer. 7-day run, 30-min feed intervals, targeting first `t-pets-blip2` post per feed. Between-subjects CRD.

**Key results:** 10 of 12 signals produce statistically significant feed composition changes (p ≤ 0.01). 6 signals produce strong personalization (R = 1.00). `requestLess` eliminates target feedContext. No-effect signals: `clickthroughReposter`, `interactionSeen`.

**Full design:** `PHASE1_DESIGN.md`  
**Full results:** `data/phase1/results.md`; analysis pipeline: `cd data/phase1 && ./analyze.sh`

### Phase 1.1: Accelerated Convergence Test

**Objective:** Replicate Phase 1 with 6× higher signal frequency (5-min intervals) over 12 hours to test robustness of personalization effects.

**Design:** 39 bot accounts (13 signals × 3 replicates). Replica IDs 10-12 (no conflict with Phase 1's 0-4).

**Full design:** `PHASE1.1_DESIGN.md`  
**Data:** `data/phase1.1/`

### Phase 1.2: Signal Effects on Fully Personalized Feeds (DRAFT)

**Objective:** Test whether signals produce different effects when starting from a saturated feed (containing all 4 feedContext types: `t-*-blip2`, `nettop*`, `userAff`, `clusterv3:*`) vs. a fresh generic feed.

**Design:** Two-phase experiment — cultivation phase (3–5 hours with `requestMore`) to saturate feeds, then 7-day intervention phase matching Phase 1 protocol. 39 bot accounts, replica IDs 20-22.

**Full design:** `PHASE1.2_DESIGN.md`

### Phase 2: LLM-Guided Preference Steering

**Objective:** Determine whether LLM-guided signal targeting can steer feeds toward specific user preferences expressed in natural language.

**Design:** 100 bot accounts (6 strong signal types × 3 preferences × 5 replicates + 5 random baseline + 5 control). 3 preferences (P8: quantum/ML/EU politics; P10: music/biking/meditation/architecture; P15: game dev + content exclusions). LLM selects most-aligned post per feed snapshot; signals sent immediately after.

**Key result:** LLM-guided `requestMore` achieves ~0.65 (P8), ~0.85 (P10), ~0.95 (P15) alignment at steady state over 144 timepoints.

**Full design:** `PHASE2_DESIGN.md`  
**Data:** `data/phase2/`; analysis pipeline: `cd data/phase2 && ./analyze.sh`

### Phase 2.1: Push-Pull, Signal Density, and Adaptive Signaling

**Objective:** Test whether (1) adding negative signals (`requestLess` on worst-aligned post) improves over positive-only, (2) sending multiple signals per fetch (top3, top5) improves convergence/ceiling, and (3) adaptive N (topN) outperforms fixed-N.

**Design:** 100 bot accounts, 8 conditions × 3 preferences, 10-min feed intervals, 1 week (1008 timepoints). All conditions except `top1-no-seen` also send `interactionSeen` to all 30 posts for feed freshness. Shared control (n=5) and random rM (n=5) baseline groups across preferences.

Account naming: `bot-{pref}-{signals}-{replica}` where `pref` is `0` (control/random), `8` (P8), `a` (P10), or `f` (P15), and `signals` encodes the exact interaction protocol (e.g., `iSrM3` = interactionSeen × 30 + requestMore × 3 top-LLM posts).

**Full design:** `PHASE2.1_DESIGN.md`  
**Data:** `data/phase2.1/`

## Data Directory

The `data/` directory contains experimental results:

**Timestamped pilot experiments:** `data/YYYY-MM-DDTHH-MMZ_description/`

- Notable experiments:
  - `2026-04-02T21-00Z_test-how-4-signal-types-changes-feed-makeup/`: Early 4-signal test
  - `2026-04-07T22-29Z_add-llm-classifier-in-place-of-feedContext-matching/`: LLM integration test
  - `2026-04-17T03-43Z_test-all-12-known-signal-types/`: Pilot study with 13 bots (1 per signal type)

**Phase Analysis Pipelines:**

- `data/phase1/`: Phase 1 results. Run `cd data/phase1 && ./analyze.sh` for full automated pipeline (JSONL → TSV → statistical results + figures).
- `data/phase1.1/`: Phase 1.1 data and setup scripts.
- `data/phase2/`: Phase 2 data. Same pipeline structure as Phase 1.
- `data/phase2.1/`: Phase 2.1 data (in progress).

Pipeline stages: `0-raw/` (JSONL logs) → `1-interim/` (TSV extracts) → `2-processed/` (statistical results + figures)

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
