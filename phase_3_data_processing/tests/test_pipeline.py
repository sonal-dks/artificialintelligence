from pathlib import Path

import pandas as pd

from phase_2_user_input.models import UserQuery
from phase_3_data_processing.pipeline import build_candidate_feature_set


def test_build_candidate_feature_set_end_to_end(tmp_path: Path) -> None:
    processed_csv = tmp_path / "processed_zomato.csv"

    df = pd.DataFrame(
        {
            "restaurant_name": ["A", "B"],
            "location": ["City1", "City2"],
            "price_range": [1, 2],
            "rating": [4.5, 3.0],
            "cuisine": ["Italian", "Indian"],
        },
    )
    df.to_csv(processed_csv, index=False)

    query = UserQuery(
        location=None,
        min_price=0,
        max_price=None,
        min_rating=0.0,
        cuisines=["Italian"],
        max_distance_km=None,
        vegetarian_only=False,
        occasion=None,
        free_text=None,
    )

    candidates = build_candidate_feature_set(processed_csv, query=query, limit=None)

    # Expect only restaurant A to remain due to cuisine preference.
    assert list(candidates["restaurant_name"]) == ["A"]
    assert "popularity_score" in candidates.columns
    assert "cuisine_match_score" in candidates.columns

