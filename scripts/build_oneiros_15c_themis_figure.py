#!/usr/bin/env python3
"""Build 600-DPI `papers/iclr2027_themis/figures/themis_method.{png,pdf}` (`15c`)."""

from __future__ import annotations

from build_oneiros_frameworks import build_figure


def main() -> int:
    build_figure("15c")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
