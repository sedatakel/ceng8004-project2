// Week 9 report, Project 2. Compile: uv run python -m src.week9_report
#set document(title: "Modules without magnitude: the naive result and why it fails", author: "Sedat Akel")
#set page(paper: "a4", margin: (x: 1.6cm, y: 1.7cm), columns: 2, numbering: "1")
#set columns(gutter: 0.55cm)
#set text(font: ("New Computer Modern", "Libertinus Serif"), size: 9.5pt)
#set par(justify: true, leading: 0.55em)
#set heading(numbering: "1.1")
#show heading.where(level: 1): set text(size: 10.5pt)
#show heading.where(level: 2): set text(size: 9.8pt)
#show heading.where(level: 3): it => text(size: 9.5pt, style: "italic", weight: "bold", it.body) + h(0.4em)
#set math.equation(numbering: "(1)")
#show figure.caption: set text(size: 8pt)
#show table: set text(size: 7.6pt)

#import "numbers.typ": N

#place(top + center, float: true, scope: "parent", clearance: 1.2em)[
  #text(size: 14pt, weight: "bold")[Modules without magnitude: the naive result and why it fails]\
  #v(0.2em)
  #text(size: 9.5pt)[Sedat Akel (253031070002) · CENG8004 · Project 2 · Week 9 milestone]\
  #text(size: 8pt)[Code and data: #link("https://github.com/sedatakel/ceng8004-project2/tree/week9")[github.com/sedatakel/ceng8004-project2], tag `week9`]
]

= Question and set-up
Modular organisation of the fly connectome is established, yet the standard clustering pipeline runs Euclidean
distance over raw synapse counts, and connection weights are the least reproducible property of the data: two copies
of the same neuron type in one brain differ in weight by more than 30% for #N.b5_share of type pairs (B5), against
a published hemisphere agreement of $R = 0.97$ for strong edges (Schlegel et al. 2024). *Question:* how much of the
modular structure survives when connection magnitude is removed from the similarity measure? This milestone runs the
method an analyst reaches for first, scikit-learn `KMeans` on raw counts, and shows with mathematics and data why it
does not answer the question.

*Data.* FAFB 783 proofread neurons (annotations v3.2.0, Buhmann synapses) and the MaleCNS v1.0 brain part (Traced,
confidence ≥ 0.5), built with `eda_shared` v0.2.0 (Shared Data Corrections). *Locked set-up* (lock note of 5 November
and its addendum; every item cited by name):

#table(
  columns: (auto, 1fr), stroke: 0.4pt + luma(170), inset: 3pt,
  [*Item*], [*Choice*],
  [Population], [Central brain (`is_optic` false, known region): #N.central_fafb FAFB, #N.central_malecns MaleCNS],
  [Threshold], [Default $tau = 10$ synapses per neuron pair; sweep over $tau = 5, 10, 31$ and 0.9%, 2.6% of the target's input],
  [Features], [Input and output synapses per canonical neuropil (sides merged) over kept pairs, partners anywhere: #N.cols_fafb / #N.cols_malecns columns],
  [Missing], [A neuron with no kept edge has a null profile and leaves both tables: #N.null_fafb / #N.null_malecns at $tau = 10$],
  [Neuron sets], [Headline: non-null at $tau = 10$ (#N.headline_fafb / #N.headline_malecns). Sweep: non-null under all five criteria (#N.fixed_fafb / #N.fixed_malecns)],
  [K-means], [$K in {25, 50, 100, 200}$, never chosen by agreement; `n_init=10`, k-means++, five seeds; primary no scaling, z-scoring as a check],
  [Labels], [Hemilineage (primary), cell class, cell type; ARI and NMI on labelled neurons],
  [Baselines], [Random partition (100 permutations); degree-preserving null (5 rewirings)],
  [Uncertainty], [Mean ± SD over seeds; 95% intervals from 200 bootstrap samples of cell types],
  [Cross-dataset], [Shared neuropils; primary 0.9% of input in both, check $tau = 10$ FAFB vs $tau = 15$ MaleCNS],
)

= The naive result
#include "results.typ"

= Why the naive result does not answer the question
#include "derivation.typ"

== The evidence
#include "evidence.typ"

== What the fix must do
#include "fix.typ"

#heading(numbering: none)[References]
#set text(size: 7.8pt)
Buhmann J. et al. (2021) Automatic detection of synaptic partners in a whole-brain _Drosophila_ EM dataset. _Nat. Methods_ 18.
· Dhillon I. S., Modha D. S. (2001) Concept decompositions for large sparse text data using clustering. _Mach. Learn._ 42.
· Dorkenwald S. et al. (2024) Neuronal wiring diagram of an adult brain. _Nature_ 634.
· Maslov S., Sneppen K. (2002) Specificity and stability in topology of protein networks. _Science_ 296.
· Pedregosa F. et al. (2011) Scikit-learn: machine learning in Python. _JMLR_ 12 (documentation of `KMeans`, v1.9.1).
· Schlegel P. et al. (2024) Whole-brain annotation and multi-connectome cell typing of _Drosophila_. _Nature_ 634.
· Berg S. et al. (2026) Sexual dimorphism in the complete connectome of the _Drosophila_ male central nervous system. _Cell_.
· Vinh N. X., Epps J., Bailey J. (2010) Information theoretic measures for clusterings comparison. _JMLR_ 11.

#include "appendix.typ"
