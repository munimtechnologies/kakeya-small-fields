# k75: route 6, a position-aware prune for the 52-point Kakeya question (code + pre-registration)

Licence: Apache-2.0 (code), CC BY 4.0 (text and data). Computer-assisted. Made with AI agents
working in the name of MV2 of Munim, Inc. (mv2@munimtech.com). **Not checked by a human
mathematician.**

**No new bound in this folder.** It holds new search code and the predictions for its first
test, written before any result. (The floor K(5,3) >= 50 is in k76; the upper bound 53 is
AlphaEvolve's set, arXiv:2511.02864.)

## Why

k74 measured route 4 at T = 52 on cell (9,9), the costliest cell: 5,899 s per unit on average,
about 340 CPU-hours per program for that cell alone. Nearly all of it is the `best_rest` search
(unit #1: 1.17 billion search nodes for 72,663 second slices, 261 survivors).

## The idea (k75/route6.py, docstring has the full argument)

In cell (a, b) = (9, 9) at T = 52 the only admissible sorted profiles of the upper slices are
(9, 9, 16) and (9, 10, 15). Both contain b = 9, so every 52-point Kakeya set framed in this cell
has at least three slices of the smallest size 9. AGL(1, 5) can send any three slice positions
to 0, 1, 2 (for a triple p, q, r some ordering has (r - p)/(q - p) = 2; checked for all 10
triples by `lambda_check`). So the frame can put the third 9-point slice at t = 2, and the union
search may demand |U_2| <= 9 at every node. Route 4 only demanded that SOME upper slice be that
small. For a < b, or a profile without b, nothing changes (the allowed set is every permutation
of every admissible profile, which is exactly route 4's sorted test).

Route 6 imports route 4 unchanged and swaps only its two profile functions. Orbit
representatives, second slices and the canonical test are untouched, so per-unit canonical
counts must equal route 4's. Search-node counts are deterministic, so nodes(route 6) /
nodes(route 4) on the same unit is an exact, machine-independent saving.

## Checks built in

- `test_route6.py`: `TestCrossRatio` (standard library only, always runs) re-checks the F_5
  triple fact, that it fails in F_7 (so the check can fail), the affine map to (0, 1, 2), and the
  allowed vectors of (9,9) at T = 52. `TestRoute6` tests route6.py itself (lambda check,
  thresholds, allowed vectors, a < b cells equal route 4, every vector route 6 accepts is accepted
  by route 4, installation); it needs k72/route4.py and its older modules, as the sealed jobs have
  them, and is skipped with the reason where they are missing.
- `control6` (run before any search): in F_5^2 for T = 17..23, for every cell with a = b, the
  AGL(2,5) closure of the allowed hits with route 4's cut must equal the closure with route 6's
  cut (the cut bites in cell (3,3) at T = 19, profile (3,5,5)).
- Route 4's 12 controls (F_3^2, F_5^2 at 16-19, F_3^3 at 12-16) run through the new cut.

Note (2026-12-12): the first attempt to commit this folder (2026-12-11 23:49Z) was refused by our
own publish check because the test imported route4, which is not beside k75/ in a k75-only
checkout. The test was split as above; route6.py and the predictions are unchanged.

## Pre-registered predictions for job kakeya-r6-sample-v1 (T = 52, cell (9,9), units 0-7 and 206)

Written 2026-12-11 before the job ran (job queued 2026-12-11 23:49Z; not run at 2026-12-12 02:30Z).

| # | prediction | probability |
|---|---|---|
| P1 | control6 and the 12 controls pass | 90% |
| P2 | canonical counts equal route 4's on every compared unit (1, 2, 4, 5, 6, 7) | 97% |
| P3 | total nodes(route 6) / nodes(route 4) on the compared units <= 0.6 | 60% |
| P4 | the same ratio <= 0.35 | 30% |
| P5 | no 52-point Kakeya set found | 97% |

If P3 holds, route 6 replaces route 4 for (9,9) and the other a = b cells at T = 52, and a
route-3 counterpart (an independent program with the same position-aware cut) is written as the
second program, because a floor here only counts when two programs cover every unit. If P3
fails, that is reported here as it stands.

## Files

- `route6.py`: the cut, `lambda_check`, `control6`.
- `test_route6.py`: unit tests (see above).
- `container/run6.py`, `container/boot.py`: the sealed-job runner (runs control6, then route 6,
  then packs a check file that compares each unit with route 4's k74 archive).
