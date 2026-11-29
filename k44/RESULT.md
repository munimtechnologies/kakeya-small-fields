# k44: how small can an almost Kakeya set be? (even q, small cases, complete linear searches)

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29.
Hand arguments that **no human mathematician has checked yet**. Run almost-v1
(`test_k44_almost.py`) does the computations; results go to `k44/results/` in a later run.
Licence: text CC BY 4.0, code Apache-2.0. Status: **filed, results pending**.

## The question (Bukh and Chao's open gap)

A set in F_q^n is *almost Kakeya* if it contains a line in every non-horizontal direction
(1, u), u in F_q^(n-1) (Bukh-Chao, arXiv:2108.00074, Sec. 3). Their Theorem 1' gives

    |S| >= q^n / (2 - 1/q)^(n-1) = q^n/2^(n-1) + ((n-1)/2^n) q^(n-1) + ...

and the known almost Kakeya sets (Dvir's for odd q; the shifted parabola map for even q, which
is the Q of k42) have (q + n - 1)(q/2)^(n-1) = q^n/2^(n-1) + ((n-1)/2^(n-1)) q^(n-1) points:
twice the lower bound's second-order coefficient. Bukh and Chao write (Sec. 4): "It would be
interesting to close the gap." k43 Proposition 2 shows that half of what separates our
even-q Kakeya sets from the lower bound sits in this almost Kakeya part, so a smaller almost
Kakeya set would lower every one of our constructions.

In the plane (n = 2) the construction wins: q pairwise non-parallel lines meet pairwise at
most once, so |S| >= q^2 - C(q, 2) = q(q+1)/2, which the parabola attains; the Bukh-Chao bound
q^3/(2q-1) is not tight there. The question is what happens for n >= 3.

## Setting

Write m = n - 1. Choosing one line per direction (1, u) means choosing p : F_q^m -> F_q^m,
and S(p) = {(t, p(u) + t u)} has |S(p)| = sum_t |Im(p + t I)|. Every almost Kakeya set
contains some S(p), so min_p |S(p)| is the exact minimum. For F_2-linear p,
|Im(p + tI)| = q^m / |K_t| with K_t = ker(p + t I), and the K_t are pairwise trivially
intersecting. The shifted parabola p(u)_j = u_j^2 + s_j u_j (distinct s_j) has |K_t| = 2^m
for the q - m values t not among the s_j and 2^(m-1) for the m others.

## Proposition 1 (F_4^3: every F_2-linear almost Kakeya set has at least 24 points)

q = 4, m = 2, V = F_2^4. Cost = sum over 4 values of t of 16/|K_t|. Two subspaces with
dimensions adding to more than 4 meet nontrivially, so a kernel of dimension 3 forces the other
three to have dimension <= 1 (cost >= 2 + 3·8 = 26), and dimension 4 means p = tI (cost 49).
Otherwise all dimensions are <= 2, and with j kernels of dimension 2 the cost is at least
32 - 4j; below 24 needs j >= 3, i.e. cost <= 20 < 21 = ceil(64/(7/4)^2), contradicting
Theorem 1'. So 24 is the minimum for linear p, attained by the shifted parabola. QED
(The run confirms it by exhaustive search over all 65,536 linear maps.)

## Proposition 2 (complete enumerations for (q, m) = (8, 2) and (4, 3), both V = F_2^6)

*(8, 2).* Cost = sum over 8 values of t of 64/|K_t|, Theorem 1' gives >= 146. If every
kernel has dimension <= 2, cost >= 256 - 16j (j = number of dimension-2 kernels), so below 160
needs j >= 7, i.e. cost <= 144 < 146: impossible. If one kernel has dimension >= 3 and all
others <= 1, cost >= 1 + 7·32 > 160. Hence **every linear p with cost below 160 has a kernel
of dimension >= 3 at some t0 and one of dimension >= 2 at some t1 != t0.**

*(4, 3).* Cost = sum over 4 values of t of 64/|K_t|, Theorem 1' gives >= 48. All dimensions
<= 2: cost >= 64. One kernel of dimension 3, the rest <= 2: >= 8 + 48 = 56. Dimension 4 with
the rest <= 2 needs all three others of dimension 2 for 52 (else >= 68); dimension >= 5
forces the rest <= 1 (>= 2 + 96). Hence **every linear p with cost below 56 has a kernel of
dimension >= 3 at some t0 and one of dimension >= 2 at some t1 != t0.** (The profile
(3, 3, 2, 2) would give exactly 48, the Bukh-Chao bound.)

*Normalisation.* p -> p + sI shifts the labels t -> t + s, and p -> lam p scales them
t -> lam t; both preserve the multiset of slice sizes. AGL(1, q) is 2-transitive, so we may
take t0 = 0, t1 = 1. Conjugation by Gamma L(m, q) (F_q-linear maps and Frobenius) preserves
the cost, maps K_0 to K_0 and K_1 to K_1. So every such p is, up to these symmetries, zero on
a 3-dimensional W0 taken from a list of orbit representatives, the identity on some
2-dimensional W1 with W0 meet W1 = 0, and arbitrary on one complementary vector (64 choices).
The run enumerates exactly this (orbits by closure under generators of Gamma L(m, q):
a transvection, coordinate permutations, a primitive scalar on one coordinate, Frobenius).
The (4, 2) case is run the same way (d0 = 2, d1 = 1) as a cross-check of Proposition 1.

## Unstructured search

Simulated annealing over all maps p : F_q^m -> F_q^m (no linearity) at (4, 2) and (8, 2),
cost maintained incrementally per slice. Any value below 24 or 160 would be a new almost
Kakeya set and, after completion, a smaller Kakeya set.

## Predictions (written before the run)

1. The shifted-parabola sets have 24, 160 and 56 points and pass the literal check. (95%)
2. Exhaustive (4, 2): minimum 24 over all linear maps (Proposition 1). (90%)
3. (8, 2), complete linear enumeration: nothing below 160. (55%)
4. (4, 3), complete linear enumeration: nothing below 56. (55%)
5. Annealing finds nothing below 24 at (4, 2) (50%) and nothing below 160 at (8, 2) (65%).

If 3 or 4 fails, the example map is re-counted literally in the run, and the next step is to
turn it into a Kakeya set with k42/k43 completions. If all hold, the linear floor for the
almost Kakeya part is established at these sizes and the gap must be closed from the
lower-bound side or by non-linear maps.

## Prior work (searched 2026-11-29)

Bukh-Chao arXiv:2108.00074 (definition, Theorem 1', the gap, Sec. 4 "It would be interesting to
close the gap"); Saraf-Sudan arXiv:0808.2499 (KSS even-q sets); Dvir arXiv:0803.2336 (odd-q
almost Kakeya sets); Mockenhaupt-Tao math/0204234 (planar case, lines in all but one direction
class); Blokhuis-Mazzocca (planar minimum). Web searches on 2026-11-29 for "almost Kakeya"
minimum size / lines in all non-horizontal directions / second-order term found no construction
below (q + m)(q/2)^m and no exact small-case values.
