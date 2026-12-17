"""Week 11 runs of the derived method (spherical k-means, src/spherical.py).

Same neuron sets, features, K grid, seeds, labels and scores as Week 9 (src/week9.py);
only the clustering changes. Week 9 outputs are read, never written.

    uv run python -m src.week11 headline     # tau = 10, K grid, 5 seeds, with / without KC (resumable)

Outputs (committed): reports/week11/results.jsonl, reports/week11/summary_headline.csv.
Labels and J traces (gitignored): data/cache/week11/.
"""
from __future__ import annotations

import logging
import sys
import time

import numpy as np
import pandas as pd

import src  # noqa: F401  (Arrow-backed strings)
from src import spherical, week9
from src.cache import root

log = logging.getLogger(__name__)

OUT = root() / "reports" / "week11"
WORK = root() / "data" / "cache" / "week11"
TABLE = "sph"                     # spherical k-means on the lock-note profile (week9.normalise)


def label_path(run: str):
    return WORK / "labels" / (run.replace("|", "__") + ".npy")


def trace_path(run: str):
    return WORK / "traces" / (run.replace("|", "__") + ".npy")


def run_block(store: week9.Store, block: str, ds: str, crit: str, kc: str, U: np.ndarray,
              meta: pd.DataFrame, size: np.ndarray, extras_seed0: bool = True) -> None:
    for K in week9.K_GRID:
        for seed in week9.SEEDS:
            run = f"{block}|{ds}|{crit}|{TABLE}|{kc}|K{K}|s{seed}"
            if run in store.done:
                continue
            t0 = time.time()
            res = spherical.fit(U, K, seed=seed)
            cl = res.labels
            sizes = np.bincount(cl, minlength=K)
            rng = np.random.default_rng(1000 + seed)          # the Week 9 scoring seeds
            row = {"run": run, "block": block, "dataset": ds, "criterion": crit, "table": TABLE,
                   "kc": kc, "K": K, "seed": seed, "n": len(meta),
                   "J": res.J, "n_iter": res.n_iter, "converged": res.converged,
                   "J_increases": spherical.increases(res.trace),
                   "J_restart_spread": float(np.max(res.init_J) - np.min(res.init_J)),
                   "singletons": int((sizes == 1).sum()), "largest_share": float(sizes.max() / len(cl)),
                   **week9.label_scores(cl, meta), **week9.size_mi(cl, size, rng)}
            if extras_seed0 and seed == 0:
                row.update(week9.random_partition(cl, meta, rng))
                row.update(week9.bootstrap(cl, meta, rng))
            row["seconds"] = round(time.time() - t0, 1)
            store.add(row)
            for path, arr in ((label_path(run), cl), (trace_path(run), res.trace)):
                path.parent.mkdir(parents=True, exist_ok=True)
                np.save(path, arr)
            log.info("%s  ARI_hl=%.3f  MIshare=%.3f  J_up=%d  %.0fs", run, row["ari_hemilineage"],
                     row["mi_size_share"], row["J_increases"], row["seconds"])


def headline(datasets=week9.DATASETS) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    store = week9.Store(OUT / "results.jsonl")
    for ds in datasets:
        long, meta_all, info = week9._data(ds)
        for kc in ("with", "without"):
            meta = week9._subset(meta_all, meta_all["headline"].to_numpy(), kc)
            X = week9.matrix(long, week9.HEADLINE, meta.index, info["columns"])
            run_block(store, "headline", ds, week9.HEADLINE, kc, week9.normalise(X), meta,
                      meta[f"size_{week9.HEADLINE}"].to_numpy())
    summary()


def summary() -> pd.DataFrame:
    """Mean and SD over seeds, next to the Week 9 raw and norm rows of the same cells."""
    r = pd.read_json(OUT / "results.jsonl", lines=True)
    w9 = week9.results()
    w9 = w9[(w9["block"] == "headline") & w9["table"].isin(["raw", "norm"])]
    both = pd.concat([w9, r[r["block"] == "headline"]], ignore_index=True)
    cols = ["ari_hemilineage", "nmi_hemilineage", "ari_cell_class", "nmi_cell_class",
            "mi_size_share", "mi_size_perm_share", "largest_share"]
    g = both.groupby(["dataset", "kc", "K", "table"])
    s = g[cols].mean().round(4).join(g[cols].std().round(4), rsuffix="_sd")
    s.insert(0, "seeds", g.size())
    s = s.reset_index()
    s.to_csv(OUT / "summary_headline.csv", index=False)
    return s


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    cmd = sys.argv[1] if len(sys.argv) > 1 else "headline"
    if cmd == "headline":
        headline(tuple(sys.argv[2:]) or week9.DATASETS)
    elif cmd == "summary":
        print(summary().to_string())
    else:
        raise SystemExit(f"unknown command {cmd}")
