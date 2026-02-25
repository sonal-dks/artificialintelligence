"""
Response formatting utilities for the recommendation API.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List

from phase_5_recommendation_engine.models import RecommendationBundle

from .config import RATING_DECIMAL_PLACES, SCHEMA_VERSION

logger = logging.getLogger(__name__)


def _format_rating(value: Any) -> float | None:
    """Round rating to configured precision."""
    if value is None:
        return None
    try:
        return round(float(value), RATING_DECIMAL_PLACES)
    except (TypeError, ValueError):
        return None


def _format_recommendation_item(rec: Dict[str, Any]) -> Dict[str, Any]:
    """Map a single recommendation to the public API schema."""
    return {
        "restaurant_name": rec.get("restaurant_name"),
        "location": rec.get("location"),
        "rating": _format_rating(rec.get("rating")),
        "price_range": rec.get("price_range"),
        "cuisine": rec.get("cuisine"),
        "explanation": rec.get("llm_explanation") or rec.get("llm_reason"),
        "explanation_source": rec.get("explanation_source", "unknown"),
    }


def format_recommendation_response(bundle: RecommendationBundle) -> Dict[str, Any]:
    """
    Transform a RecommendationBundle into an API-ready response body.

    Produces a JSON-serializable dict with:
    - version: schema version
    - recommendations: list of formatted restaurant items
    - metadata: query echo, filters, counts, llm_used
    """
    recommendations: List[Dict[str, Any]] = [
        _format_recommendation_item(rec)
        for rec in bundle.recommendations
    ]

    metadata = bundle.metadata.copy()
    response_metadata: Dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "query_location": metadata.get("query_location"),
        "query_cuisines": metadata.get("query_cuisines"),
        "query_min_rating": metadata.get("query_min_rating"),
        "candidate_count": metadata.get("candidate_count", 0),
        "returned_count": metadata.get("returned_count", len(recommendations)),
        "llm_used": metadata.get("llm_used", False),
    }
    if "fallback_reason" in metadata:
        response_metadata["fallback_reason"] = metadata["fallback_reason"]

    logger.info(
        "Formatted response: %d recommendations, llm_used=%s",
        len(recommendations),
        response_metadata["llm_used"],
    )

    return {
        "version": SCHEMA_VERSION,
        "recommendations": recommendations,
        "metadata": response_metadata,
    }
