"""
Feature engineering utilities for restaurant candidates.
"""

from __future__ import annotations

import logging
from typing import Iterable

import numpy as np
import pandas as pd

from .config import REQUIRED_PROCESSED_COLUMNS

logger = logging.getLogger(__name__)


def add_popularity_score(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add a `popularity_score` column to the dataframe.

    If a `votes` column is present, use rating * log1p(votes) to
    combine rating and engagement. Otherwise, fall back to `rating`
    as the popularity proxy.
    """
    if "rating" not in df.columns:
        raise ValueError("Expected 'rating' column to compute popularity_score.")

    df = df.copy()
    if "votes" in df.columns:
        logger.info("Computing popularity_score using rating and votes.")
        df["popularity_score"] = df["rating"] * np.log1p(df["votes"])
    else:
        logger.info("Computing popularity_score using rating only (no votes column).")
        df["popularity_score"] = df["rating"]

    return df


def add_cuisine_match_score(
    df: pd.DataFrame,
    user_cuisines: Iterable[str],
) -> pd.DataFrame:
    """
    Add a binary `cuisine_match_score` column indicating whether a restaurant's
    cuisine text matches any of the user's preferred cuisines.

    Matching is case-insensitive and uses simple substring containment.
    """
    df = df.copy()
    preferred = [c.lower() for c in user_cuisines]

    if not preferred:
        # No explicit cuisine preference – treat all equally (score 1).
        df["cuisine_match_score"] = 1.0
        return df

    def _matches(text: str) -> float:
        lower_text = str(text).lower()
        return 1.0 if any(c in lower_text for c in preferred) else 0.0

    df["cuisine_match_score"] = df["cuisine"].apply(_matches)
    return df


def add_basic_feature_set(
    df: pd.DataFrame,
    user_cuisines: Iterable[str],
) -> pd.DataFrame:
    """
    Compute a basic feature set for candidate restaurants.

    This function is deliberately simple and deterministic. It can be extended
    in later phases with more sophisticated features.
    """
    for col in REQUIRED_PROCESSED_COLUMNS:
        if col not in df.columns:
            raise ValueError(f"Required column missing for feature engineering: {col}")

    df = add_popularity_score(df)
    df = add_cuisine_match_score(df, user_cuisines=user_cuisines)
    return df

