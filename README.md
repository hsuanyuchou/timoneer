# Agent Eno

## Prerequisites

- `node` (v24.14.1)
- `pnpm` (v10.32.1)

## Configurations

Copy `.env.example` to `.env.account.nickname`, and then replace the example PDS, username, and password with yours.

## Quickstart

```bash
$ pnpm install --prod
$ pnpm start
```

## Schedule jobs using `crontab`

Make sure the cron system service is running. E.g., `systemctl status cronie`.

Edit the crontab by running `crontab -e`. An example crontab is as follows:

```crontab
PATH=/put/your/$PATH/here

*/30 * * * * cd /path/to/agent-eno && pnpm start >> "./cron.log" 2>&1
```

## Development Guides

- `@atproto/lex` (v2.6.4): CLI tool for managing ATProto Lexicon schemas and generate TypeScript validators.

**Install a lexicon schema:**

```bash
$ lex install app.bsky.feed.getFeed
```

**Generate TypeScript files:**

```bash
$ lex build --importExt ""
```

The `--importExt ""` option generates extension-less import statements, which is required for ts-node compatibility.

**Note:** The generated lexicon files trigger TypeScript diagnostic code 2345 errors. These are suppressed using `--ignoreDiagnostics 2345` in the start script.
