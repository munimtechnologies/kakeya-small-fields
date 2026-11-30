# k48: is Dvir's almost Kakeya construction beaten over F_5 and F_7?

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-30.
**No human mathematician has checked this.** Licence: text CC BY 4.0, code Apache-2.0.
Status: **filed, results pending** (runs lsq-a-v1, lsq-b-v1, lsq-c-v1, sym-v1).

## Why

An almost Kakeya set in F_q^n holds a line in every non-horizontal direction. For odd q the
standard construction (Dvir; used by Dvir-Kopparty-Saraf-Sudan) has q ((q + 1)/2)^(n-1)
points, which is 2^(1-n) q^n (1 + (n - 1)/q + O(q^-2)), while the Bukh-Chao lower bound
(arXiv:2108.00074, Theorem 1') is 2^(1-n) q^n (1 + (n - 1)/(2q) + O(q^-2)). Bukh and Chao
leave this second-order gap open. Over F_3 we found the construction optimal in dimensions 2
and 3 and beaten in dimension 4 (23 < 24, k46, two programs). In the plane it is optimal for
every odd q (q lines of distinct slopes meet pairwise at most once, so at least q(q+1)/2
points). The first open case for q > 3 is F_5^3: Dvir 45, Bukh-Chao at least 39.

A set below Dvir in F_5^3 or F_7^3 would be the first sign that the construction is not
optimal in three dimensions for some odd q; a pattern in such sets could lead to a family
with a smaller second-order term, which is what Bukh and Chao asked for.

## Method

`lsq.py` generalises k47's local search to prime q: one base point per direction u in
F_q^m, slices S_t = {X[u] + t u}, minimise the total. Starts: Dvir's set (base point
coordinates -u_i^2/4) and random assignments. Controls with proved minima: F_3^4 (23, k46)
and the planes F_5^2 (15), F_7^2 (28). Every best set is checked line by line with plain
coordinate code, and must not fall below the Bukh-Chao bound (39 for F_5^3, 100 for F_7^3,
108 for F_5^4) or the proved control minima; a set below them would mean a bug.

| run | spaces (walk seconds, random starts) |
|---|---|
| lsq-a-v1 | F_3^4 control (25 s, 1), F_5^2 control (4 s, 1), **F_5^3** (75 s, 4) |
| lsq-b-v1 | F_7^2 control (5 s, 1), **F_7^3** (85 s, 4) |
| lsq-c-v1 | **F_5^4** (135 s, 2), Dvir 135 |
| sym-v1 | symmetry group of the 23-point set in F_3^4 under the 49,128,768 maps (t, x) -> (a t + b, L x + t w + p) |

## Predictions (written before the runs)

1. All method checks pass (90%).
2. F_3^4 control reaches 23 (80%); the planar controls reach 15 and 28 (90%).
3. F_5^3: best below 45 (35%). F_7^3: best below 112 (40%). F_5^4: best below 135 (40%).
4. The 23-point set has a symmetry group of order at most 12 (70%).
