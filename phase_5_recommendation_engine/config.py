"""
Configuration for Phase 5 Recommendation Engine.
"""

from __future__ import annotations

from typing import Final

# Default number of final recommendations to return.
DEFAULT_TOP_N: Final[int] = 5

# Threshold: if candidates <= this, optionally skip LLM re-rank (use deterministic only).
SMALL_CANDIDATE_THRESHOLD: Final[int] = 3

# Max candidates sent to LLM for re-ranking (Groq on-demand tier ~6000 token limit).
# Keeps prompt under limit; LLM re-ranks this subset, we return top_n from it.
LLM_RERANK_CANDIDATE_LIMIT: Final[int] = 30
