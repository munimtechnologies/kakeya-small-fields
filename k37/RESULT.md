# A 128-point Kakeya set in F_7^3 (ties the best known; correction of 2026-11-29)

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29.
Computer-assisted; no human mathematician has checked it. Licence: text CC BY 4.0, code
Apache-2.0.

## Correction (2026-11-29, about 04:40 UTC)

The first version of this file (commit 54bf857, release v1.21.0) said this set is **below** the
best known Kakeya set in F_7^3. **That was wrong.** The Station's verification notebook
(https://dualverse.ai/station/math/finite-field-kakeya/, section 3.2, Table 3.1 "verified Station
constructions", released with arXiv:2608.23691) already lists a certified **128-point** Kakeya set
in F_7^3, and also 437 points at p = 11, 2,030 at p = 19, 3,504 at p = 23 and 8,288 at p = 31,
each 1 or 2 points below the Station's formula (2p^3 + 7p^2 + 3)/8. We had read the paper's text,
which gives only the formula and aggregate counts, and missed the per-prime table in the
notebook. Our set **ties** the best known value at p = 7. It was found independently, by a
different method; we do not know whether it is equivalent to the Station's certificate.

## Result

There is a Kakeya set in F_7^3 (a set of points containing a full line in each of the 57
directions) with **128 points**, the same size as the Station's best certificate. So, with Dvir's
lower bound C(9, 3) = 84,

  84  <=  K(3, 7)  <=  128   (the upper bound is the Station's; we reproduce it).

The set is inclusion-minimal (no point can be removed).

## The set

`../k38/results/gsearch-a.json`, key `fields.7.best.points`, and `results/f7-128.json` (128
triples (x, y, z), integers mod 7). Points per height z = 0..6: 23, 16, 17, 16, 20, 16, 20. Four
of its lines, checked by hand: (t, 5, 0), (1, t, 0), (4, 5, t) and (1 + t, 5, t), t in F_7.

## How it was found

`../k38/gsearch.py`, run gsearch-a: iterated local search over unions of one line per direction
(move one line to the parallel line that adds the fewest new points, random kicks, Metropolis
acceptance), 1.9 s after a random start (seed 7101); a run restricted to sets symmetric under
x -> -x reached 128 too.

## Run deep7-v1 (results/deep7-v1.json)

`test_k37_deep.py`, 403 s:
* q = 7: 35 runs (unrestricted and restricted to small symmetry groups). Best per run: 128 nine
  times (3 unrestricted, 6 under x -> -x), 129 seven times, then 131 (3), 133, 134 (3), 138,
  139 (3), 142 (2), and 175-214 for the point reflection and the order-3 scalars.
  **Nothing below 128.**
* q = 11: 9 runs, best 517 (unrestricted, 25 s). Far above the best known 437: random-start
  local search does not reach the structured sets at p = 11.
* Structure (`../k38/kstruct.py`): the gsearch-a set and three 128-point sets of this run fall
  into **two AGammaL(3, 7) classes** (a0 ~ d0 ~ d2, and d1). Every one has a stabiliser of
  **order 2** (complete search), no full plane, largest plane 32 points, exactly one line in
  each of the 57 directions. In d0 the involution is x -> -x.

`results/k37-results-recheck.json` (written by `test_k37_results.py`): every set in deep7-v1 and
the 128-point set re-checked with `../k39/kcomp.py`, a checker sharing no code with the search.

## What next (k39)

The Station's set is a quadratic-residue part with p((p+1)/2)^2 points plus p + 1 lines in the
plane x = 0, which add (3p^2 - 2p + 3)/8 points (17 at p = 7). The largest plane of our 128-point
sets has 32 = 16 + 16 points, which suggests the same quadratic part with a cheaper completion.
`../k39/` solves that planar completion problem exactly for small p and by search up to p = 71.

## Limits

* Computer checkers and a partial hand check; no human mathematician has checked the full set.
* It ties the best known value at p = 7; it is not a record and not a family.
* 128 is an upper bound; the true minimum is between 84 and 128.

## Prior work (searched 2026-11-29)

The Station (Chung, Du, Wesley, arXiv:2608.23691), family (2p^3 + 7p^2 + 3)/8 for p = 3 mod 4,
and its verification notebook, Table 3.1 (128 at p = 7, 437 at p = 11). AlphaEvolve
(arXiv:2511.02864): (2p^3 + 7p^2 - 1)/8 for p = 1 mod 4. Dvir (arXiv:0803.2336): lower bound.
