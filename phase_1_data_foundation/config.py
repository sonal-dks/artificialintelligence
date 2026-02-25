"""
Configuration for the Phase 1 Data Foundation layer.
"""

from typing import List

# Canonical required columns after standardization.
REQUIRED_COLUMNS: List[str] = [
    "restaurant_name",
    "location",
    "price_range",
    "rating",
    "cuisine",
]

# Default CSV-related settings.
DEFAULT_CSV_ENCODING: str = "utf-8"
DEFAULT_CSV_SEPARATOR: str = ","

