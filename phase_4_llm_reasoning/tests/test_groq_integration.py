"""
Integration tests that call the real Groq API.

Skip if GROQ_API_KEY is not set. Run with:
  pytest phase_4_llm_reasoning/tests/test_groq_integration.py -v
"""

import json
import os

import pandas as pd
import pytest

from phase_2_user_input.models import UserQuery
from phase_4_llm_reasoning.groq_client import GroqLLMClient
from phase_4_llm_reasoning.reasoning import (
    generate_explanations_with_llm,
    rerank_candidates_with_llm,
)

pytest.importorskip("dotenv", reason="python-dotenv required for .env loading")
from dotenv import load_dotenv
from pathlib import Path
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
pytestmark = pytest.mark.skipif(
    not GROQ_API_KEY,
    reason="GROQ_API_KEY not set - set in .env or export to run integration tests",
)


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


def _candidates() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "restaurant_name": ["Toscano", "China Pearl", "Toit"],
            "location": ["Koramangala", "Koramangala", "Koramangala"],
            "price_range": [3, 2, 2],
            "rating": [4.4, 4.2, 4.5],
            "cuisine": ["Italian", "Chinese, North Indian", "North Indian, Continental"],
        },
    )


def test_groq_rerank_real_api() -> None:
    """Call real Groq API for re-ranking."""
    client = GroqLLMClient()
    reranked = rerank_candidates_with_llm(_candidates(), _query(), client)
    assert len(reranked) == 3
    assert "llm_rank" in reranked.columns
    assert "llm_reason" in reranked.columns
    assert all(reranked["llm_reason"].str.len() > 0)


def test_groq_explanations_real_api() -> None:
    """Call real Groq API for explanations."""
    client = GroqLLMClient()
    candidates = _candidates()
    explained = generate_explanations_with_llm(
        candidates, _query(), client, strict=False
    )
    assert len(explained) == 3
    assert "llm_explanation" in explained.columns
    assert all(explained["llm_explanation"].str.len() > 0)
