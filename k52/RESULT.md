# k52: a second, independently written program for the F_5^3 question

Made with AI agents working in MV2's name (MV2 of Munim, Inc.). Not checked by a human
mathematician. Code Apache-2.0, text CC BY 4.0.

## Status (2026-12-02, night): both programs have searched every case

**Result (computer-assisted): no almost Kakeya set in F_5^3 has 44 or fewer points, so Dvir's
45-point construction is the smallest possible there.** Two independently written exhaustive
programs, the main program (k50/k51) and indep52.py (k52), have now each searched all 20 cells
of the case list `indep52.cell_sizes(5, 25, 44)` and agree everywhere they were compared:

- the nine cells with smallest slice 6, 7 or 8: 514 orbit representatives, 433 compared one by
  one, 81 (cells (6,6), (6,7), (6,8)) by cell totals (batches i1, p1, g12/g13, h1-h6;
  `STATUS89.md`, `results/status89-v1.json`);
- the eleven cells with smallest slice 3, 4 or 5 ((3,9), (3,10), (4,7)-(4,10), (5,5)-(5,9)):
  79 orbit representatives, compared with the main program's run k50 exact-a-v1 cell by cell
  (batch pa-v1, `results/pa-v1.json`, 2026-12-02 20:56Z, re-checked by
  `test_k52_pa_stored.py`). All eleven cells are equal in admissible second slices and in
  translation classes; total 1432860 / 162623 on both sides; nothing found.

Neither program finds an almost Kakeya set with at most 44 points in any cell. Bukh and Chao's
general lower bound is 39 (arXiv:2108.00074); Dvir's construction (arXiv:0803.2336) has 45.

What this rests on: both programs use the same short reduction to slices (written out and
re-derived in indep52.py's docstring); they were run on the same machine; no human has checked
the code or the reduction; there is no Lean proof.

## Why

k50/k51 searched every case with one program (k50/exact50.py) and found no almost Kakeya set
in F_5^3 with fewer than 45 points. A "no" from one exhaustive search rests on that code being
right. indep52.py is a second program that imports nothing from k50/k51 and makes different
choices at every step (point numbering, orbit computation, enumeration order, canonical form,
completion search); see the docstring of indep52.py. Both programs rest on the same short
reduction (slices S_0..S_4 of F_5^2, the two smallest slices moved to t = 0, 1 by an affine
change of the slice index, the first slice taken up to AGL(2,5), the second up to translation).

## A built-in cross-check that does not depend on shared choices

For a first slice A, the number of admissible second slices B containing 0, and the number of
translation classes of admissible B, are invariant under the affine group (translating A
translates the admissible B; GL maps them bijectively). So, summed over a cell, they must
equal exact50's counts exactly although the two programs pick different representatives and
different canonical slices. The number of orbit representatives is checked against
Burnside's lemma (2, 5, 11, 27, 58, 116 for 3, 4, 5, 6, 7, 8 points).

The same holds orbit by orbit. Each orbit has a key that does not depend on the program (the
smallest bit mask in the orbit, in indep52's numbering); main-program units store their first
slice, which is converted with indep52.main_mask_to_rep and keyed. So per-orbit counts of the
two programs can be compared one by one, and any disagreement is pinned to one orbit.

par53.py runs indep52.run_rep unchanged as parallel work units (cell, orbit). batch54.py runs
whole gate batches and compares every finished unit with the main program's stored units.
locate55.py finds the unchanged program, the main program's units and the earlier reports on
the gate machine and records which file it used and its hashes.

## Runs

| run | what | status |
|---|---|---|
| i1-v1 (gate) | controls; Burnside orbit counts; cells (6,6), (6,7) | done 2026-11-30: everything passed |
| p1-v1 (gate, par53) | cells (6,6), (6,7), (7,7), (6,8), (6,9), (7,8) | done 2026-12-01: all six complete, nothing found; one total check failed on the main side's bookkeeping, explained and checked directly (below) |
| (main) k51 g8-v1 | (6,9) representatives 0-10 re-run as stored per-unit results | done 2026-12-01: all 27 orbits of (6,9) equal one by one |
| g12/g13-v1-k52 (fill) | cell (7,9), 29 + 29 orbits | done 2026-12-01: all 58 equal; **cell (7,9) complete** |
| h1-v1, h2-v1 (gate, batch54) | (8,8) all orbits; (8,9) as far as time allows | done 2026-12-02: **cell (8,8) complete**, (8,9) 27 orbits, all equal |
| h3-v1, h4-v1 (gate, batch54) | (8,9) orbits 14-45; 46-57 and 71-90 | done 2026-12-02: 32 and 24 orbits finished, all equal |
| h5-v1, h6-v1 (gate, locate55) | the (8,9) orbits h1-h4 left | done 2026-12-02 (19:41-19:51Z): 17 and 16 finished, all equal; **cell (8,9) complete** |
| status89-v1 (gate) | cell (8,9) over h1-h6, generated page | done: 116 of 116, totals equal, 0 mismatches, 0 found |
| h7-v1, h8-v1 (gate) | for orbits h5/h6 might leave | stopped at setup as designed: nothing left (not committed) |
| **pa-v1 (gate, par53)** | **the eleven cells with smallest slice 3-5, against k50 exact-a-v1** | **done 2026-12-02 20:56Z (20.5 s wall, 6 workers): all 79 units done, 0 partial, 0 errors, controls passed, all eleven cells equal, nothing found** |

A note on 2026-12-02: the first attempts to run h5-h8 and the status generator ran zero tests
(their gate entries did not list `k52/__init__.py`), so their test files were committed
without having run; see `NOTE-2026-12-02-gate.md`. The h5/h6/status results above come from
the re-runs of 19:41-19:52Z, which did run (280 s and 314 s of wall time). pa-v1 listed
`k52/__init__.py` and wrote a full per-unit report (79 units with timings and worker ids).

## Results

Nine large cells (re-checked by test_k52_results.py and test_k52_status89.py):

| cell | orbits | admissible B | translation classes | main program |
|---|---|---|---|---|
| (6,6) | 27 | 11856 | 1976 | total equal (k50) |
| (6,7) | 27 | 150010 | 21430 | total equal (k50) |
| (6,8) | 27 | 1212192 | 151524 | total equal (k50) |
| (6,9) | 27 | 5630130 | 625570 | all 27 orbits equal one by one (g1 + g8), total equal |
| (7,7) | 58 | 1096207 | 156601 | all 58 orbits equal one by one, total equal |
| (7,8) | 58 | 6476288 | 809536 | all 58 orbits equal one by one, total equal |
| (7,9) | 58 | 22556160 | 2506240 | all 58 orbits equal one by one (g2 + g4 + g5), total equal |
| (8,8) | 116 | 21939440 | 2742430 | all 116 orbits equal one by one (g2 + g3 + g5 + g6), total equal |
| (8,9) | 116 | 62589159 | 6954351 | all 116 orbits equal one by one (g6-g13), total equal |
| **all nine** | **514** | **121661442** | **13969658** | **433 orbits one by one, 3 cells by totals** |

Eleven small cells (pa-v1 against k50 exact-a-v1; re-checked by test_k52_pa_stored.py):

| cell | orbits | admissible B | translation classes | main program |
|---|---|---|---|---|
| (3,9) | 2 | 0 | 0 | equal |
| (3,10) | 2 | 1256 | 132 | equal |
| (4,7) | 5 | 7 | 1 | equal |
| (4,8) | 5 | 288 | 36 | equal |
| (4,9) | 5 | 10827 | 1203 | equal |
| (4,10) | 5 | 157890 | 15817 | equal |
| (5,5) | 11 | 631 | 135 | equal |
| (5,6) | 11 | 7650 | 1275 | equal |
| (5,7) | 11 | 47404 | 6772 | equal |
| (5,8) | 11 | 226888 | 28361 | equal |
| (5,9) | 11 | 980019 | 108891 | equal |
| **all eleven** | **79** | **1432860** | **162623** | **all eleven cells equal** |

By smallest slice: 3 points 1256 / 132; 4 points 169012 / 17057; 5 points 1262592 / 145434.

**All 20 cells: 593 orbit representatives, 123094302 admissible second slices, 14132281
translation classes; 0 sets with at most 44 points from either program.**

- **The one failed check, cell (6,9) total, and how it was settled.** The p1 gate script
  compared p1's (6,9) total with the main program's stored total (k50 exact-b, representatives
  0-10, plus k51 g1, 11-26): 5716295 / 636735 against p1's 5630130 / 625570. The cause was in
  how the main total was put together: k50's exact-b run hit its time limit inside
  representative 11 and kept that unit's partial counts while "reps_done" stayed 11; g1 later
  ran representative 11 in full. **Direct check (k51 g8):** the main program re-ran
  representatives 0-10 as stored per-unit results; each equals p1's count for its orbit, their
  sum is 2643471 / 293719, and k50's stored total exceeds it by exactly 86165 / 11165, a partial
  count of representative 11. Neither program's "no set found" depended on this.

## Predictions and grades

Earlier predictions (i1, p1, g12/g13 fill, h1-h6) and their grades are in the previous
versions of this file (git history).

pa-v1 (written 2026-12-02 before it ran):
- every unit finishes inside the window: 85%. **Held** (79 of 79, 20.5 s).
- orbit counts 2 / 5 / 11 equal Burnside and the main program: 97%. **Held.**
- all eleven cells equal the main program's counts: 93%. **Held.**
- nothing found: 98%. **Held.**
- wall time under 200 s: 60%. **Held** (20.5 s).
- "the gate entry runs for more than 30 s": 80%. **Missed on the threshold** (ledger gap 28 s;
  the search itself took 20.5 s, much faster than the main program's 124.8 s; the per-unit
  report shows it really ran).

## Plan

Open questions this leaves: whether the 45-point almost Kakeya sets in F_5^3 are unique up to
symmetry; the exact size of the smallest (ordinary) Kakeya set in F_5^3, which this result
lifts to at least 45; and whether Dvir's construction is optimal in F_p^3 for every odd prime p.
