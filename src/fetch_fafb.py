"""FAFB (FlyWire, materialisation 783) tables to the Week 2 Data Conventions.

Sources (D6), all public, no token needed:
  neurons  flywire_annotations v3.2.0, Supplemental_file1_neuron_annotations.tsv
           neuron set: proofread_root_ids_783.npy (Zenodo 10676866), Week 4 correction 3
           region: per_neuron_neuropil_count_{pre,post}_783.feather (same record), correction 6
  edges    Codex per-neuropil connection table, Buhmann synapses, no threshold
           (gs://flywire-data/codex/data/fafb/783/connections_buhmann_no_threshold.csv.gz)

Week 4 corrections (eda_shared v0.2.0) are applied in fetch_neurons, in the
order the eda_shared README gives.

Raw downloads live in data/raw/fafb/ (gitignored); the cache in data/cache/.
"""
from __future__ import annotations

import logging
import urllib.request

import duckdb
import numpy as np
import pandas as pd

import config
from eda_shared.corrections import (add_nt_type_corrected, align_to_proofread,
                                    fafb_neuropil_counts, map_super_class, region_from_counts)
from src.cache import cached, root
from src.schema import log_counts, recode, to_schema
from src.validate import validate_edgeroi, validate_edges, validate_neurons

log = logging.getLogger(__name__)

DATASET = "fafb"
RELEASE = str(config.FAFB_MATERIALIZATION)
ANN_SOURCE = "ann" + config.FAFB_ANNOTATIONS_TAG.lstrip("v")      # ann3.2.0
SYN_SOURCE = config.FAFB_SYNAPSE_TABLE                            # buhmann

RAW_DIR = root() / "data" / "raw" / "fafb"
ANN_URL = ("https://raw.githubusercontent.com/flyconnectome/flywire_annotations/"
           f"{config.FAFB_ANNOTATIONS_TAG}/supplemental_files/Supplemental_file1_neuron_annotations.tsv")
ANN_FILE = RAW_DIR / f"Supplemental_file1_neuron_annotations_{config.FAFB_ANNOTATIONS_TAG}.tsv"
CODEX_URL = "https://storage.googleapis.com/flywire-data/codex/data/fafb/{release}/{name}"
CONN_NAME = {"buhmann": "connections_buhmann_no_threshold.csv.gz",
             "princeton": "connections_princeton_no_threshold.csv.gz"}[SYN_SOURCE]
CONN_FILE = RAW_DIR / f"codex_{CONN_NAME}"
ZENODO_URL = "https://zenodo.org/api/records/10676866/files/{name}/content"
PROOFREAD_FILE = RAW_DIR / f"proofread_root_ids_{RELEASE}.npy"
COUNT_FILES = {k: RAW_DIR / f"per_neuron_neuropil_count_{k}_{RELEASE}.feather" for k in ("pre", "post")}

# D3: FAFB side values -> agreed vocabulary
SIDE_MAP = {"left": "left", "right": "right", "center": "center", "na": "unknown"}
# D4: FAFB top_nt is already spelled out
NT_MAP = {v: v for v in config.NT_VALUES}
# super_class: eda_shared.corrections.map_super_class (correction 2)


def _download(url: str, path) -> None:
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    log.info("downloading %s", url)
    tmp = path.with_suffix(path.suffix + ".part")
    urllib.request.urlretrieve(url, tmp)
    tmp.rename(path)


def _raw_files() -> None:
    _download(ANN_URL, ANN_FILE)
    _download(CODEX_URL.format(release=RELEASE, name=CONN_NAME), CONN_FILE)
    for path in (PROOFREAD_FILE, *COUNT_FILES.values()):
        _download(ZENODO_URL.format(name=path.name), path)


def _con() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.execute("SET memory_limit='3GB'")
    return con


def _roi_sql() -> str:
    """Per (pre, post, neuropil) synapse counts; the Codex rows already are that."""
    return f"""SELECT pre_root_id AS pre_id, post_root_id AS post_id, neuropil,
                      SUM(syn_count) AS syn_count
               FROM read_csv_auto('{CONN_FILE}')
               GROUP BY 1, 2, 3"""


def fetch_edgeroi() -> pd.DataFrame:
    _raw_files()
    con = _con()
    df = con.sql(f"SELECT * FROM ({_roi_sql()}) WHERE pre_id <> post_id").df()
    n_self = con.sql(f"SELECT COUNT(*) FROM ({_roi_sql()}) WHERE pre_id = post_id").fetchone()[0]
    log.info("fafb edgeroi: dropped %d self-connection rows", n_self)
    df["dataset"], df["release"], df["min_syn_fetched"] = DATASET, RELEASE, config.FETCH_MIN_SYN
    return to_schema(df, config.EDGEROI_SCHEMA)


def fetch_edges() -> pd.DataFrame:
    """D8: sum over neuropils first, then threshold; drop self-connections and log."""
    _raw_files()
    con = _con()
    agg = f"""SELECT pre_id, post_id, SUM(syn_count) AS syn_count
              FROM ({_roi_sql()}) GROUP BY 1, 2"""
    n_self = con.sql(f"SELECT COUNT(*) FROM ({agg}) WHERE pre_id = post_id").fetchone()[0]
    log.info("fafb edges: dropped %d self-connections", n_self)
    df = con.sql(f"""SELECT * FROM ({agg})
                     WHERE pre_id <> post_id AND syn_count >= {config.FETCH_MIN_SYN}""").df()
    df["dataset"], df["release"], df["min_syn_fetched"] = DATASET, RELEASE, config.FETCH_MIN_SYN
    return to_schema(df, config.EDGE_SCHEMA)


def fetch_neurons() -> pd.DataFrame:
    """Week 4 order: map_super_class -> align_to_proofread -> region_from_counts
    -> add_nt_type_corrected."""
    _raw_files()
    a = pd.read_csv(ANN_FILE, sep="\t", low_memory=False, dtype={"root_id": "int64"})
    sc = map_super_class(a["super_class"], DATASET)                             # correction 2
    df = pd.DataFrame({
        "neuron_id":      a["root_id"].astype("int64"),
        "dataset":        DATASET,
        "release":        RELEASE,
        "cell_type":      a["cell_type"],
        "cell_class":     a["cell_class"],
        "cell_sub_class": a["cell_sub_class"],
        "super_class":    sc["super_class"].array,
        "side":           recode(a["side"], SIDE_MAP, "side"),
        "region":         "unknown",                   # placeholder, set below (correction 6)
        "nt_type":        recode(a["top_nt"], NT_MAP, "nt_type"),
        "nt_confidence":  a["top_nt_conf"],
        "n_pre":          pd.NA,                       # not provided by FAFB (D1)
        "n_post":         pd.NA,
        "flywire_type":   pd.NA,                       # MaleCNS-only columns
        "manc_type":      pd.NA,
        "hemibrain_type": a["hemibrain_type"],
        "dimorphism":     a["dimorphism"],
        "status":         a["status"],
        "hemilineage":    a["ito_lee_hemilineage"],
        "nt_known":       a["known_nt"],
        "super_class_source": sc["super_class_source"].array,
    })
    df.loc[df["nt_type"] == "unknown", "nt_confidence"] = pd.NA
    base = {c: v for c, v in config.NEURON_SCHEMA.items() if c in df.columns}
    df = to_schema(df, base)                         # typed, so the added rows get unknown / NA

    df, rep = align_to_proofread(df, np.load(PROOFREAD_FILE))                   # correction 3
    log.info("fafb neuron set: %s", rep)

    pre, post = (pd.read_feather(COUNT_FILES[k]) for k in ("pre", "post"))
    reg = region_from_counts(df["neuron_id"], fafb_neuropil_counts(pre, post))  # correction 6
    del pre, post
    reg = reg.set_index("neuron_id")
    df["region"] = df["neuron_id"].map(reg["region"]).astype("string")
    log.info("fafb region: %d ties, %d unknown", int(reg["tied"].sum()),
             int((reg["region"] == "unknown").sum()))

    df = add_nt_type_corrected(df)                                              # correction 1
    log_counts("fafb super_class", df["super_class"])
    log_counts("fafb side", df["side"])
    return to_schema(df, config.NEURON_SCHEMA)


def region_report(neurons: pd.DataFrame) -> pd.DataFrame:
    """region, region_count, tied per neuron (Step 0), recomputed from the count files."""
    pre, post = (pd.read_feather(COUNT_FILES[k]) for k in ("pre", "post"))
    return region_from_counts(neurons["neuron_id"], fafb_neuropil_counts(pre, post))


def load(force_refresh: bool = False) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """neurons, edges, edgeroi for FAFB, from the cache when present."""
    m = config.FETCH_MIN_SYN
    neurons = cached(config.cache_path(DATASET, "neurons", RELEASE, ANN_SOURCE),
                     fetch_neurons, validate_neurons, force_refresh)
    edges = cached(config.cache_path(DATASET, "edges", RELEASE, SYN_SOURCE, min_syn=m),
                   fetch_edges, validate_edges, force_refresh)
    edgeroi = cached(config.cache_path(DATASET, "edgeroi", RELEASE, SYN_SOURCE, min_syn=m),
                     fetch_edgeroi, validate_edgeroi, force_refresh)
    return neurons, edges, edgeroi
