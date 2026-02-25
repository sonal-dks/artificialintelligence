"""
Configuration for the Phase 4 LLM Integration & Reasoning layer.
"""

from __future__ import annotations

from typing import Final

# Default Groq model for restaurant re-ranking and explanations.
# Options: llama-3.1-8b-instant, llama-3.3-70b-versatile, llama-3.1-70b-versatile
DEFAULT_MODEL_NAME: Final[str] = "llama-3.1-8b-instant"

# Default generation parameters (interpreted by the concrete client).
DEFAULT_MAX_TOKENS: Final[int] = 512
DEFAULT_TEMPERATURE: Final[float] = 0.2

