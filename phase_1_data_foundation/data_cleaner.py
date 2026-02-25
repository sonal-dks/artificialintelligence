"""
Data cleaning and transformation utilities for the Zomato dataset.
"""

from __future__ import annotations

import logging
import re
from typing import Iterable, List, Optional

import pandas as pd

from .config import REQUIRED_COLUMNS

logger = logging.getLogger(__name__)


def standardize_column_name(name: str) -> str:
    """
    Standardize a single column name to snake_case.

    Parameters
    ----------
    name:
        Original column name.

    Returns
    -------
    str
        Standardized column name.
    """
    normalized = name.strip().lower()
    normalized = re.sub(r"[^0-9a-z]+", "_", normalized)
    normalized = re.sub(r"_+", "_", normalized).strip("_")
    return normalized


def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize column names in the dataframe.

    Returns a new dataframe with standardized column names.
    """
    new_columns = {col: standardize_column_name(col) for col in df.columns}
    logger.info("Standardizing column names: %s", new_columns)
    return df.rename(columns=new_columns)


def remove_duplicates(
    df: pd.DataFrame,
    subset: Optional[Iterable[str]] = None,
) -> pd.DataFrame:
    """
    Remove duplicate rows from the dataframe.

    Parameters
    ----------
    df:
        Input dataframe.
    subset:
        Optional column subset used to identify duplicates.

    Returns
    -------
    pd.DataFrame
        Dataframe without duplicate rows.
    """
    before = len(df)
    cleaned = df.drop_duplicates(subset=list(subset) if subset is not None else None)
    after = len(cleaned)
    logger.info("Removed %d duplicate rows", before - after)
    return cleaned


def handle_missing_values(
    df: pd.DataFrame,
    required_columns: Optional[List[str]] = None,
) -> pd.DataFrame:
    """
    Handle missing values by dropping rows with nulls in required columns.

    Parameters
    ----------
    df:
        Input dataframe.
    required_columns:
        Columns that must not contain nulls. Defaults to REQUIRED_COLUMNS.
    """
    required = required_columns or REQUIRED_COLUMNS
    before = len(df)
    cleaned = df.dropna(subset=required)
    after = len(cleaned)
    logger.info(
        "Dropped %d rows with missing values in required columns",
        before - after,
    )
    return cleaned


def convert_rating_to_numeric(df: pd.DataFrame, rating_column: str = "rating") -> pd.DataFrame:
    """
    Convert the rating column to numeric, dropping rows where conversion fails.

    Parameters
    ----------
    df:
        Input dataframe.
    rating_column:
        Name of the rating column after standardization.
    """
    if rating_column not in df.columns:
        logger.warning("Rating column '%s' not found; skipping conversion", rating_column)
        return df

    before = len(df)
    df = df.copy()
    df[rating_column] = pd.to_numeric(df[rating_column], errors="coerce")
    cleaned = df.dropna(subset=[rating_column])
    after = len(cleaned)
    logger.info(
        "Converted rating to numeric and dropped %d rows with non-numeric ratings",
        before - after,
    )
    return cleaned


def convert_price_range_to_numeric(
    df: pd.DataFrame,
    price_column: str = "price_range",
) -> pd.DataFrame:
    """
    Convert the price range column to integers where possible.

    Rows with non-convertible values are dropped.
    """
    if price_column not in df.columns:
        logger.warning("Price column '%s' not found; skipping conversion", price_column)
        return df

    before = len(df)
    df = df.copy()
    df[price_column] = pd.to_numeric(df[price_column], errors="coerce").astype("Int64")
    cleaned = df.dropna(subset=[price_column])
    after = len(cleaned)
    logger.info(
        "Converted price_range to numeric and dropped %d rows with invalid values",
        before - after,
    )
    return cleaned

