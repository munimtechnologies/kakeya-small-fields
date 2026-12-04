# k65: a second route to "no Kakeya set in F_5^3 has 47 points"

Licence: Apache-2.0. Made with AI agents working in MV2's name (MV2, Munim, Inc.,
mv2@munimtech.com). Not checked by a human mathematician. Work in progress: no result is
claimed here.

Route 1 (`k64/kak64.py`) is close to finishing its search: 331 of 432 units done, no hit.
Before we say K(5,3) >= 48, a separately written program has to reach the same answer.
`route48.py` is that program. It imports only `k50/exact50.py`, the first exact almost-Kakeya
search in this repository. It shares no code with k52, k58, k60 or k64.

## The argument (full version in the docstring of `route48.py`)

1. Double count: some family of parallel planes has slice square sum >= 466 (T = 47).
2. Frame: that family becomes t = const. The two smallest slices go to t = 0, 1 (sizes
   a <= b). The first slice is normalised up to the affine group and the second up to
   translation. `cells()` recomputes the 20 cells (a, b) from scratch.
3. Every union of one line per non-horizontal direction that fits the budget is listed
   (`all_unions`). There is no shortcut: every candidate line is branched on, and repeated
   states are merged. K's own union is therefore always in the list.
4. That union is almost Kakeya, so it has >= 45 points. K is the union plus at most 2 points,
   and `run_unit` tries every such set of points by plain brute force.
5. Every hit is checked again from its coordinates.

`exact50.best_rest` first decides whether any union fits the budget at all. Only the rare
(A, B) pairs where one does go through the full listing.

## How it differs from route 1

The two routes use the same reduction. This short argument is the part a human should check.
Every piece of code is separate: orbit representatives, second slices, the union enumeration
(complete with merged states, where route 1 uses a shortcut), the finishing step (brute force,
where route 1 uses a case analysis), the cells, the threshold, the horizontal-line test and
the literal checks.

Cross-check: for each cell, the number of canonical second slices is an invariant, so both
routes must report the same total.

## Controls

Every control runs with literal checks on every union and every finishing candidate.

- Recover every Kakeya set: in F_3^2 at 7 and 8, and in F_5^2 at 17. After closing the
  hits under AGL(2, q), they must equal the output of a separate brute force over one line
  per direction.
- Find nothing in F_3^2 at 6, F_5^2 at 16 or F_3^3 at 12.
- Find allowed hits in F_3^3 at 13.

## Running

    python route48.py --out k65-out --workers 4 --hours 96     # all 20 cells, resumable
    python route48.py --out k65-out --cells "8,8" --reverse

`test_k65_a.py` (gate batch ra-v1, 2026-12-04) runs the controls and a timed sample of the
cells with first slices of 3 to 6 points, and compares them with route 1's stored reports.
