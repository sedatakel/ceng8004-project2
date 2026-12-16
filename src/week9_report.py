"""Numbers for the week 9 report, and the PDF.

    uv run python -m src.week9_report          # writes reports/week9/report/numbers.typ, compiles report and slides PDFs

Every number quoted in the report is computed here from reports/week9/results.jsonl,
data/cache/week9/info_*.json and the EDA / addendum JSON files.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from src.cache import root
from src.week9 import WORK, results

REP = root() / "reports" / "week9" / "report"


def fmt(x, nd=2) -> str:
    if isinstance(x, (int, np.integer)):
        return f"{x:,}"
    s = f"{x:.{nd}f}"
    return s[1:] if s.startswith("-") and float(s) == 0 else s


def numbers() -> dict:
    N: dict = {}
    info = {ds: json.loads((WORK / f"info_{ds}.json").read_text()) for ds in ("fafb", "malecns")}
    for ds, i in info.items():
        N[f"central_{ds}"] = fmt(i["central"])
        N[f"cols_{ds}"] = fmt(len(i["columns"]))
        N[f"headline_{ds}"] = fmt(i["headline"])
        N[f"fixed_{ds}"] = fmt(i["fixed"])
        N[f"null_{ds}"] = fmt(i["central"] - i["headline"])
    B = json.loads((root() / "reports" / "eda_B_numbers.json").read_text())
    N["b5_share"] = f"{100 * B['B5']['tau10']['share_diff_gt_30pct']:.0f}%"
    A = json.loads((root() / "reports" / "lock_note" / "addendum_evidence.json").read_text())
    for ds in ("fafb", "malecns"):
        N[f"sigma_{ds}"] = fmt(A[ds]["mirror_twins"]["sd_log2"])

    R = results()
    if R.empty:
        return N
    h = R[(R.block == "headline")]
    g = h.groupby(["dataset", "table", "kc", "K"])
    m, s = g.mean(numeric_only=True), g.std(numeric_only=True)
    for (ds, t, kc, K), row in m.iterrows():
        key = f"{ds}_{t}_{kc}_K{K}"
        for col in ("ari_hemilineage", "nmi_hemilineage", "ari_cell_class", "nmi_cell_class",
                    "ari_cell_type", "nmi_cell_type", "mi_size_share", "mi_size_perm_share", "singletons",
                    "largest_share"):
            if col in row and pd.notna(row[col]):
                N[f"{col}_{key}"] = fmt(row[col], 0 if col == "singletons" else 3)
                sd = s.loc[(ds, t, kc, K), col]
                N[f"{col}_sd_{key}"] = fmt(sd, 3) if pd.notna(sd) else "–"
    for col in [c for c in h.columns if c.startswith(("rand_", "boot_"))]:
        for (ds, t, kc, K), row in h[h.seed == 0].set_index(["dataset", "table", "kc", "K"]).iterrows():
            if pd.notna(row[col]):
                N[f"{col}_{ds}_{t}_{kc}_K{K}"] = fmt(row[col], 3)
    for block in ("null", "rescale", "sweep_fixed", "sweep_own", "cross_primary", "cross_check"):
        b = R[R.block == block]
        if b.empty:
            continue
        cols = [c for c in ("ari_hemilineage", "nmi_hemilineage", "ari_cell_class", "mi_size_share",
                            "ari_vs_unscaled", "largest_share") if c in b]
        g = b.groupby(["dataset", "criterion", "table", "kc", "K"])[cols]
        for (ds, crit, t, kc, K), row in g.mean().iterrows():
            for col in cols:
                if pd.notna(row[col]):
                    N[f"{block}_{col}_{ds}_{crit}_{t}_{kc}_K{K}"] = fmt(row[col], 3)
        for (ds, crit, t, kc, K), row in g.std().iterrows():
            for col in cols:
                if pd.notna(row[col]):
                    N[f"{block}_{col}_sd_{ds}_{crit}_{t}_{kc}_K{K}"] = fmt(row[col], 3)
    sa = root() / "reports" / "week9" / "summary_seed_agreement.csv"
    if sa.exists():
        for r in pd.read_csv(sa).itertuples():
            N[f"seedari_{r.dataset}_{r.table}_{r.kc}_K{r.K}"] = fmt(r.ari_seed, 3)
    for (ds, t, K), row in size_profile().iterrows():
        for col, v in row.items():
            N[f"{col}_{ds}_{t}_K{K}"] = fmt(v, 2)
    N["n_fits"] = fmt(len(R))
    return N


def size_profile() -> pd.DataFrame:
    """Descriptive, from the saved headline partitions (all seeds, Kenyon cells in):
    median log10 size inside the largest cluster and outside it, and the share of the
    partition's own entropy that the size bins account for, MI(cluster, size) / H(cluster)."""
    from sklearn.metrics import mutual_info_score
    from src.week9 import HEADLINE, K_GRID, MI_BINS, SEEDS, label_path
    rows = []
    for ds in ("fafb", "malecns"):
        meta = pd.read_parquet(WORK / f"meta_{ds}.parquet")
        meta = meta[meta["headline"]]
        logr = np.log10(meta[f"size_{HEADLINE}"].to_numpy())
        bins = pd.qcut(logr, MI_BINS, labels=False, duplicates="drop")
        for t in ("raw", "raw_z", "norm"):
            for K in K_GRID:
                for s in SEEDS:
                    cl = np.load(label_path(f"headline|{ds}|{HEADLINE}|{t}|with|K{K}|s{s}"))
                    p = np.bincount(cl) / len(cl)
                    h = float(-(p[p > 0] * np.log(p[p > 0])).sum())
                    big = cl == np.argmax(np.bincount(cl))
                    rows.append({"dataset": ds, "table": t, "K": K, "seed": s,
                                 "h_cluster": h, "mi_over_h_cluster": mutual_info_score(bins, cl) / h,
                                 "med_log10_size_largest": float(np.median(logr[big])),
                                 "med_log10_size_rest": float(np.median(logr[~big]))})
    d = pd.DataFrame(rows).groupby(["dataset", "table", "K"]).mean(numeric_only=True).drop(columns="seed")
    d.round(4).to_csv(root() / "reports" / "week9" / "summary_size_profile.csv")
    return d


def write_numbers(N: dict) -> None:
    body = ",\n".join(f'  "{k}": "{v}"' for k, v in sorted(N.items()))
    (REP / "numbers.typ").write_text(f"// generated by src/week9_report.py\n#let N = (\n{body},\n)\n")
    (REP / "numbers.json").write_text(json.dumps(N, indent=1, sort_keys=True))


def compile_pdf() -> None:
    import typst
    typst.compile(str(REP / "main.typ"), output=str(REP / "week9_report.pdf"), root=str(root()))
    sl = REP.parent / "slides"
    typst.compile(str(sl / "slides.typ"), output=str(sl / "week9_slides.pdf"), root=str(root()))


if __name__ == "__main__":
    write_numbers(numbers())
    compile_pdf()
    print("wrote", REP / "week9_report.pdf", "and", REP.parent / "slides" / "week9_slides.pdf")
