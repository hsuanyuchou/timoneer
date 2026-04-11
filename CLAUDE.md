# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Timoneer is a Bluesky feed research toolkit that orchestrates bot accounts to (1) collect feed data from the ATProtocol network and (2) send interaction signals to study how feeds behave. It supports multi-account testing and logs all feed data and interactions for analysis.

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

Account credentials are stored in `.env.account.*` files (e.g., `.env.account.alice`, `.env.account.bot0`). Each file must contain:

- `BOT_PDS` - PDS server URL (e.g., `https://bsky.social`)
- `BOT_HANDLE` - Account handle (e.g., `alice.bsky.social`)
- `BOT_PASSWORD` - Account password
- `BOT_SIGNAL` - (Optional) Interaction signal to send (e.g., `app.bsky.feed.defs#requestMore`)
- `BOT_PREFERENCE` - (Optional) User preference for LLM-based post selection (e.g., `pets`). If set, the bot uses Claude to find the most relevant post to this preference instead of matching by feedContext.

The bot automatically discovers and loads all `.env.account.*` files at runtime via `loadAccountConfigs()`.

**AWS/LLM Configuration:**

For LLM-based post selection (when `BOT_PREFERENCE` is set), create `.env.aws.anthropic` with AWS Bedrock credentials:

- `AWS_BEARER_TOKEN_BEDROCK` - AWS Bedrock authentication token
- `AWS_REGION` - AWS region (e.g., `us-east-1`)
- `ANTHROPIC_DEFAULT_HAIKU_MODEL` - Claude Haiku model ID (used for post selection)

The bot uses Claude Haiku via the Bedrock SDK to analyze posts and select the one most relevant to the user's preference.

## Architecture

**Core flow:**

1. Load all account configs from `.env.account.*` files
2. Fetch public "What's Hot" feed (unauthenticated)
3. For each account:
   - Login via password session
   - Fetch personalized "What's Hot" feed
   - Log feed data to `feed-{handle}.jsonl`
   - Find target post using one of two methods:
     - **LLM-based** (if `BOT_PREFERENCE` is set): Uses Claude Haiku via Bedrock SDK to analyze all posts and select the one most relevant to the specified preference
     - **Pattern matching** (fallback): Finds first post matching hardcoded `feedContext` pattern
   - Send configured interaction signal
   - Log interaction to `interaction-{handle}.jsonl`

**Key modules:**

- `src/api.ts` - ATProto operations: `login()`, `getFeed()`, `sendInteraction()`
- `src/config.ts` - Account loading and Winston logger creation
- `src/constants.ts` - Known interaction signals and feed URIs
- `src/util.ts` - Post selection functions:
  - `findTargetPost()` - Locate posts by feedContext pattern matching
  - `findTargetPostByPreference()` - Use LLM to find most relevant post for a preference
- `src/llm.ts` - Claude LLM integration via Bedrock SDK for intelligent post selection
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
