"""Figures and summary tables for the week 9 report, from reports/week9/results.jsonl.

    uv run python -m src.week9_figures
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.cache import root
from src.plotting import style
from src.week9 import K_GRID, results

FIG = root() / "figures" / "week9"
TAB = root() / "reports" / "week9"
# three series, validated (dataviz validate_palette.js, light, all pairs: PASS); baselines in grey
SERIES = {"raw": ("#257de0", "-", "o", "raw counts"),
          "norm": ("#f47230", "-", "s", "row-normalised profile"),
          "raw_z": ("#00b894", "--", "^", "raw, z-scored (check)")}
GREY = "#8a8984"
DS = {"fafb": "FAFB (female)", "malecns": "MaleCNS brain (male)"}
CRIT_ORDER = ["tau5", "tau10", "tau31", "frac0.009", "frac0.026"]
CRIT_LABEL = {"tau5": "≥5", "tau10": "≥10", "tau31": "≥31", "frac0.009": "≥0.9%", "frac0.026": "≥2.6%"}


def summary(df: pd.DataFrame, by: list[str], cols: list[str]) -> pd.DataFrame:
    g = df.groupby(by)[cols]
    m, s = g.mean(), g.std(ddof=1)
    return m.join(s, rsuffix="_sd").reset_index()


def _line(ax, x, d, col, table, label=True):
    c, ls, mk, name = SERIES[table]
    ax.errorbar(x, d[col], yerr=d.get(col + "_sd"), color=c, ls=ls, marker=mk, ms=4, lw=1.8,
                capsize=2, label=name if label else None)


def fig_headline(R: pd.DataFrame) -> None:
    """Size dependence of the partition, raw vs normalised, K grid, tau = 10."""
    h = R[(R.block == "headline") & (R.kc == "with")]
    S = summary(h, ["dataset", "table", "K"], ["mi_size_share", "mi_size_perm_share"])
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.2), sharey=True)
    for ax, ds in zip(axes, DS):
        for t in ("raw", "raw_z", "norm"):
            d = S[(S.dataset == ds) & (S.table == t)].sort_values("K")
            _line(ax, d.K, d, "mi_size_share", t, label=ds == "fafb")
        d = S[(S.dataset == ds) & (S.table == "raw")].sort_values("K")
        ax.plot(d.K, d.mi_size_perm_share, color=GREY, ls=":", lw=1.5,
                label="permuted clusters (bias floor)" if ds == "fafb" else None)
        ax.set_xscale("log"); ax.set_xticks(K_GRID, [str(k) for k in K_GRID]); ax.minorticks_off()
        ax.set_title(DS[ds]); ax.set_xlabel("K (number of clusters)")
    axes[0].set_ylabel("MI(cluster, size) / H(size)")
    axes[0].legend(loc="upper left", fontsize=7.5)
    fig.tight_layout()
    fig.savefig(FIG / "fig1_headline_size_dependence.png")
    plt.close(fig)


def fig_labels(R: pd.DataFrame) -> None:
    """ARI against each label set: raw, normalised, null and random partition."""
    h = R[(R.block == "headline") & (R.kc == "with") & R.table.isin(["raw", "norm"])]
    nl = R[(R.block == "null") & (R.kc == "with")]
    labels = ["hemilineage", "cell_class", "cell_type"]
    fig, axes = plt.subplots(2, 3, figsize=(9.5, 5.2), sharex=True)
    for i, ds in enumerate(DS):
        for j, lab in enumerate(labels):
            ax = axes[i, j]
            col = f"ari_{lab}"
            S = summary(h[h.dataset == ds], ["table", "K"], [col])
            for t in ("raw", "norm"):
                d = S[S.table == t].sort_values("K")
                _line(ax, d.K, d, col, t, label=(i == 0 and j == 0))
            N = summary(nl[nl.dataset == ds], ["table", "K"], [col])
            for t, ls in (("raw", "--"), ("norm", "-.")):
                d = N[N.table == t].sort_values("K")
                ax.plot(d.K, d[col], color=GREY, ls=ls, lw=1.3,
                        label=f"degree-preserving null ({'raw' if t == 'raw' else 'normalised'})"
                        if (i == 0 and j == 0) else None)
            r = h[(h.dataset == ds) & (h.seed == 0) & (h.table == "raw")].sort_values("K")
            ax.plot(r.K, r[f"rand_{col}"], color=GREY, ls=":", lw=1.2,
                    label="random partition" if (i == 0 and j == 0) else None)
            ax.set_xscale("log"); ax.set_xticks(K_GRID, [str(k) for k in K_GRID]); ax.minorticks_off()
            if i == 0:
                ax.set_title(lab)
            if j == 0:
                ax.set_ylabel(f"{DS[ds]}\nARI")
            if i == 1:
                ax.set_xlabel("K")
    fig.legend(loc="lower center", ncol=3, fontsize=7.5, bbox_to_anchor=(0.5, -0.06))
    fig.tight_layout()
    fig.savefig(FIG / "fig2_label_agreement_ari.png")
    plt.close(fig)


def fig_rescale(R: pd.DataFrame) -> None:
    """ARI between the unperturbed partition and the one after row rescaling,
    against seed-to-seed agreement of the unperturbed raw partition."""
    rs = R[(R.block == "rescale") & (R.kc == "with")]
    S = summary(rs, ["dataset", "table", "K"], ["ari_vs_unscaled"])
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.0), sharey=True)
    for ax, ds in zip(axes, DS):
        for t in ("raw", "norm"):
            d = S[(S.dataset == ds) & (S.table == t)].sort_values("K")
            _line(ax, d.K, d, "ari_vs_unscaled", t, label=ds == "fafb")
        ref = seed_agreement(ds)
        ax.plot(ref.K, ref.ari_seed, color=GREY, ls=":", lw=1.5,
                label="raw, seed 0 vs seeds 1–4 (no rescaling)" if ds == "fafb" else None)
        ax.set_xscale("log"); ax.set_xticks(K_GRID, [str(k) for k in K_GRID]); ax.minorticks_off()
        ax.set_title(DS[ds]); ax.set_xlabel("K"); ax.set_ylim(0, 1.05)
    axes[0].set_ylabel("ARI with the unrescaled partition")
    axes[0].legend(loc="lower left", fontsize=7.5)
    fig.tight_layout()
    fig.savefig(FIG / "fig3_rescaling.png")
    plt.close(fig)


def seed_agreement(ds: str, table: str = "raw", kc: str = "with") -> pd.DataFrame:
    from sklearn.metrics import adjusted_rand_score
    from src.week9 import label_path
    rows = []
    for K in K_GRID:
        ref = np.load(label_path(f"headline|{ds}|tau10|{table}|{kc}|K{K}|s0"))
        a = [adjusted_rand_score(ref, np.load(label_path(f"headline|{ds}|tau10|{table}|{kc}|K{K}|s{s}")))
             for s in (1, 2, 3, 4)]
        rows.append({"dataset": ds, "table": table, "K": K, "ari_seed": np.mean(a), "ari_seed_sd": np.std(a, ddof=1)})
    return pd.DataFrame(rows)


def fig_sweep(R: pd.DataFrame, K: int = 50) -> None:
    """Threshold sweep on the fixed neuron set: size dependence and ARI (hemilineage)."""
    sw = R[(R.block == "sweep_fixed") & (R.K == K)]
    fig, axes = plt.subplots(2, 2, figsize=(8.2, 5.2), sharex=True)
    x = np.arange(len(CRIT_ORDER))
    for j, ds in enumerate(DS):
        for i, col in enumerate(["mi_size_share", "ari_hemilineage"]):
            ax = axes[i, j]
            for kc, alpha in (("with", 1.0), ("without", 0.45)):
                S = summary(sw[(sw.dataset == ds) & (sw.kc == kc)], ["table", "criterion"], [col])
                for t in ("raw", "norm"):
                    d = S[S.table == t].set_index("criterion").reindex(CRIT_ORDER)
                    c, ls, mk, name = SERIES[t]
                    ax.errorbar(x, d[col], yerr=d[col + "_sd"], color=c, ls=ls if kc == "with" else ":",
                                marker=mk, ms=4, lw=1.6, alpha=alpha, capsize=2,
                                label=f"{name}, Kenyon cells {'in' if kc == 'with' else 'out'}"
                                if (i == 0 and j == 0) else None)
            ax.axvline(2.5, color=GREY, lw=0.8)
            if i == 0:
                ax.set_title(DS[ds])
            ax.set_ylabel({"mi_size_share": "MI(cluster, size) / H(size)",
                           "ari_hemilineage": "ARI, hemilineage"}[col])
            ax.set_xticks(x, [CRIT_LABEL[c] for c in CRIT_ORDER])
    fig.legend(loc="lower center", ncol=2, fontsize=7.5, bbox_to_anchor=(0.5, -0.07))
    fig.tight_layout()
    fig.savefig(FIG / f"fig4_threshold_sweep_fixed_set_K{K}.png")
    plt.close(fig)


def tables(R: pd.DataFrame) -> None:
    cols = ["ari_hemilineage", "nmi_hemilineage", "ari_cell_class", "nmi_cell_class",
            "ari_cell_type", "nmi_cell_type", "mi_size_share", "mi_size_perm_share",
            "singletons", "largest_share", "n"]
    for block in ("headline", "sweep_fixed", "sweep_own", "null", "cross_primary", "cross_check"):
        b = R[R.block == block]
        if b.empty:
            continue
        summary(b, ["dataset", "criterion", "table", "kc", "K"], cols).round(4) \
            .to_csv(TAB / f"summary_{block}.csv", index=False)
    rs = R[R.block == "rescale"]
    if not rs.empty:
        summary(rs, ["dataset", "table", "kc", "K"], ["ari_vs_unscaled"]).round(4) \
            .to_csv(TAB / "summary_rescale.csv", index=False)
    h = R[(R.block == "headline") & (R.seed == 0)]
    keep = ["dataset", "table", "kc", "K"] + [c for c in h.columns if c.startswith(("boot_", "rand_"))]
    h[keep].round(4).to_csv(TAB / "summary_headline_bootstrap_random.csv", index=False)
    pd.concat([seed_agreement(ds, t, kc).assign(kc=kc) for ds in DS for t in ("raw", "norm")
               for kc in ("with", "without")]).round(4).to_csv(TAB / "summary_seed_agreement.csv", index=False)


def main() -> None:
    style()
    FIG.mkdir(parents=True, exist_ok=True)
    R = results()
    fig_headline(R)
    fig_labels(R)
    fig_rescale(R)
    for K in K_GRID:
        fig_sweep(R, K)
    tables(R)


if __name__ == "__main__":
    main()
