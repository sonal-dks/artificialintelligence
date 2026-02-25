"""
Flask API server for the Zomato AI Restaurant Recommendation Service.

Exposes:
- POST /recommendations - Accept preferences, return AI-powered recommendations
- GET /metadata - Return available cuisines, locations (from dataset if loaded)
"""

from __future__ import annotations

import logging
import os
from pathlib import Path

from flask import Flask, jsonify, request

# Project root for resolving paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)


def _get_processed_csv_path() -> Path:
    """Return path to processed dataset (data/processed_zomato.csv)."""
    path = PROJECT_ROOT / "data" / "processed_zomato.csv"
    if path.exists():
        return path
    # Fallback: create minimal dataset for dev if prepare script wasn't run
    path.parent.mkdir(parents=True, exist_ok=True)
    import pandas as pd
    pd.DataFrame([
        {"restaurant_name": "Toit", "location": "Koramangala", "price_range": 2, "rating": 4.5, "cuisine": "North Indian"},
        {"restaurant_name": "Toscano", "location": "Koramangala", "price_range": 3, "rating": 4.4, "cuisine": "Italian"},
    ]).to_csv(path, index=False)
    logger.warning("processed_zomato.csv not found; created minimal fallback. Run: python scripts/prepare_hf_dataset.py")
    return path


def _get_llm_client():
    """Return Groq client if API key is set, else None."""
    try:
        from phase_4_llm_reasoning.groq_client import GroqLLMClient
        return GroqLLMClient()
    except Exception as e:
        logger.warning("LLM client not available: %s", e)
        return None


@app.route("/recommendations", methods=["POST"])
def recommendations():
    """Accept user preferences and return recommendations."""
    data = request.get_json() or {}
    try:
        from phase_2_user_input.validator import build_user_query
        from phase_5_recommendation_engine.orchestrator import get_recommendations
        from phase_6_response_formatting.formatter import format_recommendation_response

        query = build_user_query(data)
        csv_path = _get_processed_csv_path()
        llm_client = _get_llm_client()
        bundle = get_recommendations(
            csv_path,
            query,
            llm_client=llm_client,
            top_n=5,
            use_llm=llm_client is not None,
        )
        return jsonify(format_recommendation_response(bundle))
    except Exception as e:
        logger.exception("Recommendation request failed")
        return jsonify({"error": str(e)}), 400


@app.route("/metadata", methods=["GET"])
def metadata():
    """Return available cuisines and locations for dropdowns."""
    try:
        import pandas as pd
        csv_path = _get_processed_csv_path()
        df = pd.read_csv(csv_path)
        col = "cuisine" if "cuisine" in df.columns else ("Cuisines" if "Cuisines" in df.columns else None)
        cuisines = (
            sorted(set(
                c.strip()
                for val in df[col].dropna().astype(str)
                for c in str(val).replace(",", ";").split(";")
                if c.strip()
            ))[:50]
            if col else []
        )
        locations = sorted(
            df["location"].dropna().unique().tolist()[:50]
            if "location" in df.columns
            else []
        )
        return jsonify({"cuisines": cuisines, "locations": locations})
    except Exception as e:
        logger.warning("Metadata load failed: %s", e)
        return jsonify({"cuisines": [], "locations": []})


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok"})


def create_app():
    """Factory for creating the Flask app (for testing)."""
    return app
