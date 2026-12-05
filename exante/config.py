"""Environment-driven configuration. Nothing secret is ever stored in tracked files.

All variables use the ``EXANTE_`` prefix, except provider-standard key names
(``ANTHROPIC_API_KEY``, ``OPENAI_API_KEY``, ...). A local ``.env`` is loaded when present.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .core.redact import endpoint_host

ROLES = ("proposer", "adversary", "judge", "writer")

DEFAULT_ROLE_MODELS = {
    "proposer": "anthropic:claude-sonnet-4-6",
    "adversary": "openai:gpt-5",
    "judge": "deepseek:deepseek-chat",
    "writer": "anthropic:claude-sonnet-4-6",
}

PROVIDERS: dict[str, dict[str, str]] = {
    "anthropic": {"base_url": "https://api.anthropic.com", "key_env": "ANTHROPIC_API_KEY"},
    "openai": {"base_url": "https://api.openai.com/v1", "key_env": "OPENAI_API_KEY"},
    "deepseek": {"base_url": "https://api.deepseek.com/v1", "key_env": "DEEPSEEK_API_KEY"},
    "openrouter": {"base_url": "https://openrouter.ai/api/v1", "key_env": "OPENROUTER_API_KEY"},
    "ollama": {"base_url": "http://localhost:11434/v1", "key_env": ""},
    "compat": {"base_url": "", "key_env": "EXANTE_COMPAT_API_KEY"},
    "scripted": {"base_url": "", "key_env": ""},
}

_FAMILY_PREFIXES = (
    ("claude", "anthropic"),
    ("gpt", "openai"),
    ("o1", "openai"),
    ("o3", "openai"),
    ("o4", "openai"),
    ("deepseek", "deepseek"),
    ("llama", "meta"),
    ("qwen", "qwen"),
    ("gemini", "google"),
    ("gemma", "google"),
    ("mistral", "mistral"),
    ("mixtral", "mistral"),
    ("grok", "xai"),
    ("kimi", "moonshot"),
    ("glm", "zhipu"),
)


def model_family(provider: str, model: str) -> str:
    """Infer the model family used for the cross-family adversary rule."""

    name = model.lower().rsplit("/", 1)[-1]
    for prefix, family in _FAMILY_PREFIXES:
        if name.startswith(prefix):
            return family
    return provider.lower()


@dataclass(frozen=True)
class RoleSpec:
    role: str
    provider: str
    model: str

    @property
    def family(self) -> str:
        if self.provider == "scripted":
            return f"scripted-{self.role}"
        return model_family(self.provider, self.model)

    @property
    def key_env(self) -> str:
        return PROVIDERS.get(self.provider, {}).get("key_env", "")

    @property
    def base_url(self) -> str:
        if self.provider == "compat":
            return os.environ.get("EXANTE_COMPAT_BASE_URL", "")
        override = os.environ.get(f"EXANTE_{self.provider.upper()}_BASE_URL")
        return override or PROVIDERS.get(self.provider, {}).get("base_url", "")

    @property
    def key_configured(self) -> bool:
        if not self.key_env:
            return True
        return bool(os.environ.get(self.key_env, "").strip())

    @staticmethod
    def parse(role: str, spec: str) -> RoleSpec:
        if ":" not in spec:
            raise ValueError(f"{role}: model spec must look like 'provider:model', got {spec!r}")
        provider, model = spec.split(":", 1)
        provider = provider.strip().lower()
        if provider not in PROVIDERS:
            raise ValueError(f"{role}: unknown provider {provider!r}; use one of {sorted(PROVIDERS)}")
        if not model.strip():
            raise ValueError(f"{role}: empty model name")
        return RoleSpec(role=role, provider=provider, model=model.strip())


def _env_float(name: str, default: float) -> float:
    raw = os.environ.get(name, "").strip()
    return float(raw) if raw else default


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name, "").strip()
    return int(raw) if raw else default


def _env_bool(name: str, default: bool = False) -> bool:
    raw = os.environ.get(name, "").strip().lower()
    if not raw:
        return default
    return raw in {"1", "true", "yes", "on"}


@dataclass
class Settings:
    home: Path
    roles: dict[str, RoleSpec]
    alpha: float = 0.05
    power: float = 0.8
    min_seeds: int = 5
    max_seeds: int = 100
    min_baselines: int = 2
    duplicate_threshold: float = 0.55
    papers_per_query: int = 12
    max_hypotheses: int = 6
    bootstrap_resamples: int = 4000
    allow_same_family: bool = False
    openalex_mailto: str = ""
    semantic_scholar_key: bool = False
    extra: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_env(cls, *, load_dotenv: bool = True, overrides: dict[str, str] | None = None):
        if load_dotenv:
            try:
                from dotenv import load_dotenv as _load

                _load(override=False)
            except ImportError:  # pragma: no cover - optional
                pass
        overrides = overrides or {}
        roles = {}
        for role in ROLES:
            spec = overrides.get(role) or os.environ.get(f"EXANTE_{role.upper()}_MODEL", "")
            roles[role] = RoleSpec.parse(role, spec or DEFAULT_ROLE_MODELS[role])
        settings = cls(
            home=Path(os.environ.get("EXANTE_HOME", "") or "exante_runs"),
            roles=roles,
            alpha=_env_float("EXANTE_ALPHA", 0.05),
            power=_env_float("EXANTE_POWER", 0.8),
            min_seeds=_env_int("EXANTE_MIN_SEEDS", 5),
            max_seeds=_env_int("EXANTE_MAX_SEEDS", 100),
            min_baselines=_env_int("EXANTE_MIN_BASELINES", 2),
            duplicate_threshold=_env_float("EXANTE_DUPLICATE_THRESHOLD", 0.55),
            papers_per_query=_env_int("EXANTE_PAPERS_PER_QUERY", 12),
            max_hypotheses=_env_int("EXANTE_MAX_HYPOTHESES", 6),
            bootstrap_resamples=_env_int("EXANTE_BOOTSTRAP_RESAMPLES", 4000),
            allow_same_family=_env_bool("EXANTE_ALLOW_SAME_FAMILY"),
            openalex_mailto=os.environ.get("EXANTE_OPENALEX_MAILTO", ""),
            semantic_scholar_key=bool(os.environ.get("SEMANTIC_SCHOLAR_API_KEY", "").strip()),
        )
        settings.validate()
        return settings

    @classmethod
    def scripted(cls, home: Path | str) -> Settings:
        """Offline settings used by tests and ``exante demo``: every role is a ScriptedLLM."""

        roles = {role: RoleSpec(role=role, provider="scripted", model="exante-demo") for role in ROLES}
        return cls(home=Path(home), roles=roles, bootstrap_resamples=2000)

    def validate(self) -> None:
        if not 0 < self.alpha <= 0.1:
            raise ValueError("EXANTE_ALPHA must be in (0, 0.1]")
        if not 0.5 <= self.power < 1:
            raise ValueError("EXANTE_POWER must be in [0.5, 1)")
        if self.min_seeds < 2 or self.max_seeds < self.min_seeds:
            raise ValueError("require 2 <= EXANTE_MIN_SEEDS <= EXANTE_MAX_SEEDS")
        if self.min_baselines < 1:
            raise ValueError("EXANTE_MIN_BASELINES must be >= 1")

    def cross_family_problems(self) -> list[str]:
        """Return violations of the rule: adversary and judge must differ from the proposer."""

        proposer = self.roles["proposer"].family
        problems = []
        for role in ("adversary", "judge"):
            if self.roles[role].family == proposer:
                problems.append(
                    f"{role} uses the same model family as the proposer ({proposer}); "
                    "self-review inflates acceptance"
                )
        return problems

    def status(self) -> dict[str, Any]:
        return {
            "home_configured": bool(os.environ.get("EXANTE_HOME")),
            "roles": {
                name: {
                    "provider": spec.provider,
                    "model": spec.model,
                    "family": spec.family,
                    "endpoint_host": endpoint_host(spec.base_url),
                    "key_env": spec.key_env,
                    "key_configured": spec.key_configured,
                }
                for name, spec in self.roles.items()
            },
            "cross_family_ok": not self.cross_family_problems(),
            "cross_family_problems": self.cross_family_problems(),
            "allow_same_family": self.allow_same_family,
            "thresholds": {
                "alpha": self.alpha,
                "power": self.power,
                "min_seeds": self.min_seeds,
                "max_seeds": self.max_seeds,
                "min_baselines": self.min_baselines,
                "duplicate_threshold": self.duplicate_threshold,
            },
            "literature": {
                "openalex_mailto_configured": bool(self.openalex_mailto),
                "semantic_scholar_key_configured": self.semantic_scholar_key,
            },
        }
