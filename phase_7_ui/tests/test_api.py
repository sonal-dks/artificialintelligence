"""Unit tests for Phase 7 API endpoints."""

import json
from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest

# Ensure project root on path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
import sys
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from phase_7_ui.api.server import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_health_endpoint(client):
    """GET /health returns ok."""
    r = client.get("/health")
    assert r.status_code == 200
    data = r.get_json()
    assert data["status"] == "ok"


def test_metadata_endpoint(client):
    """GET /metadata returns cuisines and locations."""
    r = client.get("/metadata")
    assert r.status_code == 200
    data = r.get_json()
    assert "cuisines" in data
    assert "locations" in data
    assert isinstance(data["cuisines"], list)
    assert isinstance(data["locations"], list)


def test_recommendations_endpoint_with_valid_preferences(client):
    """POST /recommendations returns recommendations for valid preferences."""
    payload = {
        "location": "Koramangala",
        "min_price": 1,
        "max_price": 3,
        "min_rating": 4.0,
        "cuisines": "Italian, Chinese",
    }
    r = client.post(
        "/recommendations",
        data=json.dumps(payload),
        content_type="application/json",
    )
    assert r.status_code == 200
    data = r.get_json()
    assert "recommendations" in data
    assert "metadata" in data
    assert "version" in data
    assert isinstance(data["recommendations"], list)
    assert data["metadata"]["returned_count"] == len(data["recommendations"])


def test_recommendations_endpoint_with_minimal_payload(client):
    """POST /recommendations accepts minimal payload."""
    r = client.post(
        "/recommendations",
        data=json.dumps({}),
        content_type="application/json",
    )
    assert r.status_code == 200
    data = r.get_json()
    assert "recommendations" in data
    assert "metadata" in data


def test_recommendations_endpoint_with_invalid_payload_returns_400(client):
    """POST /recommendations returns 400 for invalid data that breaks Phase 2."""
    # min_price > max_price causes Phase 2 validation to raise
    payload = {"min_price": 500, "max_price": 100}
    r = client.post(
        "/recommendations",
        data=json.dumps(payload),
        content_type="application/json",
    )
    assert r.status_code == 400
    data = r.get_json()
    assert "error" in data
