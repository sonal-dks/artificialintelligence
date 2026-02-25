import json
from typing import Optional

import pandas as pd
import pytest

from phase_2_user_input.models import UserQuery
from phase_4_llm_reasoning.client import LLMClient, LLMConfig
from phase_4_llm_reasoning.errors import LLMResponseFormatError
from phase_4_llm_reasoning.reasoning import (
    generate_explanations_with_llm,
    rerank_candidates_with_llm,
)


class FakeLLMClient:
    """
    Simple fake LLM client used for unit tests.
    """

    def __init__(self, response: str) -> None:
        self._response = response
        self.last_prompt: Optional[str] = None
        self.last_config: Optional[LLMConfig] = None

    def generate(self, prompt: str, config: LLMConfig | None = None) -> str:
        self.last_prompt = prompt
        self.last_config = config
        return self._response


def _query() -> UserQuery:
    return UserQuery(
        location=None,
        min_price=0,
        max_price=None,
        min_rating=0.0,
        cuisines=["Italian"],
        max_distance_km=None,
        vegetarian_only=False,
        occasion=None,
        free_text=None,
    )


def _candidates() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "restaurant_name": ["A", "B", "C"],
            "location": ["City1", "City1", "City2"],
            "price_range": [1, 2, 3],
            "rating": [4.5, 4.0, 3.5],
            "cuisine": ["Italian", "Chinese", "Indian"],
        },
    )


def test_rerank_candidates_with_llm_sorts_by_llm_rank_and_sets_reason() -> None:
    df = _candidates()
    response_data = [
        {"id": "B", "rank": 1, "reason": "Best match for the user."},
        {"id": "A", "rank": 2, "reason": "Good match but slightly worse."},
        {"id": "C", "rank": 3, "reason": "Least preferred."},
    ]
    client: LLMClient = FakeLLMClient(json.dumps(response_data))

    reranked = rerank_candidates_with_llm(df, _query(), client)

    # Ordered according to LLM ranks
    assert list(reranked["restaurant_name"]) == ["B", "A", "C"]
    assert reranked.loc[0, "llm_reason"] == "Best match for the user."


def test_rerank_candidates_with_llm_raises_on_missing_candidate_ids() -> None:
    df = _candidates()
    # Omit one candidate id in the response
    response_data = [
        {"id": "A", "rank": 1, "reason": "Good."},
        {"id": "B", "rank": 2, "reason": "Also good."},
    ]
    client: LLMClient = FakeLLMClient(json.dumps(response_data))

    with pytest.raises(LLMResponseFormatError):
        rerank_candidates_with_llm(df, _query(), client)


def test_rerank_candidates_with_llm_raises_on_invalid_json() -> None:
    df = _candidates()
    client: LLMClient = FakeLLMClient("not-json")

    with pytest.raises(LLMResponseFormatError):
        rerank_candidates_with_llm(df, _query(), client)


def test_generate_explanations_with_llm_adds_llm_explanation_column() -> None:
    df = _candidates().head(2)
    response_data = [
        {"id": "A", "explanation": "Matches your Italian preference."},
        {"id": "B", "explanation": "Good rating and price."},
    ]
    client: LLMClient = FakeLLMClient(json.dumps(response_data))

    explained = generate_explanations_with_llm(df, _query(), client)

    assert "llm_explanation" in explained.columns
    assert explained.loc[0, "llm_explanation"] == "Matches your Italian preference."


def test_generate_explanations_with_llm_raises_on_missing_ids() -> None:
    df = _candidates().head(2)
    response_data = [
        {"id": "A", "explanation": "Matches."},
        # Missing B
    ]
    client: LLMClient = FakeLLMClient(json.dumps(response_data))

    with pytest.raises(LLMResponseFormatError):
        generate_explanations_with_llm(df, _query(), client)

