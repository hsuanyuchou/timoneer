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

- `BOT_PDS` - PDS server URL (e.g., `https://bsky.social`)
- `BOT_HANDLE` - Account handle (e.g., `alice.bsky.social`)
- `BOT_PASSWORD` - Account password

**Phase 1: Pattern-Based Signal Testing (Legacy)**

- `BOT_SIGNAL` - (Optional) Interaction signal to send (e.g., `app.bsky.feed.defs#requestMore`)
  - When set without `BOT_SIGNAL_STRATEGY`, uses Phase 1 behavior
  - Finds first post matching feedContext pattern (`t-pets-blip2`) and sends signal

**Phase 2: LLM-Based Preference Steering**

- `BOT_SIGNAL_STRATEGY` - (Optional) Signal strategy: `requestMore`, `requestLess`, or `both`
- `BOT_PREFERENCE` - (Required with strategy) User preference for LLM-based post selection
  - Example: `"I want to see adorable pictures of pets, especially cats and dogs."`
  - Claude Haiku analyzes all posts and selects most/least aligned post(s) based on this preference

**Control accounts:** If neither `BOT_SIGNAL_STRATEGY` nor `BOT_SIGNAL` is configured, the account only observes (no signals sent).

**AWS/LLM Configuration:**

For LLM-based post selection (Phase 2), create `.env.aws.anthropic` with AWS Bedrock credentials:

- `AWS_BEARER_TOKEN_BEDROCK` - AWS Bedrock authentication token
- `AWS_REGION` - AWS region (e.g., `us-east-1`)
- `ANTHROPIC_DEFAULT_HAIKU_MODEL` - Claude Haiku model ID (e.g., `us.anthropic.claude-haiku-4-5-20251001-v1:0`)

The bot uses Claude Haiku via the Bedrock SDK to analyze posts and select posts aligned/misaligned with the user's stated preference.

## Architecture

**Core flow:**

1. Load all account configs from `.env.account.*` files
2. Fetch public "What's Hot" feed (unauthenticated)
3. For each account:
   - Login via password session
   - Fetch personalized "What's Hot" feed
   - Log feed data to `feed-{handle}.jsonl`
   - Select target post(s) and send signals using one of three methods:
     - **Phase 2: LLM-based strategy** (if `BOT_SIGNAL_STRATEGY` is set):
       - Uses Claude Haiku via Bedrock SDK to analyze all posts
       - Selects most/least aligned post(s) based on `BOT_PREFERENCE`
       - Sends signal(s) according to strategy: `requestMore`, `requestLess`, or `both`
     - **Phase 1: Pattern matching** (if only `BOT_SIGNAL` is set):
       - Finds first post matching hardcoded `feedContext` pattern
       - Sends the configured signal
     - **Control** (neither configured):
       - No signals sent, observation only
   - Log interaction(s) to `interaction-{handle}.jsonl`

**Key modules:**

- `src/api.ts` - ATProto operations: `login()`, `getFeed()`, `sendInteraction()`
- `src/config.ts` - Account loading, `SignalStrategy` type definition, and Winston logger creation
- `src/constants.ts` - Known interaction signals and feed URIs
- `src/util.ts` - Post selection functions:
  - `findTargetPost()` - Phase 1: Locate posts by feedContext pattern matching
  - `findTargetPostByPreference()` - Phase 1: Use LLM to find most relevant post (legacy)
  - `findTargetPostsByPreferenceAndStrategy()` - Phase 2: Use LLM with signal strategy
- `src/llm.ts` - Claude LLM integration via Bedrock SDK:
  - `findMostRelevantPost()` - Phase 1: Returns single post index
  - `findPostsByStrategy()` - Phase 2: Returns recommendations array with reasoning
  - `LLMRecommendation` interface: `{postIndex, postUri, signal, reasoning}`
- `src/index.ts` - Main orchestration loop with Phase 1/Phase 2 routing logic
- `src/lexicons/` - ATProto lexicon TypeScript type definitions (auto-generated from `lexicons.json`)

**Interaction signals:**
All known signals are defined in `KNOWN_SIGNALS` constant. These include:

- Feed preference signals: `requestLess`, `requestMore`
- Clickthrough signals: `clickthroughItem`, `clickthroughAuthor`, `clickthroughReposter`, `clickthroughEmbed`
- Interaction signals: `interactionSeen`, `interactionLike`, `interactionRepost`, `interactionReply`, `interactionQuote`, `interactionShare`

**Feed URI:**
The bot fetches from `WHATS_HOT_URI` (Bluesky's "What's Hot" feed). To test with different feeds, modify this constant.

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

**Method:**

- 13 bot accounts (1 control + 12 experimental)
- Each experimental account sends a specific signal type to posts matching feedContext `t-pets-blip2`
- Feed refreshes every 30 minutes for 3-5 days
- Observes changes in feed composition, feedContext distribution, and post reappearance behavior

**Results:** See `data/test-all-12-known-signal-types/README.md` for comprehensive findings including:

- 6 signals produce strong personalization (53-54% cluster dominance)
- `requestLess` removes entire feedContexts after single signal
- 4 signals prevent post reappearance (act as read receipts)
- `interactionSeen` and `clickthroughReposter` have no observable effect

### Phase 2: Automated Preference-Aligned Steering

**Objective:** Test whether LLM-based systems can identify preference-aligned content and steer feeds by sending appropriate signals.

**Method:**

- 13 bot accounts (1 control + 12 experimental)
- 4 user preferences × 3 signal strategies
  - Preferences from El Malki et al. (2026, CHI) covering diverse content goals
  - Strategies: `requestMore` (promotion), `requestLess` (suppression), `both` (combined)
- Claude Haiku analyzes all 30 posts per feed refresh
- Selects most/least aligned post(s) based on stated preference
- Sends targeted signals according to strategy

**Implementation:** See `PHASE2_SETUP.md` for setup guide and technical details.

## Data Directory

The `data/` directory contains experimental results in timestamped subdirectories (format: `YYYY-MM-DDTHH-MMZ_description`). Each experiment directory typically includes:

- Feed and interaction JSONL logs
- README.md describing the experiment
- Plots visualizing feed composition over time

## Data Analysis Workflow

Experiment data is analyzed using Python scripts (requires Python 3.12+). These scripts use inline dependency declarations via PEP 723 script metadata. Typical analysis workflow:

1. **Extract structured data from JSONL logs:**

   ```bash
   uv run get-timestamp-uri-feedContext-from-jsonl.py feed-{handle}.jsonl > output.tsv
   ```

   Produces TSV with columns: `timestamp`, `postUri`, `feedContext`

2. **Analyze feedContext occurrences:**

   ```bash
   uv run get-first-feedContext-occurence.py output.tsv
   ```

   Identifies when each feedContext first appeared in the feed

3. **Visualize feed composition over time:**

   ```bash
   uv run plot-stackplot-from-tsv.py output.tsv
   ```

   Generates stacked area plots showing how feedContext distributions change

4. **Check post reappearance behavior:**
   ```bash
   uv run check-if-posts-interacted-before-ever-reappeared.py feed-{handle}.jsonl interaction-{handle}.jsonl
   ```
   Determines whether interacted posts reappear in subsequent feeds

Scripts use `matplotlib` and `pandas` for visualization. `uv run` automatically handles dependencies declared in PEP 723 script metadata.

## Scheduled Execution

The bot is designed to run via cron. Example crontab entry:

```crontab
PATH=/your/path/here
*/30 * * * * cd /path/to/timoneer && pnpm start >> "./cron.log" 2>&1
```

Ensure the cron service is running (e.g., `systemctl status cronie` on systemd systems).
