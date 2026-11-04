# EDA Workstream B — notes behind the summary

Companion to `reports/eda_B.md`, kept separate so the summary stays on one page.

## Proposals for the worksheet (Project 2's view)

The completed worksheet is in `submission/`.

- **D10.** τ = 10 as default, weak confidence. At τ = 10, 11.0% (fafb) / 1.6% (malecns) of central neurons are isolated and 54% / 61% of synapses are kept. A connection below threshold is *unknown*, not absent: 56% of left–right type pairs already differ by > 30% (B5).
- **D11.** 1 synapse (permissive) and 2.6% of input (strict). They bracket the default from both sides, and both have measured persistence (42% and 99%, Schlegel et al. 2024).
- **D12.** Relative primary for cross-dataset claims, weak confidence. The absolute criterion is not comparable across pipelines (B2, B6: ×1.5 offset), and the two criteria disagree on 67–74% of passing edges (B3).
- **Bias disclosure.** Project 2's argument is that magnitude is unreliable. That makes me favour normalised or relative choices, so treat my D12 preference with that in mind.

## Choices made where the plan was silent

- **B5/B6 threshold.** τ = 10 is applied to neuron edges before summing to type level, following the plan's default. τ = 1 is reported alongside.
- **"Differ by > 30%".** Defined as larger / smaller > 1.3.
- **B2 degrees and isolated neurons.** Degrees count partners inside the population and include zeros. "Isolated" means no edge left inside the population.
- **B7 per-neuropil columns.** Use all cached edgeroi rows (τ = 1), the same basis as `total_in_syn`. Spearman ρ is added next to the specified Pearson r.
- **MaleCNS brain part (v0.2.0).** Since Week 4 the brain part is `eda_shared.corrections.malecns_brain_part`: neurons with at least one connection in a brain neuropil, edges summed over brain neuropils only, region by the shared rule over brain neuropils. The 761 `CentralBrain-unspecified` / `Optic-unspecified` neurons are back in, and so are the ascending neurons. The v0.1.1 rule (whole neurons kept or dropped by primary region) is described in `reports/v0.1.1/eda_B_notes.md`.
- **B7.** 31 central neurons with no synapses are dropped (log undefined; 45,203 → 45,172).
