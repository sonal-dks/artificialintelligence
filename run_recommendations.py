#!/usr/bin/env python3
"""
Runnable script to get AI-powered restaurant recommendations using the Groq API.

This script chains Phase 2 (user input) → Phase 3 (filtering) → Phase 4 (LLM re-rank + explain)
with real Groq API calls.

Usage:
  1. Prepare dataset (one-time):
     python scripts/prepare_hf_dataset.py

  2. Set GROQ_API_KEY:
     export GROQ_API_KEY="your-key-here"

  3. Run:
     python run_recommendations.py [path/to/processed_zomato.csv]

  If no CSV path is given, uses data/processed_zomato.csv.
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

# Load .env if python-dotenv is installed (optional)
PROJECT_ROOT = Path(__file__).resolve().parent
try:
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / ".env")
except ImportError:
    pass

# Ensure project root is on path
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from phase_2_user_input.validator import build_user_query
from phase_3_data_processing.pipeline import build_candidate_feature_set
from phase_4_llm_reasoning.client import LLMConfig
from phase_4_llm_reasoning.groq_client import GroqLLMClient
from phase_4_llm_reasoning.reasoning import (
    generate_explanations_with_llm,
    rerank_candidates_with_llm,
)

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# Sample preferences - edit these or extend to accept CLI args
SAMPLE_PREFERENCES = {
    "location": "Koramangala",
    "min_price": 1,
    "max_price": 3,
    "min_rating": 4.0,
    "cuisines": "Italian, North Indian, Chinese",
    "occasion": "casual dinner",
    "free_text": "good for groups",
}

DEFAULT_CSV = PROJECT_ROOT / "data" / "processed_zomato.csv"


def _get_processed_csv(csv_path: Path | None) -> Path:
    """Return path to processed CSV. Raises if not found."""
    path = Path(csv_path) if csv_path else DEFAULT_CSV
    if path.exists():
        return path
    logger.error(
        "Dataset not found at %s. Run: python scripts/prepare_hf_dataset.py",
        path,
    )
    raise SystemExit(1)


def main() -> None:
    csv_arg = sys.argv[1] if len(sys.argv) > 1 else None
    csv_path = Path(csv_arg) if csv_arg else None
    processed_csv = _get_processed_csv(csv_path)

    # Phase 2: Build UserQuery
    query = build_user_query(SAMPLE_PREFERENCES)
    logger.info("User query: location=%s, cuisines=%s", query.location, query.cuisines)

    # Phase 3: Filter candidates and add features
    candidates = build_candidate_feature_set(processed_csv, query, limit=10)
    if candidates.empty:
        logger.warning("No candidates found for your preferences. Try relaxing filters.")
        return

    logger.info("Found %d candidate(s). Calling Groq for re-ranking...", len(candidates))

    # Phase 4: Groq re-rank + explanations
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        logger.error(
            "GROQ_API_KEY not set. Add it to .env as GROQ_API_KEY=gsk_your_key "
            "or export GROQ_API_KEY=... Get a key at https://console.groq.com/"
        )
        sys.exit(1)
    client = GroqLLMClient()
    config = LLMConfig()

    reranked = rerank_candidates_with_llm(candidates, query, client, config=config)
    top_n = reranked.head(5)
    explained = generate_explanations_with_llm(
        top_n, query, client, config=config, strict=False
    )

    # Print results
    print("\n" + "=" * 60)
    print("AI RESTAURANT RECOMMENDATIONS")
    print("=" * 60)
    for i, row in explained.iterrows():
        print(f"\n{i + 1}. {row['restaurant_name']}")
        print(f"   Location: {row['location']} | Rating: {row['rating']} | Price: {row['price_range']}")
        print(f"   Cuisine: {row['cuisine']}")
        if "llm_reason" in row:
            print(f"   Why: {row['llm_reason']}")
        if "llm_explanation" in row:
            print(f"   Explanation: {row['llm_explanation']}")
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
