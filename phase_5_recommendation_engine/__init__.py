"""
Phase 5 – Recommendation Engine for the Zomato AI Restaurant Recommendation Service.

This package orchestrates the end-to-end flow:
- Receives UserQuery from Phase 2.
- Invokes Phase 3 (candidate selection + feature engineering).
- Optionally invokes Phase 4 (LLM re-ranking and explanations).
- Produces a final RecommendationBundle with explainability.
"""
