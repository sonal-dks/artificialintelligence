import pandas as pd

from phase_2_user_input.models import UserQuery
from phase_3_data_processing.selection import filter_candidates


def _build_dataset() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "restaurant_name": ["A", "B", "C", "D"],
            "location": ["City1", "City1", "City2", "City1"],
            "price_range": [1, 2, 3, 4],
            "rating": [4.5, 4.0, 3.0, 5.0],
            "cuisine": ["Italian", "Chinese", "Indian", "Italian, Chinese"],
        },
    )


def test_filter_candidates_filters_by_location_rating_and_price() -> None:
    df = _build_dataset()
    query = UserQuery(
        location="City1",
        min_price=1,
        max_price=2,
        min_rating=4.0,
        cuisines=[],
        max_distance_km=None,
        vegetarian_only=False,
        occasion=None,
        free_text=None,
    )

    candidates = filter_candidates(df, query=query, limit=None)

    # Only A and B are in City1; D is too expensive; all meet rating >= 4.0.
    assert list(candidates["restaurant_name"]) == ["A", "B"]


def test_filter_candidates_filters_by_cuisine_preference() -> None:
    df = _build_dataset()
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

    candidates = filter_candidates(df, query=query, limit=None)

    # A and D mention Italian.
    assert set(candidates["restaurant_name"]) == {"A", "D"}


def test_filter_candidates_respects_limit() -> None:
    df = _build_dataset()
    query = UserQuery(
        location=None,
        min_price=0,
        max_price=None,
        min_rating=0.0,
        cuisines=[],
        max_distance_km=None,
        vegetarian_only=False,
        occasion=None,
        free_text=None,
    )

    candidates = filter_candidates(df, query=query, limit=2)
    assert len(candidates) == 2

