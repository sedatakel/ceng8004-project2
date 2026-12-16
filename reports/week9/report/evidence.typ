// The evidence for the failure argument (included by main.typ).
#import "numbers.typ": N
#let n(k) = N.at(k, default: "–")
#let syn(k) = str(int(calc.round(calc.pow(10, float(n(k))), digits: -1)))

*(i) The raw clusters are size classes.* The giant cluster collects the small neurons, as the assignment
threshold $r^*$ predicts: its median neuron has about #syn("med_log10_size_largest_fafb_raw_K25") synapses at
$tau = 10$ against #syn("med_log10_size_rest_fafb_raw_K25") outside it (FAFB, $K = 25$; MaleCNS
#syn("med_log10_size_largest_malecns_raw_K25") against #syn("med_log10_size_rest_malecns_raw_K25")). Size, in
ten equal-frequency bins of $log_10 r$, accounts for #n("mi_over_h_cluster_fafb_raw_K25") of the raw partition's
own entropy, $"MI"/H("cluster")$, against #n("mi_over_h_cluster_fafb_norm_K25") for the normalised partition
(MaleCNS #n("mi_over_h_cluster_malecns_raw_K25") vs #n("mi_over_h_cluster_malecns_norm_K25")). Measured against
the entropy of the size bins instead (@fig:mi), the raw share rises from #n("mi_size_share_fafb_raw_with_K25") to
#n("mi_size_share_fafb_raw_with_K200") with $K$ and the normalised one from
#n("mi_size_share_fafb_norm_with_K25") to #n("mi_size_share_fafb_norm_with_K200"); the permutation floor is
≤ #n("mi_size_perm_share_fafb_raw_with_K200"). At $K = 25$ the two are close only because the raw partition is
nearly one cluster and has little information to share with anything. The normalised clusters are not free of
size either: neurons of one profile type tend to have similar sizes (Kenyon cells are small), so a profile
partition carries some size information legitimately. Correlation cannot separate the two sources; the next test
can.

#figure(
  image("../../../figures/week9/fig1_headline_size_dependence.png", width: 100%),
  caption: [Size information in the clusters, $"MI"("cluster", log_10 r) \/ H("size bins")$, mean ± SD over five
    seeds, Kenyon cells in. Dotted: the same for permuted cluster labels (bias floor).],
) <fig:mi>

*(ii) Size noise moves the raw partition, not the normalised one.* Each row was multiplied by $2^(sigma z_i)$,
$z_i tilde cal(N)(0, 1)$, with $sigma$ the standard deviation of $log_2$ size between mirror twins of one cell
type (#n("sigma_fafb") FAFB, #n("sigma_malecns") MaleCNS): the variation that the data already contain between
two copies of the same neuron. Over five draws, the raw partition keeps ARI
#n("rescale_ari_vs_unscaled_fafb_tau10_raw_with_K25")–#n("rescale_ari_vs_unscaled_fafb_tau10_raw_with_K200")
(FAFB) and #n("rescale_ari_vs_unscaled_malecns_tau10_raw_with_K25")–#n("rescale_ari_vs_unscaled_malecns_tau10_raw_with_K200")
(MaleCNS) with its unrescaled self at the same seed. In FAFB this is below the agreement between restarts with no
rescaling at every $K$ (#n("seedari_fafb_raw_with_K25")–#n("seedari_fafb_raw_with_K200")); in MaleCNS, whose mirror
twins differ less, it equals restart agreement at $K = 25$ (#n("seedari_malecns_raw_with_K25")) and falls below it
for $K >= 50$ (#n("seedari_malecns_raw_with_K50")–#n("seedari_malecns_raw_with_K200")). Size noise of the
size the data already contain thus changes the raw answer at least as much as the optimiser's randomness does
(@fig:rescale). The normalised partition is invariant by construction: ARI 1.000 in MaleCNS and
#n("rescale_ari_vs_unscaled_fafb_tau10_norm_with_K100") in FAFB at $K = 100$; the small departures at other $K$
in FAFB come from floating-point differences that change k-means++ seeding, not from the data.

#figure(
  image("../../../figures/week9/fig3_rescaling.png", width: 100%),
  caption: [ARI between the partition of rescaled rows and the unrescaled partition (seed 0, five draws, mean ±
    SD). Dotted: ARI between seed 0 and seeds 1–4 of the raw table without rescaling.],
) <fig:rescale>

*(iii) The raw table carries no more label information than a rewired network.* On the degree-preserving null
(Appendix C) raw K-means scores hemilineage ARI #n("null_ari_hemilineage_fafb_tau10_raw_with_K25") at $K = 25$
(FAFB; real #n("ari_hemilineage_fafb_raw_with_K25")) and #n("null_ari_hemilineage_fafb_tau10_raw_with_K200") at
$K = 200$ (real #n("ari_hemilineage_fafb_raw_with_K200")): what it sees survives randomising every partner, which
is what a size-and-degree partition would do. The normalised table beats its null (#n("ari_hemilineage_fafb_norm_with_K25")
vs #n("null_ari_hemilineage_fafb_tau10_norm_with_K25") at $K = 25$, #n("ari_hemilineage_fafb_norm_with_K200") vs
#n("null_ari_hemilineage_fafb_tau10_norm_with_K200") at $K = 200$; MaleCNS #n("ari_hemilineage_malecns_norm_with_K25")
vs #n("null_ari_hemilineage_malecns_tau10_norm_with_K25")). The null keeps output profiles, so much of the
normalised score is carried by them; the input side adds the rest (@fig:labels).

*Effect size.* Removing magnitude raises hemilineage ARI from #n("ari_hemilineage_fafb_raw_with_K25") to
#n("ari_hemilineage_fafb_norm_with_K25") at $K = 25$ in FAFB and from #n("ari_hemilineage_malecns_raw_with_K25")
to #n("ari_hemilineage_malecns_norm_with_K25") in MaleCNS, with non-overlapping bootstrap intervals. The naive
result does not say that modules are weak; it says that the method measured size.
