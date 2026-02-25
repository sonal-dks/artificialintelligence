import './FilterDropdown.css'

export default function FilterDropdown({ label, value, options, onChange, placeholder = 'Any' }) {
  return (
    <div className="filter-dropdown">
      {label && <label className="filter-label">{label}</label>}
      <select
        className="filter-select"
        value={value}
        onChange={(e) => onChange(e.target.value)}
      >
        <option value="">{placeholder}</option>
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
    </div>
  )
}
