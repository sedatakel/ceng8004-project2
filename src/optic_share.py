"""Borderline neurons of the optic / central split (Karar 5 check, Week 11).

The shared region rule (eda_shared.corrections.region_from_counts) gives each
neuron the brain neuropil with the largest count (inputs + outputs over all
partners) and is_optic follows that one neuropil. The lock note argued the tie
rule barely matters (exact ties crossing the optic line: 11 FAFB / 8 MaleCNS),
but near-ties are not ties. This module measures them and tests whether the
Week 9 headline result depends on them.

    uv run python -m src.optic_share report   # optic share per neuron, counts (~20 s)
    uv run python -m src.optic_share check    # headline K-means without the band (~7 min on Apple M-series, resumable)

optic_share = count in optic neuropils / count in all brain neuropils, with the
same counts and the same brain-neuropil filter as the region rule.
Band = optic share in [0.4, 0.6].

Outputs (committed): reports/week11/optic_share.json, optic_band_check.jsonl,
optic_band_summary.csv. Week 9 outputs are read, never written.
"""
from __future__ import annotations

import json
import logging
import sys
import time

import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score

import src  # noqa: F401  (Arrow-backed strings)
from eda_shared.corrections import fafb_neuropil_counts
from eda_shared.eda_helpers import MALECNS_NERVE_CORD, canonical_neuropil, load_neuropil_table
from src import fetch_fafb, fetch_malecns, week9
from src.cache import root
from src.populations import flag

log = logging.getLogger(__name__)

BAND = (0.4, 0.6)
WIDE = (0.3, 0.7)
TABLES = ("raw", "norm")          # the naive table and the profile table; raw_z is not rerun
OUT = root() / "reports" / "week11"


# ------------------------------------------------------------------ optic share
def shares(counts: pd.DataFrame, nerve_cord) -> pd.DataFrame:
    """Per neuron: total count in brain neuropils, count in optic neuropils, optic_share."""
    table = load_neuropil_table()
    codes, uniq = pd.factorize(counts["neuropil"].astype("string").fillna("UNASGD"))
    canon = canonical_neuropil(pd.Series(uniq, dtype="string"), table, nerve_cord)
    in_brain = canon.isin(table.index).to_numpy()
    optic = canon.map(table["is_optic"]).astype("boolean").fillna(False).to_numpy(bool)
    b = in_brain[codes] & (counts["count"].to_numpy() > 0)
    c = counts["count"].to_numpy()[b]
    df = pd.DataFrame({"neuron_id": counts["neuron_id"].to_numpy()[b],
                       "total": c, "optic": np.where(optic[codes][b], c, 0)})
    g = df.groupby("neuron_id")[["total", "optic"]].sum()
    g["optic_share"] = g["optic"] / g["total"]
    return g


def neuron_shares(ds: str) -> pd.DataFrame:
    """Neurons with a known brain region, their population and optic share."""
    if ds == "fafb":
        neurons, _, _ = fetch_fafb.load()
        pre, post = (pd.read_feather(fetch_fafb.COUNT_FILES[k]) for k in ("pre", "post"))
        g = shares(fafb_neuropil_counts(pre, post), frozenset())
    else:
        neurons, _, _ = fetch_malecns.load_brain()
        g = shares(fetch_malecns.roi_counts(), MALECNS_NERVE_CORD)
    f = flag(neurons).set_index("neuron_id")
    f = f[f["in_brain"]].join(g, how="left")
    f["population"] = np.where(f["is_optic"], "optic", "central")
    return f[["population", "super_class", "total", "optic", "optic_share"]]


def _between(s: pd.Series, lo_hi) -> pd.Series:
    return s.between(*lo_hi)


def summarise(ds: str) -> dict:
    f = neuron_shares(ds)
    s, pop = f["optic_share"], f["population"]
    meta = pd.read_parquet(week9.WORK / f"meta_{ds}.parquet").set_index("neuron_id")
    head = meta.index[meta["headline"].to_numpy()]
    hs = s.reindex(head)
    band, wide = _between(s, BAND), _between(s, WIDE)
    bins = np.r_[np.arange(0, 1.0, 0.1), 1.0000001]
    labels = [f"{int(a * 100)}-{int(a * 100) + 10}" for a in bins[:-1]]
    hist = pd.crosstab(pd.cut(s, bins, right=False, labels=labels), pop)
    return {
        "neurons": int(len(f)), "central": int((pop == "central").sum()), "optic": int((pop == "optic").sum()),
        "missing_share": int(s.isna().sum()),
        "histogram_percent": {str(k): {c: int(v) for c, v in row.items()} for k, row in hist.iterrows()},
        "band_40_60": {"all": int(band.sum()), "central": int((band & (pop == "central")).sum()),
                       "optic": int((band & (pop == "optic")).sum())},
        "band_30_70": {"all": int(wide.sum()), "central": int((wide & (pop == "central")).sum()),
                       "optic": int((wide & (pop == "optic")).sum())},
        "argmax_central_but_optic_majority": int(((pop == "central") & (s > 0.5)).sum()),
        "argmax_optic_but_central_majority": int(((pop == "optic") & (s < 0.5)).sum()),
        "band_central_super_class": {str(k): int(v) for k, v in
                                     f.loc[band & (pop == "central"), "super_class"].value_counts().items() if v},
        "band_optic_super_class": {str(k): int(v) for k, v in
                                   f.loc[band & (pop == "optic"), "super_class"].value_counts().items() if v},
        "headline": {"n": int(len(head)), "band_40_60": int(_between(hs, BAND).sum()),
                     "band_30_70": int(_between(hs, WIDE).sum()),
                     "kenyon_cells_in_band": int((_between(hs, BAND) & meta.loc[head, "kc"]).sum())},
    }


def report() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    S = {"band": BAND, "wide": WIDE, **{ds: summarise(ds) for ds in week9.DATASETS}}
    (OUT / "optic_share.json").write_text(json.dumps(S, indent=2))
    for ds in week9.DATASETS:
        d = S[ds]
        log.info("%s: band 40-60%% %s; headline %d of %d; argmax/majority conflicts %d + %d", ds,
                 d["band_40_60"], d["headline"]["band_40_60"], d["headline"]["n"],
                 d["argmax_central_but_optic_majority"], d["argmax_optic_but_central_majority"])
    return S


# ------------------------------------------------------------------ robustness check
def check(datasets=week9.DATASETS) -> None:
    """Headline K-means (tau = 10, with KC, raw and norm, K grid, 5 seeds) refitted
    without the central neurons in the 40-60% band. Scores on the reduced set, next to
    the Week 9 partition of the same run restricted to the same neurons, and the ARI
    between the two partitions."""
    OUT.mkdir(parents=True, exist_ok=True)
    store = week9.Store(OUT / "optic_band_check.jsonl")
    for ds in datasets:
        long, meta_all, info = week9._data(ds)
        cols = info["columns"]
        meta_h = week9._subset(meta_all, meta_all["headline"].to_numpy(), "with")
        s = neuron_shares(ds)["optic_share"].reindex(meta_h.index)
        drop = _between(s, BAND).to_numpy()
        meta = meta_h[~drop]
        log.info("%s: headline %d, dropped %d band neurons, kept %d", ds, len(meta_h), drop.sum(), len(meta))
        X = week9.matrix(long, week9.HEADLINE, meta.index, cols)
        size = meta[f"size_{week9.HEADLINE}"].to_numpy()
        for table in TABLES:
            Xt = week9.transform(X, table)
            for K in week9.K_GRID:
                for seed in week9.SEEDS:
                    base = f"headline|{ds}|{week9.HEADLINE}|{table}|with|K{K}|s{seed}"
                    run = f"optic_band|{ds}|{week9.HEADLINE}|{table}|with|K{K}|s{seed}"
                    if run in store.done:
                        continue
                    t0 = time.time()
                    cl, diag = week9.fit(Xt, K, seed)
                    ref = np.load(week9.label_path(base))[~drop]          # Week 9 partition, same neurons
                    rng = np.random.default_rng(1000 + seed)
                    sizes = np.bincount(ref)
                    row = {"run": run, "block": "optic_band", "dataset": ds, "criterion": week9.HEADLINE,
                           "table": table, "kc": "with", "K": K, "seed": seed, "n": len(meta),
                           "n_dropped": int(drop.sum()), **diag,
                           **week9.label_scores(cl, meta), **week9.size_mi(cl, size, rng),
                           "ari_vs_week9": adjusted_rand_score(ref, cl),
                           "week9_largest_share_same_neurons": float(sizes.max() / len(ref)),
                           "week9_mi_size_share": week9.size_mi(ref, size, np.random.default_rng(1000 + seed))[
                               "mi_size_share"],
                           **{f"week9_{k}": v for k, v in week9.label_scores(ref, meta).items()
                              if k.startswith(("ari_", "nmi_"))}}
                    row["seconds"] = round(time.time() - t0, 1)
                    store.add(row)
                    log.info("%s  ARI_hl=%.4f (week9 %.4f)  vs_week9=%.3f  %.0fs", run,
                             row["ari_hemilineage"], row["week9_ari_hemilineage"], row["ari_vs_week9"],
                             row["seconds"])
    summary()


def summary() -> pd.DataFrame:
    r = pd.DataFrame([json.loads(l) for l in (OUT / "optic_band_check.jsonl").read_text().splitlines() if l.strip()])
    cols = ["ari_hemilineage", "week9_ari_hemilineage", "nmi_hemilineage", "week9_nmi_hemilineage",
            "ari_cell_class", "week9_ari_cell_class", "largest_share", "week9_largest_share_same_neurons",
            "mi_size_share", "week9_mi_size_share", "ari_vs_week9"]
    s = r.groupby(["dataset", "table", "K"])[cols].mean().round(4)
    s.insert(0, "seeds", r.groupby(["dataset", "table", "K"]).size())
    s.insert(1, "n", r.groupby(["dataset", "table", "K"])["n"].first())
    s.reset_index().to_csv(OUT / "optic_band_summary.csv", index=False)
    return s


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    if cmd == "report":
        report()
    elif cmd == "check":
        check(tuple(sys.argv[2:]) or week9.DATASETS)
    else:
        raise SystemExit(f"unknown command {cmd}")
