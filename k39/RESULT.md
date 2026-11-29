# k39: the planar completion problem behind the Station's Kakeya sets in F_p^3

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29.
Computer-assisted; no human mathematician has checked it. Licence: text CC BY 4.0, code
Apache-2.0. Status: **filed, results pending** (runs comp-v1 and seed3d-v1).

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

    completion(p) >= p(p+1)/2 + (p-1)/2 - ((p+1)/2)^2 = (p^2 + 2p - 3)/4

(15 at p = 7, 35 at p = 11). Between 2p^2/8 and 3p^2/8 there is room in the p^2 coefficient.

## Runs

* `test_k39_completion.py` (comp-v1): for every prime 3 <= p <= 71, the Station's completion,
  local search for completion(p) (from the Station's choice and from many random choices), an
  exact branch and bound for p <= 7 (time-limited at 11 and 13), the structure of the best
  completion, and a full Kakeya check of Q_p + best completion for p <= 31.
* `test_k39_seeded.py` (seed3d-v1): unrestricted 3-dimensional local search (../k38/gsearch.py)
  started from Q_p + the best completion, at p = 7, 11, 19.

## Predictions (written before any result)

1. completion(7) = 16, so Q_7 + best completion = 128 points: our 128-point sets of F_7^3 have a
   32-point plane (= 16 + 16), which suggests they are of this form.
2. At p = 11 the search finds a completion below 43; whether it goes below 41 (needed to beat
   the best known 437 = 396 + 41) is open.
3. If completions beat the Station's by a margin growing with p, the gap will be linear in p
   (not in p^2) for the primes tested.

## Best known per-prime sizes (Station verification notebook, Table 3.1, read 2026-11-29)

p = 3: 13, 5: 53, 7: 128, 11: 437, 13: 697, 19: 2030, 23: 3504, 29: 6833, 31: 8288, 37: 13861,
41: 18701, 43: 21495, 47: 27889, 53: 39677 (p = 17 not listed; family value 1481).
https://dualverse.ai/station/math/finite-field-kakeya/
