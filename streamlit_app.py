#!/usr/bin/env python3
"""
Streamlit app for Zomato AI Restaurant Recommendations.

Run locally:
  streamlit run streamlit_app.py

Deploy on Streamlit Cloud:
  - Point to this repo and set run command: streamlit run streamlit_app.py
  - Add GROQ_API_KEY as a secret in Streamlit Cloud dashboard
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / ".env")
except ImportError:
    pass

import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Zomato AI Recommendations",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Constants (mirror React app) ---
PRICE_OPTIONS = [
    ("Any", None, None),
    ("Budget (₹300 for 2)", 1, 1),
    ("Moderate (₹300–600)", 2, 2),
    ("Premium (₹600+)", 3, 4),
]
RATING_OPTIONS = [("Any", None), ("3.0+", 3.0), ("3.5+", 3.5), ("4.0+", 4.0), ("4.5+", 4.5)]
DISTANCE_OPTIONS = [("Any", None), ("1 km", 1), ("3 km", 3), ("5 km", 5), ("10 km", 10)]
DIETARY_OPTIONS = [("None", ""), ("Vegetarian", "vegetarian"), ("Vegan", "vegan"), ("Halal", "halal")]
OCCASION_OPTIONS = [
    ("Any", ""),
    ("Date Night", "Date Night"),
    ("Family Dinner", "Family Dinner"),
    ("Team Lunch", "Team Lunch"),
    ("Casual", "Casual"),
]


def _get_processed_csv_path() -> Path:
    path = PROJECT_ROOT / "data" / "processed_zomato.csv"
    if path.exists():
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([
        {"restaurant_name": "Toit", "location": "Koramangala", "price_range": 2, "rating": 4.5, "cuisine": "North Indian"},
        {"restaurant_name": "Toscano", "location": "Koramangala", "price_range": 3, "rating": 4.4, "cuisine": "Italian"},
    ]).to_csv(path, index=False)
    return path


@st.cache_data
def _load_metadata():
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
    return {"locations": locations, "cuisines": cuisines}


def _get_llm_client():
    try:
        from phase_4_llm_reasoning.groq_client import GroqLLMClient
        return GroqLLMClient()
    except Exception:
        return None


def _run_recommendations(payload: dict):
    from phase_2_user_input.validator import build_user_query
    from phase_5_recommendation_engine.orchestrator import get_recommendations
    csv_path = _get_processed_csv_path()
    llm_client = _get_llm_client()
    query = build_user_query(payload)
    bundle = get_recommendations(
        csv_path,
        query,
        llm_client=llm_client,
        top_n=5,
        use_llm=llm_client is not None,
    )
    recs = []
    for r in bundle.recommendations:
        recs.append({
            "restaurant_name": r.get("restaurant_name"),
            "location": r.get("location"),
            "rating": r.get("rating"),
            "price_range": r.get("price_range"),
            "cuisine": r.get("cuisine"),
            "explanation": r.get("llm_explanation") or r.get("llm_reason"),
            "explanation_source": r.get("explanation_source", "template"),
        })
    meta = bundle.metadata
    return recs, meta


def _price_label(pr):
    if pr is None:
        return None
    m = {1: "Budget", 2: "Moderate", 3: "Premium", 4: "Premium"}
    return m.get(pr, f"₹×{pr}")


# --- UI ---
def main():
    meta_data = _load_metadata()
    locations = meta_data["locations"]
    cuisines_list = meta_data["cuisines"]

    st.markdown(
        """
        <div style="text-align: center; margin-bottom: 2rem;">
            <h1 style="color: #e23744; font-size: 2rem;">🍽️ Discover the best restaurants near you</h1>
            <p style="color: #6b6b6b;">Personalized recommendations powered by AI</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("filters_form"):
        st.subheader("Filters")
        loc = st.selectbox(
            "Location *",
            options=[""] + (locations or ["Select location"]),
            format_func=lambda x: "Select location" if x == "" else x,
        )
        col1, col2, col3 = st.columns(3)
        with col1:
            selected_cuisines = st.multiselect("Cuisine", options=cuisines_list or [], default=[])
            price_idx = st.selectbox(
                "Price Range",
                options=list(range(len(PRICE_OPTIONS))),
                format_func=lambda i: PRICE_OPTIONS[i][0],
            )
        with col2:
            rating_idx = st.selectbox(
                "Min Rating",
                options=list(range(len(RATING_OPTIONS))),
                format_func=lambda i: RATING_OPTIONS[i][0],
            )
            distance_idx = st.selectbox(
                "Max Distance",
                options=list(range(len(DISTANCE_OPTIONS))),
                format_func=lambda i: DISTANCE_OPTIONS[i][0],
            )
        with col3:
            dietary_idx = st.selectbox(
                "Dietary",
                options=list(range(len(DIETARY_OPTIONS))),
                format_func=lambda i: DIETARY_OPTIONS[i][0],
            )
            occasion_idx = st.selectbox(
                "Occasion",
                options=list(range(len(OCCASION_OPTIONS))),
                format_func=lambda i: OCCASION_OPTIONS[i][0],
            )
        free_text = st.text_area("Free-text preference (optional)", placeholder="e.g. cozy, good for groups", height=80)
        submitted = st.form_submit_button("Find Restaurants")

    if submitted:
        if not (loc and str(loc).strip()):
            st.error("Please select a location.")
        else:
            payload = {"location": str(loc).strip()}
            if selected_cuisines:
                payload["cuisines"] = selected_cuisines
            min_p, max_p = PRICE_OPTIONS[price_idx][1], PRICE_OPTIONS[price_idx][2]
            if min_p is not None:
                payload["min_price"] = min_p
            if max_p is not None:
                payload["max_price"] = max_p
            rv = RATING_OPTIONS[rating_idx][1]
            if rv is not None:
                payload["min_rating"] = float(rv)
            dv = DISTANCE_OPTIONS[distance_idx][1]
            if dv is not None:
                payload["max_distance_km"] = float(dv)
            dietary = DIETARY_OPTIONS[dietary_idx][1]
            if dietary == "vegetarian":
                payload["vegetarian_only"] = True
            if dietary and dietary != "vegetarian":
                ft = (free_text or "").strip()
                payload["free_text"] = f"{ft}. {dietary} options".strip(" .") if ft else f"{dietary} options"
            elif free_text and free_text.strip():
                payload["free_text"] = free_text.strip()
            occ = OCCASION_OPTIONS[occasion_idx][1]
            if occ:
                payload["occasion"] = occ

            with st.spinner("Finding restaurants..."):
                try:
                    recs, meta = _run_recommendations(payload)
                except Exception as e:
                    st.exception(e)
                    recs, meta = [], {}

            if recs:
                summary = f"Showing {meta.get('returned_count', len(recs))} for {meta.get('query_location', loc)}"
                if meta.get("llm_used"):
                    summary += " · AI-ranked"
                st.success(summary)
                if meta.get("llm_used") is False and meta.get("returned_count", 0) > 0:
                    st.info("Using deterministic ranking (AI unavailable)")

                for i, r in enumerate(recs, 1):
                    with st.container():
                        c1, c2 = st.columns([3, 1])
                        with c1:
                            st.markdown(f"### #{i} {r.get('restaurant_name', '—')}")
                        with c2:
                            if r.get("rating") is not None:
                                st.metric("Rating", f"★ {float(r['rating']):.1f}")
                            if r.get("price_range") is not None:
                                st.caption(_price_label(r["price_range"]) or "")
                        if r.get("location"):
                            st.caption(f"📍 {r['location']}")
                        if r.get("cuisine"):
                            st.markdown(f"**Cuisine:** {r['cuisine']}")
                        if r.get("explanation"):
                            st.info(r["explanation"])
                        st.divider()
            else:
                if meta.get("fallback_reason") == "no_candidates":
                    st.warning("No restaurants found. Try widening your filters.")
                else:
                    st.info("No recommendations. Try different filters.")


if __name__ == "__main__":
    main()
