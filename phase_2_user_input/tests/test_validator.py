import pytest

from phase_2_user_input.errors import UserInputValidationError
from phase_2_user_input.models import UserQuery
from phase_2_user_input.validator import build_user_query


def test_build_user_query_with_minimal_valid_input() -> None:
    raw = {
        "location": "Koramangala",
        "cuisines": "Italian, Chinese",
    }

    query = build_user_query(raw)

    assert isinstance(query, UserQuery)
    assert query.location == "Koramangala"
    assert query.cuisines == ["Italian", "Chinese"]
    assert query.min_price == 0
    assert query.max_price is None
    assert query.min_rating == 0.0
    assert query.vegetarian_only is False


def test_build_user_query_with_full_input_and_parsing() -> None:
    raw = {
        "location": " Indiranagar ",
        "min_price": "100",
        "max_price": "500",
        "min_rating": "4.0",
        "cuisines": ["italian", "mexican"],
        "max_distance_km": "5",
        "vegetarian_only": "yes",
        "occasion": "  date night  ",
        "free_text": "cozy place with outdoor seating ",
    }

    query = build_user_query(raw)

    assert query.location == "Indiranagar"
    assert query.min_price == 100
    assert query.max_price == 500
    assert query.min_rating == 4.0
    assert query.cuisines == ["Italian", "Mexican"]
    assert query.max_distance_km == 5.0
    assert query.vegetarian_only is True
    assert query.occasion == "date night"
    assert query.free_text == "cozy place with outdoor seating"


def test_build_user_query_raises_on_invalid_price_order() -> None:
    raw = {
        "min_price": 500,
        "max_price": 100,
    }

    with pytest.raises(UserInputValidationError):
        build_user_query(raw)


def test_build_user_query_raises_on_invalid_rating() -> None:
    raw = {
        "min_rating": "6.0",  # Above MAX_RATING (5.0)
    }

    with pytest.raises(UserInputValidationError):
        build_user_query(raw)


def test_build_user_query_raises_on_invalid_distance() -> None:
    raw = {
        "max_distance_km": "-1",
    }

    with pytest.raises(UserInputValidationError):
        build_user_query(raw)


def test_build_user_query_raises_on_invalid_boolean() -> None:
    raw = {
        "vegetarian_only": "maybe",
    }

    with pytest.raises(UserInputValidationError):
        build_user_query(raw)

