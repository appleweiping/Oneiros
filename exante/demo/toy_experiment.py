"""Toy experiment used by ``exante demo`` (synthetic; runs under the attested runner).

Reads the contract environment set by the runner and writes per-seed observations to
``$EXANTE_OUTPUT``. Values are drawn from fixed Gaussian distributions so the demo is fully
deterministic. Nothing here is a real measurement.
"""

from __future__ import annotations

import json
import os
import random

# (mean, sd) per (arm, metric). Purely synthetic.
DISTRIBUTIONS = {
    ("rerank_adaptive", "accuracy"): (0.66, 0.02),
    ("rerank_fixed", "accuracy"): (0.64, 0.02),
    ("no_rerank", "accuracy"): (0.62, 0.02),
    ("rerank_adaptive", "latency_ms"): (110.0, 8.0),
    ("rerank_fixed", "latency_ms"): (120.0, 8.0),
    ("no_rerank", "latency_ms"): (60.0, 8.0),
}


def main() -> None:
    seeds = [int(s) for s in os.environ["EXANTE_SEEDS"].split(",") if s]
    arms = os.environ["EXANTE_ARMS"].split(",")
    metrics = os.environ["EXANTE_METRICS"].split(",")
    observations = []
    for arm in arms:
        for metric in metrics:
            mean, sd = DISTRIBUTIONS[(arm, metric)]
            for seed in seeds:
                rng = random.Random(f"{arm}|{metric}|{seed}")
                observations.append(
                    {"arm": arm, "metric": metric, "seed": seed, "value": round(rng.gauss(mean, sd), 6)}
                )
    with open(os.environ["EXANTE_OUTPUT"], "w", encoding="utf-8") as handle:
        json.dump({"observations": observations}, handle)


if __name__ == "__main__":
    main()
