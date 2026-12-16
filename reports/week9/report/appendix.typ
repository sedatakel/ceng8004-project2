#import "numbers.typ": N
#pagebreak(weak: true)
#set page(columns: 1)
#set text(size: 8.5pt)
#heading(numbering: none)[Appendix]

*A. Deviations and clarifications.* (1) The week 11 semi-supervised model will be seeded with hemilineage, not the
brief's cell-type labels (addendum). (2) Optic lobes are not clustered in week 9: hemilineage covers 2.1% of FAFB and
1.6% of MaleCNS optic neurons and MaleCNS cell class 4.3%, so no label set scores them in both datasets (addendum).
(3) The lock note's "162 columns (B7)" counted side-specific neuropil names plus four degree columns; the feature
table has canonical names only (addendum). (4) Hemilineage values `primary` and `putative_primary` are treated as
unlabelled: they mark embryonic-born neurons of many lineages, not a hemilineage (FAFB 3,742, MaleCNS 3,797 central
neurons). This follows from the label's definition and was fixed before any fit. (5) Feature columns are the canonical
neuropils used by central neurons under any criterion (#N.cols_fafb / #N.cols_malecns); a column unused at a
threshold is all zero there, which changes no distance. The cross-dataset runs use the 39 neuropils used at
$tau = 10$ in both datasets (addendum). (6) *Order of work.* No written feedback on the lock note was received; the
addendum (16 December) fixed every choice above before the first fit, and the run uses it unchanged. (7) *Step 0.*
Our corrected Step 0 matches every FAFB reference number of the Shared Data Corrections; a comparison with the
group's posted table is pending and will be reported.

*B. The fixed neuron set is size-selected.* Requiring a non-null profile under all five criteria keeps 53.4% of FAFB
central neurons (80.5% MaleCNS) and favours large neurons: median $log_10$ synapses 3.05 kept against 2.51 dropped
(FAFB); 1,720 of 5,177 FAFB Kenyon cells stay. Because size is the variable under study, sweep results are read
together with this bias; the per-criterion sets are reported as a check (`summary_sweep_own.csv`).

*C. The degree-preserving null.* `eda_shared.randomiser.randomise_edges` (double-edge swaps, Maslov and Sneppen 2002)
keeps every column except `post_id` on its row. Each kept edge therefore keeps its presynaptic neuron and its
neuropil composition and receives a new target: every neuron keeps its in- and out-degree, its out-strength and its
output neuropil profile, while its partners and its input profile are randomised. The null thus tests whether input
profiles carry label information beyond what degrees and output profiles carry; it is not a null for output
structure. Five rewirings at $tau = 10$, ten swaps per edge.

*D. Labels.* Cell-class vocabularies differ between the datasets (for example FAFB `AN`, `LHLN`, `visual` have no
MaleCNS counterpart), so cell-class scores are compared within, not across, datasets. Cell-type agreement is partly
circular (types were partly defined from connectivity) and supports no conclusion.

#figure(
  image("../../../figures/week9/fig4_threshold_sweep_fixed_set_K50.png", width: 72%),
  caption: [Threshold sweep on the fixed neuron set, $K = 50$ (mean ± SD over five seeds). Top: size information
    in the clusters; bottom: hemilineage ARI. Other $K$: `figures/week9/fig4_*`.],
) <fig:sweep>

*E. Reproduction.* From the cache, without network access:
`uv sync`; `uv run pytest tests eda_shared/tests` (55 tests: 49 shared, 6 synthetic checks of this pipeline);
`uv run python -m src.week9 build` (feature tables, neuron sets, folds; about 15 min);
`uv run python -m src.week9 run` (all #N.at("n_fits", default: "–") K-means fits; resumable);
`uv run python -m src.week9_figures`; `uv run python -m src.week9_report`. The notebook
`notebooks/week9_naive.ipynb` reproduces every figure and table from `reports/week9/results.jsonl` and refits one
headline partition to check it. Seeds are fixed in `src/week9.py`; the 5-fold split grouped by cell type is saved
in `reports/week9/folds_<dataset>.csv` for week 11.
