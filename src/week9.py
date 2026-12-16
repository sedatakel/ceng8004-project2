"""Week 9 naive result for Project 2: scikit-learn KMeans on raw-count neuropil profiles.

Every choice comes from the lock note (5 Nov) and its addendum (16 Dec):
reports/lock_note/lock_note_project2.md, reports/lock_note/lock_note_project2_addendum.md.

    uv run python -m src.week9 build      # feature tables, neuron sets, folds  (~3 min)
    uv run python -m src.week9 run        # all K-means fits and scores         (~3 h, resumable)

Outputs (committed): reports/week9/results.jsonl, shared_neuropils.json, folds_<ds>.csv.
Intermediate tables (gitignored): data/cache/week9/.
No number here comes from a from-scratch model (that is week 11).
"""
from __future__ import annotations

import json
import logging
import sys
import time
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, mutual_info_score, normalized_mutual_info_score
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

import src  # noqa: F401  (Arrow-backed strings)
from eda_shared.corrections import is_kenyon_cell
from eda_shared.eda_helpers import MALECNS_NERVE_CORD, canonical_neuropil, load_neuropil_table
from eda_shared.randomiser import randomise_edges
from src import fetch_fafb, fetch_malecns
from src.cache import root
from src.populations import eda_tables, population_ids

log = logging.getLogger(__name__)

# ------------------------------------------------------------------ locked choices
DATASETS = ("fafb", "malecns")
CRITERIA = {"tau5": ("abs", 5), "tau10": ("abs", 10), "tau31": ("abs", 31),       # lock note + Week 9
            "frac0.009": ("rel", 0.009), "frac0.026": ("rel", 0.026)}
EXTRA = {"tau15": ("abs", 15)}                    # cross-dataset check: tau scaled by the B6 ratio (malecns)
HEADLINE = "tau10"
K_GRID = (25, 50, 100, 200)                       # addendum: K
SEEDS = (0, 1, 2, 3, 4)                           # addendum: five K-means seeds
KMEANS = dict(init="k-means++", n_init=10, max_iter=300, tol=1e-4, algorithm="lloyd")
TABLES = ("raw", "raw_z", "norm")                 # raw counts; StandardScaler check; row-normalised profile
LABELS = ("hemilineage", "cell_class", "cell_type")
NOT_A_HEMILINEAGE = {"primary", "putative_primary"}  # embryonic-born neurons of many lineages
MI_BINS = 10
N_PERM = 100
N_BOOT = 200
NULL_SEEDS = (0, 1, 2, 3, 4)
RESCALE_DRAWS = (0, 1, 2, 3, 4)
MIRROR_SIGMA = {"fafb": 0.514, "malecns": 0.304}  # addendum_evidence.json, mirror twins
CROSS = {"primary": {"fafb": "frac0.009", "malecns": "frac0.009"},
         "check": {"fafb": "tau10", "malecns": "tau15"}}

OUT = root() / "reports" / "week9"
WORK = root() / "data" / "cache" / "week9"


# ------------------------------------------------------------------ building the tables
def _load(ds: str):
    if ds == "fafb":
        n, e, er = fetch_fafb.load()
        nc = frozenset()
    else:
        n, e, er = fetch_malecns.load_brain()
        nc = MALECNS_NERVE_CORD
    n, e = eda_tables(n, e)                       # frac with the fixed tau = 1 denominator
    return n, e, er, nc


def _neuropil_map(er: pd.DataFrame, nc) -> pd.DataFrame:
    """source neuropil name -> canonical brain neuropil (side marker stripped)."""
    table = load_neuropil_table()
    u = pd.Series(er["neuropil"].astype("string").unique(), dtype="string")
    canon = canonical_neuropil(u, table, nc)
    m = pd.DataFrame({"neuropil": u.to_numpy(dtype=object), "np": canon.to_numpy(dtype=object)})
    return m[m["np"].isin(table.index)].reset_index(drop=True)


def _criteria_sql() -> str:
    parts = []
    for name, (kind, v) in {**CRITERIA, **EXTRA}.items():
        cond = f"pair >= {v}" if kind == "abs" else f"frac >= {v}"
        parts.append(f'SUM(syn) FILTER (WHERE {cond}) AS "{name}"')
    return ",\n               ".join(parts)


def long_counts(e: pd.DataFrame, er: pd.DataFrame, npmap: pd.DataFrame, ids: pd.Index) -> pd.DataFrame:
    """Synapses per (central neuron, direction, canonical neuropil), one column per
    criterion: the edgeroi rows of pairs kept by that criterion, partners anywhere."""
    con = duckdb.connect()
    con.execute("SET memory_limit='3GB'")
    con.execute(f"SET temp_directory='{WORK / 'duckdb_tmp'}'")
    con.register("e", e[["pre_id", "post_id", "syn_count", "frac"]])
    con.register("er", er[["pre_id", "post_id", "neuropil", "syn_count"]])
    con.register("npmap", npmap)
    con.register("cent", pd.DataFrame({"neuron_id": ids.to_numpy(np.int64)}))
    q = f"""
        WITH j AS (
            SELECT er.pre_id, er.post_id, m.np, er.syn_count AS syn, e.syn_count AS pair, e.frac AS frac
            FROM er JOIN e USING (pre_id, post_id) JOIN npmap m ON CAST(er.neuropil AS VARCHAR) = m.neuropil)
        SELECT neuron_id, dir, np,
               {_criteria_sql()}
        FROM (SELECT pre_id AS neuron_id, 'out' AS dir, np, syn, pair, frac FROM j
                WHERE pre_id IN (SELECT neuron_id FROM cent)
              UNION ALL
              SELECT post_id, 'in', np, syn, pair, frac FROM j
                WHERE post_id IN (SELECT neuron_id FROM cent))
        GROUP BY 1, 2, 3"""
    df = con.sql(q).df()
    con.close()
    for c in {**CRITERIA, **EXTRA}:
        df[c] = df[c].fillna(0).astype("int64")
    return df


def kept_edgeroi(e: pd.DataFrame, er: pd.DataFrame, npmap: pd.DataFrame, tau: int):
    """Kept edges at tau (all partners) with an edge id, and their per-neuropil synapses."""
    k = e.loc[e["syn_count"] >= tau, ["pre_id", "post_id"]].reset_index(drop=True)
    k["eid"] = np.arange(len(k), dtype=np.int64)
    con = duckdb.connect()
    con.execute("SET memory_limit='3GB'")
    con.register("k", k)
    con.register("er", er[["pre_id", "post_id", "neuropil", "syn_count"]])
    con.register("npmap", npmap)
    erk = con.sql("""SELECT k.eid, m.np, SUM(er.syn_count) AS syn
                     FROM er JOIN k USING (pre_id, post_id)
                     JOIN npmap m ON CAST(er.neuropil AS VARCHAR) = m.neuropil
                     GROUP BY 1, 2""").df()
    con.close()
    return k, erk


def matrix(long: pd.DataFrame, crit: str, ids, cols: list[str]) -> np.ndarray:
    """Rows = ids, columns = in_<np> then out_<np>; synapses on pairs kept by crit."""
    d = long.loc[long[crit] > 0, ["neuron_id", "dir", "np", crit]]
    d = d.assign(col=d["dir"] + "_" + d["np"])
    w = d.pivot_table(index="neuron_id", columns="col", values=crit, aggfunc="sum", fill_value=0)
    return w.reindex(index=pd.Index(ids), columns=cols, fill_value=0).to_numpy(np.float64)


def normalise(X: np.ndarray) -> np.ndarray:
    """Lock note profile: each half (in, out) divided by its total, then unit length."""
    h = X.shape[1] // 2
    out = np.zeros_like(X)
    for sl in (slice(0, h), slice(h, None)):
        s = X[:, sl].sum(axis=1, keepdims=True)
        np.divide(X[:, sl], s, out=out[:, sl], where=s > 0)
    norm = np.linalg.norm(out, axis=1, keepdims=True)
    return np.divide(out, norm, out=np.zeros_like(out), where=norm > 0)


def transform(X: np.ndarray, table: str) -> np.ndarray:
    if table == "raw":
        return X
    if table == "raw_z":
        return StandardScaler().fit_transform(X)
    if table == "norm":
        return normalise(X)
    raise ValueError(table)


def build(ds: str) -> None:
    """Long count table, neuron metadata, neuron sets, folds and the null's inputs."""
    t0 = time.time()
    WORK.mkdir(parents=True, exist_ok=True)
    n, e, er, nc = _load(ds)
    ids = population_ids(n, "central")
    npmap = _neuropil_map(er, nc)
    long = long_counts(e, er, npmap, ids)
    nps = sorted(long["np"].unique())
    cols = [f"in_{p}" for p in nps] + [f"out_{p}" for p in nps]

    meta = n.set_index("neuron_id").loc[ids, ["cell_type", "cell_class", "hemilineage", "side",
                                             "super_class", "nt_type_corrected"]].copy()
    meta["kc"] = is_kenyon_cell(meta["cell_type"]).to_numpy()
    hl = meta["hemilineage"].astype("string")
    meta["hemilineage"] = hl.mask(hl.isin(NOT_A_HEMILINEAGE))
    sets = {}
    for c in {**CRITERIA, **EXTRA}:
        rs = matrix(long, c, ids, cols).sum(axis=1)
        meta[f"size_{c}"] = rs
        sets[c] = rs > 0
    meta["fixed"] = np.logical_and.reduce([sets[c] for c in CRITERIA])
    meta["headline"] = sets[HEADLINE]

    # 5-fold split grouped by cell type, drawn once and saved for week 11 (lock note: Split)
    groups = meta["cell_type"].astype("string").fillna(pd.Series(meta.index.astype(str), index=meta.index))
    folds = np.empty(len(meta), dtype=np.int64)
    for f, (_, test) in enumerate(GroupKFold(n_splits=5, shuffle=True, random_state=0)
                                  .split(meta, groups=groups)):
        folds[test] = f
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"neuron_id": meta.index, "fold": folds}).to_csv(OUT / f"folds_{ds}.csv", index=False)

    k, erk = kept_edgeroi(e, er, npmap, CRITERIA[HEADLINE][1])
    WORK.mkdir(parents=True, exist_ok=True)
    long.to_parquet(WORK / f"long_{ds}.parquet", index=False)
    meta.reset_index().to_parquet(WORK / f"meta_{ds}.parquet", index=False)
    k.to_parquet(WORK / f"kept_{ds}.parquet", index=False)
    erk.to_parquet(WORK / f"kept_np_{ds}.parquet", index=False)
    info = {"columns": cols, "neuropils": nps, "central": int(len(ids)),
            "sets": {c: int(v.sum()) for c, v in sets.items()},
            "fixed": int(meta["fixed"].sum()), "headline": int(meta["headline"].sum()),
            "kc_central": int(meta["kc"].sum()),
            "kept_edges_tau10": int(len(k)), "build_seconds": round(time.time() - t0)}
    (WORK / f"info_{ds}.json").write_text(json.dumps(info, indent=2))
    log.info("%s built: %s", ds, {k_: v for k_, v in info.items() if k_ not in ("columns", "neuropils")})


# ------------------------------------------------------------------ scoring
def _labels(meta: pd.DataFrame, name: str) -> np.ndarray:
    return meta[name].astype("string").to_numpy(dtype=object)


def size_mi(clusters: np.ndarray, size: np.ndarray, rng: np.random.Generator) -> dict:
    """Plug-in MI (nats) between cluster and log10 size in 10 equal-frequency bins,
    its share of the bins' entropy, and the mean MI of N_PERM label permutations."""
    bins = pd.qcut(np.log10(size), MI_BINS, labels=False, duplicates="drop")
    mi = mutual_info_score(bins, clusters)
    p = np.bincount(bins) / len(bins)
    h = float(-(p[p > 0] * np.log(p[p > 0])).sum())
    perm = np.mean([mutual_info_score(bins, rng.permutation(clusters)) for _ in range(N_PERM)])
    return {"mi_size": mi, "mi_size_share": mi / h, "mi_size_perm": float(perm),
            "mi_size_perm_share": float(perm) / h}


def label_scores(clusters: np.ndarray, meta: pd.DataFrame) -> dict:
    out = {}
    for name in LABELS:
        y = _labels(meta, name)
        m = pd.notna(y)
        out[f"ari_{name}"] = adjusted_rand_score(y[m], clusters[m])
        out[f"nmi_{name}"] = normalized_mutual_info_score(y[m], clusters[m])
        out[f"n_{name}"] = int(m.sum())
    return out


def random_partition(clusters: np.ndarray, meta: pd.DataFrame, rng: np.random.Generator) -> dict:
    """ARI and NMI of N_PERM permutations of the cluster labels (cluster sizes kept)."""
    out = {}
    for name in LABELS:
        y = _labels(meta, name)
        m = pd.notna(y)
        c = clusters[m]
        a, b = [], []
        for _ in range(N_PERM):
            pc = rng.permutation(c)
            a.append(adjusted_rand_score(y[m], pc))
            b.append(normalized_mutual_info_score(y[m], pc))
        out[f"rand_ari_{name}"] = float(np.mean(a))
        out[f"rand_nmi_{name}"] = float(np.mean(b))
        out[f"rand_nmi_{name}_p95"] = float(np.quantile(b, 0.95))
    return out


def bootstrap(clusters: np.ndarray, meta: pd.DataFrame, rng: np.random.Generator) -> dict:
    """95% intervals of ARI / NMI over N_BOOT resamples of cell types (untyped
    neurons are singleton types)."""
    types = meta["cell_type"].astype("string").fillna(pd.Series(meta.index.astype(str), index=meta.index))
    codes, uniq = pd.factorize(types)
    members = pd.Series(np.arange(len(codes))).groupby(codes).apply(np.array).to_list()
    out = {}
    stats = {f"{m}_{name}": [] for name in LABELS for m in ("ari", "nmi")}
    for _ in range(N_BOOT):
        pick = rng.integers(0, len(uniq), len(uniq))
        idx = np.concatenate([members[i] for i in pick])
        for name in LABELS:
            y = _labels(meta, name)[idx]
            m = pd.notna(y)
            stats[f"ari_{name}"].append(adjusted_rand_score(y[m], clusters[idx][m]))
            stats[f"nmi_{name}"].append(normalized_mutual_info_score(y[m], clusters[idx][m]))
    for k, v in stats.items():
        out[f"boot_{k}_lo"], out[f"boot_{k}_hi"] = (float(x) for x in np.quantile(v, [0.025, 0.975]))
    return out


def fit(X: np.ndarray, K: int, seed: int) -> tuple[np.ndarray, dict]:
    km = KMeans(n_clusters=K, random_state=seed, **KMEANS).fit(X)
    sizes = np.bincount(km.labels_, minlength=K)
    return km.labels_.astype(np.int32), {"inertia": float(km.inertia_), "n_iter": int(km.n_iter_),
                                         "singletons": int((sizes == 1).sum()),
                                         "largest_share": float(sizes.max() / len(X))}


# ------------------------------------------------------------------ the run
class Store:
    """Append-only results (JSON lines, one fit per line), resumable by run id.
    Blocks write different columns; results() turns the file into one table."""

    def __init__(self, path: Path):
        self.path = path
        self.done = ({json.loads(l)["run"] for l in path.read_text().splitlines() if l.strip()}
                     if path.exists() else set())

    def add(self, row: dict) -> None:
        with self.path.open("a") as f:
            f.write(json.dumps(row, default=float) + "\n")
        self.done.add(row["run"])


def results() -> pd.DataFrame:
    path = OUT / "results.jsonl"
    return pd.DataFrame([json.loads(l) for l in path.read_text().splitlines() if l.strip()])


def label_path(run: str) -> Path:
    return WORK / "labels" / (run.replace("|", "__") + ".npy")


def _data(ds: str):
    long = pd.read_parquet(WORK / f"long_{ds}.parquet")
    meta = pd.read_parquet(WORK / f"meta_{ds}.parquet").set_index("neuron_id")
    info = json.loads((WORK / f"info_{ds}.json").read_text())
    return long, meta, info


def _subset(meta: pd.DataFrame, mask: np.ndarray, kc: str) -> pd.DataFrame:
    m = mask & (~meta["kc"].to_numpy() if kc == "without" else True)
    return meta[m]


def run_block(store: Store, block: str, ds: str, crit: str, table: str, kc: str, X: np.ndarray,
              meta: pd.DataFrame, size: np.ndarray, seeds=SEEDS, extras_seed0: bool = False,
              keep_labels: bool = False, tag: dict | None = None) -> None:
    Xt = transform(X, table)
    for K in K_GRID:
        for seed in seeds:
            run = f"{block}|{ds}|{crit}|{table}|{kc}|K{K}|s{seed}" + ("|" + tag["id"] if tag else "")
            if run in store.done:
                continue
            t0 = time.time()
            cl, diag = fit(Xt, K, seed)
            rng = np.random.default_rng(1000 + seed)
            row = {"run": run, "block": block, "dataset": ds, "criterion": crit, "table": table,
                   "kc": kc, "K": K, "seed": seed, "n": len(meta), **diag,
                   **label_scores(cl, meta), **size_mi(cl, size, rng)}
            if extras_seed0 and seed == 0:
                row.update(random_partition(cl, meta, rng))
                row.update(bootstrap(cl, meta, rng))
            if tag:
                row.update({k: v for k, v in tag.items() if k != "id"})
            row["seconds"] = round(time.time() - t0, 1)
            store.add(row)
            if keep_labels:
                label_path(run).parent.mkdir(parents=True, exist_ok=True)
                np.save(label_path(run), cl)
            log.info("%s  ARI_hl=%.3f  MIshare=%.3f  %.0fs", run, row["ari_hemilineage"],
                     row["mi_size_share"], row["seconds"])


def null_features(ds: str, meta_ids: pd.Index, cols: list[str], seed: int) -> np.ndarray:
    """Feature table rebuilt from the degree-preserving randomised kept edges (tau = 10).
    randomise_edges keeps every column but post_id on its row, so each edge keeps its
    presynaptic neuron and its neuropil composition (eid) and gets a new target."""
    k = pd.read_parquet(WORK / f"kept_{ds}.parquet")
    erk = pd.read_parquet(WORK / f"kept_np_{ds}.parquet")
    r = randomise_edges(k, seed=seed)
    comp = erk.merge(r[["eid", "pre_id", "post_id"]], on="eid")
    ids = set(meta_ids)
    out_ = comp[comp["pre_id"].isin(ids)].assign(col="out_" + comp["np"])
    in_ = comp[comp["post_id"].isin(ids)].assign(col="in_" + comp["np"])
    w_out = out_.pivot_table(index="pre_id", columns="col", values="syn", aggfunc="sum", fill_value=0)
    w_in = in_.pivot_table(index="post_id", columns="col", values="syn", aggfunc="sum", fill_value=0)
    w = w_in.join(w_out, how="outer").fillna(0)
    return w.reindex(index=meta_ids, columns=cols, fill_value=0).to_numpy(np.float64)


def run(datasets=DATASETS) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    store = Store(OUT / "results.jsonl")
    for ds in datasets:
        long, meta_all, info = _data(ds)
        cols = info["columns"]
        ids_all = meta_all.index

        # 1. Headline: tau = 10 non-null set, K grid, 5 seeds, three tables, with / without KC
        for kc in ("with", "without"):
            meta = _subset(meta_all, meta_all["headline"].to_numpy(), kc)
            X = matrix(long, HEADLINE, meta.index, cols)
            size = meta[f"size_{HEADLINE}"].to_numpy()
            for table in TABLES:
                run_block(store, "headline", ds, HEADLINE, table, kc, X, meta, size,
                          extras_seed0=True, keep_labels=True)

        # 2. Threshold sweep on the fixed set (all five criteria), raw and norm
        for kc in ("with", "without"):
            meta = _subset(meta_all, meta_all["fixed"].to_numpy(), kc)
            for crit in CRITERIA:
                X = matrix(long, crit, meta.index, cols)
                for table in ("raw", "norm"):
                    run_block(store, "sweep_fixed", ds, crit, table, kc, X, meta,
                              meta[f"size_{crit}"].to_numpy())

        # 3. Check: each criterion on its own non-null set (tau10 is the headline)
        for kc in ("with", "without"):
            for crit in CRITERIA:
                if crit == HEADLINE:
                    continue
                meta = _subset(meta_all, meta_all[f"size_{crit}"].to_numpy() > 0, kc)
                X = matrix(long, crit, meta.index, cols)
                for table in ("raw", "norm"):
                    run_block(store, "sweep_own", ds, crit, table, kc, X, meta,
                              meta[f"size_{crit}"].to_numpy())

        # 4. Cross-dataset: 39 shared neuropils; primary f = 0.9%, check tau 10 / tau 15
        shared = json.loads((OUT / "shared_neuropils.json").read_text())
        scols = [c for c in cols if c.split("_", 1)[1] in shared]
        for setting, by_ds in CROSS.items():
            crit = by_ds[ds]
            for kc in ("with", "without"):
                X_all = matrix(long, crit, ids_all, scols)
                keep = X_all.sum(axis=1) > 0
                meta = _subset(meta_all, keep, kc)
                X = matrix(long, crit, meta.index, scols)
                for table in ("raw", "norm"):
                    run_block(store, f"cross_{setting}", ds, crit, table, kc, X, meta,
                              X.sum(axis=1))

        # 5. Degree-preserving null (tau = 10, headline set), one K-means seed per replicate
        for kc in ("with", "without"):
            meta = _subset(meta_all, meta_all["headline"].to_numpy(), kc)
            for s in NULL_SEEDS:
                todo = [f"null|{ds}|{HEADLINE}|{t}|{kc}|K{K}|s{s}" for t in ("raw", "norm") for K in K_GRID]
                if all(r in store.done for r in todo):
                    continue
                Xn = null_features(ds, meta.index, cols, s)
                keep = Xn.sum(axis=1) > 0
                for table in ("raw", "norm"):
                    run_block(store, "null", ds, HEADLINE, table, kc, Xn[keep], meta[keep],
                              Xn[keep].sum(axis=1), seeds=(s,))

        # 6. Rescaling: each raw row x 2^(sigma z); ARI against the seed-0 headline partition
        for kc in ("with", "without"):
            meta = _subset(meta_all, meta_all["headline"].to_numpy(), kc)
            X = matrix(long, HEADLINE, meta.index, cols)
            for d in RESCALE_DRAWS:
                s = 2.0 ** (MIRROR_SIGMA[ds] * np.random.default_rng(500 + d).standard_normal(len(X)))
                for table in ("raw", "norm"):
                    Xt = transform(X * s[:, None], table)
                    for K in K_GRID:
                        run = f"rescale|{ds}|{HEADLINE}|{table}|{kc}|K{K}|s0|d{d}"
                        if run in store.done:
                            continue
                        cl, diag = fit(Xt, K, 0)
                        ref = np.load(label_path(f"headline|{ds}|{HEADLINE}|{table}|{kc}|K{K}|s0"))
                        row = {"run": run, "block": "rescale", "dataset": ds, "criterion": HEADLINE,
                               "table": table, "kc": kc, "K": K, "seed": 0, "draw": d, "n": len(meta),
                               **diag, "ari_vs_unscaled": adjusted_rand_score(ref, cl),
                               **label_scores(cl, meta)}
                        store.add(row)
                        log.info("%s  ARI_vs_unscaled=%.3f", run, row["ari_vs_unscaled"])


def shared_neuropils() -> list[str]:
    """Neuropils used by central neurons at tau = 10 in both datasets (addendum: 39)."""
    def used(ds):
        long = pd.read_parquet(WORK / f"long_{ds}.parquet")
        return set(long.loc[long[HEADLINE] > 0, "np"])
    s = sorted(used("fafb") & used("malecns"))
    (OUT / "shared_neuropils.json").write_text(json.dumps(s, indent=1))
    return s


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "build":
        for ds in DATASETS:
            build(ds)
        log.info("shared neuropils: %d", len(shared_neuropils()))
    elif cmd == "run":
        run(tuple(sys.argv[2:]) or DATASETS)
    else:
        raise SystemExit(f"unknown command {cmd}")
