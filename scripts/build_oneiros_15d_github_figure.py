#!/usr/bin/env python3
"""Build 600-DPI `docs/assets/framework.png` (`15d`)."""

from __future__ import annotations

from build_oneiros_frameworks import build_figure


def main() -> int:
    build_figure("15d")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
