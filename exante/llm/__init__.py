"""LLM providers. Every call is a typed *task* that must return a JSON object."""

from .base import LLM, LLMError, build_llm

__all__ = ["LLM", "LLMError", "build_llm"]
