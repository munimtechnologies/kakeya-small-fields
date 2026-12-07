# Every Kakeya set in F_5^3 has at least 49 points (two routes)

Licence: text CC BY 4.0, code Apache-2.0. Made with AI agents working in MV2's name (MV2,
Munim, Inc., mv2@munimtech.com). Computer-assisted. **Not checked by a human mathematician.**

## Statement

There is no Kakeya set in F_5^3 with 48 points. Adding points to a Kakeya set keeps it Kakeya, so
there is none with 48 or fewer points either, and

    49 <= K(5,3) <= 53

where K(5,3) is the size of the smallest Kakeya set in F_5^3 (a set holding a full line in each of
the 31 directions). The upper bound 53 is the construction of AlphaEvolve (arXiv:2511.02864),
also found by the Station (arXiv:2608.23691). This supersedes our earlier floors 46 (k58/k59),
47 (k60-k62, release v1.56.0) and the 47-point search k64/k65 (which would have given 48).

## Evidence in this folder

- `kakeya-r1-48.tar.gz`: the complete output folder of route 1 (`k67/kak67.py`, on
  `k52/indep52.py`, `k58/kak58.py`, `k60/kak60.py`, `k64/kak64.py`), one sealed CPU job on MV2's
  own machine, 2026-12-07 05:48-06:54 UTC (job kakeya-t48-r1-v1). Short check:
  `kakeya-r1-48-check.json`.
- `kakeya-r2-48.tar.gz`: the complete output folder of route 2 (`k67/route2_48.py`, which runs
  `k65/route48.py` unchanged at KMAX 3; built only on `k50/exact50.py`), 2026-12-07 06:56-07:48
  UTC (job kakeya-t48-r2-v1). Short check: `kakeya-r2-48-check.json`.
- `test_k69_t48.py` reads every unit file in both archives. This folder was committed only
  because that test passed, so these are checked facts about the archives:
  - each route has all 495 units (22 cells, one unit per AGL(2,5) orbit of first slices), each
    finished at T = 48 with threshold 485;
  - every control of each route passed (seven earlier controls plus F_3^2 at 9, F_5^2 at 18 and
    F_3^3 at 15, which exercise the 3-point finishing step against brute force);
  - no unit of either route has a hit, an allowed hit, a failed literal check or an
    out-of-range union (route 2 also: no survivor without a union);
  - in every one of the 22 cells the numbers of admissible and of canonical second slices are
    the same in both routes (invariants of the cell, computed by code the routes do not share);
  - the module hashes recorded in the summaries are those of the published code, and the
    archive hashes equal those recorded by the jobs.

## Numbers (from the two summaries)

| | route 1 (kak67) | route 2 (route48 at KMAX 3) |
|---|---|---|
| first-slice orbits (units) | 495 | 495 |
| admissible second slices | 64,692,138 | 64,692,138 |
| canonical second slices | 7,589,116 | 7,589,116 |
| unions of lines with 46 points | 16 | 16 |
| unions with 47 points | 64 | 64 |
| unions with 48 points | 846 | 972 |
| unions with 45 points (would need 3 added points) | 0 | 0 |
| Kakeya sets with 48 points | 0 | 0 |
| CPU time of the units | 15,022 s | 11,958 s |

Route 2 lists every distinct union of lines within the budget; route 1 lists unions with
kak58's shortcut, which keeps every union that a 48-point Kakeya set could have (so it lists
fewer 48-point unions). Both agree on the 46- and 47-point unions, cell by cell, and the 16
unions of 46 points are in cell (8,8), as in the 46-point search (k60-k62).

Canonical second slices per cell (both routes): (3,9) 0, (3,10) 132, (3,11) 1,373, (4,7) 1,
(4,8) 36, (4,9) 1,203, (4,10) 15,817, (4,11) 74,538, (5,5) 135, (5,6) 1,275, (5,7) 6,772,
(5,8) 28,361, (5,9) 108,891, (5,10) 335,275, (6,6) 1,976, (6,7) 21,430, (6,8) 151,524,
(6,9) 625,570, (7,7) 156,601, (7,8) 809,536, (7,9) 2,506,240, (8,8) 2,742,430.

## The argument (short)

1. Double count over the 31 families of parallel planes: two distinct points share a plane in
   exactly 6 families, so the slice square sums of a 48-point set add up to
   31 * 48 + 6 * 48 * 47 = 15,024 and some family has square sum >= 485.
2. Send that family to the planes t = const and relabel so the two smallest slices are t = 0, 1
   (sizes a <= b). With a * b >= 25 (each non-horizontal direction needs its own pair), 22 cells
   (a, b) can reach 485. Affine maps normalise the first slice to an orbit representative and
   the second slice up to translation.
3. Pick one line of K in each of the 25 non-horizontal directions. Their union U, together with
   the first two slices, is an almost Kakeya set, so |U| >= 45 (the almost Kakeya minimum,
   k50-k53). Hence K is U plus k = 48 - |U| <= 3 points in slices 2..4.
4. Both routes list every such U in every cell and every way to add k points that gives a full
   line in every horizontal direction. Neither finds a Kakeya set. Details: the docstrings of
   `k67/kak67.py`, `k64/kak64.py` and `k65/route48.py`.

Nothing in steps 1-4 assumes the set is minimal, so the search covers every 48-point set.

## Limits

Computer-assisted, by programs written with AI agents; no human mathematician has checked the
argument or the code, and there is no formal (Lean) proof. The two routes share no search code
but rest on the same reduction (steps 1-3) and ran on the same machine. Step 3 uses the almost
Kakeya minimum 45 from k50-k53, which is itself computer-assisted.

## Next

`k68/` runs the same question at T = 49 (two routes, queued). One empty search at T = 52 would
prove K(5,3) = 53, i.e. that the AlphaEvolve construction is optimal.
