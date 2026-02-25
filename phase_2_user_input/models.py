"""
Data models for user preferences and normalized query objects.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class UserQuery:
    """
    Normalized representation of a user's restaurant search preferences.

    All fields are normalized to types and formats suitable for downstream
    filtering and ranking.
    """

    location: Optional[str]
    min_price: int
    max_price: Optional[int]
    min_rating: float
    cuisines: List[str]
    max_distance_km: Optional[float]
    vegetarian_only: bool
    occasion: Optional[str]
    free_text: Optional[str]

