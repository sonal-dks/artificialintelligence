import pandas as pd

from phase_1_data_foundation.config import REQUIRED_COLUMNS
from phase_1_data_foundation.data_cleaner import (
    convert_price_range_to_numeric,
    convert_rating_to_numeric,
    handle_missing_values,
    remove_duplicates,
    standardize_column_names,
)


def _build_sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Restaurant Name": ["A", "A", "B", "C", None],
            "Location": ["City1", "City1", "City2", "City3", "City4"],
            "Price Range": ["1", "1", "2", "invalid", "3"],
            "Rating": ["4.5", "4.5", "bad", "3.0", None],
            "Cuisine": ["Italian", "Italian", "Indian", "Chinese", "Thai"],
        },
    )


def test_standardize_column_names() -> None:
    df = _build_sample_df()
    standardized = standardize_column_names(df)
    assert set(standardized.columns) == set(REQUIRED_COLUMNS)


def test_remove_duplicates_removes_duplicate_restaurant_location_pairs() -> None:
    df = _build_sample_df()
    df = standardize_column_names(df)
    deduped = remove_duplicates(df, subset=["restaurant_name", "location"])
    # Original has a duplicate pair for ("A", "City1")
    assert len(deduped) == len(df) - 1


def test_handle_missing_values_drops_rows_with_nulls_in_required_columns() -> None:
    df = _build_sample_df()
    df = standardize_column_names(df)
    cleaned = handle_missing_values(df, required_columns=REQUIRED_COLUMNS)
    # Last row has a null in restaurant_name and rating; should be dropped.
    assert cleaned["restaurant_name"].isna().sum() == 0
    assert len(cleaned) == len(df) - 1


def test_convert_rating_to_numeric_drops_invalid_ratings() -> None:
    df = _build_sample_df()
    df = standardize_column_names(df)
    df = handle_missing_values(df, required_columns=REQUIRED_COLUMNS)
    converted = convert_rating_to_numeric(df, rating_column="rating")
    assert converted["rating"].dtype.kind in {"f", "i"}
    # "bad" rating should be dropped
    assert (converted["rating"] == "bad").sum() == 0
    assert converted["rating"].isna().sum() == 0


def test_convert_price_range_to_numeric_drops_invalid_prices() -> None:
    df = _build_sample_df()
    df = standardize_column_names(df)
    df = handle_missing_values(df, required_columns=REQUIRED_COLUMNS)
    converted = convert_price_range_to_numeric(df, price_column="price_range")
    # "invalid" price row should be dropped
    assert converted["price_range"].dtype.name.startswith("Int")
    assert converted["price_range"].isna().sum() == 0

