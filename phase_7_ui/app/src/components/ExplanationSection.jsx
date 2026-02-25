import './ExplanationSection.css'

/**
 * Parses explanation text for structured reasoning chips.
 * Returns chips like "Matches your cuisine", "Within budget", etc.
 */
function parseExplanationChips(explanation, explanationSource) {
  const chips = []
  if (!explanation) return chips
  const lower = String(explanation).toLowerCase()
  if (lower.includes('cuisine') || lower.includes('matches')) chips.push('Matches your cuisine')
  if (lower.includes('budget') || lower.includes('price') || lower.includes('affordable')) chips.push('Within budget')
  if (lower.includes('rating') || lower.includes('highly rated') || lower.includes('rated')) chips.push('Highly rated')
  if (lower.includes('location') || lower.includes('near') || lower.includes('area')) chips.push('Near your location')
  if (chips.length === 0) chips.push('Recommended for you')
  return chips
}

export default function ExplanationSection({ explanation, explanationSource }) {
  const chips = parseExplanationChips(explanation, explanationSource)

  return (
    <div className="explanation-section">
      {chips.length > 0 && (
        <div className="explanation-chips">
          {chips.map((chip) => (
            <span key={chip} className="chip">{chip}</span>
          ))}
        </div>
      )}
      {explanation && (
        <p className="explanation-text">
          {explanation}
          {explanationSource === 'llm' && (
            <span className="ai-badge">AI</span>
          )}
        </p>
      )}
    </div>
  )
}
