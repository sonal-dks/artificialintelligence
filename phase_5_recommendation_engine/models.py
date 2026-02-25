"""
Data models for the Phase 5 Recommendation Engine output.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class RecommendationBundle:
    """
    Final output of the recommendation engine.

    Contains the top N restaurant recommendations with structured
    explainability and metadata.
    """

    recommendations: List[Dict[str, Any]]
    """List of recommendation objects: restaurant info + explanation fields."""

    metadata: Dict[str, Any]
    """Query echo, applied filters, whether LLM was used, etc."""
