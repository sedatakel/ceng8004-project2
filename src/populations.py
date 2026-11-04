"""Datasets and populations as the Week 3 EDA Plan defines them.

fafb      the 783 proofread neurons (Week 4 correction 3)
malecns   its brain part, cropped by synapse location (Week 4 correction 4):
          fetch_malecns.load_brain / eda_shared.corrections.malecns_brain_part
Populations: all, central (is_optic == False and a known region, as Step 0
defines it), optic (is_optic == True).
An edge belongs to a population when both of its neurons do.
"""
from __future__ import annotations

import pandas as pd

from eda_shared.eda_helpers import MALECNS_NERVE_CORD, add_provisional_flags, relative_weight


def flag(neurons: pd.DataFrame) -> pd.DataFrame:
    """add_provisional_flags for either dataset (eda_shared v0.2.0 nerve-cord list)."""
    if (neurons["dataset"] == "malecns").any():
        return add_provisional_flags(neurons, nerve_cord=MALECNS_NERVE_CORD)
    return add_provisional_flags(neurons)


def eda_tables(neurons: pd.DataFrame, edges: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Flagged neurons and edges for one dataset as the EDA uses it.

    Pass the FAFB tables, or the MaleCNS brain part (fetch_malecns.load_brain).
    Edges gain `frac`, the relative weight with the fixed denominator
    total_in_syn(post) over the table passed at tau = 1, computed before any
    filtering; for malecns that is the input inside the brain (correction 5).
    """
    n = flag(neurons)
    if (n["dataset"] == "malecns").any() and not n["in_brain"].all():
        raise ValueError("eda_tables: neurons outside the brain; pass the malecns brain part")
    e = edges.reset_index(drop=True)
    e["frac"] = relative_weight(e)
    return n, e


def population_ids(neurons: pd.DataFrame, population: str) -> pd.Index:
    if population == "all":
        m = pd.Series(True, index=neurons.index)
    elif population == "central":
        m = ~neurons["is_optic"] & neurons["in_brain"]
    elif population == "optic":
        m = neurons["is_optic"]
    else:
        raise ValueError(f"population: {population}")
    return pd.Index(neurons.loc[m, "neuron_id"])


def restrict(edges: pd.DataFrame, ids: pd.Index) -> pd.DataFrame:
    """Edges whose two neurons are both in `ids`."""
    return edges[edges["pre_id"].isin(ids) & edges["post_id"].isin(ids)]
