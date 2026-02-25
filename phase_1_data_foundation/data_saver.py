"""
Utilities for persisting processed Zomato datasets.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Union

import pandas as pd

logger = logging.getLogger(__name__)

PathLike = Union[str, Path]


def save_processed_dataset(df: pd.DataFrame, path: PathLike) -> Path:
    """
    Save the processed dataset to a CSV file.

    Parameters
    ----------
    df:
        Processed dataframe to save.
    path:
        Target CSV path.

    Returns
    -------
    Path
        Path to the saved file.
    """
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    logger.info("Saving processed dataset to %s", output_path)
    df.to_csv(output_path, index=False)
    return output_path

