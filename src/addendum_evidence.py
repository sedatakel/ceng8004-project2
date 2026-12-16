"""Numbers behind the Week 9 addendum to the Project 2 lock note (EDA only, no model).

    uv run python -m src.addendum_evidence   -> reports/lock_note/addendum_evidence.json
"""
from __future__ import annotations

import gc
import json

import numpy as np
import pandas as pd

import src  # noqa: F401
from eda_shared.corrections import is_kenyon_cell
from eda_shared.eda_helpers import MALECNS_NERVE_CORD, canonical_neuropil, load_neuropil_table
from src import fetch_fafb, fetch_malecns
from src.cache import root
from src.populations import eda_tables, population_ids

CRITERIA = {"tau5": ("abs", 5), "tau10": ("abs", 10), "tau31": ("abs", 31),
            "frac0.009": ("rel", 0.009), "frac0.026": ("rel", 0.026)}


def _kept(e: pd.DataFrame, kind: str, v) -> pd.Series:
    return e["syn_count"] >= v if kind == "abs" else e["frac"] >= v


def _nonnull(ids: pd.Index, k: pd.DataFrame) -> pd.Series:
    return pd.Series(ids.isin(k["post_id"].unique()) | ids.isin(k["pre_id"].unique()), index=ids)


def _labels(n: pd.DataFrame) -> dict:
    out = {}
    for c in ("hemilineage", "cell_class", "cell_type"):
        v = n[c].astype("string").dropna()
        s = v.value_counts()
        out[c] = {"labelled": int(len(v)), "values": int(len(s)), "values_ge5": int((s >= 5).sum())}
    return out


def one(ds: str) -> dict:
    if ds == "fafb":
        n, e, er = fetch_fafb.load(); nc = frozenset()
    else:
        n, e, er = fetch_malecns.load_brain(); nc = MALECNS_NERVE_CORD
    n, e = eda_tables(n, e)
    ids = population_ids(n, "central")
    nn = {name: _nonnull(ids, e[_kept(e, *c)]) for name, c in CRITERIA.items()}
    fixed = pd.concat(nn, axis=1).all(axis=1)
    kc = pd.Series(is_kenyon_cell(n.set_index("neuron_id").loc[ids, "cell_type"]).to_numpy(), index=ids)
    nc_ = n.set_index("neuron_id").loc[ids]
    size = (e.groupby("post_id")["syn_count"].sum().reindex(ids, fill_value=0)
            + e.groupby("pre_id")["syn_count"].sum().reindex(ids, fill_value=0))

    # neuropil columns at tau = 10 (edges with any partner, rows = central neurons)
    k10 = e.loc[e["syn_count"] >= 10, ["pre_id", "post_id"]]
    er10 = er.merge(k10, on=["pre_id", "post_id"], how="inner")
    table = load_neuropil_table()
    er10["np"] = canonical_neuropil(er10["neuropil"].astype("string"), table, nc).to_numpy()
    er10 = er10[er10["np"].isin(table.index)]
    cols_side = er10.loc[er10["pre_id"].isin(ids) | er10["post_id"].isin(ids), "neuropil"].nunique()
    cols_canon = sorted(er10.loc[er10["pre_id"].isin(ids) | er10["post_id"].isin(ids), "np"].unique())

    # magnitude noise between mirror twins: types with exactly one left and one right central neuron
    tw = nc_[nc_["side"].isin(["left", "right"])].assign(size=size)
    tw = tw[tw["cell_type"].notna()]
    g = tw.groupby("cell_type", observed=True)["side"].agg(lambda s: tuple(sorted(s)))
    pairs = g[g == ("left", "right")].index
    p = tw[tw["cell_type"].isin(pairs)].pivot_table(index="cell_type", columns="side", values="size", observed=True)
    p = p[(p > 0).all(axis=1)]
    lr = np.log2(p["left"] / p["right"])

    r = {
        "central": int(len(ids)),
        "nonnull": {k: int(v.sum()) for k, v in nn.items()},
        "fixed_set": int(fixed.sum()),
        "fixed_set_pct": round(100 * fixed.mean(), 1),
        "fixed_set_without_kc": int((fixed & ~kc).sum()),
        "kc_central": int(kc.sum()), "kc_in_fixed": int((fixed & kc).sum()),
        "median_log10_size": {"central": round(float(np.log10(size[size > 0]).median()), 3),
                              "fixed": round(float(np.log10(size[fixed]).median()), 3),
                              "dropped": round(float(np.log10(size[~fixed & (size > 0)]).median()), 3)},
        "labels_central": _labels(nc_),
        "labels_fixed": _labels(nc_[fixed.to_numpy()]),
        "neuropil_columns_tau10": {"side_specific": int(cols_side), "canonical": len(cols_canon),
                                   "canonical_names": cols_canon},
        "mirror_twins": {"types": int(len(lr)), "sd_log2": round(float(lr.std()), 3),
                         "median_abs_log2": round(float(lr.abs().median()), 3),
                         "share_gt_30pct": round(float((2 ** lr.abs() > 1.3).mean()), 3)},
        "edges_kept_tau10_all_partners": int(len(k10)),
    }
    del n, e, er, er10, k10
    gc.collect()
    return r


if __name__ == "__main__":
    R = {ds: one(ds) for ds in ("fafb", "malecns")}
    out = root() / "reports" / "lock_note" / "addendum_evidence.json"
    out.write_text(json.dumps(R, indent=2))
    for ds, r in R.items():
        print(ds, json.dumps({k: v for k, v in r.items() if k != "neuropil_columns_tau10"}, indent=1))
        print(ds, "columns", {k: v for k, v in r["neuropil_columns_tau10"].items() if k != "canonical_names"})
