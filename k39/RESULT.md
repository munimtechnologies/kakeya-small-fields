# k39: the planar completion problem behind the Station's Kakeya sets in F_p^3

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29.
Computer-assisted; no human mathematician has checked it. Licence: text CC BY 4.0, code
Apache-2.0. Status: **runs comp-v1 and seed3d-v1 finished; results in `results/`**, re-checked by
`test_k39_results.py`.

## The question

The Station's Kakeya sets in F_p^3 (Chung, Du, Wesley, arXiv:2608.23691, section 6.1) are

    K_p = Q_p  u  (p + 1 lines in the plane x = 0),
    Q_p = {(x, y, z) : x^2 + 4y in S, x^2 + 4z in S},   S = squares of F_p including 0.

Q_p is the union of the p^2 lines (u, a u + a^2, b u + b^2) (one per direction (1, a, b)) and has
p ((p+1)/2)^2 points; each slice x = x0 of Q_p is a translate of S x S. The p + 1 directions with
first coordinate 0 must be covered by lines inside slices x = const, and a line in a slice meets
Q_p only in that slice. So the best Kakeya set of the form "Q_p plus lines" has

    p ((p+1)/2)^2 + completion(p)   points,
    completion(p) = min |(L_0 u ... u L_p) \ (S x S)|  over one line L_d per direction of AG(2, p)

(using one slice is optimal, as all slices are translates). The Station's lines give
(3p^2 - 2p + 3)/8 for p = 3 mod 4 and (3p^2 - 2p - 1)/8 for p = 1 mod 4 (17 at p = 7, 43 at
p = 11). Their notebook proves every "nondegenerate one-pole completion" costs 3p^2/8 + O(p);
we found no study of the general completion. By Blokhuis-Mazzocca, p + 1 lines in distinct
directions cover at least p(p+1)/2 + (p-1)/2 points, so

    completion(p) >= p(p+1)/2 + (p-1)/2 - ((p+1)/2)^2 = (p^2 + 2p - 3)/4.

## Results

`results/comp-v1.json` (all primes 3..71, 300 s) and `results/seed3d-v1.json`.

| p | |Q_p| | Station completion | best completion | exact? | Q_p + best | best known (Table 3.1) |
|---|------|------|------|------|------|------|
| 3 | 12 | 3 | 3 | yes | 15 | 13 |
| 5 | 45 | 8 | 8 | yes | 53 | 53 |
| 7 | 112 | 17 | **16** | **yes** | **128** | 128 |
| 11 | 396 | 43 | **41** | **yes** | **437** | 437 |
| 13 | 637 | 60 | 60 | no (search) | 697 | 697 |
| 19 | 1900 | 131 | 131 | no | 2031 | 2030 |
| 23 | 3312 | 193 | 193 | no | 3505 | 3504 |
| 31 | 7936 | 353 | 353 | no | 8289 | 8288 |

For every other prime up to 71, local search found nothing below the Station's completion.

* **completion(7) = 16 and completion(11) = 41, proved by exhaustive branch and bound.** So the
  certified 128-point (p = 7) and 437-point (p = 11) sets of the Station's notebook have exactly
  the size of Q_p plus an optimal completion, and no "Q_p plus lines" set can do better there.
  At p = 7 the optimal union of 8 lines has 31 points, the Blokhuis-Mazzocca minimum, and covers
  15 of the 16 grid points.
* From p = 13 on, many short local-search runs never beat the Station's completion. The
  improvements of 1 at p = 19, 23, 31 listed in Table 3.1 are not reached by changing the lines
  alone (at least not by our search). If they come from this framework at all, they need changes
  to Q_p itself.
* seed3d-v1: unrestricted 3-dimensional local search started from Q_p + the best completion
  gives 128 (p = 7), 437 (p = 11), 2031 (p = 19), and never goes below the best known.

## Predictions (written before the runs) and how they did

1. completion(7) = 16, giving 128 points: **correct** (exact).
2. At p = 11 a completion below 43: **correct** (41, exact); below 41: **no** (41 is optimal).
3. If completions beat the Station's by a growing margin, the gap is linear in p: **failed in a
   stronger way**: the margin is 1 at p = 7, 2 at p = 11 and 0 at every larger prime tested.

## What it means

Within the "Q_p plus lines" family the Station's completion is optimal or near optimal: the
p^2 coefficient 3/8 was not beaten at any prime up to 71. That family is not the route below
the Station's sets. Our even-q work (k40) takes up the same idea where it does change the count.

## Best known per-prime sizes (Station verification notebook, Table 3.1, read 2026-11-29)

p = 3: 13, 5: 53, 7: 128, 11: 437, 13: 697, 19: 2030, 23: 3504, 29: 6833, 31: 8288, 37: 13861,
41: 18701, 43: 21495, 47: 27889, 53: 39677 (p = 17 not listed; family value 1481).
https://dualverse.ai/station/math/finite-field-kakeya/
