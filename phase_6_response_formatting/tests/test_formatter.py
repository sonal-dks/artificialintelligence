"""Unit tests for the Phase 6 response formatter."""

import json

from phase_5_recommendation_engine.models import RecommendationBundle
from phase_6_response_formatting.config import SCHEMA_VERSION
from phase_6_response_formatting.formatter import format_recommendation_response


def _sample_bundle() -> RecommendationBundle:
    return RecommendationBundle(
        recommendations=[
            {
                "restaurant_name": "Toit",
                "location": "Koramangala",
                "rating": 4.5,
                "price_range": 2,
                "cuisine": "North Indian, Continental",
                "llm_reason": "Best match for groups.",
                "llm_explanation": "Toit offers great North Indian food and is ideal for casual dinner.",
                "explanation_source": "llm",
            },
            {
                "restaurant_name": "Toscano",
                "location": "Koramangala",
                "rating": 4.36,
                "price_range": 3,
                "cuisine": "Italian",
                "llm_reason": None,
                "llm_explanation": "Italian cuisine in your budget.",
                "explanation_source": "template",
            },
        ],
        metadata={
            "query_location": "Koramangala",
            "query_cuisines": ["Italian", "North Indian"],
            "query_min_rating": 4.0,
            "candidate_count": 5,
            "returned_count": 2,
            "llm_used": True,
        },
    )


def test_format_recommendation_response_structure() -> None:
    """Response has version, recommendations, and metadata keys."""
    bundle = _sample_bundle()
    resp = format_recommendation_response(bundle)

    assert "version" in resp
    assert "recommendations" in resp
    assert "metadata" in resp
    assert resp["version"] == SCHEMA_VERSION


def test_format_recommendation_response_maps_recommendations() -> None:
    """Recommendations are mapped to public schema with explanation."""
    bundle = _sample_bundle()
    resp = format_recommendation_response(bundle)

    recs = resp["recommendations"]
    assert len(recs) == 2
    assert recs[0]["restaurant_name"] == "Toit"
    assert recs[0]["location"] == "Koramangala"
    assert recs[0]["rating"] == 4.5
    assert recs[0]["price_range"] == 2
    assert recs[0]["cuisine"] == "North Indian, Continental"
    assert recs[0]["explanation"] == "Toit offers great North Indian food and is ideal for casual dinner."
    assert recs[0]["explanation_source"] == "llm"


def test_format_recommendation_response_rounds_rating() -> None:
    """Rating is rounded to configured decimal places."""
    bundle = _sample_bundle()
    resp = format_recommendation_response(bundle)

    # Toscano has rating 4.36 -> rounded to 4.4
    rec = next(r for r in resp["recommendations"] if r["restaurant_name"] == "Toscano")
    assert rec["rating"] == 4.4


def test_format_recommendation_response_empty_bundle() -> None:
    """Empty bundle produces valid response with empty recommendations."""
    bundle = RecommendationBundle(
        recommendations=[],
        metadata={
            "query_location": "Koramangala",
            "query_cuisines": [],
            "candidate_count": 0,
            "returned_count": 0,
            "llm_used": False,
            "fallback_reason": "no_candidates",
        },
    )

    resp = format_recommendation_response(bundle)

    assert resp["recommendations"] == []
    assert resp["metadata"]["returned_count"] == 0
    assert resp["metadata"]["fallback_reason"] == "no_candidates"


def test_format_recommendation_response_is_json_serializable() -> None:
    """Output can be serialized to JSON."""
    bundle = _sample_bundle()
    resp = format_recommendation_response(bundle)

    # Should not raise
    json_str = json.dumps(resp)
    parsed = json.loads(json_str)
    assert parsed["version"] == resp["version"]
    assert len(parsed["recommendations"]) == len(resp["recommendations"])
