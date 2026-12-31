#!/usr/bin/env python3
"""Build 600-DPI `papers/icml2027_oneiros/figures/oneiros_method.{png,pdf}` (`15a`)."""

from __future__ import annotations

from build_oneiros_frameworks import build_figure


def main() -> int:
    build_figure("15a")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
