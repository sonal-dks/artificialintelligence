"""
Configuration for the Phase 3 Data Processing & Feature Engineering layer.
"""

from __future__ import annotations

from typing import Final, List

# Columns that must be present in the processed dataset to run Phase 3.
REQUIRED_PROCESSED_COLUMNS: Final[List[str]] = [
    "restaurant_name",
    "location",
    "price_range",
    "rating",
    "cuisine",
]

# Default maximum number of candidate restaurants to keep after filtering.
DEFAULT_CANDIDATE_LIMIT: Final[int] = 200

