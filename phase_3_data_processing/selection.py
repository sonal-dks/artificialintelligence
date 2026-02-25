"""
Structured candidate selection based on processed dataset and UserQuery.
"""

from __future__ import annotations

import logging
from typing import Optional

import pandas as pd

from .config import DEFAULT_CANDIDATE_LIMIT, REQUIRED_PROCESSED_COLUMNS
from .errors import SchemaMismatchError
from phase_2_user_input.models import UserQuery

logger = logging.getLogger(__name__)


def _ensure_required_columns(df: pd.DataFrame) -> None:
    missing = [col for col in REQUIRED_PROCESSED_COLUMNS if col not in df.columns]
    if missing:
        raise SchemaMismatchError(f"Processed dataset is missing required columns: {missing}")


def filter_candidates(
    df: pd.DataFrame,
    query: UserQuery,
    limit: Optional[int] = None,
) -> pd.DataFrame:
    """
    Apply structured filters to produce a candidate set for a given UserQuery.

    Filters include:
    - Location equality (if location is provided).
    - Rating >= query.min_rating.
    - Price range between min_price and max_price (if max_price is set).
    - Cuisine string containing any of the preferred cuisines (if any).

    Results are sorted by rating (descending), then restaurant_name, and truncated to `limit`.
    """
    _ensure_required_columns(df)

    candidates = df.copy()

    # Location filter (simple equality, later phases may support radius/geospatial).
    if query.location:
        logger.info("Filtering by location: %s", query.location)
        candidates = candidates[candidates["location"] == query.location]

    # Rating filter.
    logger.info("Filtering by minimum rating: %.2f", query.min_rating)
    candidates = candidates[candidates["rating"] >= query.min_rating]

    # Price range filter.
    if query.max_price is not None:
        logger.info("Filtering by price_range between %d and %d", query.min_price, query.max_price)
        candidates = candidates[
            (candidates["price_range"] >= query.min_price)
            & (candidates["price_range"] <= query.max_price)
        ]
    else:
        logger.info("Filtering by price_range >= %d", query.min_price)
        candidates = candidates[candidates["price_range"] >= query.min_price]

    # Cuisine filter – keep rows whose cuisine text mentions at least one preferred cuisine.
    if query.cuisines:
        logger.info("Filtering by cuisines: %s", query.cuisines)
        preferred = [c.lower() for c in query.cuisines]

        def _matches_cuisine(text: str) -> bool:
            lower_text = str(text).lower()
            return any(c in lower_text for c in preferred)

        candidates = candidates[candidates["cuisine"].apply(_matches_cuisine)]

    if len(candidates) == 0:
        logger.info("Selected 0 candidate rows for the query.")
        return candidates.reset_index(drop=True)

    # Sort and limit.
    candidates = candidates.sort_values(
        by=["rating", "restaurant_name"],
        ascending=[False, True],
    )

    limit_val = limit or DEFAULT_CANDIDATE_LIMIT
    if limit_val > 0:
        candidates = candidates.head(limit_val)

    logger.info("Selected %d candidate rows for the query.", len(candidates))
    return candidates.reset_index(drop=True)

