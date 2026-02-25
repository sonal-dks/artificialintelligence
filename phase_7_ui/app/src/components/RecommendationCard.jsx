import ExplanationSection from './ExplanationSection'
import './RecommendationCard.css'

function priceLabel(pr) {
  if (pr == null) return null
  const map = { 1: 'Budget', 2: 'Moderate', 3: 'Premium', 4: 'Premium' }
  return map[pr] || `₹×${pr}`
}

export default function RecommendationCard({ recommendation, rank }) {
  const {
    restaurant_name,
    location,
    rating,
    price_range,
    cuisine,
    explanation,
    explanation_source
  } = recommendation

  return (
    <article className="rec-card">
      <div className="rec-card-header">
        <div className="rec-card-title">
          <span className="rec-rank">#{rank}</span>
          <h3 className="rec-name">{restaurant_name}</h3>
        </div>
        <div className="rec-badges">
          {rating != null && (
            <span className="badge rating">
              ★ {Number(rating).toFixed(1)}
            </span>
          )}
          {price_range != null && (
            <span className="badge price">{priceLabel(price_range)}</span>
          )}
        </div>
      </div>
      {location && <p className="rec-location">📍 {location}</p>}
      {cuisine && (
        <div className="rec-cuisines">
          {String(cuisine)
            .split(/[,;]/)
            .map((c) => c.trim())
            .filter(Boolean)
            .slice(0, 5)
            .map((c) => (
              <span key={c} className="cuisine-tag">{c}</span>
            ))}
        </div>
      )}
      <ExplanationSection explanation={explanation} explanationSource={explanation_source} />
    </article>
  )
}
