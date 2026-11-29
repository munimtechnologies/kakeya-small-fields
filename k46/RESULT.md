# k46: the exact minimum size of an almost Kakeya set in F_3^4

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29.
**No human mathematician has checked this.** Licence: text CC BY 4.0, code Apache-2.0.
Status: **filed, results pending.** Runs tri-a-v1, tri-b-v1, tri-c-v1 (`tri.py`,
`test_k46_a.py`, `test_k46_b.py`, `test_k46_c.py`) do the computation; outcomes go to
`k46/results/` in a later commit.

## Why

k45 found that the known almost Kakeya sets are exactly optimal in F_3^3 (12 points, Dvir)
and F_4^3 (24, shifted parabola). Is that a small-case accident or does Dvir's
q((q+1)/2)^(n-1) stay optimal one dimension up? F_3^4 is the next case: Dvir's set has
3 * 2^3 = 24 points, the Bukh-Chao bound (arXiv:2108.00074, Theorem 1') gives 18. Bukh and
Chao: "It would be interesting to close the gap." A set below 24 would be the first almost
Kakeya set below Dvir's construction; a proof that 24 is the minimum would be the first exact
value in dimension 4.

It also bears on full Kakeya sets over F_3: every Kakeya set is almost Kakeya, so exact
almost Kakeya minima are lower bounds for the Kakeya numbers k_n (k_3 = 13, k_4 = 27 by our
earlier exhaustive searches; 45 <= k_5 <= 53). A later F_3^5 value above 45 would raise the
lower bound for k_5.

## Method

Over F_3 a line {(t, x + t u)} has slices x, x + u, x - u, which add up to 0. So
S = A x {0} u B x {1} u C x {2} is almost Kakeya exactly when every u in F_3^3 is b - a for
some a in A, b in B, c in C with a + b + c = 0 (the slice form of the F_3 Kakeya problem, as
on the Polymath Kakeya wiki). This condition is symmetric under all permutations of
(A, B, C) and under (A, B, C) -> (L A + al, L B + be, L C + ga), L in GL(3, 3),
al + be + ga = 0. So for a smallest set:

- |A| <= |B| <= |C|, and |A| |B| >= 27 (each u needs its own pair);
- A is one representative (containing 0) of each AGL(3, 3)-orbit of |A|-subsets;
- B contains 0 and is the smallest bit mask among its translates that contain 0;
- C is a least set meeting every F_u = {a - u : a in A, a + u in B}, found by an exact
  branch and bound for minimum hitting sets (disjoint-family lower bound).

With T = 23 (one below Dvir) the possible (|A|, |B|) are (3, 9-10), (4, 7-9), (5, 6-9),
(6, 6-8), (7, 7-8). Run a covers |A| <= 5, run b |A| = 6, run c |A| = 7. A complete run
that finds nothing proves no almost Kakeya set in F_3^4 has at most 23 points in its range;
all three together would prove the minimum is 24.

Method checks in run a: F_3^2 (true value 6 = q(q+1)/2) at T = 6 and 5, F_3^3 (true value
12, k45) at T = 12 and 11; Dvir's set checked line by line with 6, 12, 24 points; every orbit
computation accounts for all 0-containing subsets; 3-subsets fall into 2 orbits (collinear
or not) in F_3^2 and F_3^3. Every set the search reports is checked line by line by plain
coordinate arithmetic, not the search's tables.

## Predictions (written before the run)

1. All method checks pass (95%).
2. F_3^4: the minimum is 24 (70%), 22 or 23 (22%), 21 or less (8%).
3. All three parts finish inside their caps (75%).

If 2 lands below 24, that is the first almost Kakeya set below Dvir's construction; the next
step is to read its slice sizes and structure and look for a family in every dimension. If
24 holds, the next step is F_3^5 (Dvir 48, Bukh-Chao 32), where any value above 45 would also
raise the lower bound for the Kakeya number k_5.

## Prior work (searched 2026-11-29 ~20:50 UTC)

Bukh-Chao arXiv:2108.00074; Dvir arXiv:0803.2336; Polymath Kakeya wiki (slice form,
k_n bounds); Lev 2009 (k_4 <= 27); our k34/k45 (exact K(3,4) = 28; almost Kakeya F_3^3 = 12,
F_4^3 = 24). Searches for exact or computer-found almost Kakeya minima and for the
three-set problem in F_3^n returned no exact values.
