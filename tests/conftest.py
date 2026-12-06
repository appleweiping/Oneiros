"""Shared pytest fixtures for Oneiros."""

from __future__ import annotations

from pathlib import Path

import pytest

from oneiros.config import Settings
from oneiros.service import OneirosService


@pytest.fixture
def offline_settings(tmp_path: Path) -> Settings:
    return Settings.offline(tmp_path / "runs")


@pytest.fixture
def service(offline_settings: Settings) -> OneirosService:
    return OneirosService(offline_settings)
