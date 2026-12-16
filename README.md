# CENG8004 — Project 2: Modules without magnitude

How much of the reported modular structure of the *Drosophila* connectome survives when
connection magnitude is removed from the similarity measure?

EDA workstream owned by this repository: **B — Edge weights and thresholds** (Week 3 EDA Plan).

## Pinned releases (D6)

| Dataset | Release | Neurons | Edges | Filter |
|---|---|---|---|---|
| `fafb` | materialisation 783, annotations v3.2.0, Buhmann synapses | flywire_annotations v3.2.0 | Codex `connections_buhmann_no_threshold.csv.gz` (per neuropil) | none |
| `malecns` | `male-cns:v1.0` | bulk `body-annotations` + `body-neurotransmitters`; neuPrint for `n_pre`, `n_post`, `roiInfo` | bulk `connectome-weights-…-minconf-0.5-traced-only`; edgeroi from `syn-partners-…-traced-only` | Traced, synapse confidence ≥ 0.5 |

All values live in `config.py` (v0.2.0, copied unchanged with `eda_shared` v0.2.0).

Week 4 inputs (Zenodo record 10676866, downloaded by `fetch_fafb`): `proofread_root_ids_783.npy` (the neuron set) and
`per_neuron_neuropil_count_{pre,post}_783.feather` (FAFB region). MaleCNS region uses the neuPrint roiInfo extract
(`upstream` + `downstream`, primary ROIs), already cached in `data/raw/malecns/neuprint_traced_roiinfo_v1.0.parquet`.

Bulk download addresses:

- FAFB annotations: `https://raw.githubusercontent.com/flyconnectome/flywire_annotations/v3.2.0/supplemental_files/Supplemental_file1_neuron_annotations.tsv`
- FAFB connections: `https://storage.googleapis.com/flywire-data/codex/data/fafb/783/connections_buhmann_no_threshold.csv.gz`
  (the public bucket behind codex.flywire.ai downloads)
- MaleCNS: `https://storage.googleapis.com/flyem-male-cns/v1.0/connectome-data/flat-connectome/<file>`

## Setup

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh     # uv; Homebrew builds Rust from source on Intel macOS
uv sync                                             # Python 3.12 + locked packages (.venv)
cp .env.example .env                                # then paste CAVE_TOKEN and NEUPRINT_APPLICATION_CREDENTIALS
uv run pytest eda_shared/tests tests                # 55 tests: 49 shared (eda_shared v0.2.0) + 6 week 9 checks
```

In VS Code select `.venv` (Python 3.12) as the notebook kernel. Tokens live only in the gitignored `.env`.

`cryptography<49` is pinned in `pyproject.toml`: newer versions ship no Intel-macOS wheel.

Machine used: Intel i5 macOS, 8 GB RAM. Heavy aggregation runs in DuckDB (streamed from disk); strings are
Arrow-backed (`src/__init__.py`).

## Building the cache

```python
import src
from src import fetch_fafb, fetch_malecns
from src.validate import validate_dataset, assert_interchangeable
fn, fe, fr = fetch_fafb.load()          # downloads raw files on first run
mn, me, mr = fetch_malecns.load_brain() # the MaleCNS brain part: the MaleCNS tables of every analysis
```

`uv run python -m src.step0` writes the Step 0 report (`reports/step0_v0.2.0.md` / `.json`) from the cache.

**Week 4 corrections in the fetch code.** `fetch_fafb.fetch_neurons`: `map_super_class` → `align_to_proofread` →
`region_from_counts` (FlyWire count files) → `add_nt_type_corrected`. `fetch_malecns.fetch_neurons`: `map_super_class` →
`add_nt_type_corrected`; `fetch_malecns.load_brain`: `malecns_brain_part` (corrections 4 and 6), whose edges are the
denominator of `relative_weight` (correction 5). The local superclass maps, nerve-cord list and unspecified-region
workaround were deleted. Analyses use `nt_type_corrected`, never `nt_type`.

| Step | Cold | Warm (cache) |
|---|---|---|
| FAFB neurons + edges + edgeroi | 76 s (after download), peak RSS 2.6 GB | 6 s, no network |
| MaleCNS neurons (neuPrint roiInfo for 165,122 neurons) | 862 s | — |
| MaleCNS edges | 20 s, peak RSS 2.9 GB | — |
| MaleCNS edgeroi (124M synapse rows → 29.4M, DuckDB) | 228 s, peak RSS 2.6 GB | — |
| FAFB neurons, v0.2.0 (count files, 46M rows) | 130 s, peak RSS 2.7 GB | — |
| MaleCNS brain part (`malecns_brain_part`) | 132 s, peak RSS 2.7 GB | — |
| `notebooks/eda_B.ipynb`, all B items, network blocked | — | 159–211 s |

Cache files (D7), in `data/cache/` (gitignored):

```
fafb_neurons_783_ann3.2.0.parquet
fafb_edges_783_buhmann_min1.parquet
fafb_edgeroi_783_buhmann_min1.parquet
malecns_neurons_v1.0_traced.parquet
malecns_edges_v1.0_traced_min1_conf0.5.parquet
malecns_edgeroi_v1.0_traced_min1_conf0.5.parquet
malecns_neurons_brain_v1.0_traced.parquet                  # brain part (v0.2.0)
malecns_edges_brain_v1.0_traced_min1_conf0.5.parquet
malecns_edgeroi_brain_v1.0_traced_min1_conf0.5.parquet
malecns_brain_part_report_v1.0.json                        # Step 0 counts from malecns_brain_part
v0.1.1/                                                    # the pre-correction neuron tables, kept
```

## Step 0 counts (corrected tables, eda_shared v0.2.0)

| Quantity | This repository |
|---|---|
| FAFB neurons | 139,255 = 139,241 kept + 14 added; 7 dropped (of 139,248 annotation rows) |
| FAFB superclasses | optic 77,537; central 32,383; sensory 16,904; visual_projection 8,038; ascending 1,750; descending 1,303; sensory_ascending 612; visual_centrifugal 524; motor 110; endocrine 80; unknown 14 |
| FAFB edges | τ = 1: 15,091,983 (54,492,922 synapses); ≥ 5: 2,700,513 |
| FAFB region | 78 values; ties 232; unknown 281; per region in step0_v0.2.0.json |
| MaleCNS brain part | 144,414 kept, 20,708 dropped (of 165,122 Traced); ascending 1,841, sensory_ascending 534 kept |
| MaleCNS brain edges | τ = 1: 21,706,010 (99,982,458 synapses); ≥ 5: 5,143,528. Synapses in brain 99,982,458, nerve cord 24,041,864, no location 251 |
| MaleCNS region | 81 values; ties 76; unknown 0 |
| Self-connections dropped | FAFB 0, MaleCNS 101 |
| Central population | FAFB 45,203; MaleCNS 45,642 (is_optic False, known region) |
| Transmitter correction | FAFB: 77,169 rows from known_nt, of which 18,513 change; 5,177 of 5,177 Kenyon cells acetylcholine; dopamine 5,909 → 638. MaleCNS (brain part): 4,064 rows kc_override, 4,064 change; dopamine 4,443 → 385 |

Every FAFB reference number of the Shared Data Corrections matches exactly. Kenyon-cell types printed and checked
(`reports/step0_v0.2.0.json`, `kenyon_cell_types`): only Kenyon cells. All 761 MaleCNS neurons with an unspecified brain
region are back in the brain part (correction 4). MaleCNS edgeroi comes from the bulk synapse-partner file
(`primary_post`, one row per primary neuropil), not from neuPrint `fetch_adjacencies`; if another repository's brain
edge counts differ, this is the first place to look.

The pre-correction Step 0 table (139,262 FAFB neurons; MaleCNS cut by primary region) is in git history and in
`reports/v0.1.1/`.

## Points reported to the group

Resolved by eda_shared v0.2.0: the FAFB id set (correction 3), `sensory_ascending` and the MaleCNS-only superclass
levels (correction 2), and `CentralBrain-unspecified` / `Optic-unspecified` (correction 6). Open: none.

## Source column mapping

| Target | FAFB | MaleCNS |
|---|---|---|
| neuron_id | root_id | bodyId |
| cell_type / cell_class / cell_sub_class | cell_type / cell_class / cell_sub_class | type / class / subclass |
| super_class / super_class_source | `map_super_class(super_class)` | `map_super_class(superclass)` |
| side | side (`na` → unknown) | somaSide, else rootSide (L/R/M → left/right/center) |
| region | `region_from_counts`, FlyWire per-neuron neuropil counts (all synapses) | brain part: `region_from_counts` over brain neuropils, neuPrint roiInfo `upstream + downstream` (primary ROIs) |
| nt_type / nt_confidence | top_nt / top_nt_conf | predicted_nt / predicted_nt_confidence (`unclear` → unknown) |
| n_pre / n_post | missing | neuPrint pre / post |
| flywire_type / manc_type | missing | flywireType / mancType |
| hemibrain_type | hemibrain_type | hemibrainType |
| dimorphism, status | dimorphism, status | dimorphism, status |
| hemilineage | ito_lee_hemilineage | itoleeHl |
| nt_known | known_nt | missing |
| nt_type_corrected / nt_correction_source | `add_nt_type_corrected` (known_nt where single) | `add_nt_type_corrected` (Kenyon cells → acetylcholine) |
| pre_id / post_id / syn_count | pre_root_id / post_root_id / syn_count | body_pre / body_post / weight |
| neuropil (edgeroi) | neuropil (e.g. `AVLP_R`) | primary_post (e.g. `AVLP(R)`); null → `unknown` |

**Region rule (Week 4 correction 6, shared).** The brain neuropil with most synapses, inputs plus outputs, over all
partners: FAFB from FlyWire's per-neuron neuropil counts, MaleCNS from neuPrint roiInfo `upstream + downstream`;
ties to the alphabetically first name; no candidate → `unknown`. Implemented by `eda_shared.corrections.region_from_counts`.
The v0.1.1 rule (FAFB from edgeroi) is no longer used.

## EDA workstream B

`notebooks/eda_B.ipynb` regenerates every figure in `figures/eda/B*` and every table in `reports/eda_B_tables/`
from the cache, with no network calls; rerun on the corrected tables (v0.1.1 outputs kept in `figures/eda/v0.1.1/`
and `reports/v0.1.1/`). Summary: `reports/eda_B.md`. Numbers: `reports/eda_B_numbers.json`.

## Week 9 — naive result and failure argument (tag `week9`)

Report: `reports/week9/report/week9_report.pdf`; slides: `reports/week9/slides/week9_slides.pdf` (Typst sources alongside, numbers generated into `reports/week9/report/numbers.typ`).
Figures: `figures/week9/`. Fits: `reports/week9/results.jsonl`; summaries: `reports/week9/summary_*.csv`.

**Lock-note choices in force** (lock note `reports/lock_note/lock_note_project2.md`, addendum
`reports/lock_note/lock_note_project2_addendum.md`):

| Item | Choice |
|---|---|
| Population | Central brain: `is_optic == False`, known region (FAFB 45,203; MaleCNS 45,642) |
| Threshold | τ = 10 synapses per neuron pair (after summing over neuropils); sweep τ = 5, 10, 31 and 0.9%, 2.6% of input |
| Features | In/out synapses per canonical neuropil over kept pairs, partners anywhere; MaleCNS brain part only |
| Missing values | No kept edge → null profile, leaves both tables |
| Neuron sets | Headline: non-null at τ = 10 (40,876 / 44,741). Sweep: non-null under all five criteria (24,154 / 36,723) |
| K-means | `KMeans(init="k-means++", n_init=10, max_iter=300, tol=1e-4)`, K ∈ {25, 50, 100, 200}, seeds 0–4; no scaling (primary), StandardScaler (check) |
| Labels | Hemilineage (primary; `primary`/`putative_primary` = unlabelled), cell_class, cell_type (circular, reported only) |
| Baselines | Random partition (100 permutations); degree-preserving null (`randomise_edges`, seeds 0–4) |
| Uncertainty | Five seeds; 200 bootstrap samples of cell types |
| Kenyon cells | Every result with and without |
| Cross-dataset | 39 shared neuropils; primary 0.9% of input; check τ = 10 FAFB vs τ = 15 MaleCNS |
| Split | 5 folds grouped by cell type, `reports/week9/folds_<ds>.csv` (for week 11) |

**Stated deviations.** Week 11 GMM seeded with hemilineage, not cell type; optic lobes not clustered in week 9 (labels
absent); lock note column count corrected (canonical neuropils). See the report's appendix.

**Rerun** (from the cache, no network):

```bash
uv run pytest eda_shared/tests tests
uv run python -m src.week9 build        # feature tables, neuron sets, folds (~15 min)
uv run python -m src.week9 run          # all K-means fits (about 4 h per dataset on a 4-core laptop; resumable; run `run fafb` and `run malecns` in parallel)
uv run python -m src.week9_figures      # figures/week9, reports/week9/summary_*.csv
uv run python -m src.week9_report       # report numbers, report and slides PDFs
```

`notebooks/week9_naive.ipynb` reruns the figures, tables and report from `results.jsonl` and refits one headline
partition to check it. Step 0 matches every FAFB reference number; comparison with the group's posted table is pending.

