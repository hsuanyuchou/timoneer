# When Bluesky Web App Sends Each Interaction Type

This document explains when each interaction type is sent to feed generators, based on analysis of `src/state/feed-feedback.tsx` (8446efb) in the `bluesky-social/social-app` codebase.

## Overview of the System

The feed feedback system:

1. Collects interactions in a queue as the user browses
2. Throttles sending to the feed generator (10 second batches)
3. Flushes remaining interactions when the app goes to background
4. Only sends interactions that are "allowed" for that feed type

## Allowed Interactions for Discover and Third-Party Feeds

| Interaction            | Discover | Third-Party | Trigger                       |
| ---------------------- | -------- | ----------- | ----------------------------- |
| `requestLess`          | ✅       | ✅          | Click "show less like this"\* |
| `requestMore`          | ✅       | ✅          | Click "show more like this"\* |
| `clickthroughItem`     | ✅       | ❌          | Click post content            |
| `clickthroughAuthor`   | ✅       | ❌          | Click author profile          |
| `clickthroughReposter` | ✅       | ❌          | Click reposter                |
| `clickthroughEmbed`    | ✅       | ❌          | Click embedded content        |
| `interactionSeen`      | ✅       | ✅          | Post scrolled into view       |
| `interactionLike`      | ✅       | ✅          | User likes post               |
| `interactionRepost`    | ✅       | ✅          | User reposts post             |
| `interactionReply`     | ✅       | ✅          | User replies to post          |
| `interactionQuote`     | ✅       | ✅          | User quote-posts              |
| `interactionShare`     | ✅       | ❌          | Share outside app (not sent)  |

## Each Interaction Type Explained

### `request*`

#### `requestLess`

**When it's sent:** When user explicitly clicks "show less like this" on a post

**How it triggers:** Menu action handler calls `sendInteraction()` with:

```typescript
event: 'app.bsky.feed.defs#requestLess'
```

**Key details:**

- Explicit user intent signal
- User is directly telling the feed "reduce content like this"
- Allowed for both Discover and third-party feeds
- Very valuable negative feedback for feed algorithms
- Currently listed as supported

**Real-world note:** This feature is partially implemented for Discover but pending fuller implementation for third-party feeds (per issue #7285).

---

#### `requestMore`

**When it's sent:** When user explicitly clicks "show more like this" on a post

**How it triggers:** Menu action handler calls `sendInteraction()` with:

```typescript
event: 'app.bsky.feed.defs#requestMore'
```

**Key details:**

- Explicit user intent signal
- User is directly telling the feed "I want more content like this"
- Allowed for both Discover and third-party feeds
- High-value signal for feed algorithm tuning
- Currently listed in the code as supported

**Real-world note:** As of the GitHub issue #7285, this is intended to be implemented but may not yet be fully integrated in the UI for third-party feeds. It's in the allowed list but the UI menu might not show it yet for all feeds.

---

### `clickthrough*`

#### `clickthroughItem`

**When it's sent:** Never to third-party feeds - only to Discover

**Likely trigger:** User clicks directly on the post content area

**Privacy note:** Not sent to third-party to prevent detailed click tracking

---

#### `clickthroughAuthor` (NOT SENT TO THIRD-PARTY)

**When it's sent:** Never to third-party feeds - only to Discover

**Code evidence:**

```typescript
case 'app.bsky.feed.defs#clickthroughAuthor':
case 'app.bsky.feed.defs#clickthroughEmbed':
case 'app.bsky.feed.defs#clickthroughItem':
case 'app.bsky.feed.defs#clickthroughReposter': {
  stats.clickthroughCount++
  break
}
```

**Likely trigger:** User clicks on the author's profile from a post in the feed

**Privacy rationale:** These are NOT sent to third-party feeds because they indicate where the user navigates after seeing content - considered more sensitive than just "saw and interacted" signals.

---

#### `clickthroughReposter`

**When it's sent:** Never to third-party feeds - only to Discover

**Likely trigger:** User clicks on who reposted this item

**Privacy note:** Navigation metadata, not sent to third-party feeds

---

#### `clickthroughEmbed`

**When it's sent:** Never to third-party feeds - only to Discover

**Likely trigger:** User clicks on an embedded preview (link card, image gallery, etc.)

**Privacy note:** Blocked from third-party feeds to prevent tracking navigation patterns

---

### `interaction*`

#### `interactionSeen`

**When it's sent:** Automatically when a post item appears in the user's viewport as they scroll through the feed

**Code location:** The `onItemSeen` callback in feed-feedback.tsx

```typescript
const onItemSeen = useCallback(
  (feedItem: any) => {
    if (!enabled) return
    const items = getItemsForFeedback(feedItem)
    for (const { item: postItem, feedContext, reqId } of items) {
      if (!history.current.has(postItem)) {
        history.current.add(postItem)
        queue.current.add(
          toString({
            item: postItem.uri,
            event: 'app.bsky.feed.defs#interactionSeen',
            feedContext,
            reqId,
          }),
        )
        sendToFeed()
      }
    }
  },
  [enabled, sendToFeed],
)
```

**Key details:**

- Uses `WeakSet` to track which posts have already been reported as seen
- Only sent once per post (won't duplicate if you scroll back up)
- Triggered automatically by the list virtualization component
- `feedContext` and `reqId` are included to help feed generators track requests
- Essential for third-party feeds to know which items were actually viewed

---

#### `interactionLike`

**When it's sent:** When user likes a post

**How it triggers:** Some component (not shown in this file, likely in post action handlers) calls:

```typescript
sendInteraction({
  item: postUri,
  event: 'app.bsky.feed.defs#interactionLike',
})
```

**Key details:**

- Explicit user action (clicking like button)
- Obviously inferrable from the firehose by feed generators
- Allowed for both Discover and third-party feeds
- Sent to feed generator immediately via the throttled queue

---

#### `interactionRepost`

**When it's sent:** When user reposts (shares) a post

**How it triggers:** Repost action handler calls `sendInteraction()` with:

```typescript
event: 'app.bsky.feed.defs#interactionRepost'
```

**Key details:**

- Explicit user action (clicking repost button)
- Clearly visible on the firehose
- Allowed for both feed types
- Strong engagement signal

---

#### `interactionReply`

**When it's sent:** When user replies to a post in the feed

**How it triggers:** Reply action handler calls `sendInteraction()` with:

```typescript
event: 'app.bsky.feed.defs#interactionReply'
```

**Key details:**

- Explicit user action (replying to post)
- Very obvious from the firehose
- Allowed for both feed types
- Acts as engagement signal for feed generators

---

#### `interactionQuote`

**When it's sent:** When user quote-posts a post

**How it triggers:** Quote post action handler calls `sendInteraction()` with:

```typescript
event: 'app.bsky.feed.defs#interactionQuote'
```

**Key details:**

- Explicit user action (creating a quote post)
- Obviously public and on the firehose
- Allowed for both feed types
- Indicates the user created original content inspired by this post

---

#### `interactionShare` (NOT CURRENTLY SENT)

**When it's sent:** NEVER - This is blocked in the code

**Code evidence:**

```typescript
case 'app.bsky.feed.defs#interactionShare': {
  stats.engagedCount++
  break
}
```

While there's handling for it in stats aggregation, it's not in the allowed interactions list.

**Likely use case:** When user shares a post outside the app (to clipboard, email, etc.) - but this is NOT sent back to feed generators for privacy reasons.

---

## Implementation Details

### Batching and Throttling

Interactions are not sent immediately. Instead:

1. **Queuing:** Interactions are added to a Set-based queue (using string keys to deduplicate)
2. **Throttling:** Sends are throttled to 10-second intervals
   ```typescript
   const sendToFeed = useMemo(
     () =>
       throttle(sendToFeedNoDelay, 10e3, { leading: false, trailing: true }),
     [sendToFeedNoDelay],
   )
   ```
3. **Flushing on background:** When app goes to background, all queued interactions are sent immediately
   ```typescript
   useEffect(() => {
     if (!enabled) return
     const sub = AppState.addEventListener('change', (state) => {
       if (state === 'background') {
         sendToFeed.flush()
       }
     })
     return () => sub.remove()
   }, [enabled, sendToFeed])
   ```

### Deduplication

Interactions are deduplicated using a WeakSet to prevent sending the same event twice:

```typescript
const history = useRef<
  WeakSet<FeedPostSliceItem | AppBskyFeedDefs.Interaction>
>(new WeakSet())
```

This uses referential identity, so if the same post object appears twice in different contexts, it might be sent twice - but the same exact interaction object won't be sent twice.

### Analytics Aggregation

Interactions are also aggregated for analytics:

- `clickthroughCount` - All clickthrough types
- `engagedCount` - Likes, replies, reposts, quotes, shares
- `seenCount` - Seen interactions

These are flushed every 45 seconds with throttling.

## Feed Generator Configuration

For a feed to receive interactions, it must:

1. Have `acceptsInteractions: true` in its feed declaration record
2. Be either:
   - A Discover feed (in PROD_FEEDS or STAGING_FEEDS)
   - OR a third-party feed with the flag enabled

Example:

```json
{
  "displayName": "My Feed",
  "did": "did:web:example.com",
  "acceptsInteractions": true
}
```

When `sendInteractions` is called, it includes the feed's DID via a proxy header:

```typescript
agent.app.bsky.feed.sendInteractions(
  { interactions: interactionsToSend, feed: feed?.uri },
  {
    encoding: 'application/json',
    headers: {
      'atproto-proxy': `${proxyDid}#bsky_fg`,
    },
  },
)
```
