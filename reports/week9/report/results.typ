// The naive result (included by main.typ). Every number comes from numbers.typ.
#import "numbers.typ": N
#let n(k) = N.at(k, default: "–")
#let syn(k) = str(int(calc.round(calc.pow(10, float(n(k))), digits: -1)))
#let row(K) = (
  [#K],
  n("ari_hemilineage_fafb_raw_with_K" + str(K)), n("ari_hemilineage_fafb_norm_with_K" + str(K)),
  n("ari_hemilineage_malecns_raw_with_K" + str(K)), n("ari_hemilineage_malecns_norm_with_K" + str(K)),
  n("largest_share_fafb_raw_with_K" + str(K)), n("largest_share_malecns_raw_with_K" + str(K)),
)

*Method.* `KMeans(n_clusters=K, init="k-means++", n_init=10, max_iter=300, tol=1e-4)` on the raw table of the
headline set (Kenyon cells in), five seeds per $K$, #n("n_fits") fits in all. The row-normalised table (each
half divided by its total, then the row scaled to unit length) is run beside it, not as the naive method but as the
reference the argument of Section 3 predicts; z-scored raw counts are the addendum's scaling check.

*Result.* The naive partition is one giant cluster and a tail of small ones (@tab:headline). At $K = 25$ the
largest cluster holds #n("largest_share_fafb_raw_with_K25") of FAFB and #n("largest_share_malecns_raw_with_K25")
of MaleCNS neurons; at $K = 200$ it still holds #n("largest_share_fafb_raw_with_K200") and
#n("largest_share_malecns_raw_with_K200"), and on average #n("singletons_fafb_raw_with_K200") single-neuron clusters
appear. Agreement with hemilineage is at the level of chance: ARI #n("ari_hemilineage_fafb_raw_with_K25") to
#n("ari_hemilineage_fafb_raw_with_K200") (FAFB) and #n("ari_hemilineage_malecns_raw_with_K25") to
#n("ari_hemilineage_malecns_raw_with_K200") (MaleCNS), against #n("rand_ari_hemilineage_fafb_raw_with_K25") for
a random partition with the same cluster sizes; the bootstrap 95% interval at $K = 25$ is
[#n("boot_ari_hemilineage_lo_fafb_raw_with_K25"), #n("boot_ari_hemilineage_hi_fafb_raw_with_K25")].
Seeds agree with one another (ARI #n("seedari_fafb_raw_with_K25") between seed 0 and seeds 1–4 at $K = 25$), so
this is a stable answer, not noise. Z-scoring the columns makes it worse (largest cluster
#n("largest_share_fafb_raw_z_with_K25"), ARI #n("ari_hemilineage_fafb_raw_z_with_K25")). Removing Kenyon cells
lowers ARI further (#n("ari_hemilineage_fafb_raw_without_K25")–#n("ari_hemilineage_fafb_raw_without_K200")
FAFB): most of the little agreement there is comes from the mushroom-body hemilineages. NMI is higher
(#n("nmi_hemilineage_fafb_raw_with_K25")–#n("nmi_hemilineage_fafb_raw_with_K200") FAFB), but it is not corrected
for chance and grows with $K$ (random partition #n("rand_nmi_hemilineage_fafb_raw_with_K25") to
#n("rand_nmi_hemilineage_fafb_raw_with_K200")), so we read ARI.

#figure(
  table(
    columns: 7, align: (center,) + (right,) * 6, stroke: none, inset: (x: 3pt, y: 2pt),
    table.hline(stroke: 0.6pt),
    table.header(
      [], table.cell(colspan: 4)[*ARI with hemilineage*], table.cell(colspan: 2)[*Largest cluster, raw*],
      table.hline(start: 1, end: 5, stroke: 0.3pt), table.hline(start: 5, end: 7, stroke: 0.3pt),
      [$K$], [FAFB raw], [FAFB norm], [MCNS raw], [MCNS norm], [FAFB], [MCNS],
    ),
    table.hline(stroke: 0.3pt),
    ..row(25), ..row(50), ..row(100), ..row(200),
    table.hline(stroke: 0.6pt),
  ),
  caption: [Headline result at $tau = 10$, Kenyon cells in; mean of five seeds (SDs ≤ 0.02, `summary_headline.csv`).
    "norm" is the row-normalised reference; largest cluster as a share of neurons. MCNS: MaleCNS.],
) <tab:headline>

#figure(
  placement: top, scope: "parent",
  image("../../../figures/week9/fig2_label_agreement_ari.png", width: 88%),
  caption: [Agreement with labels (ARI, mean ± SD over five seeds; $tau = 10$, Kenyon cells in). Grey: the
    degree-preserving null (dashed raw, dash-dot normalised; five rewirings) and a random partition with the raw
    cluster sizes (dotted). Cell type is partly circular (Appendix D).],
) <fig:labels>

The normalised reference finds what the raw table does not: hemilineage ARI
#n("ari_hemilineage_fafb_norm_with_K25")–#n("ari_hemilineage_fafb_norm_with_K50") (FAFB) and
#n("ari_hemilineage_malecns_norm_with_K25")–#n("ari_hemilineage_malecns_norm_with_K100") (MaleCNS), bootstrap
interval at $K = 25$ [#n("boot_ari_hemilineage_lo_fafb_norm_with_K25"),
#n("boot_ari_hemilineage_hi_fafb_norm_with_K25")], and cell-class ARI #n("ari_cell_class_fafb_norm_with_K25") /
#n("ari_cell_class_malecns_norm_with_K25") against #n("ari_cell_class_fafb_raw_with_K25") /
#n("ari_cell_class_malecns_raw_with_K25") raw. Raw agreement rises with $K$ as the giant cluster breaks up, and
for cell class at $K = 200$ in MaleCNS it passes the reference (#n("ari_cell_class_malecns_raw_with_K200") vs
#n("ari_cell_class_malecns_norm_with_K200")); for hemilineage it stays below at every $K$ in both datasets.

*Robustness.* The pattern holds in both datasets on the 39 shared neuropils at the primary 0.9% criterion (raw
ARI #n("cross_primary_ari_hemilineage_fafb_frac0.009_raw_with_K25") / #n("cross_primary_ari_hemilineage_malecns_frac0.009_raw_with_K25")
at $K = 25$, normalised #n("cross_primary_ari_hemilineage_fafb_frac0.009_norm_with_K25") /
#n("cross_primary_ari_hemilineage_malecns_frac0.009_norm_with_K25")), in the $tau = 10$ / $tau = 15$ check, and at
every threshold of the sweep on the fixed neuron set for $K <= 50$ (raw hemilineage ARI ≤ 0.023, normalised
0.13–0.23; Appendix, @fig:sweep). At $K = 200$ raw ARI rises at some criteria (up to 0.09 FAFB, 0.21 MaleCNS) as
the size classes become fine enough to split along lineages; `summary_sweep_fixed.csv`.
