"""
Configuration for the Phase 2 User Input Handling layer.
"""

from __future__ import annotations

from typing import Final, List, Optional

# Rating bounds used during validation.
MIN_RATING: Final[float] = 0.0
MAX_RATING: Final[float] = 5.0

# Reasonable bounds for distance, in kilometers.
MIN_DISTANCE_KM: Final[float] = 0.0
MAX_DISTANCE_KM: Final[float] = 50.0

# Default values used when a field is omitted.
DEFAULT_MIN_RATING: Final[float] = 0.0
DEFAULT_MIN_PRICE: Final[int] = 0
DEFAULT_MAX_PRICE: Final[Optional[int]] = None

# Normalization options.
CUISINE_SEPARATOR_CHARS: Final[List[str]] = [",", ";", "/"]

