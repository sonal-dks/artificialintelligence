import pandas as pd

from phase_3_data_processing.features import (
    add_basic_feature_set,
    add_cuisine_match_score,
    add_popularity_score,
)


def _build_base_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "restaurant_name": ["A", "B", "C"],
            "location": ["City1", "City1", "City2"],
            "price_range": [1, 2, 3],
            "rating": [4.5, 3.5, 4.0],
            "cuisine": ["Italian, Chinese", "Indian", "Thai"],
        },
    )


def test_add_popularity_score_without_votes_uses_rating() -> None:
    df = _build_base_df()
    enriched = add_popularity_score(df)
    assert "popularity_score" in enriched.columns
    assert all(enriched["popularity_score"] == enriched["rating"])


def test_add_popularity_score_with_votes_uses_rating_and_votes() -> None:
    df = _build_base_df()
    df["votes"] = [100, 50, 0]

    enriched = add_popularity_score(df)
    assert "popularity_score" in enriched.columns
    # Popularity for restaurant with more votes should be higher if ratings are similar.
    assert enriched.loc[0, "popularity_score"] > enriched.loc[1, "popularity_score"]


def test_add_cuisine_match_score_with_preferences() -> None:
    df = _build_base_df()
    enriched = add_cuisine_match_score(df, user_cuisines=["Italian"])

    assert "cuisine_match_score" in enriched.columns
    # First row mentions Italian, others do not.
    assert enriched.loc[0, "cuisine_match_score"] == 1.0
    assert enriched.loc[1, "cuisine_match_score"] == 0.0
    assert enriched.loc[2, "cuisine_match_score"] == 0.0


def test_add_cuisine_match_score_without_preferences_sets_all_ones() -> None:
    df = _build_base_df()
    enriched = add_cuisine_match_score(df, user_cuisines=[])

    assert "cuisine_match_score" in enriched.columns
    assert all(enriched["cuisine_match_score"] == 1.0)


def test_add_basic_feature_set_adds_expected_columns() -> None:
    df = _build_base_df()
    enriched = add_basic_feature_set(df, user_cuisines=["Italian"])

    assert "popularity_score" in enriched.columns
    assert "cuisine_match_score" in enriched.columns
    # Original required columns are preserved.
    assert "restaurant_name" in enriched.columns
    assert "rating" in enriched.columns

