"""Unit tests for the Phase 5 recommendation orchestrator."""

import json
from pathlib import Path
from typing import List, Optional

import pandas as pd
import pytest

from phase_2_user_input.models import UserQuery
from phase_4_llm_reasoning.client import LLMClient, LLMConfig
from phase_5_recommendation_engine.models import RecommendationBundle
from phase_5_recommendation_engine.orchestrator import get_recommendations


class FakeLLMClientWithResponses:
    """Fake LLM client that returns predefined responses in order."""

    def __init__(self, responses: List[str]) -> None:
        self._responses = list(responses)
        self._index = 0

    def generate(self, prompt: str, config: LLMConfig | None = None) -> str:
        if self._index >= len(self._responses):
            raise RuntimeError("No more fake responses")
        out = self._responses[self._index]
        self._index += 1
        return out


def _query() -> UserQuery:
    return UserQuery(
        location="Koramangala",
        min_price=1,
        max_price=3,
        min_rating=4.0,
        cuisines=["Italian", "Chinese"],
        max_distance_km=None,
        vegetarian_only=False,
        occasion=None,
        free_text=None,
    )


def _create_sample_csv(tmp_path: Path) -> Path:
    df = pd.DataFrame({
        "restaurant_name": ["A", "B", "C"],
        "location": ["Koramangala", "Koramangala", "Koramangala"],
        "price_range": [1, 2, 2],
        "rating": [4.5, 4.2, 4.0],
        "cuisine": ["Italian", "Chinese", "Indian, Chinese"],
    })
    csv_path = tmp_path / "processed.csv"
    df.to_csv(csv_path, index=False)
    return csv_path


def test_get_recommendations_without_llm_returns_deterministic_bundle(tmp_path: Path) -> None:
    """Without LLM client, returns deterministic ranking with template explanations."""
    csv_path = _create_sample_csv(tmp_path)
    query = _query()

    bundle = get_recommendations(
        csv_path,
        query,
        llm_client=None,
        top_n=2,
        use_llm=True,
    )

    assert isinstance(bundle, RecommendationBundle)
    assert len(bundle.recommendations) == 2
    assert bundle.metadata["llm_used"] is False
    assert bundle.metadata["returned_count"] == 2

    for rec in bundle.recommendations:
        assert "restaurant_name" in rec
        assert "llm_explanation" in rec
        assert rec["explanation_source"] == "template"
        assert "rating" in rec["llm_explanation"] or "price" in rec["llm_explanation"]


def test_get_recommendations_respects_top_n(tmp_path: Path) -> None:
    """Orchestrator respects top_n parameter."""
    csv_path = _create_sample_csv(tmp_path)
    query = _query()

    bundle = get_recommendations(
        csv_path,
        query,
        llm_client=None,
        top_n=1,
    )

    assert len(bundle.recommendations) == 1
    assert bundle.metadata["returned_count"] == 1


def test_get_recommendations_with_llm_returns_llm_explanations(tmp_path: Path) -> None:
    """With FakeLLMClient, returns LLM-based re-ranking and explanations."""
    csv_path = _create_sample_csv(tmp_path)
    query = _query()

    rerank_response = json.dumps([
        {"id": "B", "rank": 1, "reason": "Best match."},
        {"id": "A", "rank": 2, "reason": "Good."},
        {"id": "C", "rank": 3, "reason": "Also good."},
    ])
    expl_response = json.dumps([
        {"id": "B", "explanation": "Matches Chinese preference."},
        {"id": "A", "explanation": "Matches Italian preference."},
        {"id": "C", "explanation": "Good rating."},
    ])

    client: LLMClient = FakeLLMClientWithResponses([rerank_response, expl_response])

    bundle = get_recommendations(
        csv_path,
        query,
        llm_client=client,
        top_n=3,
        use_llm=True,
    )

    assert bundle.metadata["llm_used"] is True
    assert len(bundle.recommendations) == 3
    names = [r["restaurant_name"] for r in bundle.recommendations]
    assert names == ["B", "A", "C"]
    assert bundle.recommendations[0]["llm_explanation"] == "Matches Chinese preference."
    assert bundle.recommendations[0]["explanation_source"] == "llm"


def test_get_recommendations_llm_failure_falls_back_to_template(tmp_path: Path) -> None:
    """When LLM raises, falls back to deterministic ranking and template explanations."""

    class FailingLLMClient:
        def generate(self, prompt: str, config: LLMConfig | None = None) -> str:
            raise RuntimeError("API rate limit")

    csv_path = _create_sample_csv(tmp_path)
    query = _query()
    client: LLMClient = FailingLLMClient()

    bundle = get_recommendations(
        csv_path,
        query,
        llm_client=client,
        top_n=2,
        use_llm=True,
    )

    assert bundle.metadata["llm_used"] is False
    assert len(bundle.recommendations) == 2
    for rec in bundle.recommendations:
        assert rec["explanation_source"] == "template"


def test_get_recommendations_empty_candidates(tmp_path: Path) -> None:
    """When no candidates match, returns empty recommendations."""
    df = pd.DataFrame({
        "restaurant_name": ["X"],
        "location": ["OtherCity"],
        "price_range": [1],
        "rating": [4.0],
        "cuisine": ["Thai"],
    })
    csv_path = tmp_path / "processed.csv"
    df.to_csv(csv_path, index=False)

    query = _query()  # location Koramangala, Italian/Chinese

    bundle = get_recommendations(csv_path, query, llm_client=None)

    assert len(bundle.recommendations) == 0
    assert bundle.metadata["candidate_count"] == 0
    assert bundle.metadata.get("fallback_reason") == "no_candidates"
