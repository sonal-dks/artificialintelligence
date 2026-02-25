"""
LLM-based re-ranking and explanation logic.
"""

from __future__ import annotations

import json
import logging
import re
from typing import Any, List

import pandas as pd

from .client import LLMClient, LLMConfig
from .errors import LLMResponseFormatError
from .prompts import build_explanation_prompt, build_rerank_prompt
from phase_2_user_input.models import UserQuery

logger = logging.getLogger(__name__)


def _extract_json(raw: str) -> str:
    """Strip markdown code blocks if present (LLMs often wrap JSON in ```json ... ```)."""
    raw = raw.strip()
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", raw)
    if match:
        return match.group(1).strip()
    return raw


def _extract_json_array(raw: str) -> str:
    """Extract a JSON array from raw text (handles leading/trailing text, markdown)."""
    cleaned = _extract_json(raw).strip()
    start = cleaned.find("[")
    if start == -1:
        return cleaned
    # Match brackets, respecting strings so we don't break on ] inside "reason": "item [1]"
    depth = 0
    in_string = False
    escape = False
    end = start
    for i in range(start, len(cleaned)):
        c = cleaned[i]
        if escape:
            escape = False
            continue
        if in_string:
            if c == "\\":
                escape = True
            elif c == '"':
                in_string = False
            continue
        if c == '"':
            in_string = True
            continue
        if c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                end = i
                break
    return cleaned[start : end + 1]


def _parse_rerank_response(raw: str) -> List[dict]:
    json_str = _extract_json_array(raw)
    try:
        data = json.loads(json_str)
    except json.JSONDecodeError as exc:
        logger.debug("LLM rerank raw response (first 500 chars): %s", raw[:500])
        raise LLMResponseFormatError("Failed to parse LLM re-rank response as JSON.") from exc

    if not isinstance(data, list):
        raise LLMResponseFormatError("LLM re-rank response must be a JSON array.")

    for item in data:
        if not isinstance(item, dict):
            raise LLMResponseFormatError("Each item in re-rank response must be an object.")
        if "id" not in item or "rank" not in item or "reason" not in item:
            raise LLMResponseFormatError(
                "Each item must contain 'id', 'rank', and 'reason' fields.",
            )
    return data


def rerank_candidates_with_llm(
    candidates: pd.DataFrame,
    query: UserQuery,
    client: LLMClient,
    *,
    id_column: str = "restaurant_name",
    config: LLMConfig | None = None,
) -> pd.DataFrame:
    """
    Use the LLM to re-rank candidate restaurants and attach reasons.

    The result dataframe is sorted according to the LLM-provided rank and
    includes a new column `llm_reason`.
    """
    if id_column not in candidates.columns:
        raise ValueError(f"Candidates must contain identifier column '{id_column}'.")

    prompt = build_rerank_prompt(query, candidates, id_column=id_column)
    logger.info("Calling LLM for re-ranking %d candidates.", len(candidates))
    raw_response = client.generate(prompt, config=config)

    parsed = _parse_rerank_response(raw_response)

    # Map id -> (rank, reason)
    mapping: dict[str, tuple[int, str]] = {}
    for item in parsed:
        identifier = str(item["id"])
        rank = int(item["rank"])
        reason = str(item["reason"])
        if identifier in mapping:
            # Keep the best (lowest) rank if duplicates appear.
            if rank < mapping[identifier][0]:
                mapping[identifier] = (rank, reason)
        else:
            mapping[identifier] = (rank, reason)

    missing_ids = [
        str(row[id_column])
        for _, row in candidates.iterrows()
        if str(row[id_column]) not in mapping
    ]
    if missing_ids:
        raise LLMResponseFormatError(
            f"LLM response did not provide rankings for candidate ids: {missing_ids}",
        )

    df = candidates.copy()
    df["llm_rank"] = df[id_column].astype(str).map(lambda x: mapping[x][0])
    df["llm_reason"] = df[id_column].astype(str).map(lambda x: mapping[x][1])

    df = df.sort_values(by=["llm_rank", "rating"], ascending=[True, False]).reset_index(drop=True)
    return df


def _repair_json(s: str) -> str:
    """Fix common LLM JSON mistakes: trailing commas before ] or }."""
    return re.sub(r",\s*([}\]])", r"\1", s)


def _parse_explanations_response(raw: str) -> List[dict]:
    json_str = _extract_json_array(raw)
    for attempt in (json_str, _repair_json(json_str)):
        try:
            data = json.loads(attempt)
            break
        except json.JSONDecodeError:
            continue
    else:
        logger.info("LLM explanation parse failed. Raw (first 800 chars): %s", raw[:800])
        raise LLMResponseFormatError("Failed to parse LLM explanation response as JSON.")

    if not isinstance(data, list):
        raise LLMResponseFormatError("LLM explanation response must be a JSON array.")

    for item in data:
        if not isinstance(item, dict):
            raise LLMResponseFormatError("Each item in explanation response must be an object.")
        id_key = next((k for k in ("id", "name", "restaurant_name") if k in item), None)
        expl_key = next((k for k in ("explanation", "reason", "text") if k in item), None)
        if id_key is None or expl_key is None:
            raise LLMResponseFormatError(
                "Each item must contain 'id' (or 'name') and 'explanation' (or 'reason') fields.",
            )
    return data


def generate_explanations_with_llm(
    recommendations: pd.DataFrame,
    query: UserQuery,
    client: LLMClient,
    *,
    id_column: str = "restaurant_name",
    config: LLMConfig | None = None,
    strict: bool = True,
) -> pd.DataFrame:
    """
    Use the LLM to generate short explanations for recommended restaurants.

    Returns a copy of `recommendations` with an added `llm_explanation` column.
    """
    if id_column not in recommendations.columns:
        raise ValueError(f"Recommendations must contain identifier column '{id_column}'.")

    prompt = build_explanation_prompt(query, recommendations, id_column=id_column)
    logger.info("Calling LLM for generating explanations for %d recommendations.", len(recommendations))
    raw_response = client.generate(prompt, config=config)

    parsed = _parse_explanations_response(raw_response)

    mapping: dict[str, str] = {}
    mapping_normalized: dict[str, str] = {}  # lowercase key -> explanation
    for item in parsed:
        id_key = next((k for k in ("id", "name", "restaurant_name") if k in item), "id")
        expl_key = next((k for k in ("explanation", "reason", "text") if k in item), "explanation")
        identifier = str(item[id_key]).strip()
        explanation = str(item[expl_key]).strip()
        mapping[identifier] = explanation
        mapping_normalized[identifier.lower().strip()] = explanation

    def _find_explanation(rid: str) -> str | None:
        rid_str = str(rid).strip()
        if rid_str in mapping:
            return mapping[rid_str]
        rid_lower = rid_str.lower()
        if rid_lower in mapping_normalized:
            return mapping_normalized[rid_lower]
        # Fuzzy: LLM may return "The Toit" or "Toit Brewpub"
        for key, expl in mapping.items():
            if rid_lower in key.lower() or key.lower() in rid_lower:
                return expl
        return None

    missing_ids = [
        str(row[id_column])
        for _, row in recommendations.iterrows()
        if _find_explanation(row[id_column]) is None
    ]
    if missing_ids:
        if strict:
            raise LLMResponseFormatError(
                f"LLM explanation response missing entries for ids: {missing_ids}",
            )
        logger.warning(
            "LLM explanation response missing entries for ids: %s; using fallback text.",
            missing_ids,
        )

    fallback = "Recommended based on your preferences."
    df = recommendations.copy()
    df["llm_explanation"] = df[id_column].apply(
        lambda x: _find_explanation(x) or fallback
    )
    return df

