"""
Prompt construction utilities for LLM-based re-ranking and explanations.
"""

from __future__ import annotations

from typing import Iterable

import pandas as pd

from phase_2_user_input.models import UserQuery


def build_user_summary(query: UserQuery) -> str:
    """
    Build a short natural-language summary of user preferences.
    """
    parts: list[str] = []

    if query.location:
        parts.append(f"in {query.location}")

    parts.append(f"rating at least {query.min_rating:.1f}")

    if query.max_price is not None:
        parts.append(f"price between {query.min_price} and {query.max_price}")
    else:
        parts.append(f"price at least {query.min_price}")

    if query.cuisines:
        cuisines_str = ", ".join(query.cuisines)
        parts.append(f"cuisines: {cuisines_str}")

    if query.vegetarian_only:
        parts.append("vegetarian-only options")

    if query.occasion:
        parts.append(f"for {query.occasion}")

    if query.free_text:
        parts.append(f"extra preference description: {query.free_text!r}")

    return "; ".join(parts)


def _serialize_candidate_row(row: pd.Series, fields: Iterable[str]) -> str:
    data = {field: row.get(field) for field in fields}
    return ", ".join(f"{key}={value}" for key, value in data.items())


def build_rerank_prompt(
    query: UserQuery,
    candidates: pd.DataFrame,
    id_column: str = "restaurant_name",
) -> str:
    """
    Build a prompt asking the LLM to re-rank candidate restaurants.

    The expected response format is a JSON array like:
    [
      {"id": "<id_value>", "rank": 1, "reason": "<short reason>"},
      ...
    ]
    """
    user_summary = build_user_summary(query)

    candidate_lines: list[str] = []
    for _, row in candidates.iterrows():
        identifier = str(row[id_column])
        serialized = _serialize_candidate_row(
            row,
            fields=[
                id_column,
                "location",
                "rating",
                "price_range",
                "cuisine",
            ],
        )
        candidate_lines.append(f"- [{identifier}] {serialized}")

    candidates_block = "\n".join(candidate_lines)

    instructions = (
        "You are a restaurant recommendation assistant.\n"
        "You will receive a list of candidate restaurants and a summary of user preferences.\n"
        "Re-rank ONLY the provided candidates from best to worst for this user.\n"
        "Return a JSON array where each element has: id, rank (1 is best), and reason.\n"
        "Do not include any restaurants that are not in the candidate list."
    )

    return (
        f"{instructions}\n\n"
        f"User preferences: {user_summary}\n\n"
        f"Candidates:\n{candidates_block}\n\n"
        "Respond with JSON only, no extra text."
    )


def build_explanation_prompt(
    query: UserQuery,
    recommendations: pd.DataFrame,
    id_column: str = "restaurant_name",
) -> str:
    """
    Build a prompt asking the LLM to generate short explanations for
    the final recommendations.
    """
    user_summary = build_user_summary(query)

    rec_lines: list[str] = []
    for _, row in recommendations.iterrows():
        identifier = str(row[id_column])
        serialized = _serialize_candidate_row(
            row,
            fields=[id_column, "location", "rating", "price_range", "cuisine"],
        )
        rec_lines.append(f"- [{identifier}] {serialized}")

    rec_block = "\n".join(rec_lines)

    instructions = (
        "You are explaining restaurant recommendations to a user.\n"
        "For each restaurant, provide a short, human-friendly explanation "
        "of why it matches the user's preferences.\n"
        "Return a JSON array where each element has: id and explanation."
    )

    return (
        f"{instructions}\n\n"
        f"User preferences: {user_summary}\n\n"
        f"Recommended restaurants:\n{rec_block}\n\n"
        "Respond with JSON only, no extra text."
    )

