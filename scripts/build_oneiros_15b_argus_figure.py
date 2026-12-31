#!/usr/bin/env python3
"""Build 600-DPI `papers/neurips2027_argus/figures/argus_method.{png,pdf}` (`15b`)."""

from __future__ import annotations

from build_oneiros_frameworks import build_figure


def main() -> int:
    build_figure("15b")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
