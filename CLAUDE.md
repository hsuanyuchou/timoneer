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
   - Select target post(s) and send signals using one of three methods:
     - **Phase 1** (if only `BOT_SIGNAL` is set):
       - Finds first post matching hardcoded `feedContext` pattern
       - Sends the configured signal
     - **Control** (neither configured):
       - No signals sent, observation only
   - Log interaction(s) to `interaction-{handle}.jsonl`

**Key modules:**

- `src/api.ts`: ATProto operations: `login()`, `getFeed()`, `sendInteraction()`
- `src/config.ts`: Account loading, `SignalStrategy` type definition, and Winston logger creation
- `src/constants.ts`: Known interaction signals and feed URIs
- `src/util.ts`: Post selection functions:
  - `findTargetPost()`: Phase 1: Locate posts by feedContext pattern matching
  - `findTargetPostByPreference()`: Phase 1: Use LLM to find most relevant post (legacy)
  - `findTargetPostsByPreferenceAndStrategy()`: Phase 2: Use LLM with signal strategy
- `src/llm.ts`: Claude LLM integration via Bedrock SDK:
  - `findMostRelevantPost()`: Phase 1: Returns single post index
  - `findPostsByStrategy()`: Phase 2: Returns recommendations array with reasoning
  - `LLMRecommendation` interface: `{postIndex, postUri, signal, reasoning}`
- `src/index.ts`: Main orchestration loop with Phase 1/Phase 2 routing logic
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

**Phase 2 interaction log format:**

```json
{
  "timestamp": "2026-04-13T10:30:00.000Z",
  "event": "app.bsky.feed.defs#requestMore",
  "feedContext": "t-pets-blip2",
  "item": "at://did:plc:xyz/app.bsky.feed.post/abc123",
  "reqId": "1234567890",
  "strategy": "requestMore",
  "preference": "I want to see adorable pictures of pets...",
  "reasoning": "This post features a cute dog photo with care tips.",
  "postIndex": 7
}
```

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
- **Duration:** 3 days (144 feed snapshots per bot)
- **Feed frequency:** Every 30 minutes (48 requests per day)
- **Signal frequency:** 1 signal per feed request (1:1 ratio, 48 signals per day)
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
  - Phase continuity: Phase 2 uses pets as one preference
- Alternative rejected: Random post selection (may never reach steady state due to contradictory signals)

**Complete design details:** See `PHASE1_DESIGN.md`

**Results:** See `data/2026-04-17T03-43Z_test-all-12-known-signal-types/README.md` for pilot findings and `data/phase-1/README.md` for full analysis pipeline:

- 6 signals produce strong personalization (53-54% cluster dominance)
- `requestLess` removes entire feedContexts after single signal
- 4 signals prevent post reappearance (act as read receipts)
- `interactionSeen` and `clickthroughReposter` have no observable effect

### Phase 2: Automated Preference-Aligned Steering

**Objective:** Test whether LLM-based systems can identify preference-aligned content and steer feeds by sending appropriate signals.

**Research Question:** Can automated systems identify preference-aligned content and effectively steer algorithmic feeds by sending appropriate interaction signals?

**Method:**

- 17 bot accounts: 1 control + 12 experimental (4 preferences × 3 strategies) + 4 random baselines
- 4 user preferences × 5 signal strategies
  - Preferences from El Malki et al. (2026, CHI) covering diverse content goals:
    - P4: Geographic exclusion (no US content)
    - P7: Niche interest (film festivals, critics)
    - P8: Mainstream interest (adorable pets)
    - P15: Content moderation (avoid controversial content)
  - Strategies: `control` (no signals), `requestMore` (promotion), `requestLess` (suppression), `both` (combined), `random` (negative control)
- Feed refreshes every 30 minutes for 5 days (240 snapshots per bot)
- Claude Haiku analyzes all 30 posts per feed refresh
- Selects most/least aligned post(s) based on stated preference
- Sends targeted signals according to strategy

**Dependent Variables:**

- DV1: Feed composition (ANOSIM with Bray-Curtis dissimilarity)
- DV2: Preference alignment score (tracked over time)
- DV3: Steering convergence and stability (convergence time, temporal variance)

**Validation:**

- Manual annotation: 650 posts stratified across temporal phases
- Cross-model validation: Claude Sonnet 4.5 and GPT-4 scoring for generalizability

**Implementation:** See `PHASE2_SETUP.md` for setup guide and technical details.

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
- Run `./analyze.sh` for automated analysis from raw JSONL to publication-ready results
- See `README.md` for documentation

## Development Best Practices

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
- `sec_methods.tex`: Methodology for Phase 1 and Phase 2
- `sec_results.tex`: Experimental results
- `sec_discussion.tex`: Discussion and implications
- `sec_ethics.tex`: Ethical considerations
- `sec_conclusion.tex`: Conclusion
- `zotero.bib`: Bibliography (managed with Zotero)
- `references/`: Reference materials
