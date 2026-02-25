"""
End-to-end Phase 3 pipeline: from processed dataset + UserQuery to
candidate set with engineered features.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Union

import pandas as pd

from .features import add_basic_feature_set
from .selection import filter_candidates
from phase_1_data_foundation.data_loader import PathLike, load_dataset
from phase_2_user_input.models import UserQuery

logger = logging.getLogger(__name__)


def build_candidate_feature_set(
    processed_csv: PathLike,
    query: UserQuery,
    *,
    limit: int | None = None,
) -> pd.DataFrame:
    """
    Load the processed dataset and produce a candidate feature set for a query.

    Parameters
    ----------
    processed_csv:
        Path to the Phase 1 processed Zomato dataset.
    query:
        Normalized UserQuery object from Phase 2.
    limit:
        Optional hard limit on the number of candidates (overrides default).

    Returns
    -------
    pd.DataFrame
        Candidate restaurants with engineered features.
    """
    logger.info("Building candidate feature set from %s", processed_csv)
    df = load_dataset(processed_csv)
    candidates = filter_candidates(df, query=query, limit=limit)
    if candidates.empty:
        return candidates
    candidates_with_features = add_basic_feature_set(
        candidates,
        user_cuisines=query.cuisines,
    )
    logger.info(
        "Built candidate feature set with shape: %d rows, %d columns",
        candidates_with_features.shape[0],
        candidates_with_features.shape[1],
    )
    return candidates_with_features

