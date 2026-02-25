"""
Validation and construction of normalized UserQuery objects.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from . import config
from .errors import UserInputValidationError
from .models import UserQuery
from .normalization import normalize_cuisines, normalize_location

logger = logging.getLogger(__name__)


def _parse_optional_bool(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, bool):
        return value

    str_val = str(value).strip().lower()
    if str_val in {"true", "1", "yes", "y"}:
        return True
    if str_val in {"false", "0", "no", "n"}:
        return False

    raise UserInputValidationError(f"Invalid boolean value: {value!r}")


def _parse_optional_float(
    value: Any,
    *,
    field_name: str,
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
    default: Optional[float] = None,
) -> Optional[float]:
    if value is None or value == "":
        return default

    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise UserInputValidationError(f"Invalid float for {field_name}: {value!r}") from exc

    if min_value is not None and number < min_value:
        raise UserInputValidationError(
            f"{field_name} must be >= {min_value}, got {number}",
        )
    if max_value is not None and number > max_value:
        raise UserInputValidationError(
            f"{field_name} must be <= {max_value}, got {number}",
        )
    return number


def _parse_optional_int(
    value: Any,
    *,
    field_name: str,
    min_value: Optional[int] = None,
    default: Optional[int] = None,
) -> Optional[int]:
    if value is None or value == "":
        return default

    try:
        number = int(value)
    except (TypeError, ValueError) as exc:
        raise UserInputValidationError(f"Invalid integer for {field_name}: {value!r}") from exc

    if min_value is not None and number < min_value:
        raise UserInputValidationError(
            f"{field_name} must be >= {min_value}, got {number}",
        )
    return number


def build_user_query(raw: Dict[str, Any]) -> UserQuery:
    """
    Build a normalized UserQuery from a raw preferences dictionary.

    Expected keys (all optional unless noted in later phases):
    - location: str
    - min_price: int
    - max_price: int
    - min_rating: float
    - cuisines: list[str] or comma-separated str
    - max_distance_km: float
    - vegetarian_only: bool or truthy/falsey string
    - occasion: str
    - free_text: str

    Raises
    ------
    UserInputValidationError
        If values are inconsistent or invalid (e.g., min_price > max_price).
    """
    location = normalize_location(raw.get("location"))

    min_price = _parse_optional_int(
        raw.get("min_price"),
        field_name="min_price",
        min_value=0,
        default=config.DEFAULT_MIN_PRICE,
    )
    max_price = _parse_optional_int(
        raw.get("max_price"),
        field_name="max_price",
        min_value=0,
        default=config.DEFAULT_MAX_PRICE,
    )

    if max_price is not None and min_price is not None and min_price > max_price:
        raise UserInputValidationError(
            f"min_price ({min_price}) cannot be greater than max_price ({max_price})",
        )

    min_rating = _parse_optional_float(
        raw.get("min_rating"),
        field_name="min_rating",
        min_value=config.MIN_RATING,
        max_value=config.MAX_RATING,
        default=config.DEFAULT_MIN_RATING,
    )

    max_distance_km = _parse_optional_float(
        raw.get("max_distance_km"),
        field_name="max_distance_km",
        min_value=config.MIN_DISTANCE_KM,
        max_value=config.MAX_DISTANCE_KM,
        default=None,
    )

    vegetarian_only = _parse_optional_bool(raw.get("vegetarian_only"))

    cuisines = normalize_cuisines(raw.get("cuisines"))

    occasion_raw: Optional[str] = raw.get("occasion")
    occasion = occasion_raw.strip() if isinstance(occasion_raw, str) else None
    occasion = occasion or None

    free_text_raw: Optional[str] = raw.get("free_text")
    free_text = free_text_raw.strip() if isinstance(free_text_raw, str) else None
    free_text = free_text or None

    query = UserQuery(
        location=location,
        min_price=min_price or 0,
        max_price=max_price,
        min_rating=min_rating or config.DEFAULT_MIN_RATING,
        cuisines=cuisines,
        max_distance_km=max_distance_km,
        vegetarian_only=vegetarian_only,
        occasion=occasion,
        free_text=free_text,
    )

    logger.info("Built UserQuery: %s", query)
    return query

