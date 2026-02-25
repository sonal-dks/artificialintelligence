/**
 * Dropdown option constants for filters.
 * Aligns with backend Phase 2 UserQuery schema.
 */

export const PRICE_OPTIONS = [
  { value: '', label: 'Any', min_price: undefined, max_price: undefined },
  { value: 'budget', label: 'Budget (₹300 for 2)', min_price: 1, max_price: 1 },
  { value: 'moderate', label: 'Moderate (₹300–600)', min_price: 2, max_price: 2 },
  { value: 'premium', label: 'Premium (₹600+)', min_price: 3, max_price: 4 },
]

export const RATING_OPTIONS = [
  { value: '', label: 'Any' },
  { value: '3.0', label: '3.0+' },
  { value: '3.5', label: '3.5+' },
  { value: '4.0', label: '4.0+' },
  { value: '4.5', label: '4.5+' },
]

export const DISTANCE_OPTIONS = [
  { value: '', label: 'Any' },
  { value: 1, label: '1 km' },
  { value: 3, label: '3 km' },
  { value: 5, label: '5 km' },
  { value: 10, label: '10 km' },
]

export const DIETARY_OPTIONS = [
  { value: '', label: 'None' },
  { value: 'vegetarian', label: 'Vegetarian' },
  { value: 'vegan', label: 'Vegan' },
  { value: 'halal', label: 'Halal' },
]

export const OCCASION_OPTIONS = [
  { value: '', label: 'Any' },
  { value: 'Date Night', label: 'Date Night' },
  { value: 'Family Dinner', label: 'Family Dinner' },
  { value: 'Team Lunch', label: 'Team Lunch' },
  { value: 'Casual', label: 'Casual' },
]
