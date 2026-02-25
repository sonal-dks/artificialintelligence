"""
Data loading utilities for the Zomato dataset.
"""

from pathlib import Path
from typing import Union

import logging
import pandas as pd

from .config import DEFAULT_CSV_ENCODING, DEFAULT_CSV_SEPARATOR
from .errors import DataLoadError

logger = logging.getLogger(__name__)


PathLike = Union[str, Path]


def load_dataset(path: PathLike, encoding: str = DEFAULT_CSV_ENCODING) -> pd.DataFrame:
    """
    Load the Zomato dataset from a CSV file.

    Parameters
    ----------
    path:
        Path to the CSV file.
    encoding:
        Encoding used to read the CSV file.

    Returns
    -------
    pd.DataFrame
        Loaded dataset.

    Raises
    ------
    DataLoadError
        If the file does not exist or cannot be read.
    """
    csv_path = Path(path)
    logger.info("Loading dataset from %s", csv_path)

    if not csv_path.exists():
        logger.error("Dataset file not found at %s", csv_path)
        raise DataLoadError(f"Dataset file not found: {csv_path}")

    try:
        df = pd.read_csv(csv_path, encoding=encoding, sep=DEFAULT_CSV_SEPARATOR)
    except Exception as exc:  # noqa: BLE001
        logger.exception("Failed to read CSV at %s", csv_path)
        raise DataLoadError(f"Failed to read dataset: {csv_path}") from exc

    logger.info("Loaded dataset with %d rows and %d columns", df.shape[0], df.shape[1])
    return df

