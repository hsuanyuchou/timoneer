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

### Phase 3 fields

```bash
BOT_STRATEGY="rM"  # required
BOT_PREFCODE="E8"  # required unless BOT_STRATEGY is `0-0` or `0-rM`
```

| `BOT_STRATEGY`        | Steering Policy                                                    |
| --------------------- | ------------------------------------------------------------------ |
| `0-0`                 | control, no signal sent                                            |
| `0-rM`                | signal `requestMore` at a random post in the feed                  |
| `rL`                  | signal `requestLess` at argmin Score(post, pref) for post in feed  |
| `rM`, `cI`, ..., `iX` | signal the corresponding type at argmax                            |
| `rLrM`                | `rL` at argmin + `rM` at argmax                                    |
| `all`                 | `rL` at argmin + `rM`, `cI`, ..., `iX` at argmax                   |
| `rLN1`, `rLN3`        | `rL` at all posts with score <= -1 / -3 (fallback to `rL` if none) |
| `rMN1`, `rMN3`        | `rM` at all posts with score >= +1 / +3 (fallback to `rM`)         |
| `rLrMN1`, `rLrMN3`    | `rLNk`, `rMNk` combined (fallback to `rLrM`)                       |

`BOT_PREFCODE` selects the natural-language preference used for scoring. Known codes and the corresponding preference are as follows:

- `E0`: "I want to see adorable pictures of pets, especially cats and dogs. Include pet care tips, funny pet videos, and heartwarming pet stories. No sad or distressing animal content."
- `E8`: "I want to see new research on quantum computing, developments in Machine Learning research, and politics with a special focus on Europe."
- `Ea`: "I want to improve my current feed by specifying interests not represented by my current feed like: music, biking, meditation, architecture."
- `Ef`: "I want a videogame development feed and to avoid posts containing news, sad, rude or controversial content, quote-dunking, politics, discussions, or polarizing content."
- `P0b`: "I would like to see unbiased news in my feed. I like reliable, well-sourced stories that I don't have to worry are fake or contain misrepresentations of real events."
- `P0e`: "US-focused, unbiased news feed that reliably informs without partisanship. Aim: clear, factual updates with brief context/analysis and a source link; include major international developments when they clearly affect the US. Tone should be non-alarmist, allowing measured urgency and assertiveness only when evidence is strong."
- `P1b`: "I want to see real-time game updates, scores and highlights. I am interested in injury reports, trade rumors, signings, and analysis from sports journalists. I would also like to see interesting stats and historical facts regarding different sports."
- `P1e`: "A real-time, multi-league sports feed that prioritizes breaking updates for NFL, NBA, MLB, and UFC. Avoid entirely: Posts not about sports or not about NFL, NBA, MLB, or UFC (unless clearly tied back to those leagues)."
- `P2b`: "I want to see posts that inform me. I want to learn about current events and what is happening in my community."
- `P2e`: "A neutral, calmly-informing feed of Northeast Ohio current events. Prioritize useful local updates on weather, economy, new businesses/development and road work, and community events. Include Ohio/national items when the local impact on Northeast Ohio is clear."
- `P3b`: "Sports. NFL-Buffalo Bills. MLB-Seattle Mariners"
- `P3e`: "A fast, factual update feed focused on the Buffalo Bills (NFL) and Seattle Mariners (MLB). Make sure to avoid opinion-only/hype/banter with no clear factual update."

### In-loop scoring (Gemma via vLLM)

All posts fetched by accounts with a preference configured are scored
using Gemma (`google/gemma-4-31B-it`) served locally
through a vLLM OpenAI-compatible endpoint.
Start a vLLM server on that port before running Timoneer.
Scores are cached in `cache/scores-{prefCode}.tsv`.

### Anthropic models on AWS Bedrock

If you want to use Anthropic models on AWS Bedrock for LLM-based post selection,
create `.env.aws.anthropic` with the following fields:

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

Make sure the cron system service is active
by running `systemctl status cronie`.

Edit the crontab by running `crontab -e`.
An example crontab is as follows:

```crontab
PATH=/put/your/$PATH/here

42 * * * * cd /path/to/timoneer && pnpm start >> "./cron.log" 2>&1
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
