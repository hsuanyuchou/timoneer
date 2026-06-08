# Phase 2.1.1: Personalization Decay

**Start:** 2026-06-08T04:39Z (first cron fire after Phase 2.1 final run at 2026-06-08T04:29Z)

**Feed request frequency:** Every 10 minutes (unchanged from Phase 2.1)

**Duration:** Open-ended; stop when decay curves plateau or reach control-group baseline. Expected: 2 weeks.

Phase 2.1.1 is the decay observation phase immediately following Phase 2.1. The same 100 bot accounts are reused with all targeted signals removed. The experiment observes how feeds evolve after signal cessation from a saturated personalized state (14 days of continuous Phase 2.1 signaling).

No new accounts are created. No LLM calls are made during this phase.

## Experimental Design

### Design Type

Within-subjects longitudinal observation. Same accounts as Phase 2.1; independent variable is time since signal cessation.

### Conditions

All 8 Phase 2.1 conditions carry over, but with signals stripped:

| Condition      | Phase 2.1 signals                                     | Phase 2.1.1 signals |
| :------------- | :---------------------------------------------------- | :------------------ |
| Control        | `iS` x 30                                             | `iS` x 30           |
| Random `rM`    | `iS` x 30 + `rM` x 1 (random)                         | `iS` x 30           |
| top1-no-seen   | `rM` x 1 (LLM top-1)                                  | --                  |
| top1           | `iS` x 30 + `rM` x 1 (LLM top-1)                      | `iS` x 30           |
| top-and-bottom | `iS` x 30 + `rM` x 1 (LLM top-1) + `rL` x 1 (LLM bot) | `iS` x 30           |
| top3           | `iS` x 30 + `rM` x3 (LLM top-3)                       | `iS` x 30           |
| top5           | `iS` x 30 + `rM` x5 (LLM top-5)                       | `iS` x 30           |
| topN           | `iS` x 30 + `rM` xN (LLM all)                         | `iS` x 30           |

**`iS` is retained** for all bots that had it in Phase 2.1. Rationale: Phase 1 confirmed zero personalization effect (R = -0.16, p = 0.90); retaining it models "user keeps browsing but stops expressing preferences" rather than complete disengagement, which is the more realistic and scientifically interesting decay scenario.

### Account Configuration

**Accounts:** Same 100 accounts as Phase 2.1.

**Env changes:**

Experimental bots -- remove `BOT_SIGNAL`, `BOT_STRATEGY`, `BOT_PREFERENCE` from all `bot-{8,a,f}-*` files:

```bash
for f in .env.account.bot-{8,a,f}-*; do
  sed -i '/^BOT_SIGNAL=/d; /^BOT_STRATEGY=/d; /^BOT_PREFERENCE=/d' "$f";
done
```

Random `rM` bots -- remove `BOT_SIGNAL` and `BOT_STRATEGY` from `bot-0-iSrM-\*` files:

```bash
for f in .env.account.bot-0-iSrM-*; do
  sed -i '/^BOT_SIGNAL=/d; /^BOT_STRATEGY=/d' "$f";
done
```
