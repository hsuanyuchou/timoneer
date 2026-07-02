import OpenAI from 'openai'

import * as app from './lexicons/app'
import {
  KNOWN_PREFERENCES,
  PreferenceCode,
  Score,
  RATING_TO_SCORE,
} from './constants'
import { parseJsonFromMarkdown } from './llm-bedrock'
import { logLlmResponse } from './logging'
import { promptForLikert } from './prompts'
import { summarizePostView } from './summary'

const GEMMA_MODEL = 'google/gemma-4-31B-it'

const gemma = new OpenAI({
  baseURL: 'http://localhost:8000/v1',
  apiKey: 'EMPTY',
})

function parseScoreResponse(responseText: string): Score {
  const parsed = parseJsonFromMarkdown(responseText)
  const rating = String(parsed.rating ?? '')
    .trim()
    .toLowerCase()
  const score = RATING_TO_SCORE[rating]

  if (score === undefined) {
    throw new Error(
      `Unrecognized rating in response: ${JSON.stringify(parsed)}`,
    )
  }

  return score
}

export async function scorePostByPreference(
  post: app.bsky.feed.defs.$defs.PostView,
  prefCode: PreferenceCode,
  handle: string,
): Promise<Score> {
  const { summary, imageUrls } = summarizePostView(post)
  const prompt = promptForLikert(
    KNOWN_PREFERENCES[prefCode],
    JSON.stringify(summary),
    imageUrls.length,
  )

  const content: OpenAI.Chat.Completions.ChatCompletionContentPart[] = [
    ...imageUrls.map(
      (url) => ({ type: 'image_url', image_url: { url } }) as const,
    ),
    { type: 'text', text: prompt },
  ]

  const completion = await gemma.chat.completions.create({
    model: GEMMA_MODEL,
    messages: [{ role: 'user', content }],
    max_tokens: 512,
    seed: 42,
    temperature: 1.0,
    top_p: 0.95,
    ...({ top_k: 64 } as object),
  })

  logLlmResponse({ uri: post.uri, imageUrls, prompt, completion }, handle)

  const responseText = completion.choices[0]?.message?.content || ''
  return parseScoreResponse(responseText)
}
