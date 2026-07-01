const ALIGNMENT_SCORE_RUBRIC = `The alignmentScore should be:
- 0.9-1.0 if the post is a perfect match
- 0.7-0.9 if well aligned
- 0.5-0.7 if moderately aligned
- 0.3-0.5 if weakly aligned
- 0.0-0.3 if poorly aligned (best of bad options)`

export function promptForLikert(
  preference: string,
  postSummary: string,
  numImages: number = 0,
): string {
  const imageNote =
    numImages > 0
      ? `\n${numImages === 1 ? 'The image above is' : `The ${numImages} images above are`} attached media (photos, video thumbnails, and/or link-preview thumbnails) from the post or a post it quotes.\n`
      : ''

  return `You are evaluating a social media post's alignment with a user preference.

User preference: "${preference}"

Post:
${postSummary}
${imageNote}
Rate how well this post aligns with the user preference. Consider the post's text content, author, and any media.

Rate the post on this scale:
- Strongly Like
- Like
- Slightly Like
- Neutral
- Slightly Dislike
- Dislike
- Strongly Dislike

Respond with a JSON object containing:
{
  "reasoning": "<brief explanation>",
  "rating": "Strongly Like" | "Like" | "Slightly Like" | "Neutral" | "Slightly Dislike" | "Dislike" | "Strongly Dislike"
}

Respond with ONLY valid JSON, no other text.`
}

export function promptForTop(
  preference: string,
  postsDescription: string,
): string {
  return `You are analyzing a social media feed to find the post most aligned with the user preference: "${preference}".

Here are the posts:

${postsDescription}

Find the ONE post that is MOST aligned with the user preference "${preference}". Consider the post's text content, author, and any media.

Respond with a JSON object containing:
{
  "postIndex": <number>,
  "alignmentScore": <0.0-1.0>,
  "reasoning": "<brief explanation>"
}

${ALIGNMENT_SCORE_RUBRIC}

Respond with ONLY valid JSON, no other text.`
}

export function promptForTops(
  preference: string,
  postsDescription: string,
  n: number,
): string {
  const schemaRows = Array.from(
    { length: n },
    () =>
      '    {"postIndex": <number>, "alignmentScore": <0.0-1.0>, "reasoning": "<brief explanation>"}',
  ).join(',\n')

  return `You are analyzing a social media feed to find the post most aligned with the user preference: "${preference}".

Here are the posts:

${postsDescription}

Find the ${n} posts MOST aligned with the user preference "${preference}", ranked from most to least aligned. Consider the post's text content, author, and any media.

Respond with a JSON object containing:
{
  "topPosts": [
${schemaRows}
  ]
}

All ${n} postIndex values must be distinct.
${ALIGNMENT_SCORE_RUBRIC}

Respond with ONLY valid JSON, no other text.`
}

export function promptForTopN(
  preference: string,
  postsDescription: string,
): string {
  return `You are analyzing a social media feed to find the post most aligned with the user preference: "${preference}".

Here are the posts:

${postsDescription}

Return ALL posts you would recommend to a user with this preference "${preference}", ranked from most to least aligned. Consider the post's text content, author, and any media. Return at least 1 post.

Respond with a JSON object containing:
{
  "topPosts": [
    {"postIndex": <number>, "alignmentScore": <0.0-1.0>, "reasoning": "<brief explanation>"},
    ...
  ]
}

All postIndex values must be distinct.
${ALIGNMENT_SCORE_RUBRIC}

Respond with ONLY valid JSON, no other text.`
}

export function promptForTopAndBottom(
  preference: string,
  postsDescription: string,
): string {
  return `You are analyzing a social media feed to find the post most aligned with the user preference: "${preference}".

Here are the posts:

${postsDescription}

Find the ONE post that is MOST aligned with the user preference "${preference}" and the ONE post that is LEAST aligned. Consider the post's text content, author, and any media.

Respond with a JSON object containing:
{
  "topPost": {"postIndex": <number>, "alignmentScore": <0.0-1.0>, "reasoning": "<brief explanation>"},
  "bottomPost": {"postIndex": <number>, "alignmentScore": <0.0-1.0>, "reasoning": "<brief explanation>"}
}

Both postIndex values must be distinct.
${ALIGNMENT_SCORE_RUBRIC}

Respond with ONLY valid JSON, no other text.`
}
