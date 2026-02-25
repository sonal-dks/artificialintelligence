import pandas as pd
import pytest

from phase_1_data_foundation.config import REQUIRED_COLUMNS
from phase_1_data_foundation.data_validator import validate_required_columns
from phase_1_data_foundation.errors import SchemaValidationError


def test_validate_required_columns_passes_when_all_present() -> None:
    """Validation should pass when all required columns are present."""
    data = {col: [1] for col in REQUIRED_COLUMNS}
    df = pd.DataFrame(data)

    # Should not raise
    validate_required_columns(df, REQUIRED_COLUMNS)


def test_validate_required_columns_raises_when_missing() -> None:
    """Validation should raise when a required column is missing."""
    # Drop one required column
    cols = REQUIRED_COLUMNS[:-1]
    data = {col: [1] for col in cols}
    df = pd.DataFrame(data)

    with pytest.raises(SchemaValidationError):
        validate_required_columns(df, REQUIRED_COLUMNS)

