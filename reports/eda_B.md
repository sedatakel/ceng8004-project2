# EDA Workstream B — Edge weights and thresholds (Project 2)

**Rerun on the corrected tables (eda_shared v0.2.0, Week 4 Shared Data Corrections).** The v0.1.1 version of this page, its figures and numbers are kept in `reports/v0.1.1/` and `figures/eda/v0.1.1/`.

fafb = FlyWire 783 proofread set (139,255 neurons), annotations v3.2.0, Buhmann synapses. malecns = male CNS v1.0, Traced, conf ≥ 0.5, **brain part cropped by synapse location** (144,414 neurons).
Central = `is_optic == False` and a known region (fafb 45,203; malecns 45,642). Figures: `figures/eda/B*`; tables: `reports/eda_B_tables/`; notebook: `notebooks/eda_B.ipynb`.

| Item | Number | What it means |
|---|---|---|
| **B1** Edge strength | 9.1% (fafb) and 12.0% (malecns) of central edges reach 10 synapses; 1.8% / 2.9% reach 31. Aggregation check: edgeroi sums equal edge sums exactly (fafb 54.49M, malecns-brain 99.98M synapses); self-connections 0 in both tables (logged drops: fafb 0, malecns 101) | Most edges are weak (Guide §1). D8 is implemented correctly |
| **B2** Threshold table | Central, τ = 10: isolated neurons **9.7% fafb vs 2.0% malecns**; edges kept 9.1% / 12.0%; synapses kept 53.8% / 61.1%; median in/out degree 4/5 vs 9/13. τ = 31 isolates 46.5% / 17.6%. Relative 0.9% isolates 0.2% / 0.3% | τ = 10 leaves both central graphs usable, but **one absolute threshold is a different cut in the two datasets** |
| **B3** Absolute vs relative | Central, ≥ 10 syn vs ≥ 0.9% of input: disagree on **74% (fafb) / 68% (malecns)** of edges passing either (15.4% / 11.9% of all edges). fafb: 213k pass only the count, 696k only the share, 324k both | The criteria are not interchangeable; one must be primary |
| **B4** Concentration | Edges ≥ 10 syn: 9% of central edges carry 54% of synapses (fafb); 12% carry 61% (malecns) | Lower than Schlegel et al.'s 16% / 79%, which is **type-level**; ours is neuron-level |
| **B5** Left–right (fafb) | Type-level, central, τ = 10: **R(log10) = 0.79** on 78,520 pairs present on both sides; **56%** of them differ by > 30%; 66,399 pairs on one side only. τ = 1: R = 0.77, 68% | Well below the published R = 0.97: within one brain, weights of the same type pair are noisy (Guide §6) |
| **B6** Across animals | 7,325 matched types, right side, τ = 10: R = 0.77; 72% of shared pairs differ by > 30%; **median log2(malecns / fafb) = +0.58 (×1.5)** | A systematic pipeline offset (malecns records more synapses per connection; 1.49 in Scheffer 2025); extra spread over B5 is small |
| **B7** Magnitude in features | fafb central, 45,172 neurons × 162 raw-count columns: PC1 vs log10 total synapses **Pearson r = 0.42, Spearman ρ = 0.86**; PC3 r = −0.39 (ρ = −0.63). Row-normalised profiles: PC1 r = 0.00, ρ = −0.05 | **Neuron size orders the raw feature space**; Pearson understates it because a few huge neurons dominate PC1. Normalising removes it. Project 2's first measurement |

**What surprised me.** The two datasets differ by almost a factor of two in synapses (central: 48.7M synapses on 9.03M edges in malecns vs 24.9M on 5.89M in fafb, for about the same number of neurons, 45.6k vs 45.2k): ×1.3 synapses per edge and ×1.5 edges per neuron. So "10 synapses" isolates 9.7% of fafb central neurons but 2.0% of malecns, and type-pair weights are 1.5× higher in malecns.

**What the corrections changed.** Every B conclusion stands; numbers moved by under one percentage point except the malecns brain part (141,996 → 144,414 neurons: the 761 unspecified-region neurons and the ascending neurons are back) and fafb central (44,494 → 45,203, region now from all synapses).

Notes behind this page, and the choices made where the plan was silent: `reports/eda_B_notes.md`.
