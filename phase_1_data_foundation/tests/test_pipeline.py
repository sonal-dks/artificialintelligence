from pathlib import Path

import pandas as pd

from phase_1_data_foundation.config import REQUIRED_COLUMNS
from phase_1_data_foundation.pipeline import build_processed_dataset


def test_build_processed_dataset_end_to_end(tmp_path: Path) -> None:
    """End-to-end test for the Phase 1 pipeline."""
    raw_csv = tmp_path / "raw_zomato.csv"
    processed_csv = tmp_path / "processed_zomato.csv"

    # Build a minimal but representative raw dataset
    df_raw = pd.DataFrame(
        {
            "Restaurant Name": ["A", "A", "B", None],
            "Location": ["City1", "City1", "City2", "City3"],
            "Price Range": ["1", "1", "2", "3"],
            "Rating": ["4.5", "4.5", "3.5", "4.0"],
            "Cuisine": ["Italian", "Italian", "Indian", "Thai"],
        },
    )
    df_raw.to_csv(raw_csv, index=False)

    processed = build_processed_dataset(raw_csv, processed_csv)

    # Basic checks on processed dataframe
    assert set(REQUIRED_COLUMNS).issubset(processed.columns)
    assert not processed.empty
    assert processed_csv.exists()

