import pandas as pd

from phase_2_user_input.models import UserQuery
from phase_4_llm_reasoning.prompts import (
    build_explanation_prompt,
    build_rerank_prompt,
    build_user_summary,
)


def _query() -> UserQuery:
    return UserQuery(
        location="Koramangala",
        min_price=100,
        max_price=500,
        min_rating=4.0,
        cuisines=["Italian", "Chinese"],
        max_distance_km=5.0,
        vegetarian_only=True,
        occasion="date night",
        free_text="cozy place with outdoor seating",
    )


def _candidates_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "restaurant_name": ["A", "B"],
            "location": ["Koramangala", "Indiranagar"],
            "price_range": [3, 4],
            "rating": [4.5, 4.2],
            "cuisine": ["Italian", "Chinese"],
        },
    )


def test_build_user_summary_contains_key_preferences() -> None:
    summary = build_user_summary(_query())
    assert "Koramangala" in summary
    assert "rating at least 4.0" in summary
    assert "Italian, Chinese" in summary
    assert "vegetarian-only" in summary or "vegetarian-only options" in summary


def test_build_rerank_prompt_includes_candidates_and_user_prefs() -> None:
    prompt = build_rerank_prompt(_query(), _candidates_df())
    # User preferences should appear
    assert "Koramangala" in prompt
    # Candidate identifiers should appear
    assert "[A]" in prompt
    assert "[B]" in prompt


def test_build_explanation_prompt_includes_recommendations() -> None:
    prompt = build_explanation_prompt(_query(), _candidates_df())
    assert "Recommended restaurants" in prompt
    assert "[A]" in prompt
    assert "[B]" in prompt

