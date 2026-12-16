The fix must cluster on $u_i$ with a centroid that minimises the profile distance. For cosine this is spherical
K-means: assign $i$ to $arg max_k u_i^top m_k$, update $m_k = sum_(i in C_k) u_i \/ norm(sum_(i in C_k) u_i)$. Week 11
will derive this update, prove that neither step increases $J_"prof"$ (and say what that does and does not
guarantee), show on our data that $J_"prof"$ can increase when the cosine assignment is kept but the arithmetic mean
is used, and argue that for the Jensen–Shannon divergence, which has no closed-form centroid, K-medoids is the
available alternative. The coinciding case of the previous section is its verification: on equal-magnitude rows the
from-scratch partition must match scikit-learn's with renormalised centroids. The semi-supervised extension (a
Gaussian mixture with clamped responsibilities) will be seeded with *hemilineage* rather than the brief's cell-type
labels, a stated deviation: cell types were partly defined from connectivity, so clamping them would feed the
answer into the model.
