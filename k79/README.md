# k79: route 7, the positional profile cut written again in route 1's lineage (no bound claimed)

Licence: Apache-2.0 (code), CC BY 4.0 (text and data). Made with AI agents working in the name of
MV2 of Munim, Inc. (mv2@munimtech.com). **Not checked by a human mathematician.**
**Untested when committed (2026-12-15):** the sealed job `kakeya-r7-sample-v1` is its first run.
This folder makes no claim about K(5,3) (still 51 <= K(5,3) <= 53, k77).

## Why

The goal is an empty search at T = 52 on two programs, which would show K(5,3) = 53. The costliest
cell is (9,9). Route 6 (k75: route 4 plus a positional cut, built on k50/k65) needed 0.2749 of
route 4's search nodes on six compared (9,9) units at T = 52, with identical canonical counts
and its amended control passing (graded in `k75/GRADES-2026-12-15.md`). A floor counts here only
when two programs that share no search code cover every unit, so k75 committed to writing the
same cut a second time, in route 1's lineage. `route7.py` does that: it is k71's `leaves71`
(route 3's enumeration, on k68/kak68 -> k64 -> k52/k58/k60) with one added test, and imports
nothing from route 4, route 6, k50 or k65.

## The cut

For q = 5 and a cell with a = b: if K has a third slice of the smallest size b, the three
positions are an arithmetic progression in some order (true for every 3-subset of F_5), so an
affine relabelling of t puts them at 0, 1, 2 with the two smallest still at t = 0, 1. The frame
asks nothing of A and B beyond |A| = a <= b = |B| (A goes to an orbit representative, B to a
canonical translate, by maps that keep every slice at its t), so K has a frame with |K_2| = b.
The search then cuts a node when its per-position lower bounds (v_2, v_3, v_4), **unsorted**,
are dominated by no vector of ALLOWED (the module docstring gives ALLOWED and the full
argument). At T = 52, cell (9,9) has admissible profiles (9,9,16) and (9,10,15) only, so ALLOWED
is (9,9,16), (9,16,9), (9,10,15), (9,15,10): the slice at t = 2 must stay at 9.

## Files

- `route7.py`: `leaves7` (= k71 `leaves71` plus the marked test), `allowed_vectors`,
  `dominated_pos`, `midpoint_check`, `control7`, spawn-safe `_work7`.
- `test_route7.py`: standard-library tests of the facts (always run) and tests of the module
  (run where k71 and older modules are present, as in the sealed job).
- `container/boot7.py`, `container/run7.py`, `container/compare7.py`: the sealed job.

## The first job: `kakeya-r7-sample-v1` (cost sample, no claim)

1. `python -m unittest discover -s k79 -v`
2. route 7 at T = 52, cell (9,9), units 0, 1, 2 and the last orbit (kak68 `--sample 3`):
   control7 first (F_5^2 at T = 17, 18, 19: the AGL(2,5) closure of the allowed hits under
   kak71's own `leaves71` and under `leaves7` must be equal, with no literal or finishing
   mismatch, and the cut must bite with a non-empty closure at least once), then kak68's 12
   controls through `leaves7`, then the units.
3. route 3 (`run_job.py --route 3`, unchanged) on the same units, each capped at 4.5 h.
4. `compare7.py`: unit by unit, canonical counts, leaves and kak68's deterministic step counts.

## Predictions (written 2026-12-15, before the job ran)

| # | prediction | p |
|---|---|---|
| Q1 | the k79 unit tests pass in the container and control7 passes (closures equal at T = 17, 18, 19; it bites at T = 19 with a non-empty closure) | 0.85 |
| Q2 | kak68's 12 controls pass with route 7 installed | 0.92 |
| Q3 | canonical counts equal route 3's on every unit both finish | 0.97 |
| Q4 | route 7's leaves and steps never exceed route 3's on any compared unit | 0.95 |
| Q5 | total steps(route 7) / steps(route 3) on the compared units <= 0.6 | 0.65 |
| Q6 | the same ratio <= 0.35 | 0.35 |
| Q7 | no 52-point Kakeya set found by either route on these units | 0.97 |
| Q8 | route 7 finishes all 4 sampled units within its 5.5 h | 0.55 |

If Q1-Q4 hold and Q5 holds, route 7 and route 6 become the two programs for the a = b cells of
the 52-point question (route 4 and route 3 for the cells where the cut cannot bite, where they
are identical to routes 6 and 7). A failure of Q1, Q2 or Q3 stops any use of the positional
cut until explained. Results will be published unchanged either way.
