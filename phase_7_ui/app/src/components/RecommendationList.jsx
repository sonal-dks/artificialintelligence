import RecommendationCard from './RecommendationCard'
import LoadingSkeleton from './LoadingSkeleton'
import './RecommendationList.css'

export default function RecommendationList({ recommendations, metadata, loading }) {
  if (loading) {
    return (
      <section className="rec-section">
        <div className="rec-section-header">
          <h2>Recommendations</h2>
        </div>
        <LoadingSkeleton count={5} />
      </section>
    )
  }

  if (!recommendations?.length) {
    if (metadata?.fallback_reason === 'no_candidates') {
      return (
        <section className="rec-section">
          <div className="rec-empty">
            <p className="rec-empty-title">No restaurants found</p>
            <p className="rec-empty-text">Try widening your filters — location, cuisines, or price range.</p>
          </div>
        </section>
      )
    }
    if (metadata && Object.keys(metadata).length > 0) {
      return (
        <section className="rec-section">
          <div className="rec-empty">
            <p className="rec-empty-title">No recommendations yet</p>
            <p className="rec-empty-text">Submit your preferences above to get started.</p>
          </div>
        </section>
      )
    }
    return null
  }

  const summary = metadata?.query_location
    ? `Showing ${metadata.returned_count} for ${metadata.query_location}${metadata.llm_used ? ' · AI-ranked' : ''}`
    : null

  return (
    <section className="rec-section">
      <div className="rec-section-header">
        <h2>Recommendations</h2>
        {summary && <p className="rec-summary">{summary}</p>}
        {metadata?.llm_used === false && metadata?.returned_count > 0 && (
          <div className="llm-fallback-banner">
            Using deterministic ranking (AI unavailable)
          </div>
        )}
      </div>
      <div className="rec-grid">
        {recommendations.map((rec, i) => (
          <RecommendationCard key={i} recommendation={rec} rank={i + 1} />
        ))}
      </div>
    </section>
  )
}
