import './PreferenceSummaryBar.css'

export default function PreferenceSummaryBar({ location, filters }) {
  const chips = []
  if (location) chips.push({ key: 'loc', label: location, icon: '📍' })
  if (filters.cuisines?.length) chips.push({ key: 'cui', label: filters.cuisines.join(', '), icon: '🍽' })
  if (filters.priceLabel) chips.push({ key: 'pri', label: filters.priceLabel, icon: '💰' })
  if (filters.ratingLabel) chips.push({ key: 'rat', label: filters.ratingLabel, icon: '⭐' })

  if (chips.length === 0) return null

  return (
    <div className="preference-summary">
      {chips.map((c) => (
        <span key={c.key} className="preference-chip">
          {c.icon} {c.label}
        </span>
      ))}
    </div>
  )
}
