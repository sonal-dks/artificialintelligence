"""
Abstract LLM client interface used by the reasoning layer.

Concrete implementations (e.g., OpenAI, Azure, local models) should
implement the LLMClient protocol. Tests use a fake client to avoid
any real network calls.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from .config import DEFAULT_MAX_TOKENS, DEFAULT_MODEL_NAME, DEFAULT_TEMPERATURE


@dataclass(frozen=True)
class LLMConfig:
    """
    Configuration for an LLM generation call.
    """

    model: str = DEFAULT_MODEL_NAME
    max_tokens: int = DEFAULT_MAX_TOKENS
    temperature: float = DEFAULT_TEMPERATURE


class LLMClient(Protocol):
    """
    Protocol for an LLM client.

    Any concrete implementation must implement `generate`, but the
    Phase 4 logic does not depend on any specific provider.
    """

    def generate(self, prompt: str, config: LLMConfig | None = None) -> str:
        """
        Generate a completion for the given prompt.
        """

