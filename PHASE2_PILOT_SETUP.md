# Phase 2 Setup Guide

## Implementation Summary

The Phase 2 LLM-based feed steering system has been implemented. The system uses Claude Haiku via AWS Bedrock to analyze posts and select targets based on user preferences and signal strategies.

## Files Created

### Environment Configuration Files (13 accounts)

All `.env.account.*` files have been created with the following structure:

- **`.env.account.control`** - Control account (no signals)
- **`.env.account.p4-requestMore`** - P4 preference, requestMore strategy
- **`.env.account.p4-requestLess`** - P4 preference, requestLess strategy
- **`.env.account.p4-both`** - P4 preference, both signals strategy
- **`.env.account.p7-*`** - P7 preference (film festival news) with 3 strategies
- **`.env.account.p8-*`** - P8 preference (adorable pets) with 3 strategies
- **`.env.account.p15-*`** - P15 preference (avoid controversial content) with 3 strategies

### User Preferences (from El Malki et al. 2026. CHI.)

- **P4**: "I want my chronological following timeline without any US mention."
- **P7**: "I want to see film festival news, film critics, artists' sharing their experiences or new releases, experimental / AI films."
- **P8**: "I want to see adorable pictures of pets, especially cats and dogs. Include pet care tips, funny pet videos, and heartwarming pet stories. No sad or distressing animal content."
- **P15**: "I want to avoid posts containing news, sad, rude or controversial content, quote-dunking, politics, discussions, or polarizing content."

### Signal Strategies

1. **No strategy** - Control account, `BOT_SIGNAL_STRATEGY` not configured (account only observes)
2. **`requestMore`** - LLM finds most aligned post, sends `requestMore`
3. **`requestLess`** - LLM finds least aligned post, sends `requestLess`
4. **`both`** - LLM finds both most and least aligned posts, sends both signals

## Code Changes

### Modified Files

1. **`src/config.ts`**
   - Added `SignalStrategy` type: `'requestMore' | 'requestLess' | 'both'`
   - Updated `AccountConfig` interface to include optional `signalStrategy`
   - Config loader now reads `BOT_SIGNAL_STRATEGY` from env files (undefined for control accounts)

2. **`src/llm.ts`**
   - Added `LLMRecommendation` interface
   - Added `findPostsByStrategy()` function supporting all three strategies
   - Returns structured recommendations with reasoning

3. **`src/util.ts`**
   - Added `findTargetPostsByPreferenceAndStrategy()` function
   - Wraps LLM calls and logs recommendations

4. **`src/index.ts`**
   - Updated main loop to detect signal strategy
   - Phase 2 path: Uses new LLM-based strategy selection
   - Phase 1 path: Maintains backward compatibility for old experiments
   - Enhanced logging with strategy, preference, and reasoning

## Next Steps: Account Creation & Deployment

### 1. Create 13 Bluesky Accounts

Create 13 new Bluesky accounts with handles like:

- `phase2-control.bsky.social`
- `phase2-p4-requestmore.bsky.social`
- `phase2-p4-requestless.bsky.social`
- `phase2-p4-both.bsky.social`
- (and so on for p7, p8, p15...)

### 2. Update Environment Files

For each `.env.account.*` file, replace:

```bash
BOT_HANDLE=REPLACE_WITH_ACTUAL_HANDLE
BOT_PASSWORD=REPLACE_WITH_ACTUAL_PASSWORD
```

With the actual credentials.

### 3. Verify AWS Bedrock Configuration

Ensure `.env.aws.anthropic` exists with:

```bash
AWS_BEARER_TOKEN_BEDROCK=your_token
AWS_REGION=us-east-1
ANTHROPIC_DEFAULT_HAIKU_MODEL=us.anthropic.claude-haiku-4-5-20251001-v1:0
```

### 4. Test Locally

Run a test with one or two accounts first:

```bash
pnpm start
```

Check:

- Feed logs created: `feed-{handle}.jsonl`
- Interaction logs created: `interaction-{handle}.jsonl`
- LLM responses appear in console output
- Signals are sent successfully

### 5. Deploy to Cron

Once verified, deploy to cron with the existing 30-minute schedule:

```crontab
*/30 * * * * cd /path/to/timoneer && pnpm start >> "./cron.log" 2>&1
```

### 6. Monitor & Collect Data

Run the experiment for 3-5 days (similar to Phase 1). Monitor:

- Cron logs for errors
- LLM API costs (estimated $2-5/day)
- Feed composition changes
- Signal success rates

## Data Analysis

After data collection, use the existing analysis scripts:

```bash
# Extract data
uv run get-timestamp-uri-feedContext-from-jsonl.py feed-{handle}.jsonl > output.tsv

# Analyze and visualize
uv run plot-stackplot-from-tsv.py output.tsv
uv run check-if-posts-interacted-before-ever-reappeared.py feed-{handle}.jsonl interaction-{handle}.jsonl
```

## Logging Schema

Interaction logs now include Phase 2 metadata:

```json
{
  "timestamp": "2026-04-13T10:30:00.000Z",
  "event": "app.bsky.feed.defs#requestMore",
  "feedContext": "t-pets-blip2",
  "item": "at://did:plc:xyz/app.bsky.feed.post/abc123",
  "reqId": "1234567890",
  "strategy": "requestMore",
  "preference": "I want to see adorable pictures of pets...",
  "reasoning": "This post features a cute dog photo with care tips, directly aligned with the preference.",
  "postIndex": 7
}
```

## Expected Outcomes

Based on Phase 1 findings:

- **`requestMore`** accounts should develop strong personalization (4-36 clusters, target content increases)
- **`requestLess`** accounts should suppress target content (negative personalization)
- **`both`** accounts should show the strongest personalization effect (both promotion and suppression)
- Control account should maintain baseline feed composition

## Cost Estimate

- **13 accounts** × **48 refreshes/day** × **~30 posts** = ~18,720 posts/day
- **Claude Haiku** via Bedrock: ~$0.25/M input tokens, ~$1.25/M output tokens
- **Estimated cost**: $2-5/day for 5-day experiment = **$10-25 total**
