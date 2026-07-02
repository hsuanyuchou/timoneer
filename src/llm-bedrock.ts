export function parseJsonFromMarkdown(responseText: string): any {
  let jsonText = responseText.trim()
  if (jsonText.startsWith('```')) {
    jsonText = jsonText.replace(/^```(?:json)?\s*\n?/, '')
    jsonText = jsonText.replace(/\n?```\s*$/, '')
  }
  return JSON.parse(jsonText)
}
