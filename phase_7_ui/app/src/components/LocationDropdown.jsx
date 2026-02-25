import { useState, useRef, useEffect } from 'react'
import './LocationDropdown.css'

export default function LocationDropdown({ value, options, onChange, placeholder = 'Select location', error }) {
  const [open, setOpen] = useState(false)
  const [search, setSearch] = useState('')
  const containerRef = useRef(null)

  const filtered = options.filter((opt) =>
    opt.toLowerCase().includes((search || '').toLowerCase())
  )

  useEffect(() => {
    function handleClickOutside(e) {
      if (containerRef.current && !containerRef.current.contains(e.target)) {
        setOpen(false)
      }
    }
    document.addEventListener('click', handleClickOutside)
    return () => document.removeEventListener('click', handleClickOutside)
  }, [])

  return (
    <div ref={containerRef} className={`location-dropdown ${error ? 'has-error' : ''}`}>
      <label className="dropdown-label">📍 Location <span className="required">*</span></label>
      <div
        className="location-trigger"
        onClick={() => setOpen(!open)}
        role="combobox"
        aria-expanded={open}
        aria-haspopup="listbox"
      >
        <span className={value ? 'value' : 'placeholder'}>{value || placeholder}</span>
        <span className="chevron">{open ? '▲' : '▼'}</span>
      </div>
      {error && <span className="dropdown-error">{error}</span>}
      {open && (
        <div className="location-panel">
          <input
            type="text"
            className="location-search"
            placeholder="Search locations..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            autoFocus
            onClick={(e) => e.stopPropagation()}
          />
          <ul className="location-list" role="listbox">
            {filtered.length === 0 ? (
              <li className="location-item empty">No locations found</li>
            ) : (
              filtered.map((opt) => (
                <li
                  key={opt}
                  className={`location-item ${value === opt ? 'selected' : ''}`}
                  onClick={() => { onChange(opt); setOpen(false); setSearch(''); }}
                  role="option"
                  aria-selected={value === opt}
                >
                  {opt}
                </li>
              ))
            )}
          </ul>
        </div>
      )}
    </div>
  )
}
