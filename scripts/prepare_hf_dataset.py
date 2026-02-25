#!/usr/bin/env python3
"""
Download and transform the Hugging Face Zomato dataset for the recommendation app.

Dataset: https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation
Output: data/processed_zomato.csv (51k+ rows, schema: restaurant_name, location, price_range, rating, cuisine)

Usage:
  pip install datasets
  python scripts/prepare_hf_dataset.py
"""

from __future__ import annotations

import logging
import re
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def _parse_rating(value: str | None) -> float | None:
    """Parse '4.1/5' or '4.1' to float. Return None for invalid values."""
    if value is None or str(value).strip() in ("", "-", "NEW"):
        return None
    s = str(value).strip()
    match = re.search(r"(\d+\.?\d*)", s)
    if match:
        try:
            v = float(match.group(1))
            return v if 0 <= v <= 5 else None
        except ValueError:
            pass
    return None


def _cost_to_price_range(cost: str | int | float | None) -> int | None:
    """
    Map approx_cost(for two people) to price_range 1-4.
    Zomato convention: 1=budget, 2=moderate, 3=upmarket, 4=expensive.
    """
    if cost is None or str(cost).strip() == "":
        return None
    try:
        c = float(str(cost).replace(",", "").strip())
        if c <= 300:
            return 1
        if c <= 600:
            return 2
        if c <= 900:
            return 3
        return 4
    except (ValueError, TypeError):
        return None


def prepare_hf_dataset(output_path: Path | None = None) -> Path:
    """
    Download HF Zomato dataset, transform to app schema, and save CSV.

    Returns
    -------
    Path
        Path to the saved processed CSV.
    """
    try:
        from datasets import load_dataset
    except ImportError as e:
        raise ImportError("Install datasets: pip install datasets") from e

    output_path = output_path or PROJECT_ROOT / "data" / "processed_zomato.csv"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    logger.info("Loading dataset from Hugging Face: ManikaSaini/zomato-restaurant-recommendation")
    ds = load_dataset("ManikaSaini/zomato-restaurant-recommendation", split="train")
    df = ds.to_pandas()

    logger.info("Raw dataset: %d rows, columns: %s", len(df), list(df.columns))

    # Map HF columns to app schema
    # HF: name, location, rate, approx_cost(for two people), cuisines
    rows = []
    for _, row in df.iterrows():
        name = row.get("name")
        location = row.get("location")
        rate = _parse_rating(row.get("rate"))
        cost = row.get("approx_cost(for two people)")
        cuisines = row.get("cuisines")

        if not name or not location:
            continue
        if rate is None:
            continue
        price_range = _cost_to_price_range(cost)
        if price_range is None:
            continue
        cuisine_str = str(cuisines).strip() if cuisines is not None and str(cuisines) != "nan" else ""
        if not cuisine_str or cuisine_str.lower() == "nan":
            cuisine_str = "Other"

        rows.append({
            "restaurant_name": str(name).strip(),
            "location": str(location).strip(),
            "price_range": int(price_range),
            "rating": float(rate),
            "cuisine": cuisine_str,
        })

    out_df = pd.DataFrame(rows)

    # Deduplicate by restaurant_name + location
    out_df = out_df.drop_duplicates(subset=["restaurant_name", "location"])
    out_df = out_df.sort_values(["location", "rating"], ascending=[True, False])

    out_df.to_csv(output_path, index=False)
    logger.info("Saved %d rows to %s", len(out_df), output_path)
    return output_path


if __name__ == "__main__":
    prepare_hf_dataset()
