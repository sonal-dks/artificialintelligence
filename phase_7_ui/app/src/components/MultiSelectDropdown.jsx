import { useState, useRef, useEffect } from 'react'
import './MultiSelectDropdown.css'

export default function MultiSelectDropdown({ label, value = [], options, onChange, placeholder = 'Select cuisines' }) {
  const [open, setOpen] = useState(false)
  const containerRef = useRef(null)

  const toggle = (opt) => {
    const next = value.includes(opt)
      ? value.filter((v) => v !== opt)
      : [...value, opt]
    onChange(next)
  }

  useEffect(() => {
    function handleClickOutside(e) {
      if (containerRef.current && !containerRef.current.contains(e.target)) {
        setOpen(false)
      }
    }
    document.addEventListener('click', handleClickOutside)
    return () => document.removeEventListener('click', handleClickOutside)
  }, [])

  const display = value.length ? `${value.length} selected` : placeholder

  return (
    <div ref={containerRef} className="multi-select">
      {label && <label className="filter-label">{label}</label>}
      <div
        className="multi-trigger"
        onClick={() => setOpen(!open)}
        role="button"
        aria-expanded={open}
      >
        <span className={value.length ? 'value' : 'placeholder'}>{display}</span>
        <span className="chevron">{open ? '▲' : '▼'}</span>
      </div>
      {open && (
        <div className="multi-panel">
          <ul className="multi-list">
            {options.map((opt) => (
              <li key={opt} className="multi-item">
                <label>
                  <input
                    type="checkbox"
                    checked={value.includes(opt)}
                    onChange={() => toggle(opt)}
                  />
                  <span>{opt}</span>
                </label>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}
