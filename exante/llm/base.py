"""Provider-neutral LLM interface.

The pipeline never sends free-form prompts: each call names a *task* (see ``prompts.TASKS``)
and passes a JSON payload. Providers render the task into a prompt and must return a JSON
object; malformed output gets exactly one repair attempt and then fails closed.
"""

from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from typing import Any

import httpx

from ..config import RoleSpec
from ..core.redact import safe_error
from .prompts import render_prompt


class LLMError(RuntimeError):
    pass


_FENCE = re.compile(r"```(?:json)?\s*(.*?)```", re.S)


def extract_json(text: str) -> dict[str, Any]:
    """Extract the first JSON object from model text (tolerates code fences / chatter)."""

    candidates = [m.group(1) for m in _FENCE.finditer(text)] + [text]
    for candidate in candidates:
        start = candidate.find("{")
        while start != -1:
            depth = 0
            in_str = False
            escape = False
            for index in range(start, len(candidate)):
                char = candidate[index]
                if in_str:
                    if escape:
                        escape = False
                    elif char == "\\":
                        escape = True
                    elif char == '"':
                        in_str = False
                    continue
                if char == '"':
                    in_str = True
                elif char == "{":
                    depth += 1
                elif char == "}":
                    depth -= 1
                    if depth == 0:
                        try:
                            value = json.loads(candidate[start : index + 1])
                        except json.JSONDecodeError:
                            break
                        if isinstance(value, dict):
                            return value
                        break
            start = candidate.find("{", start + 1)
    raise LLMError("model output did not contain a JSON object")


class LLM(ABC):
    """Base class: ``complete_json(task, payload)`` → dict."""

    def __init__(self, spec: RoleSpec):
        self.spec = spec
        self.calls = 0

    async def complete_json(self, task: str, payload: dict[str, Any]) -> dict[str, Any]:
        system, user = render_prompt(task, payload)
        self.calls += 1
        text = await self._complete(system, user)
        try:
            return extract_json(text)
        except LLMError:
            repair = (
                user
                + "\n\nYour previous answer was not a single valid JSON object. "
                + "Reply again with ONLY the JSON object described above."
            )
            self.calls += 1
            return extract_json(await self._complete(system, repair))

    @abstractmethod
    async def _complete(self, system: str, user: str) -> str: ...


class AnthropicLLM(LLM):
    async def _complete(self, system: str, user: str) -> str:
        import os

        key = os.environ.get(self.spec.key_env, "")
        if not key:
            raise LLMError(f"{self.spec.role}: {self.spec.key_env} is not set")
        body = {
            "model": self.spec.model,
            "max_tokens": 4096,
            "system": system,
            "messages": [{"role": "user", "content": user}],
        }
        headers = {
            "x-api-key": key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        try:
            async with httpx.AsyncClient(timeout=180) as client:
                resp = await client.post(
                    f"{self.spec.base_url.rstrip('/')}/v1/messages", json=body, headers=headers
                )
                resp.raise_for_status()
                data = resp.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise LLMError(f"{self.spec.role} ({self.spec.model}): {safe_error(exc)}") from None
        return "".join(
            block.get("text", "") for block in data.get("content", []) if block.get("type") == "text"
        )


class OpenAICompatLLM(LLM):
    """Any ``/chat/completions`` endpoint: OpenAI, DeepSeek, OpenRouter, vLLM, Ollama, ..."""

    async def _complete(self, system: str, user: str) -> str:
        import os

        base = self.spec.base_url
        if not base:
            raise LLMError(f"{self.spec.role}: no base URL configured for {self.spec.provider}")
        headers = {"content-type": "application/json"}
        if self.spec.key_env:
            key = os.environ.get(self.spec.key_env, "")
            if not key:
                raise LLMError(f"{self.spec.role}: {self.spec.key_env} is not set")
            headers["authorization"] = f"Bearer {key}"
        body = {
            "model": self.spec.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        try:
            async with httpx.AsyncClient(timeout=180) as client:
                resp = await client.post(f"{base.rstrip('/')}/chat/completions", json=body, headers=headers)
                resp.raise_for_status()
                data = resp.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise LLMError(f"{self.spec.role} ({self.spec.model}): {safe_error(exc)}") from None
        try:
            return data["choices"][0]["message"]["content"] or ""
        except (KeyError, IndexError, TypeError):
            raise LLMError(f"{self.spec.role}: unexpected response shape") from None


def build_llm(spec: RoleSpec) -> LLM:
    if spec.provider == "scripted":
        from .scripted import ScriptedLLM

        return ScriptedLLM(spec)
    if spec.provider == "anthropic":
        return AnthropicLLM(spec)
    return OpenAICompatLLM(spec)
