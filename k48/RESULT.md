# k48: is Dvir's almost Kakeya construction beaten over F_5 and F_7?

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-30.
**No human mathematician has checked this.** Licence: text CC BY 4.0, code Apache-2.0.
Status: **graded 2026-11-30 (a negative result for this method)**. Results in `results/`,
re-checked by `test_k48_results.py` with its own arithmetic.

## Why

An almost Kakeya set in F_q^n holds a line in every non-horizontal direction. For odd q the
standard construction (Dvir; used by Dvir-Kopparty-Saraf-Sudan) has q ((q + 1)/2)^(n-1)
points, which is 2^(1-n) q^n (1 + (n - 1)/q + O(q^-2)), while the Bukh-Chao lower bound
(arXiv:2108.00074, Theorem 1') is 2^(1-n) q^n (1 + (n - 1)/(2q) + O(q^-2)). Bukh and Chao
leave this second-order gap open. Over F_3 we found the construction optimal in dimensions 2
and 3 and beaten in dimension 4 (23 < 24, k46, two programs). In the plane it is optimal for
every odd q (q lines of distinct slopes meet pairwise at most once, so at least q(q+1)/2
points). The first open case for q > 3 is F_5^3: Dvir 45, Bukh-Chao at least 39.

## Method

`lsq.py` generalises k47's local search to prime q: one base point per direction u in
F_q^m, slices S_t = {X[u] + t u}, minimise the total. Starts: Dvir's set (base point
coordinates -u_i^2/4) and random assignments. Controls with proved minima: F_3^4 (23, k46)
and the planes F_5^2 (15), F_7^2 (28).

| run | spaces (walk seconds, random starts) |
|---|---|
| lsq-a-v1 | F_3^4 control (25 s, 1), F_5^2 control (4 s, 1), **F_5^3** (75 s, 4) |
| lsq-b-v1 | F_7^2 control (5 s, 1), **F_7^3** (85 s, 4) |
| lsq-c-v1 | **F_5^4** (135 s, 2), Dvir 135 |
| sym-v1 | symmetry group of the 23-point set in F_3^4 under the 49,128,768 maps (t, x) -> (a t + b, L x + t w + p) |

## Results

| space | Dvir | Bukh-Chao bound | Dvir start | random starts (start -> best) | best |
|---|---|---|---|---|---|
| F_3^4 (control) | 24 | 18 | 24 -> **23** | 50 -> 23 | 23 (proved minimum) |
| F_5^2 (control) | 15 | 14 | 15 -> 15 | 16 -> 15 | 15 (proved minimum) |
| F_5^3 | 45 | 39 | 45 -> 45 | 79 -> 45, 82 -> 45, 83 -> 45, 79 -> 45 | **45** |
| F_7^2 (control) | 28 | 27 | 28 -> 28 | 30 -> 28 | 28 (proved minimum) |
| F_7^3 | 112 | 100 | 112 -> 112 | 223 -> 120, 223 -> 112, 213 -> 118, 222 -> 121 | **112** |
| F_5^4 | 135 | 108 | 135 -> 135 | 387 -> 154, 397 -> 164 | **135** |

Symmetry (sym-v1): the 23-point set's stabiliser in the 49,128,768-element group has
**order 2**: the identity and (t, x1, x2, x3) -> (2t, x1 + 2t, x3, x2). So its orbit has
24,564,384 sets. Both maps were re-applied point by point in `test_k48_results.py`.

## Grading of the predictions (written before the runs)

1. All method checks pass (90%): **held** (the gate tests of parts a, b and sym passed; part
   c's run finished with no error but its gate entry was cut off by the publish lane before
   the commit, so its stored result is re-checked here by test_k48_results.py instead).
2. F_3^4 control reaches 23 (80%), planar controls 15 and 28 (90%): **held**, from every start.
3. F_5^3 below 45 (35%), F_7^3 below 112 (40%), F_5^4 below 135 (40%): **all failed**.
   Nothing below Dvir's construction for q = 5 or 7.
4. Stabiliser of order at most 12 (70%): **held** (order 2).

## What it means

The same search that finds the 23-point surgery in F_3^4 from Dvir's set and from a random
start finds nothing below Dvir in F_5^3, F_7^3 or F_5^4. In F_5^3 all four random starts,
from 79 to 83 points, stopped at exactly 45, the size of Dvir's set; this is the behaviour
one would expect if 45 were the minimum there, as 12 is in F_3^3 (k45). A heuristic proves
no minimum, so this is a negative result for this method only. The 23-point set is almost
rigid (only one non-trivial symmetry); Dvir's set is fixed by at least the 6 permutations of
the three coordinates, since its base points -u_i^2/4 are built coordinate by coordinate.
