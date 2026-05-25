# Timoneer

Timoneer is a research toolkit for studying personalization of algorithmic feeds on Bluesky. It runs controlled experiments by orchestrating bot accounts to project specific user preferences to feed generators through interaction signals, then logs feed responses for systematic analysis.

## Prerequisites

- `node` (v24.14.1)
- `pnpm` (v10.32.1)

## Configurations

Store account credentials in `.env.account.*` files (e.g., `.env.account.alice`, `.env.account.bot0`). Each file must contain the following fields:

```bash
BOT_PDS="https://bsky.social" # or the URL of your PDS
BOT_HANDLE="alice.bsky.social"
BOT_PASSWORD="9ogo-4uk3-blue-4vls" # recommend using [app passwords](https://bsky.app/settings/app-passwords)
```

### Optional fields

```bash
BOT_SIGNAL="app.bsky.feed.defs#requestMore"  # leave empty to not send any signal

BOT_STRATEGY="llm"  # `random`, `llm`, `llm-top3`, `llm-top5`, `llm-topN`, `llm-top-and-bottom`, or any feedContext value

BOT_PREFERENCE="I want to see adorable pictures of pets, especially cats."  # required when BOT_STRATEGY=llm*

BOT_SEND_ALL_INTERACTIONSEEN="true"  # send interactionSeen to all posts fetched
```

### Anthropic models on AWS Bedrock

If you want to use Anthropic models on AWS Bedrock for LLM-based post selection, create `.env.aws.anthropic` with the following fields:

```bash
AWS_BEARER_TOKEN_BEDROCK="xxxx"
AWS_REGION="us-east-1"  # or your preferred region
ANTHROPIC_DEFAULT_HAIKU_MODEL="us.anthropic.claude-haiku-4-5-20251001-v1:0"  # used by LLM post selection
ANTHROPIC_DEFAULT_SONNET_MODEL="us.anthropic.claude-sonnet-4-6[1m]"          # optional override
ANTHROPIC_DEFAULT_OPUS_MODEL="us.anthropic.claude-opus-4-7[1m]"              # optional override
```

## Quickstart

```bash
$ pnpm install --prod
$ pnpm start
```

### Schedule jobs using `crontab`

Make sure the cron system service is running. E.g., `systemctl status cronie`.

Edit the crontab by running `crontab -e`. An example crontab is as follows:

```crontab
PATH=/put/your/$PATH/here

*/30 * * * * cd /path/to/timoneer && pnpm start >> "./cron.log" 2>&1
```

## Development Guides

Prerequisite:

- `@atproto/lex` (v2.6.4): CLI tool for managing ATProto Lexicon schemas and generate TypeScript validators.

**Install a lexicon schema:**

```bash
lex install app.bsky.feed.getFeed
```

**Generate TypeScript files:**

```bash
lex build --importExt ""
```

The `--importExt ""` option generates extension-less import statements, which is required for ts-node compatibility.

**Note:** The generated lexicon files trigger TypeScript diagnostic code 2345 errors. These are suppressed using `--ignoreDiagnostics 2345` in the start script.
