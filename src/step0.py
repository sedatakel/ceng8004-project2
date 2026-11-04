"""Step 0 on the corrected tables (Week 4 Shared Data Corrections, eda_shared v0.2.0).

    uv run python -m src.step0

Reads the cache only (build it with fetch_fafb.load() and fetch_malecns.load_brain()).
Writes reports/step0_v0.2.0.json and reports/step0_v0.2.0.md.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import config
import src  # noqa: F401  (Arrow-backed strings)
from eda_shared.corrections import kenyon_cell_types, nt_correction_summary
from src import fetch_fafb, fetch_malecns
from src.cache import root
from src.populations import flag
from src.validate import validate_dataset

SELF_LOGGED = {"fafb": 0, "malecns": 101}      # from the fetch logs (fetch_fafb / fetch_malecns)


def _fafb_set() -> dict:
    ann = pd.read_csv(fetch_fafb.ANN_FILE, sep="\t", usecols=["root_id"], dtype={"root_id": "int64"})
    pr = np.load(fetch_fafb.PROOFREAD_FILE).astype(np.int64)     # stored as uint64
    inside = ann["root_id"].isin(pr)
    return {"annotation_rows": len(ann), "kept": int(inside.sum()), "dropped": int((~inside).sum()),
            "added": int(len(np.setdiff1d(pr, ann["root_id"]))), "proofread_ids": len(pr)}


def _counts(s: pd.Series) -> dict:
    return {str(k): int(v) for k, v in s.value_counts().items() if v}


def _nt(neurons: pd.DataFrame) -> dict:
    kc = kenyon_cell_types(neurons)
    summ = nt_correction_summary(neurons)
    is_kc = neurons["cell_type"].astype("string").str.startswith("KC").fillna(False)
    return {
        "by_source": summ.drop(columns="dataset").set_index("nt_correction_source").to_dict("index"),
        "kenyon_cell_types": dict(zip(kc["cell_type"], kc["neurons"].astype(int))),
        "kenyon_cells": int(is_kc.sum()),
        "kenyon_cells_acetylcholine_after": int((neurons.loc[is_kc, "nt_type_corrected"] == "acetylcholine").sum()),
        "dopamine_before": int((neurons["nt_type"] == "dopamine").sum()),
        "dopamine_after": int((neurons["nt_type_corrected"] == "dopamine").sum()),
        "nt_type_corrected": _counts(neurons["nt_type_corrected"]),
    }


def main() -> dict:
    fn, fe, fr = fetch_fafb.load()
    mn, me, mr = fetch_malecns.load_brain()
    validate_dataset(fn, fe, fr)
    validate_dataset(mn, me, mr)
    mn_cns = pd.read_parquet(root() / config.cache_path("malecns", "neurons", fetch_malecns.RELEASE,
                                                        fetch_malecns.SOURCE))
    brain = fetch_malecns.brain_report()
    freg = fetch_fafb.region_report(fn).set_index("neuron_id")
    fflag, mflag = flag(fn), flag(mn)

    unspecified = mn_cns["region"].astype("string").str.contains("-unspecified").fillna(False) \
        & ~mn_cns["region"].isin(["VNC-unspecified", "CV-unspecified"])
    S = {
        "eda_shared": __import__("eda_shared").__version__,
        "config": config.CONFIG_VERSION,
        "fafb": {
            "neurons": len(fn),
            "neuron_set": _fafb_set(),
            "super_class": _counts(fn["super_class"]),
            "edges_tau1": len(fe), "edges_ge5": int((fe["syn_count"] >= 5).sum()),
            "synapses_tau1": int(fe["syn_count"].sum()),
            "edgeroi_rows": len(fr),
            "region": {"per_region": _counts(fn["region"]), "n_regions": int(fn["region"].nunique()),
                       "ties": int(freg["tied"].sum()),
                       "unknown": int((fn["region"] == "unknown").sum()),
                       "unknown_by_super_class": _counts(fn.loc[fn["region"] == "unknown", "super_class"])},
            "self_connections_dropped": SELF_LOGGED["fafb"],
            "populations": {"all": len(fn), "central": int((~fflag["is_optic"] & fflag["in_brain"]).sum()),
                            "optic": int(fflag["is_optic"].sum())},
            "nt": _nt(fn),
        },
        "malecns": {
            "neurons_traced": len(mn_cns),
            "super_class_traced": _counts(mn_cns["super_class"]),
            "brain_part": {k: brain[k] for k in ("neurons_in", "neurons_kept", "neurons_dropped",
                                                 "ascending_kept", "sensory_ascending_kept",
                                                 "region_changed", "region_ties")},
            "super_class_brain": _counts(mn["super_class"]),
            "unspecified_region_cns": int(unspecified.sum()),
            "unspecified_region_cns_kept": int(unspecified[mn_cns["neuron_id"].isin(mn["neuron_id"])].sum()),
            "edges_tau1": brain["edges_tau1"], "edges_ge5": brain["edges_ge5"],
            "synapses_tau1": brain["synapses_tau1"],
            "edgeroi_rows_brain": len(mr),
            "synapses_by_location": {"brain": brain["edgeroi_syn_brain"],
                                     "nerve_cord": brain["edgeroi_syn_nerve_cord"],
                                     "no_location": brain["edgeroi_syn_no_location"]},
            "region": {"per_region": _counts(mn["region"]), "n_regions": int(mn["region"].nunique()),
                       "ties": brain["region_ties"], "unknown": int((mn["region"] == "unknown").sum())},
            "self_connections_dropped": SELF_LOGGED["malecns"],
            "populations": {"all": len(mn), "central": int((~mflag["is_optic"] & mflag["in_brain"]).sum()),
                            "optic": int(mflag["is_optic"].sum())},
            "nt": _nt(mn),
        },
    }
    out = root() / "reports"
    (out / "step0_v0.2.0.json").write_text(json.dumps(S, indent=2))
    (out / "step0_v0.2.0.md").write_text(markdown(S))
    return S


def markdown(S: dict) -> str:
    f, m = S["fafb"], S["malecns"]
    ns, b, loc = f["neuron_set"], m["brain_part"], m["synapses_by_location"]
    fnt, mnt = f["nt"], m["nt"]
    k = fnt["by_source"].get("known_nt", {"rows": 0, "changed": 0})
    kc = mnt["by_source"].get("kc_override", {"rows": 0, "changed": 0})
    sc = "; ".join(f"{a} {v:,}" for a, v in f["super_class"].items())
    rows = [
        ("FAFB neurons", f"{f['neurons']:,} = {ns['kept']:,} kept + {ns['added']} added; {ns['dropped']} dropped "
                         f"(of {ns['annotation_rows']:,} annotation rows)"),
        ("FAFB superclasses", sc),
        ("FAFB edges", f"τ = 1: {f['edges_tau1']:,} ({f['synapses_tau1']:,} synapses); ≥ 5: {f['edges_ge5']:,}"),
        ("FAFB region", f"{f['region']['n_regions']} values; ties {f['region']['ties']}; "
                        f"unknown {f['region']['unknown']}; per region in step0_v0.2.0.json"),
        ("MaleCNS brain part", f"{b['neurons_kept']:,} kept, {b['neurons_dropped']:,} dropped "
                               f"(of {b['neurons_in']:,} Traced); ascending {b['ascending_kept']:,}, "
                               f"sensory_ascending {b['sensory_ascending_kept']} kept"),
        ("MaleCNS brain edges", f"τ = 1: {m['edges_tau1']:,} ({m['synapses_tau1']:,} synapses); "
                                f"≥ 5: {m['edges_ge5']:,}. Synapses in brain {loc['brain']:,}, nerve cord "
                                f"{loc['nerve_cord']:,}, no location {loc['no_location']:,}"),
        ("MaleCNS region", f"{m['region']['n_regions']} values; ties {m['region']['ties']}; "
                           f"unknown {m['region']['unknown']}"),
        ("Self-connections dropped", f"FAFB {f['self_connections_dropped']}, MaleCNS {m['self_connections_dropped']}"),
        ("Central population", f"FAFB {f['populations']['central']:,}; MaleCNS {m['populations']['central']:,} "
                               "(is_optic False, known region)"),
        ("Transmitter correction", f"FAFB: {k['rows']:,} rows from known_nt, of which {k['changed']:,} change; "
                                   f"{fnt['kenyon_cells_acetylcholine_after']:,} of {fnt['kenyon_cells']:,} Kenyon "
                                   f"cells acetylcholine; dopamine {fnt['dopamine_before']:,} → {fnt['dopamine_after']:,}. "
                                   f"MaleCNS (brain part): {kc['rows']:,} rows kc_override, {kc['changed']:,} change; "
                                   f"dopamine {mnt['dopamine_before']:,} → {mnt['dopamine_after']:,}"),
    ]
    head = (f"# Step 0, corrected tables (eda_shared {S['eda_shared']}, config {S['config']})\n\n"
            "Generated by `uv run python -m src.step0` from the cache.\n\n"
            "| Quantity | This repository |\n|---|---|\n")
    return head + "\n".join(f"| {a} | {v} |" for a, v in rows) + "\n"


if __name__ == "__main__":
    S = main()
    print(markdown(S))
    for ds in ("fafb", "malecns"):
        print(ds, "Kenyon-cell types:", S[ds]["nt"]["kenyon_cell_types"])
