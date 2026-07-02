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
