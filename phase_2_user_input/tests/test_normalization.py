from phase_2_user_input.normalization import normalize_cuisines, normalize_location


def test_normalize_cuisines_from_comma_separated_string() -> None:
    raw = "italian, chinese ; indian/Thai"
    cuisines = normalize_cuisines(raw)
    assert cuisines == ["Italian", "Chinese", "Indian", "Thai"]


def test_normalize_cuisines_from_list_with_duplicates_and_whitespace() -> None:
    raw = [" italian ", "Italian", "CHINESE"]
    cuisines = normalize_cuisines(raw)
    assert cuisines == ["Italian", "Chinese"]


def test_normalize_cuisines_none_returns_empty_list() -> None:
    assert normalize_cuisines(None) == []


def test_normalize_location_trims_and_preserves_value() -> None:
    assert normalize_location("  Koramangala  ") == "Koramangala"


def test_normalize_location_none_returns_none() -> None:
    assert normalize_location(None) is None

