"""
Normalization utilities for user-provided preference fields.
"""

from __future__ import annotations

import logging
import re
from typing import Iterable, List, Optional, Sequence

from .config import CUISINE_SEPARATOR_CHARS

logger = logging.getLogger(__name__)


def _split_multi_value_string(value: str, separators: Sequence[str]) -> List[str]:
    pattern = "|".join(re.escape(sep) for sep in separators)
    parts = re.split(pattern, value)
    return [part.strip() for part in parts if part.strip()]


def normalize_cuisine_value(value: str) -> str:
    """
    Normalize a single cuisine string.
    """
    normalized = value.strip()
    # Use title case for readability, but keep semantics simple.
    return normalized.title()


def normalize_cuisines(raw: Optional[Iterable[str] | str]) -> List[str]:
    """
    Normalize user-provided cuisines into a list of canonical strings.

    Accepts:
    - None
    - A single string (possibly comma/semicolon separated)
    - An iterable of strings
    """
    if raw is None:
        return []

    cuisines: List[str] = []

    if isinstance(raw, str):
        items = _split_multi_value_string(raw, CUISINE_SEPARATOR_CHARS)
    else:
        items = []
        for item in raw:
            if item is None:
                continue
            items.extend(_split_multi_value_string(str(item), CUISINE_SEPARATOR_CHARS))

    for item in items:
        normalized = normalize_cuisine_value(item)
        cuisines.append(normalized)

    # Deduplicate while preserving order.
    seen = set()
    unique_cuisines: List[str] = []
    for cuisine in cuisines:
        if cuisine not in seen:
            seen.add(cuisine)
            unique_cuisines.append(cuisine)

    logger.info("Normalized cuisines: %s", unique_cuisines)
    return unique_cuisines


def normalize_location(raw: Optional[str]) -> Optional[str]:
    """
    Normalize a free-form location string.
    """
    if raw is None:
        return None
    normalized = raw.strip()
    return normalized or None

