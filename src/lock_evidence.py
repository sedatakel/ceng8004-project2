"""Numbers behind the Project 2 lock note, from the corrected tables (eda_shared v0.2.0).

    uv run python -m src.lock_evidence      -> reports/lock_note/lock_evidence.json

EDA only: labels, coverage, degrees and scale. No model is fitted here.
"""
from __future__ import annotations

import gc
import json

import numpy as np
import pandas as pd

import src  # noqa: F401
from eda_shared.eda_helpers import load_neuropil_table
from src import fetch_fafb, fetch_malecns
from src.cache import root
from src.populations import eda_tables, population_ids

TAUS = (1, 5, 10, 31)
LABELS = ("cell_type", "cell_class", "cell_sub_class", "hemilineage")


def _coverage(n: pd.DataFrame) -> dict:
    out = {}
    for c in LABELS:
        v = n[c].astype("string")
        v = v[v.notna() & ~v.isin(["unknown", "na", ""])]
        sizes = v.value_counts()
        out[c] = {"labelled": int(len(v)), "labelled_pct": round(100 * len(v) / len(n), 1),
                  "values": int(len(sizes)), "values_ge5": int((sizes >= 5).sum()),
                  "median_size": float(sizes.median()) if len(sizes) else None}
    return out


def _null_profiles(ids: pd.Index, e: pd.DataFrame) -> dict:
    """Central neurons as rows; their edges with ANY partner of the dataset."""
    out = {}
    crit = {f"tau{t}": e["syn_count"] >= t for t in TAUS}
    crit["frac0.009"] = e["frac"] >= 0.009
    for name, keep in crit.items():
        k = e[keep]
        has_in = ids.isin(k["post_id"].unique())
        has_out = ids.isin(k["pre_id"].unique())
        out[name] = {"no_input": int((~has_in).sum()), "no_output": int((~has_out).sum()),
                     "neither": int((~has_in & ~has_out).sum()), "of": int(len(ids))}
    return out


def _type_sizes(n: pd.DataFrame) -> dict:
    size = n.groupby("cell_type", observed=True)["neuron_id"].transform("size")
    out = {}
    for pop in ("optic", "central"):
        m = n["is_optic"] if pop == "optic" else (~n["is_optic"] & n["in_brain"])
        big = (size[m] >= 100).sum()
        out[pop] = {"in_types_ge100": int(big), "of": int(m.sum()), "pct": round(100 * big / m.sum(), 1)}
    return out


def _ties_across_optic(n: pd.DataFrame, counts: pd.DataFrame, nerve_cord) -> dict:
    """Tied neurons whose tied top neuropils include both optic and non-optic ones."""
    from eda_shared.corrections import neuropil_location
    from eda_shared.eda_helpers import canonical_neuropil
    table = load_neuropil_table()
    c = counts[counts["neuron_id"].isin(n["neuron_id"])].copy()
    c = c[(neuropil_location(c["neuropil"], table, nerve_cord) == "brain").to_numpy() & (c["count"] > 0).to_numpy()]
    c = c.groupby(["neuron_id", "neuropil"], observed=True)["count"].sum().reset_index()
    top = c[c["count"] == c.groupby("neuron_id")["count"].transform("max")]
    tied = top[top.duplicated("neuron_id", keep=False)].copy()
    tied["is_optic"] = canonical_neuropil(tied["neuropil"].astype("string"), table, nerve_cord) \
        .map(table["is_optic"]).astype(bool).to_numpy()
    mixed = tied.groupby("neuron_id")["is_optic"].nunique() > 1
    return {"tied": int(tied["neuron_id"].nunique()), "tied_across_optic_line": int(mixed.sum())}


def one(ds: str) -> dict:
    if ds == "fafb":
        n, e, _ = fetch_fafb.load()
        pre, post = (pd.read_feather(fetch_fafb.COUNT_FILES[k]) for k in ("pre", "post"))
        from eda_shared.corrections import fafb_neuropil_counts
        counts, nc = fafb_neuropil_counts(pre, post), frozenset()
        del pre, post
    else:
        n, e, _ = fetch_malecns.load_brain()
        from eda_shared.eda_helpers import MALECNS_NERVE_CORD
        counts, nc = fetch_malecns.roi_counts(), MALECNS_NERVE_CORD
    n, e = eda_tables(n, e)
    ids = population_ids(n, "central")
    nc_ = n[n["neuron_id"].isin(ids)]
    ec = e[e["pre_id"].isin(ids) & e["post_id"].isin(ids)]
    deg_in = ec.groupby("post_id").size()
    r = {
        "central": int(len(ids)),
        "central_super_class": {k: int(v) for k, v in nc_["super_class"].value_counts().items() if v},
        "region_unknown_excluded": int((~n["in_brain"]).sum()),
        "labels_central": _coverage(nc_),
        "null_profiles_central": _null_profiles(ids, e),
        "type_sizes": _type_sizes(n),
        "ties": _ties_across_optic(n, counts, nc),
        "central_tau1": {"edges": int(len(ec)), "synapses": int(ec["syn_count"].sum()),
                         "syn_per_edge": round(float(ec["syn_count"].mean()), 3),
                         "edges_per_neuron": round(len(ec) / len(ids), 2),
                         "median_in_degree": float(deg_in.reindex(ids, fill_value=0).median())},
    }
    del n, e, ec, counts
    gc.collect()
    return r


if __name__ == "__main__":
    R = {ds: one(ds) for ds in ("fafb", "malecns")}
    f, m = R["fafb"]["central_tau1"], R["malecns"]["central_tau1"]
    R["ratios_malecns_over_fafb"] = {"syn_per_edge": round(m["syn_per_edge"] / f["syn_per_edge"], 3),
                                     "edges_per_neuron": round(m["edges_per_neuron"] / f["edges_per_neuron"], 3)}
    B = json.loads((root() / "reports" / "eda_B_numbers.json").read_text())
    R["B6_median_log2"] = B["B6"]["tau10"]["median_log2_b_over_a"]
    R["B6_ratio"] = round(2 ** R["B6_median_log2"], 3)
    out = root() / "reports" / "lock_note" / "lock_evidence.json"
    out.write_text(json.dumps(R, indent=2))
    print(json.dumps(R, indent=1))
