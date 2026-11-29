# k45: the exact minimum size of an almost Kakeya set in F_3^3 and F_4^3, over all sets

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29.
**No human mathematician has checked this.** Licence: text CC BY 4.0, code Apache-2.0.
Status: **results in, both values by two programs (2026-11-29).** F_3^3: **12** (exact-v1,
indep-v1 and indep-v2 agree). F_4^3: **24** (exact-v1, and indep-v2 `indep2.py`, complete:
a 24-point set at T = 24, nothing at T = 23).

## Why

An almost Kakeya set in F_q^n holds a line in every non-horizontal direction (1, u),
u in F_q^(n-1) (Bukh-Chao, arXiv:2108.00074). Their Theorem 1' gives
|S| >= q^n/(2 - 1/q)^(n-1); the known sets have (q + n - 1)(q/2)^(n-1) points (q even) and
q((q+1)/2)^(n-1) (q odd, Dvir), twice the lower bound's second-order term. Bukh and Chao: "It
would be interesting to close the gap." In the plane the known sets are optimal (q(q+1)/2).
For n >= 3 no exact value had been published (searches 2026-11-29). k44 showed that at
F_4^3, F_8^3 and F_4^4 no F_2-linear choice of lines beats the construction. k45 drops
linearity.

## Results

| space | Bukh-Chao bound | known set | true minimum | slice sizes of a smallest set |
|---|---|---|---|---|
| F_3^3 (q = 3, n = 3) | 10 | 12 (Dvir) | **12** (exact-v1, indep-v1, indep-v2, all complete) | 4, 4, 4 |
| F_4^3 (q = 4, n = 3) | 21 | 24 (shifted parabola) | **24** (exact-v1 and indep-v2, both complete) | 4, 4, 8, 8 |

So the known constructions are exactly optimal in the first two cases beyond the plane, and
the Bukh-Chao lower bound is not attained there (12 > 10, 24 > 21). These are, to our
knowledge, the first exact values of the almost Kakeya problem in dimension 3. One dimension
up the picture changes: k46 finds that in F_3^4 the minimum is 23, below Dvir's 24.

Run details (results/exact-v1.json, results/indep-v1.json, results/indep-v2.json):

- exact-v1: all six tiny brute-force checks agree ((q, m) = (2,2): 4, (2,3): 6, (3,1): 6,
  (4,1): 10, (5,1): 15, (7,1): 28, the planar ones equal to q(q+1)/2; each search at the true
  value finds it and one below finds nothing). F_3^3: complete in 0.0 s. F_4^3: complete in
  1.0 s, 157,560 slices S_1 tested, 2,616 canonical covering pairs, minimum 24.
- indep-v1 (translation + shear only, 0 in both small slices): F_3^3 complete, minimum 12.
  F_4^3 stopped at its 330 s cap with a 24-point set, not complete.
- indep-v2 (S_0 and S_1 each the smallest of their 0-containing translates): F_3^3 at T = 12
  finds 12 and at T = 11 nothing (complete); F_4^3 at T = 23: complete in 29.5 s, 464
  canonical S_0, 1,972,789 pairs tested, 109,018 canonical covers, **nothing found**; at
  T = 24: complete in 27.0 s, a 24-point set, checked line by line.
- results-check-v2 (`test_k45_results.py`): re-checks every stored set line by line with
  field arithmetic written separately, and the reported flags and minima of all three runs.

## Predictions (written before the runs) and grades

1. Every method check agrees with brute force and with q(q+1)/2 (95%). **Held.**
2. F_3^3: the minimum is 12 (60%), 11 (28%), 10 (12%). **12: held (the 60% branch).**
3. F_4^3: the minimum is 24 (80%), 22 or 23 (18%), 21 (2%). **24: held, by two programs.**
4. Both searches finish inside their caps (75%) and, where both finish, agree (95%).
   **Half failed:** indep-v1 did not finish F_4^3; indep-v2 did, and agrees.

## Method (why the search is complete)

Every almost Kakeya set contains one of the form S(p) = {(t, p(u) + t u)}, so it suffices to
find the least |S(p)| = sum_t |S_t|, S_t = Im(p + tI). Symmetries preserving the property and
the multiset of slice sizes:

1. relabelling t -> lam t + s (the line (t, b + t u) becomes a line in direction u/lam);
   AGL(1, q) is 2-transitive, so the two smallest slices are S_0 and S_1, and
   a0 = |S_0| <= a1 = |S_1| <= |S_t| for all t;
2. (t, x) -> (t^sigma, A x^sigma + c), A in GL(2, q), sigma a field automorphism (fixes the
   labels 0 and 1): S_0 is an orbit representative of a0-subsets under A Gamma L(2, q);
3. the shear (t, x) -> (t, x + t w) (direction u becomes u + w) fixes S_0 and translates S_1:
   S_1 is the least of its translates.

Necessary conditions: S_1 - S_0 = F_q^2, so a0 a1 >= q^2; a0 + (q - 1) a1 <= T. Given S_0 and
S_1, the remaining slices are {b(u) + t u} with b(u) in B_u = {b in S_0 : b + u in S_1}; a
branch and bound over these choices (each remaining slice counted at least a1) finds the
least total. The independent checks use only translation and shear.

## Prior work (searched 2026-11-29 ~20:50 and ~21:45 UTC)

Bukh-Chao arXiv:2108.00074 (definition, Theorem 1', the gap); Dvir arXiv:0803.2336 (odd-q
almost Kakeya sets); Saraf-Sudan arXiv:0808.2499 (even q); Blokhuis-Mazzocca (planar exact
values); Lund-Saraf-Wolf arXiv:1609.01048 (three dimensions, Kakeya); the Polymath Kakeya wiki
(slice form over F_3). Web searches for exact or computer-found minimum almost Kakeya sets
returned none.
