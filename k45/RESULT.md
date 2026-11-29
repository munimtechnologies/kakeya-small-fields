# k45: the exact minimum size of an almost Kakeya set in F_3^3 and F_4^3, over all sets

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29.
**No human mathematician has checked this.** Runs exact-v1 (`test_k45_exact.py`, `exact.py`)
and indep-v1 (`test_k45_indep.py`, `indep.py`, written separately, no shared code) do the
computations; results go to `k45/results/` in a later commit.
Licence: text CC BY 4.0, code Apache-2.0. Status: **filed, results pending.**

## Why

An almost Kakeya set in F_q^n holds a line in every non-horizontal direction (1, u),
u in F_q^(n-1) (Bukh-Chao, arXiv:2108.00074). Their Theorem 1' gives
|S| >= q^n/(2 - 1/q)^(n-1); the known sets have (q + n - 1)(q/2)^(n-1) points (q even) and
q((q+1)/2)^(n-1) (q odd, Dvir), twice the lower bound's second-order term. Bukh and Chao: "It
would be interesting to close the gap." In the plane the known sets are optimal (q(q+1)/2).
For n >= 3 no exact value has been published (searches 2026-11-29). k44 showed that at
F_4^3, F_8^3 and F_4^4 no F_2-linear choice of lines beats the construction. k45 drops
linearity: it computes the true minimum over all sets for the two smallest non-planar cases.

| space | Bukh-Chao bound | known set | true minimum |
|---|---|---|---|
| F_3^3 (q = 3, n = 3) | 10 | 12 (Dvir: q((q+1)/2)^2) | run exact-v1 / indep-v1 |
| F_4^3 (q = 4, n = 3) | 21 | 24 (shifted parabola, (q + 2)(q/2)^2) | run exact-v1 / indep-v1 |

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

Necessary conditions: S_1 - S_0 = F_q^2 (the line in direction u meets S_0 at b and S_1 at
b + u), so a0 a1 >= q^2; a0 + (q - 1) a1 <= T. Given S_0 and S_1, the remaining slices are
{b(u) + t u} with b(u) in B_u = {b in S_0 : b + u in S_1}; a branch and bound over these
choices (each remaining slice counted at least a1) finds the least total. The global bound
is lowered whenever a set is found, so with T = the known size the result is the exact
minimum. The independent check uses only translation and shear (0 in S_0 and in S_1) instead
of orbits.

Method checks in the same run: brute force over all maps p (with p(0) = 0) at
(q, m) = (2, 2), (2, 3), (3, 1), (4, 1), (5, 1), (7, 1), each search run at the true value
and one below; the planar values must be q(q+1)/2.

## Predictions (written before the run)

1. Every method check agrees with brute force and with q(q+1)/2. (95%)
2. F_3^3: the minimum is 12 (60%), 11 (28%), 10 (12%).
3. F_4^3: the minimum is 24 (80%), 22 or 23 (18%), 21 (2%).
4. Both searches finish inside their caps (75%) and, where both finish, agree (95%).

If 2 or 3 comes out below the known set, that is the first almost Kakeya set below Dvir's /
the shifted parabola in any dimension n >= 3, and the next step is to read its structure and
look for a family. If both equal the known sets, those are the first exact values of the
almost Kakeya problem beyond the plane, and the Bukh-Chao bound is not tight at n = 3.

## Prior work (searched 2026-11-29 ~20:00 UTC)

Bukh-Chao arXiv:2108.00074 (definition, Theorem 1', the gap); Dvir arXiv:0803.2336 (odd-q
almost Kakeya sets); Saraf-Sudan arXiv:0808.2499 (even q); Blokhuis-Mazzocca (planar exact
values); Lund-Saraf-Wolf arXiv:1609.01048 (three dimensions, Kakeya); our own k34 (exact
K(3, 4) = 28 for full Kakeya sets) and k44 (linear floor). Two web searches for exact or
computer-found minimum almost Kakeya sets returned none.
