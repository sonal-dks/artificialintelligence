import { useState } from 'react'
import LocationDropdown from './LocationDropdown'
import FilterDropdown from './FilterDropdown'
import MultiSelectDropdown from './MultiSelectDropdown'
import {
  PRICE_OPTIONS,
  RATING_OPTIONS,
  DISTANCE_OPTIONS,
  DIETARY_OPTIONS,
  OCCASION_OPTIONS
} from '../constants'
import './FilterPanel.css'

export default function FilterPanel({
  location,
  setLocation,
  cuisines,
  setCuisines,
  priceValue,
  setPriceValue,
  ratingValue,
  setRatingValue,
  distanceValue,
  setDistanceValue,
  dietaryValue,
  setDietaryValue,
  occasionValue,
  setOccasionValue,
  freeText,
  setFreeText,
  locationOptions,
  cuisineOptions,
  locationError,
  onSubmit,
  loading
}) {
  const priceOpt = PRICE_OPTIONS.find((o) => o.value === priceValue)
  const ratingOpt = RATING_OPTIONS.find((o) => o.value === ratingValue)
  const distanceOpt = DISTANCE_OPTIONS.find((o) => String(o.value) === String(distanceValue))
  const dietaryOpt = DIETARY_OPTIONS.find((o) => o.value === dietaryValue)

  const buildPayload = () => {
    const payload = { location: location?.trim() || undefined }
    if (cuisines?.length) payload.cuisines = cuisines
    if (priceOpt?.min_price != null) payload.min_price = priceOpt.min_price
    if (priceOpt?.max_price != null) payload.max_price = priceOpt.max_price
    if (ratingOpt?.value) payload.min_rating = parseFloat(ratingOpt.value)
    if (distanceOpt?.value) payload.max_distance_km = Number(distanceOpt.value)
    if (dietaryValue === 'vegetarian') payload.vegetarian_only = true
    if (dietaryValue === 'vegan' || dietaryValue === 'halal') {
      payload.free_text = [freeText?.trim(), `${dietaryValue} options`].filter(Boolean).join('. ')
    } else if (freeText?.trim()) {
      payload.free_text = freeText.trim()
    }
    if (occasionValue) payload.occasion = occasionValue
    return payload
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!location?.trim()) return
    onSubmit(buildPayload())
  }

  const isValid = Boolean(location?.trim())

  return (
    <div className="filter-panel">
      <h2 className="filter-panel-title">Filters</h2>
      <form onSubmit={handleSubmit} className="filter-form">
        <div className="filter-row filter-location">
          <LocationDropdown
            value={location}
            options={locationOptions}
            onChange={setLocation}
            placeholder="Select location"
            error={locationError}
          />
        </div>

        <div className="filter-row filter-grid">
          <MultiSelectDropdown
            label="🍽 Cuisine"
            value={cuisines}
            options={cuisineOptions}
            onChange={setCuisines}
            placeholder="Any"
          />
          <FilterDropdown
            label="💰 Price Range"
            value={priceValue}
            options={PRICE_OPTIONS.filter((o) => o.value)}
            onChange={setPriceValue}
            placeholder="Any"
          />
          <FilterDropdown
            label="⭐ Min Rating"
            value={ratingValue}
            options={RATING_OPTIONS.filter((o) => o.value)}
            onChange={setRatingValue}
            placeholder="Any"
          />
          <FilterDropdown
            label="📏 Distance"
            value={String(distanceValue)}
            options={DISTANCE_OPTIONS.filter((o) => o.value)}
            onChange={(v) => setDistanceValue(v ? Number(v) : '')}
            placeholder="Any"
          />
          <FilterDropdown
            label="🌿 Dietary"
            value={dietaryValue}
            options={DIETARY_OPTIONS.filter((o) => o.value)}
            onChange={setDietaryValue}
            placeholder="None"
          />
          <FilterDropdown
            label="🎉 Occasion"
            value={occasionValue}
            options={OCCASION_OPTIONS.filter((o) => o.value)}
            onChange={setOccasionValue}
            placeholder="Any"
          />
        </div>

        <div className="filter-row">
          <label className="filter-label">🧠 Free-text preference (optional)</label>
          <textarea
            className="filter-textarea"
            value={freeText}
            onChange={(e) => setFreeText(e.target.value)}
            placeholder="e.g. cozy, good for groups"
            rows={2}
          />
        </div>

        <button
          type="submit"
          className="btn-primary"
          disabled={!isValid || loading}
        >
          {loading ? 'Finding...' : 'Find Restaurants'}
        </button>
      </form>
    </div>
  )
}
