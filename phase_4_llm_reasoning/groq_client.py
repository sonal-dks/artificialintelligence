"""
Concrete Groq-based LLM client implementation for Phase 4.

This client:
- Reads the Groq API key from the GROQ_API_KEY environment variable by default.
- Uses the `groq` Python SDK to call `chat.completions.create`.
- Implements the generic `LLMClient` protocol used by the reasoning layer.

IMPORTANT: This module assumes that:
- The `groq` package is installed in your environment.
- GROQ_API_KEY is set in the environment or passed explicitly.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from groq import Groq  # type: ignore[import]

from .client import LLMClient, LLMConfig

# Load .env from project root when this module is imported
try:
    from dotenv import load_dotenv
    _project_root = Path(__file__).resolve().parent.parent.parent
    load_dotenv(_project_root / ".env")
except ImportError:
    pass


class GroqLLMClient(LLMClient):
    """
    Groq-backed implementation of the LLMClient protocol.
    """

    def __init__(self, api_key: Optional[str] = None) -> None:
        key = api_key or os.environ.get("GROQ_API_KEY")
        if not key:
            raise RuntimeError(
                "GROQ_API_KEY is not set. Please export GROQ_API_KEY or pass api_key explicitly.",
            )
        self._client = Groq(api_key=key)

    def generate(self, prompt: str, config: LLMConfig | None = None) -> str:
        """
        Call the Groq chat completion API with the given prompt.

        The `config.model` value should be set to a valid Groq model name.
        """
        cfg = config or LLMConfig()

        response = self._client.chat.completions.create(
            model=cfg.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            max_tokens=cfg.max_tokens,
            temperature=cfg.temperature,
        )

        # Groq's Python SDK returns a structure similar to OpenAI's;
        # we take the first choice's message content as the completion text.
        return response.choices[0].message.content  # type: ignore[no-any-return]

