"""
Orchestration logic for the recommendation engine.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional, Union

import pandas as pd

from phase_2_user_input.models import UserQuery
from phase_3_data_processing.pipeline import build_candidate_feature_set
from phase_4_llm_reasoning.client import LLMClient, LLMConfig
from phase_4_llm_reasoning.reasoning import (
    generate_explanations_with_llm,
    rerank_candidates_with_llm,
)

from .config import DEFAULT_TOP_N, LLM_RERANK_CANDIDATE_LIMIT, SMALL_CANDIDATE_THRESHOLD
from .models import RecommendationBundle

logger = logging.getLogger(__name__)

PathLike = Union[str, Path]


def _build_template_explanation(row: pd.Series, query: UserQuery) -> str:
    """Generate a deterministic explanation when LLM is unavailable."""
    parts: list[str] = []
    if query.location and "location" in row:
        parts.append(f"Located in {row['location']}")
    if "rating" in row:
        parts.append(f"rating {row['rating']}")
    if "price_range" in row:
        parts.append(f"price range {row['price_range']}")
    if query.cuisines and "cuisine" in row:
        parts.append(f"cuisine: {row['cuisine']}")
    return "; ".join(str(p) for p in parts) if parts else "Recommended based on your preferences."


def _dataframe_to_recommendation_list(
    df: pd.DataFrame,
    query: UserQuery,
    use_llm: bool,
) -> list[dict]:
    """Convert the final dataframe to list of recommendation dicts."""
    recs: list[dict] = []
    for _, row in df.iterrows():
        rec: dict = {
            "restaurant_name": row.get("restaurant_name"),
            "location": row.get("location"),
            "rating": float(row["rating"]) if "rating" in row else None,
            "price_range": int(row["price_range"]) if "price_range" in row else None,
            "cuisine": row.get("cuisine"),
        }
        if "llm_reason" in row and pd.notna(row["llm_reason"]):
            rec["llm_reason"] = str(row["llm_reason"])
        if "llm_explanation" in row and pd.notna(row["llm_explanation"]):
            rec["llm_explanation"] = str(row["llm_explanation"])
        else:
            rec["llm_explanation"] = _build_template_explanation(row, query)
        rec["explanation_source"] = "llm" if use_llm and "llm_explanation" in row else "template"
        recs.append(rec)
    return recs


def get_recommendations(
    processed_csv: PathLike,
    query: UserQuery,
    *,
    llm_client: Optional[LLMClient] = None,
    top_n: int = DEFAULT_TOP_N,
    use_llm: bool = True,
    candidate_limit: Optional[int] = None,
) -> RecommendationBundle:
    """
    Orchestrate the full recommendation pipeline.

    Parameters
    ----------
    processed_csv:
        Path to the Phase 1 processed Zomato dataset.
    query:
        Normalized UserQuery from Phase 2.
    llm_client:
        Optional LLM client for re-ranking and explanations. If None, uses deterministic flow.
    top_n:
        Number of final recommendations to return.
    use_llm:
        If True and llm_client provided, use LLM for re-rank and explanations.
        On failure, falls back to deterministic ranking + template explanations.
    candidate_limit:
        Optional limit on candidate set size (passed to Phase 3).

    Returns
    -------
    RecommendationBundle
        Final recommendations with metadata.
    """
    logger.info("Starting recommendation orchestration for query: %s", query.location or "any")

    # 1. Phase 3: Candidate selection + features
    candidates = build_candidate_feature_set(
        processed_csv,
        query,
        limit=candidate_limit,
    )

    if candidates.empty:
        return RecommendationBundle(
            recommendations=[],
            metadata={
                "query_location": query.location,
                "query_cuisines": query.cuisines,
                "candidate_count": 0,
                "llm_used": False,
                "fallback_reason": "no_candidates",
            },
        )

    # 2. Decide whether to use LLM
    effective_use_llm = (
        use_llm
        and llm_client is not None
        and len(candidates) > 0
    )

    use_llm_success = False
    df_final: pd.DataFrame

    if effective_use_llm:
        rerank_config = LLMConfig(max_tokens=2048)
        expl_config = LLMConfig(max_tokens=1024)
        llm_candidates = candidates.head(LLM_RERANK_CANDIDATE_LIMIT)

        try:
            reranked = rerank_candidates_with_llm(
                llm_candidates, query, llm_client, config=rerank_config
            )
            top_df = reranked.head(top_n)
        except Exception as exc:  # noqa: BLE001
            logger.warning("LLM re-rank failed, falling back to deterministic ranking: %s", exc)
            top_df = candidates.head(top_n).copy()
            top_df["llm_reason"] = None

        if not top_df.empty and "llm_reason" in top_df.columns and top_df["llm_reason"].notna().any():
            use_llm_success = True

        try:
            explained = generate_explanations_with_llm(
                top_df,
                query,
                llm_client,
                config=expl_config,
                strict=False,
            )
            df_final = explained
            logger.info("LLM re-ranking and explanations completed successfully.")
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "LLM explanation generation failed, using template explanations: %s", exc
            )
            df_final = top_df.copy()
            if "llm_explanation" not in df_final.columns:
                df_final["llm_explanation"] = df_final.apply(
                    lambda r: _build_template_explanation(r, query),
                    axis=1,
                )
    else:
        # Deterministic: Phase 3 already sorts by rating
        df_final = candidates.head(top_n).copy()
        df_final["llm_reason"] = None
        df_final["llm_explanation"] = df_final.apply(
            lambda r: _build_template_explanation(r, query),
            axis=1,
        )

    # 3. Build recommendation list and metadata
    recommendations = _dataframe_to_recommendation_list(df_final, query, use_llm_success)
    metadata: dict = {
        "query_location": query.location,
        "query_cuisines": query.cuisines,
        "query_min_rating": query.min_rating,
        "candidate_count": len(candidates),
        "returned_count": len(recommendations),
        "llm_used": use_llm_success,
    }

    return RecommendationBundle(recommendations=recommendations, metadata=metadata)
