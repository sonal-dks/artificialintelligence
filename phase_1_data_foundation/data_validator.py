"""
Schema validation utilities for the Zomato dataset.
"""

from __future__ import annotations

import logging
from typing import Iterable, List

import pandas as pd

from .config import REQUIRED_COLUMNS
from .errors import SchemaValidationError

logger = logging.getLogger(__name__)


def validate_required_columns(
    df: pd.DataFrame,
    required_columns: Iterable[str] | None = None,
) -> None:
    """
    Validate that all required columns are present in the dataframe.

    Parameters
    ----------
    df:
        Input dataframe.
    required_columns:
        Iterable of required column names. Defaults to REQUIRED_COLUMNS.

    Raises
    ------
    SchemaValidationError
        If one or more required columns are missing.
    """
    required: List[str] = list(required_columns or REQUIRED_COLUMNS)
    present = set(df.columns)
    missing = [col for col in required if col not in present]

    if missing:
        logger.error("Missing required columns: %s", missing)
        raise SchemaValidationError(f"Missing required columns: {missing}")

    logger.info("All required columns are present.")

