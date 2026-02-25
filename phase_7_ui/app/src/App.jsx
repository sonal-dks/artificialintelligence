import { useState, useEffect } from 'react'
import Navbar from './components/Navbar'
import FilterPanel from './components/FilterPanel'
import PreferenceSummaryBar from './components/PreferenceSummaryBar'
import RecommendationList from './components/RecommendationList'
import ErrorBanner from './components/ErrorBanner'
import { PRICE_OPTIONS, RATING_OPTIONS } from './constants'
import './App.css'

const API_BASE = import.meta.env.VITE_API_URL || '/api'

export default function App() {
  const [locations, setLocations] = useState([])
  const [cuisines, setCuisines] = useState([])
  const [location, setLocation] = useState('')
  const [cuisineSelection, setCuisineSelection] = useState([])
  const [priceValue, setPriceValue] = useState('')
  const [ratingValue, setRatingValue] = useState('')
  const [distanceValue, setDistanceValue] = useState('')
  const [dietaryValue, setDietaryValue] = useState('')
  const [occasionValue, setOccasionValue] = useState('')
  const [freeText, setFreeText] = useState('')
  const [recommendations, setRecommendations] = useState([])
  const [metadata, setMetadata] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [locationError, setLocationError] = useState(null)

  useEffect(() => {
    fetch(`${API_BASE}/metadata`)
      .then((r) => r.json())
      .then((data) => {
        setLocations(data.locations || [])
        setCuisines(data.cuisines || [])
      })
      .catch(() => {
        setLocations([])
        setCuisines([])
      })
  }, [])

  const handleSubmit = async (payload) => {
    if (!payload.location?.trim()) {
      setLocationError('Please select a location')
      return
    }
    setLocationError(null)
    setLoading(true)
    setError(null)
    try {
      const res = await fetch(`${API_BASE}/recommendations`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.error || 'Request failed')
      setRecommendations(data.recommendations || [])
      setMetadata(data.metadata || {})
    } catch (e) {
      setError(e.message)
      setRecommendations([])
      setMetadata(null)
    } finally {
      setLoading(false)
    }
  }

  const priceOpt = PRICE_OPTIONS.find((o) => o.value === priceValue)
  const ratingOpt = RATING_OPTIONS.find((o) => o.value === ratingValue)

  const preferenceFilters = {
    cuisines: cuisineSelection,
    priceLabel: priceOpt?.label,
    ratingLabel: ratingOpt?.label
  }

  return (
    <div className="app">
      <Navbar />
      <main className="main">
        <section className="hero">
          <h1 className="hero-title">Discover the best restaurants near you</h1>
          <p className="hero-subtitle">Personalized recommendations powered by AI</p>
        </section>

        <FilterPanel
          location={location}
          setLocation={setLocation}
          cuisines={cuisineSelection}
          setCuisines={setCuisineSelection}
          priceValue={priceValue}
          setPriceValue={setPriceValue}
          ratingValue={ratingValue}
          setRatingValue={setRatingValue}
          distanceValue={distanceValue}
          setDistanceValue={setDistanceValue}
          dietaryValue={dietaryValue}
          setDietaryValue={setDietaryValue}
          occasionValue={occasionValue}
          setOccasionValue={setOccasionValue}
          freeText={freeText}
          setFreeText={setFreeText}
          locationOptions={locations}
          cuisineOptions={cuisines}
          locationError={locationError}
          onSubmit={handleSubmit}
          loading={loading}
        />

        {metadata && (
          <PreferenceSummaryBar location={location} filters={preferenceFilters} />
        )}

        <ErrorBanner message={error} onDismiss={() => setError(null)} />

        <RecommendationList
          recommendations={recommendations}
          metadata={metadata}
          loading={loading}
        />
      </main>
    </div>
  )
}
