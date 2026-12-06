"""Environment-driven settings, role routing, model-family detection, and Reviewer Independence rules."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

ROLES = ("executor", "critic", "reviewer", "auditor", "writer")

DEFAULT_ROLE_MODELS: dict[str, str] = {
    "executor": "anthropic:claude-sonnet-4-6",
    "critic": "openai:gpt-5",
    "reviewer": "openai:gpt-5",
    "auditor": "deepseek:deepseek-chat",
    "writer": "anthropic:claude-sonnet-4-6",
}

PROVIDERS: dict[str, dict[str, str]] = {
    "anthropic": {"base_url": "https://api.anthropic.com", "key_env": "ANTHROPIC_API_KEY"},
    "openai": {"base_url": "https://api.openai.com/v1", "key_env": "OPENAI_API_KEY"},
    "deepseek": {"base_url": "https://api.deepseek.com/v1", "key_env": "DEEPSEEK_API_KEY"},
    "gemini": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "key_env": "GEMINI_API_KEY",
    },
    "openrouter": {"base_url": "https://openrouter.ai/api/v1", "key_env": "OPENROUTER_API_KEY"},
    "ollama": {"base_url": "http://127.0.0.1:11434/v1", "key_env": ""},
    "compat": {"base_url": "", "key_env": "ONEIROS_COMPAT_API_KEY"},
    "cli": {"base_url": "", "key_env": ""},
    "offline": {"base_url": "", "key_env": ""},
}

_FAMILY_PREFIXES: tuple[tuple[str, str], ...] = (
    ("claude", "anthropic"),
    ("gpt", "openai"),
    ("o1", "openai"),
    ("o3", "openai"),
    ("o4", "openai"),
    ("codex", "openai"),
    ("deepseek", "deepseek"),
    ("gemini", "google"),
    ("gemma", "google"),
    ("qwen", "qwen"),
    ("llama", "meta"),
    ("mistral", "mistral"),
    ("mixtral", "mistral"),
    ("glm", "zhipu"),
    ("kimi", "moonshot"),
    ("minimax", "minimax"),
    ("grok", "xai"),
    ("offline-critic", "offline_critic"),
    ("offline-exec", "offline_exec"),
)

EFFORT_PRESETS: dict[str, dict[str, int]] = {
    "lite": {"max_review_rounds": 1, "seeds": 3, "pilot_seeds": 2, "papers_per_query": 6},
    "balanced": {"max_review_rounds": 2, "seeds": 5, "pilot_seeds": 2, "papers_per_query": 10},
    "max": {"max_review_rounds": 3, "seeds": 8, "pilot_seeds": 3, "papers_per_query": 14},
    "overnight": {"max_review_rounds": 4, "seeds": 10, "pilot_seeds": 3, "papers_per_query": 18},
}


def infer_model_family(provider: str, model: str) -> str:
    """Infer underlying model lineage so cross-family routing works even behind gateways/OpenRouter."""
    leaf = model.lower().strip().rsplit("/", 1)[-1]
    for prefix, family in _FAMILY_PREFIXES:
        if leaf.startswith(prefix):
            return family
    return provider.lower().strip()


@dataclass(frozen=True)
class RoleSpec:
    role: str
    provider: str
    model: str

    @classmethod
    def parse(cls, role: str, spec: str) -> RoleSpec:
        raw = spec.strip()
        if ":" in raw:
            provider, model = raw.split(":", 1)
        else:
            fam = infer_model_family("compat", raw)
            provider = fam if fam in PROVIDERS else "openai"
            model = raw
        provider = provider.strip().lower()
        if provider not in PROVIDERS:
            raise ValueError(f"Unknown provider {provider!r} in role {role!r} ({spec!r})")
        return cls(role=role, provider=provider, model=model.strip())

    @property
    def family(self) -> str:
        return infer_model_family(self.provider, self.model)

    @property
    def label(self) -> str:
        return f"{self.provider}:{self.model}"


def _env_bool(name: str, default: bool = False) -> bool:
    val = os.environ.get(name, "").strip().lower()
    if not val:
        return default
    return val in {"1", "true", "yes", "on"}


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name, "").strip()
    return int(raw) if raw else default


def _env_float(name: str, default: float) -> float:
    raw = os.environ.get(name, "").strip()
    return float(raw) if raw else default


@dataclass
class Settings:
    home: Path
    roles: dict[str, RoleSpec]
    effort: str = "balanced"
    allow_same_family: bool = False
    max_review_rounds: int = 2
    target_score: float = 7.2
    max_repairs: int = 3
    seeds: int = 5
    pilot_seeds: int = 2
    papers_per_query: int = 10
    duplicate_threshold: float = 0.55
    task_timeout_s: int = 300
    compat_base_url: str = ""
    compat_api_key: str = ""
    openalex_mailto: str = ""
    semantic_scholar_key: str = ""
    ssh_host: str = ""
    ssh_user: str = ""
    ssh_port: int = 22
    ssh_remote_dir: str = ""
    extra_keys: dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_env(cls, *, load_dotenv_file: bool = True) -> Settings:
        if load_dotenv_file:
            load_dotenv(override=False)
        effort = os.environ.get("ONEIROS_EFFORT", "balanced").strip().lower()
        if effort not in EFFORT_PRESETS:
            effort = "balanced"
        preset = EFFORT_PRESETS[effort]
        roles: dict[str, RoleSpec] = {}
        for role in ROLES:
            env_key = f"ONEIROS_{role.upper()}_MODEL"
            roles[role] = RoleSpec.parse(role, os.environ.get(env_key) or DEFAULT_ROLE_MODELS[role])
        home_raw = os.environ.get("ONEIROS_HOME", "").strip() or "oneiros_runs"
        keys = {}
        for prov, meta in PROVIDERS.items():
            ke = meta.get("key_env", "")
            if ke and os.environ.get(ke):
                keys[prov] = os.environ[ke]
        return cls(
            home=Path(home_raw).resolve(),
            roles=roles,
            effort=effort,
            allow_same_family=_env_bool("ONEIROS_ALLOW_SAME_FAMILY", False),
            max_review_rounds=_env_int("ONEIROS_MAX_REVIEW_ROUNDS", preset["max_review_rounds"]),
            target_score=_env_float("ONEIROS_TARGET_SCORE", 7.2),
            max_repairs=_env_int("ONEIROS_MAX_REPAIRS", 3),
            seeds=_env_int("ONEIROS_SEEDS", preset["seeds"]),
            pilot_seeds=_env_int("ONEIROS_PILOT_SEEDS", preset["pilot_seeds"]),
            papers_per_query=_env_int("ONEIROS_PAPERS_PER_QUERY", preset["papers_per_query"]),
            duplicate_threshold=_env_float("ONEIROS_DUPLICATE_THRESHOLD", 0.55),
            task_timeout_s=_env_int("ONEIROS_TASK_TIMEOUT_S", 300),
            compat_base_url=os.environ.get("ONEIROS_COMPAT_BASE_URL", "").strip(),
            compat_api_key=os.environ.get("ONEIROS_COMPAT_API_KEY", "").strip(),
            openalex_mailto=os.environ.get("ONEIROS_OPENALEX_MAILTO", "").strip(),
            semantic_scholar_key=os.environ.get("SEMANTIC_SCHOLAR_API_KEY", "").strip(),
            ssh_host=os.environ.get("ONEIROS_SSH_HOST", "").strip(),
            ssh_user=os.environ.get("ONEIROS_SSH_USER", "").strip(),
            ssh_port=_env_int("ONEIROS_SSH_PORT", 22),
            ssh_remote_dir=os.environ.get("ONEIROS_SSH_REMOTE_DIR", "").strip(),
            extra_keys=keys,
        )

    @classmethod
    def offline(cls, home: Path | str | None = None) -> Settings:
        """Zero-API-key deterministic mode that still executes real Python experiments locally."""
        resolved_home = Path(home or os.environ.get("ONEIROS_HOME", "").strip() or "oneiros_runs").resolve()
        return cls(
            home=resolved_home,
            roles={
                "executor": RoleSpec("executor", "offline", "offline-exec-v1"),
                "critic": RoleSpec("critic", "offline", "offline-critic-v1"),
                "reviewer": RoleSpec("reviewer", "offline", "offline-critic-v1"),
                "auditor": RoleSpec("auditor", "offline", "offline-critic-v1"),
                "writer": RoleSpec("writer", "offline", "offline-exec-v1"),
            },
            effort="balanced",
            max_review_rounds=3,
            target_score=7.4,
            max_repairs=3,
            seeds=5,
            pilot_seeds=2,
        )

    def api_key_for(self, provider: str) -> str:
        if provider == "compat":
            return self.compat_api_key
        return self.extra_keys.get(provider, "")

    def base_url_for(self, provider: str) -> str:
        if provider == "compat":
            return self.compat_base_url.rstrip("/")
        return PROVIDERS[provider]["base_url"].rstrip("/")

    def role_ready(self, role: str) -> bool:
        spec = self.roles[role]
        if spec.provider in {"offline", "ollama", "cli"}:
            return True
        if spec.provider == "compat":
            return bool(self.compat_base_url and self.compat_api_key)
        return bool(self.api_key_for(spec.provider))

    def cross_family_violations(self) -> list[str]:
        exec_fam = self.roles["executor"].family
        issues: list[str] = []
        for check_role in ("critic", "reviewer", "auditor"):
            fam = self.roles[check_role].family
            if fam == exec_fam:
                issues.append(
                    f"{check_role} ({self.roles[check_role].label}) shares model family {exec_fam!r} "
                    f"with executor ({self.roles['executor'].label})"
                )
        return issues

    def validate_independence(self) -> None:
        problems = self.cross_family_violations()
        if problems and not self.allow_same_family:
            raise ValueError(
                "Reviewer Independence violation: "
                + "; ".join(problems)
                + ". Configure a cross-family critic/reviewer/auditor or set ONEIROS_ALLOW_SAME_FAMILY=1."
            )

    def public_status(self) -> dict[str, Any]:
        """Status dictionary guaranteed free of API keys, local paths, or private gateway URLs."""
        violations = self.cross_family_violations()
        return {
            "effort": self.effort,
            "roles": {
                r: {
                    "provider": s.provider,
                    "model": s.model,
                    "family": s.family,
                    "ready": self.role_ready(r),
                }
                for r, s in self.roles.items()
            },
            "reviewer_independence": {
                "cross_family_ok": not violations,
                "cold_thread_enforced": True,
                "allow_same_family_override": self.allow_same_family,
                "violations": violations,
            },
            "budgets": {
                "max_review_rounds": self.max_review_rounds,
                "target_score": self.target_score,
                "max_repairs": self.max_repairs,
                "seeds": self.seeds,
                "pilot_seeds": self.pilot_seeds,
                "duplicate_threshold": self.duplicate_threshold,
            },
            "ssh_configured": bool(self.ssh_host and self.ssh_user),
            "literature": {
                "openalex_polite": bool(self.openalex_mailto),
                "semantic_scholar_key": bool(self.semantic_scholar_key),
            },
        }
