// Failure argument: the mathematics (included by main.typ). Symbols are defined once, here.

=== The target
Let $x_i in RR_(>=0)^d$ be neuron $i$'s row of the raw table: its input and output synapses in each of
$P$ canonical neuropils, over the edges kept at the threshold ($d = 2P$). Write it as magnitude times profile,
$ x_i = r_i u_i, quad r_i = norm(x_i), quad norm(u_i) = 1. $
The research question asks for modules of _profile_: a partition $C = (C_1, dots, C_K)$ that does not move when
the magnitudes $r_i$ change. With the cosine distance $1 - cos(x, m)$ this is
$ J_"prof"(C, m) = sum_(k=1)^K sum_(i in C_k) (1 - (u_i^top m_k) / norm(m_k)), $
which depends on $x_i$ only through $u_i$: replacing $x_i$ by $s_i x_i$ with any $s_i > 0$ leaves $J_"prof"$, and
hence its minimiser, unchanged.

=== What the naive method computes
`sklearn.cluster.KMeans` minimises the inertia
$ J_E (C, mu) = sum_(k=1)^K sum_(i in C_k) norm(x_i - mu_k)^2 $
by Lloyd's algorithm: assign each point to its nearest centroid, then set each centroid to its cluster mean.
Library defaults (version 1.9.1): `init="k-means++"`, `n_init="auto"` (one start for k-means++), `max_iter=300`,
`tol=1e-4`, `algorithm="lloyd"`; there is no `metric` argument. We set `n_init=10` (addendum).
For a fixed cluster the update is the minimiser of a convex function:
$ nabla_mu sum_(i in C_k) norm(x_i - mu)^2 = -2 sum_(i in C_k) (x_i - mu) = 0
  quad => quad mu_k = 1/abs(C_k) sum_(i in C_k) x_i , $
and the Hessian $2 abs(C_k) I$ is positive definite, so this is the global minimum. Each Lloyd step therefore
cannot increase $J_E$; this guarantees convergence to a local minimum, not to the global one, hence the restarts.

=== The gap
*Magnitude enters the distance.* Expanding with $x = r u$ and the angle $theta$ between $u$ and $mu$,
$ norm(x - mu)^2 = r^2 + norm(mu)^2 - 2 r norm(mu) cos theta . $ <eq:expand>
For two neurons with the same profile ($u_1 = u_2$, so $theta = 0$ between them),
$ norm(x_1 - x_2)^2 = (r_1 - r_2)^2 , $
so magnitude alone separates identical profiles, while their cosine distance is $0$.

*Magnitude decides the assignment.* A neuron goes to centroid $a$ rather than $b$ exactly when
$norm(x - mu_a)^2 < norm(x - mu_b)^2$; by @eq:expand the $r^2$ terms cancel and
$ norm(mu_a)^2 - norm(mu_b)^2 < 2 r (norm(mu_a) cos theta_a - norm(mu_b) cos theta_b) . $
The left side is fixed; the right side grows linearly in $r$. Unless $norm(mu_a) = norm(mu_b)$, a neuron of fixed
profile $u$ changes cluster as its size $r$ crosses
$r^* = (norm(mu_a)^2 - norm(mu_b)^2) \/ (2 (norm(mu_a) cos theta_a - norm(mu_b) cos theta_b))$.
Small neurons go to small centroids and large neurons to large ones, whatever their profile.

*Magnitude weights the centroid.* The K-means centroid points along
$mu_k prop sum_(i in C_k) r_i u_i$, a size-weighted mean of profiles. The minimiser of $J_"prof"$ for a fixed
cluster solves $max_(norm(m) = 1) sum_(i in C_k) u_i^top m$; with a Lagrange multiplier $lambda$,
$ sum_(i in C_k) u_i = 2 lambda m quad => quad m_k = (sum_(i in C_k) u_i) / norm(sum_(i in C_k) u_i) , $
the unweighted mean direction. The two directions differ by
$ mu_k / norm(mu_k) - m_k prop sum_(i in C_k) (r_i - macron(r)_k) u_i quad "(up to normalisation)", $
which is zero only when all sizes in the cluster are equal: one large neuron pulls the K-means centroid towards its
own profile in proportion to its size. Inserting the arithmetic mean into the cosine objective is therefore not a
minimisation step for $J_"prof"$, and Lloyd's descent guarantee does not transfer; this is why `KMeans` cannot
accept a metric argument.

=== When the two coincide
If every row has the same magnitude, $r_i = r$, then for any two neurons
$ norm(x_i - x_j)^2 = 2 r^2 (1 - cos(x_i, x_j)) , $
a strictly decreasing function of the cosine, and the K-means centroid direction
$sum_i r u_i prop sum_i u_i$ equals the profile centroid. On unit-normalised rows, K-means with each centroid
rescaled to unit length _is_ spherical K-means (Dhillon and Modha 2001). Two checks follow for week 11: on
equal-magnitude data the from-scratch spherical K-means must reproduce scikit-learn's partition when centroids are
renormalised; and rescaling the rows ($x_i -> s_i x_i$) must leave its partition unchanged.

=== What the argument predicts in the data
(i) Clusters of the raw table carry information about size: $"MI"("cluster", log r)$ well above the permutation
floor, and well above the same quantity for the row-normalised table. (ii) Rescaling rows by a size noise as large
as that between the two mirror copies of a neuron moves the raw partition and cannot move the normalised one.
(iii) The bias grows with the spread of $r$ within the data, so it should be larger where sizes vary more.
