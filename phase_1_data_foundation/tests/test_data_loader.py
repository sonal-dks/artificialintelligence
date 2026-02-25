from pathlib import Path

import pandas as pd
import pytest

from phase_1_data_foundation.data_loader import load_dataset
from phase_1_data_foundation.errors import DataLoadError


def test_load_dataset_valid_path(tmp_path: Path) -> None:
    """Dataset should load correctly from a valid CSV path."""
    csv_path = tmp_path / "sample.csv"
    df = pd.DataFrame({"restaurant_name": ["A"], "location": ["City"]})
    df.to_csv(csv_path, index=False)

    loaded = load_dataset(csv_path)
    assert not loaded.empty
    assert list(loaded.columns) == ["restaurant_name", "location"]


def test_load_dataset_invalid_path_raises(tmp_path: Path) -> None:
    """Invalid path should raise DataLoadError."""
    csv_path = tmp_path / "non_existent.csv"

    with pytest.raises(DataLoadError):
        load_dataset(csv_path)

