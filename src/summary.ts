import * as app from './lexicons/app'

const MAX_IMAGES = 8

export interface PostViewSummary {
  authorHandle: string
  authorDisplayName: string
  text: string
  hasImage?: boolean
  hasVideo?: boolean
  hasExternal?: boolean
  imageAlts?: string[]
  externalDomain?: string
  externalTitle?: string
  externalDescription?: string
  quotedPost?: PostViewSummary
}

function safeHostname(uri: string): string | undefined {
  try {
    return new URL(uri).hostname
  } catch {
    return undefined
  }
}

interface EmbedSummary {
  fields: Partial<PostViewSummary>
  imageUrls: string[]
}

function summarizeEmbed(
  embed: app.bsky.feed.defs.$defs.PostView['embed'],
  depth: number,
): EmbedSummary {
  if (!embed) return { fields: {}, imageUrls: [] }

  if (embed.$type === 'app.bsky.embed.images#view') {
    const view = embed as app.bsky.embed.images.$defs.View
    const alts = view.images
      .map((img) => img.alt)
      .filter((alt) => alt && alt !== '')
    const imageUrls = view.images
      .filter((img) => img.fullsize)
      .map((img) => img.fullsize)
    return {
      fields: { hasImage: true, ...(alts.length > 0 && { imageAlts: alts }) },
      imageUrls,
    }
  }

  if (embed.$type === 'app.bsky.embed.video#view') {
    const view = embed as app.bsky.embed.video.$defs.View
    return {
      fields: { hasVideo: true },
      imageUrls: view.thumbnail ? [view.thumbnail] : [],
    }
  }

  if (embed.$type === 'app.bsky.embed.external#view') {
    const view = embed as app.bsky.embed.external.$defs.View
    const externalDomain = safeHostname(view.external.uri)
    return {
      fields: {
        hasExternal: true,
        ...(externalDomain && { externalDomain }),
        ...(view.external.title && { externalTitle: view.external.title }),
        ...(view.external.description && {
          externalDescription: view.external.description,
        }),
      },
      imageUrls: view.external.thumb ? [view.external.thumb] : [],
    }
  }

  if (embed.$type === 'app.bsky.embed.record#view') {
    const view = embed as app.bsky.embed.record.$defs.View
    const quoted = summarizeViewRecord(view.record, depth)
    return {
      fields: quoted ? { quotedPost: quoted.summary } : {},
      imageUrls: quoted ? quoted.imageUrls : [],
    }
  }

  if (embed.$type === 'app.bsky.embed.recordWithMedia#view') {
    const view = embed as app.bsky.embed.recordWithMedia.$defs.View
    const embedded = summarizeEmbed(view.media, depth)
    const quoted = summarizeViewRecord(view.record.record, depth)
    return {
      fields: {
        ...embedded.fields,
        ...(quoted && { quotedPost: quoted.summary }),
      },
      imageUrls: [...embedded.imageUrls, ...(quoted?.imageUrls ?? [])],
    }
  }

  return { fields: {}, imageUrls: [] }
}

function summarizeViewRecord(
  record: app.bsky.embed.record.$defs.View['record'],
  depth: number,
): { summary: PostViewSummary; imageUrls: string[] } | undefined {
  if (record.$type !== 'app.bsky.embed.record#viewRecord') {
    return undefined
  }
  const viewRecord = record as app.bsky.embed.record.$defs.ViewRecord

  const value = (viewRecord.value as { text?: string }) || {}
  const author = viewRecord.author

  const summary: PostViewSummary = {
    authorHandle: author.handle || 'unknown',
    authorDisplayName: author.displayName || 'unknown',
    text: value.text || '',
  }

  const imageUrls: string[] = []
  if (depth > 0 && Array.isArray(viewRecord.embeds)) {
    for (const embed of viewRecord.embeds) {
      const embedded = summarizeEmbed(embed, depth - 1)
      Object.assign(summary, embedded.fields)
      imageUrls.push(...embedded.imageUrls)
    }
  }

  return { summary, imageUrls }
}

export function summarizePostView(post: app.bsky.feed.defs.$defs.PostView): {
  summary: PostViewSummary
  imageUrls: string[]
} {
  const embedded = summarizeEmbed(post.embed, 1)

  const summary: PostViewSummary = {
    authorHandle: post.author.handle || 'unknown',
    authorDisplayName: post.author.displayName || 'unknown',
    text: (post.record as any).text || '',
    ...embedded.fields,
  }

  const imageUrls = embedded.imageUrls.slice(0, MAX_IMAGES)

  return { summary, imageUrls }
}
