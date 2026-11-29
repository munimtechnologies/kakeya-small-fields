# k44: how small can an almost Kakeya set be? (even q, small cases, complete linear searches)

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29.
Hand arguments that **no human mathematician has checked yet**. Run almost-v1
(`test_k44_almost.py`) did the computations; its output is `k44/results/almost-v1.json`, re-checked
by the separately written `test_k44_results.py`.
Licence: text CC BY 4.0, code Apache-2.0. Status: **graded, all five predictions held.**

## Result (graded 2026-11-29)

| (q, m), space | Bukh-Chao bound | construction | linear minimum | best non-linear (annealing) |
|---|---|---|---|---|
| (4, 2), F_4^3 | 21 | 24 | **24** (all 65,536 linear maps; and normalised) | 24 (22 of 29 runs) |
| (8, 2), F_8^3 | 146 | 160 | **160** (no linear map below; best in the forced class 184) | 169 (51 runs) |
| (4, 3), F_4^4 | 48 | 56 | **56** (forced class minimum 56, 168 maps) | not run |

* **Every F_2-linear almost Kakeya set in F_4^3, F_8^3 and F_4^4 has at least as many points as
  the shifted-parabola construction: 24, 160 and 56.** For (4, 2) this is Proposition 1 plus an
  exhaustive search; for (8, 2) and (4, 3) it is Proposition 2 (every linear map below the
  construction lies in the class "kernel of dimension >= 3 at t0, >= 2 at t1") plus a complete
  enumeration of that class up to symmetry: 1,344 subspace pairs x 64 (86,016 maps, minimum 184)
  at (8, 2) and 896 x 64 (57,344 maps, minimum 56, attained 168 times) at (4, 3).
* The histograms add up to the number of maps enumerated (65,536; 384; 86,016; 57,344).
* Annealing over all maps, linear or not, never went below the construction: 24 at (4, 2),
  169 at (8, 2) (random starts are weak there: run bests spread from 169 to 207).
* So at these sizes **the gap Bukh and Chao asked about cannot be closed by F_2-linear line
  choices**: the linear floor equals the construction. A smaller almost Kakeya set would need a
  non-linear choice of lines, or the lower bound must rise. k45 settles the first exact case
  over all sets.

Predictions (written before the run): (1) construction 24/160/56: **held**. (2) exhaustive (4, 2)
= 24: **held**. (3) (8, 2) nothing below 160: **held**. (4) (4, 3) nothing below 56: **held**.
(5) annealing nothing below 24 / 160: **held**.

## The question (Bukh and Chao's open gap)

A set in F_q^n is *almost Kakeya* if it contains a line in every non-horizontal direction
(1, u), u in F_q^(n-1) (Bukh-Chao, arXiv:2108.00074, Sec. 3). Their Theorem 1' gives

    |S| >= q^n / (2 - 1/q)^(n-1) = q^n/2^(n-1) + ((n-1)/2^n) q^(n-1) + ...

and the known almost Kakeya sets (Dvir's for odd q; the shifted parabola map for even q, which
is the Q of k42) have (q + n - 1)(q/2)^(n-1) points (q((q+1)/2)^(n-1) for odd q):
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
(Confirmed by exhaustive search over all 65,536 linear maps: minimum 24, attained 1,080 times.)

## Proposition 2 (complete enumerations for (q, m) = (8, 2) and (4, 3), both V = F_2^6)

*(8, 2).* Cost = sum over 8 values of t of 64/|K_t|, Theorem 1' gives >= 146. If every
kernel has dimension <= 2, the cost is at least 256 - 16j (j = number of dimension-2 kernels),
so a cost below 160 needs j >= 7, and then the cost is 128 or 144 (or 176), so below 160 means
at most 144 < 146: impossible. If one kernel has dimension >= 3 and all others <= 1,
cost >= 1 + 7·32 > 160. Hence **every linear p with cost below 160 has a kernel of dimension
>= 3 at some t0 and one of dimension >= 2 at some t1 != t0.**

*(4, 3).* Cost = sum over 4 values of t of 64/|K_t|, Theorem 1' gives >= 48. All dimensions
<= 2: cost >= 64. Largest dimension d >= 3 with all others <= 1: cost >= 1 + 3·32 > 56. Hence
**every linear p with cost below 56 has a kernel of dimension >= 3 at some t0 and one of
dimension >= 2 at some t1 != t0.** (The profile (3, 3, 2, 2) would give exactly 48, the
Bukh-Chao bound.)

*Normalisation.* p -> p + sI shifts the labels t -> t + s, and p -> lam p scales them
t -> lam t; both preserve the multiset of slice sizes. AGL(1, q) is 2-transitive, so we may
take t0 = 0, t1 = 1. Conjugation by Gamma L(m, q) (F_q-linear maps and Frobenius) preserves
the cost, maps K_0 to K_0 and K_1 to K_1. So every such p is, up to these symmetries, zero on
a 3-dimensional W0 taken from a list of orbit representatives, the identity on some
2-dimensional W1 with W0 meet W1 = 0, and arbitrary on one complementary vector (64 choices).
The run enumerated exactly this (orbits by closure under generators of Gamma L(m, q):
a transvection, coordinate permutations, a primitive scalar on one coordinate, Frobenius):
3 orbit representatives at (8, 2) (orbit sizes 9, 882, 504 = all 1,395 subspaces of
dimension 3) and 2 at (4, 3) (315 + 1,080 = 1,395).

## Unstructured search

Simulated annealing over all maps p : F_q^m -> F_q^m (no linearity) at (4, 2) (30 s, 29 runs)
and (8, 2) (50 s, 51 runs), cost maintained incrementally per slice.

## Prior work (searched 2026-11-29)

Bukh-Chao arXiv:2108.00074 (definition, Theorem 1', the gap, Sec. 4 "It would be interesting to
close the gap"); Saraf-Sudan arXiv:0808.2499 (KSS even-q sets); Dvir arXiv:0803.2336 (odd-q
almost Kakeya sets); Mockenhaupt-Tao math/0204234 (planar case); Blokhuis-Mazzocca (planar
minimum). Web searches on 2026-11-29 (twice) for "almost Kakeya" minimum size / exact small
cases / lines in all non-horizontal directions found no construction below the known sets and
no exact values for n >= 3.
