// Week 9 talk (10 min + questions). Compile: uv run python -m src.week9_report
#import "../report/numbers.typ": N
#set page(width: 25.4cm, height: 14.29cm, margin: (x: 1.4cm, top: 1.1cm, bottom: 1.0cm),
  footer: context [#set text(size: 9pt, fill: luma(120)); Sedat Akel · CENG8004 Project 2 · Modules without magnitude #h(1fr) #counter(page).display()])
#set text(font: ("New Computer Modern Sans", "New Computer Modern"), size: 17pt)
#set par(leading: 0.6em)
#let ink = rgb("#1b2a3a")
#let blue = rgb("#257de0")
#let orange = rgb("#f47230")
#let muted = luma(110)
#show heading.where(level: 1): it => block(below: 0.6em, text(size: 25pt, weight: "bold", fill: ink, it.body))
#show raw: set text(size: 0.9em)
#let slide(body) = { pagebreak(weak: true); body }
#let fig(path, w: 100%) = image("/figures/week9/" + path, width: w)
#let note(t) = text(size: 12pt, fill: muted, t)
#let big(t, c: blue) = text(size: 36pt, weight: "bold", fill: c, t)
#let n(k) = N.at(k, default: "–")
#let pct(k) = str(calc.round(100 * float(n(k)))) + "%"
#let syn(k) = str(int(calc.round(calc.pow(10, float(n(k))), digits: -1)))
#let card(body, fill: luma(245)) = block(fill: fill, inset: 12pt, radius: 6pt, width: 100%, body)

// 1 ─ title
#slide[
  #v(2.2cm)
  #text(size: 32pt, weight: "bold", fill: ink)[Modules without magnitude]\
  #v(0.2em)
  #text(size: 21pt)[The naive result and why it fails]
  #v(1.2cm)
  Sedat Akel · CENG8004 · Project 2 · Week 9 milestone\
  #note[FAFB v783 and MaleCNS v1.0 · `eda_shared` v0.2.0 · github.com/sedatakel/ceng8004-project2, tag `week9`]
]

// 2 ─ question
#slide[
  = The question
  #grid(columns: (1.1fr, 1fr), gutter: 1cm,
    [
      Fly-brain modules are well established, but the standard pipeline clusters *raw synapse counts* with
      Euclidean distance.

      #v(0.4em)
      Connection *weight* is the least reproducible property of the data.

      #v(0.6em)
      *How much modular structure survives when magnitude is removed from the similarity measure?*
    ],
    [
      #card[
        #big(N.b5_share) \
        of same-type pairs in one brain differ in weight by more than 30% (B5, $tau = 10$)
      ]
      #v(0.3em)
      #card[
        #big("R = 0.97", c: ink) \
        published hemisphere agreement for strong edges only (Schlegel et al. 2024)
      ]
    ],
  )
]

// 3 ─ set-up
#slide[
  = Locked set-up (lock note + addendum)
  #set text(size: 14pt)
  #table(columns: (auto, 1fr), stroke: none, inset: (x: 6pt, y: 5pt),
    table.hline(stroke: 0.5pt),
    [*Neurons*], [Central brain, non-null profile at $tau = 10$: #N.headline_fafb FAFB · #N.headline_malecns MaleCNS],
    [*Features*], [Input + output synapses per canonical neuropil (#N.cols_fafb / #N.cols_malecns columns)],
    [*Naive method*], [`sklearn KMeans`, $K in {25, 50, 100, 200}$, k-means++, `n_init=10`, 5 seeds; z-scoring as a check],
    [*Labels*], [Hemilineage (primary) · cell class · cell type (circular); ARI, NMI],
    [*Baselines*], [Random partition (100 perm.) · degree-preserving null (5 rewirings) · bootstrap over cell types],
    [*Robustness*], [Threshold sweep $tau = 5, 10, 31$, 0.9%, 2.6% · Kenyon cells in/out · 39 shared neuropils across datasets],
    table.hline(stroke: 0.5pt),
  )
  #note[Every choice was fixed before the first fit; #n("n_fits") K-means fits in total.]
]

// 4 ─ naive result, numbers
#slide[
  = Naive result: one giant cluster
  #grid(columns: (1fr, 1fr, 1fr), gutter: 0.6cm,
    card[#big(pct("largest_share_fafb_raw_with_K25")) \ of FAFB neurons in the largest of 25 clusters
      (MaleCNS #pct("largest_share_malecns_raw_with_K25"))],
    card[#big(n("ari_hemilineage_fafb_raw_with_K25")) \ ARI with hemilineage, $K = 25$
      (random partition #n("rand_ari_hemilineage_fafb_raw_with_K25"))],
    card[#big(n("seedari_fafb_raw_with_K25"), c: ink) \ ARI between seeds: a stable answer, not noise],
  )
  #v(0.5em)
  - Still #pct("largest_share_fafb_raw_with_K200") in one cluster at $K = 200$; z-scoring is worse
    (#pct("largest_share_fafb_raw_z_with_K25") at $K = 25$).
  - Hemilineage ARI ≤ #n("ari_hemilineage_malecns_raw_with_K200") at every $K$, in both datasets.
  - Same picture on the 39 shared neuropils and at every threshold for $K <= 50$.
]

// 5 ─ naive result, figure
#slide[
  = The same data without magnitude finds lineages
  #grid(columns: (2.3fr, 1fr), gutter: 0.6cm,
    fig("fig2_label_agreement_ari.png"),
    [
      #set text(size: 14pt)
      #text(fill: blue, weight: "bold")[Raw counts]: ARI #n("ari_hemilineage_fafb_raw_with_K25") (FAFB) ·
      #n("ari_hemilineage_malecns_raw_with_K25") (MaleCNS)

      #text(fill: orange, weight: "bold")[Row-normalised profile]: #n("ari_hemilineage_fafb_norm_with_K25") ·
      #n("ari_hemilineage_malecns_norm_with_K25")

      Bootstrap 95% intervals do not overlap.

      #note[Cell type is partly circular (types were defined partly from connectivity); NMI grows with $K$ even
      for random partitions, so ARI is read.]
    ],
  )
]

// 6 ─ target vs naive objective
#slide[
  = Why: what we want vs what KMeans minimises
  Write each row as magnitude × profile: #h(0.4em) $x_i = r_i u_i, quad r_i = norm(x_i), quad norm(u_i) = 1$
  #v(0.3em)
  #grid(columns: (1fr, 1fr), gutter: 0.8cm,
    card(fill: rgb("#fdeee5"))[
      *Target: modules of profile*
      $ J_"prof" = sum_k sum_(i in C_k) (1 - (u_i^top m_k) / norm(m_k)) $
      depends on $u_i$ only: any rescaling $x_i -> s_i x_i$ leaves it unchanged.
    ],
    card(fill: rgb("#e6f0fb"))[
      *Naive: `KMeans` inertia*
      $ J_E = sum_k sum_(i in C_k) norm(x_i - mu_k)^2 $
      Lloyd: nearest centroid, then $mu_k = 1/abs(C_k) sum x_i$. No `metric` argument.
    ],
  )
]

// 7 ─ the gap
#slide[
  = The gap: magnitude enters three times
  #set text(size: 16.5pt)
  $norm(x - mu)^2 = r^2 + norm(mu)^2 - 2 r norm(mu) cos theta$
  #v(0.2em)
  + *Distance.* Same profile, different size: $norm(x_1 - x_2)^2 = (r_1 - r_2)^2$, cosine distance 0.
  + *Assignment.* $a$ beats $b$ iff $norm(mu_a)^2 - norm(mu_b)^2 < 2r(norm(mu_a) cos theta_a - norm(mu_b) cos theta_b)$:
    a neuron of fixed profile switches cluster at a size threshold $r^*$. Small neurons go to small centroids.
  + *Centroid.* $mu_k prop sum r_i u_i$ (size-weighted) vs the profile optimum
    $m_k = sum u_i \/ norm(sum u_i)$ (Lagrange). They differ by $sum (r_i - macron(r)) u_i$.
  #v(0.3em)
  #card[*When they coincide:* all $r_i = r$ ⇒ $norm(x_i - x_j)^2 = 2r^2(1 - cos)$, and K-means on unit rows with
    renormalised centroids _is_ spherical K-means (Dhillon & Modha 2001).]
]

// 8 ─ evidence: size classes
#slide[
  = Evidence 1: the raw clusters are size classes
  #fig("fig1_headline_size_dependence.png", w: 74%)
  #grid(columns: (1fr, 1fr), gutter: 0.8cm,
    [
      #set text(size: 14.5pt)
      Giant cluster (FAFB, $K = 25$): median
      #text(fill: blue, weight: "bold")[#syn("med_log10_size_largest_fafb_raw_K25")] synapses, vs
      #syn("med_log10_size_rest_fafb_raw_K25") outside it.

    ],
    [
      #set text(size: 14.5pt)
      Size explains #text(fill: blue, weight: "bold")[#pct("mi_over_h_cluster_fafb_raw_K25")] of the raw
      partition's entropy, #text(fill: orange, weight: "bold")[#pct("mi_over_h_cluster_fafb_norm_K25")] of the
      normalised one.
      #note[Profile clusters also carry some size (Kenyon cells are small); correlation alone cannot separate
      the two. Next slide can.]
    ],
  )
]

// 9 ─ evidence: rescaling + null
#slide[
  = Evidence 2: realistic size noise moves the answer
  #fig("fig3_rescaling.png", w: 60%)
  #v(-0.4em)
  #note[Rows × $2^(sigma z)$, $sigma$ = mirror-twin SD of $log_2$ size (#N.sigma_fafb FAFB, #N.sigma_malecns MaleCNS); dotted: agreement between restarts without rescaling.]
  #grid(columns: (1fr, 1fr), gutter: 0.8cm,
    [
      #set text(size: 14.5pt)
      #text(fill: blue, weight: "bold")[Raw]: ARI with itself
      #n("rescale_ari_vs_unscaled_fafb_tau10_raw_with_K200")–#n("rescale_ari_vs_unscaled_fafb_tau10_raw_with_K25")
      (FAFB), #n("rescale_ari_vs_unscaled_malecns_tau10_raw_with_K200")–#n("rescale_ari_vs_unscaled_malecns_tau10_raw_with_K25") (MaleCNS): at or below restart agreement — size noise matters at least as much as the optimiser.

      #text(fill: orange, weight: "bold")[Normalised]: invariant by construction (ARI ≈ 1).
    ],
    [
      #set text(size: 14.5pt)
      *Degree-preserving null:* raw K-means scores the same on a rewired network
      (#n("null_ari_hemilineage_fafb_tau10_raw_with_K25") vs #n("ari_hemilineage_fafb_raw_with_K25")); the
      profile table beats its null.
    ],
  )
]

// 10 ─ next
#slide[
  = Conclusion and next steps
  #card[The naive result does not say modules are weak. *It says the method measured size.*]
  #v(0.3em)
  *Week 11 — the fix*
  - Spherical K-means from scratch: derive the update, prove neither step increases $J_"prof"$.
  - Show $J_"prof"$ can rise when the arithmetic mean is kept (no descent guarantee).
  - Checks: reproduce sklearn on equal-magnitude rows; invariance to row rescaling.
  - Semi-supervised GMM seeded with *hemilineage* (cell types are circular) — stated deviation.
  #note[Open: comparison of our Step 0 table with the group's posted table; lock-note feedback not yet received.]
]
