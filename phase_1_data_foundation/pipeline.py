"""
End-to-end Phase 1 data foundation pipeline.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Union

import pandas as pd

from .config import REQUIRED_COLUMNS
from .data_cleaner import (
    convert_price_range_to_numeric,
    convert_rating_to_numeric,
    handle_missing_values,
    remove_duplicates,
    standardize_column_names,
)
from .data_loader import PathLike, load_dataset
from .data_saver import save_processed_dataset
from .data_validator import validate_required_columns

logger = logging.getLogger(__name__)


def build_processed_dataset(
    input_csv: PathLike,
    output_csv: PathLike,
) -> pd.DataFrame:
    """
    Run the full Phase 1 pipeline: load → standardize → validate → clean → save.

    Parameters
    ----------
    input_csv:
        Path to the raw Zomato CSV.
    output_csv:
        Path where the processed CSV should be written.

    Returns
    -------
    pd.DataFrame
        Processed dataframe that was saved to disk.
    """
    logger.info("Starting Phase 1 data foundation pipeline.")

    # 1. Load
    df = load_dataset(input_csv)

    # 2. Standardize column names
    df = standardize_column_names(df)

    # 3. Validate schema
    validate_required_columns(df, REQUIRED_COLUMNS)

    # 4. Remove duplicates (by restaurant + location)
    df = remove_duplicates(df, subset=["restaurant_name", "location"])

    # 5. Handle missing values on required columns
    df = handle_missing_values(df, required_columns=REQUIRED_COLUMNS)

    # 6. Convert data types
    df = convert_rating_to_numeric(df, rating_column="rating")
    df = convert_price_range_to_numeric(df, price_column="price_range")

    # 7. Save processed dataset
    save_processed_dataset(df, output_csv)

    logger.info("Phase 1 pipeline complete. Final shape: %d rows, %d columns", df.shape[0], df.shape[1])
    return df

