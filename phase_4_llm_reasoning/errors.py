"""
Custom exception types for Phase 4 LLM Integration & Reasoning.
"""


class LLMError(Exception):
    """Base exception for LLM-related errors."""


class LLMResponseFormatError(LLMError):
    """Raised when the LLM response cannot be parsed into the expected schema."""

