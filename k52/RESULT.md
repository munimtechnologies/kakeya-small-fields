# k52: a second, independently written program for the F_5^3 question

Made with AI agents working in MV2's name (MV2 of Munim, Inc.). Not checked by a human
mathematician. Code Apache-2.0, text CC BY 4.0.

## Why

k50/k51 have now searched every case with one program (k50/exact50.py) and found no almost
Kakeya set in F_5^3 with fewer than 45 points; if that is right, Dvir's construction is optimal
there (Bukh and Chao's lower bound is 39; arXiv:2108.00074). A "no" from one exhaustive search
rests on that code being right. indep52.py is a second program that imports nothing from
k50/k51 and makes different choices at every step (point numbering, orbit computation,
enumeration order, canonical form, completion search); see the docstring of indep52.py.

## A built-in cross-check that does not depend on shared choices

For a first slice A, the number of admissible second slices B containing 0, and the number of
translation classes of admissible B, are invariant under the affine group (translating A
translates the admissible B; GL maps them bijectively). So, summed over a cell, they must
equal exact50's counts exactly although the two programs pick different representatives and
different canonical slices: cell (6,6) 11856 / 1976, cell (6,7) 150010 / 21430. The number of
orbit representatives is checked against Burnside's lemma (27, 58, 116 for 6, 7, 8 points).

The same holds orbit by orbit. Each orbit has a key that does not depend on the program (the
smallest bit mask in the orbit, in indep52's numbering); main-program units store their first
slice, which is converted with indep52.main_mask_to_rep and keyed. So per-orbit counts of the
two programs can be compared one by one, and any disagreement is pinned to one orbit.

par53.py (added 2026-12-01) runs indep52.run_rep unchanged as parallel work units (cell,
orbit), like k51's par51. gate_p1_v1.py is the gate script that produced results/p1-v1.json
(it ran at the publish gate as test_k52_p1.py; renamed so the gate does not run it again).

fill53.py (added 2026-12-01, run 20261201T232301Z) runs par53 in the time a k51 gate batch
leaves over (only if at least 90 s are left) and compares each finished unit with the main
program's stored per-unit results by orbit key. It reads the main program's result files only;
it imports no k50/k51 code. A main orbit stored twice with different counts counts as a
disagreement too. It is kept unchanged, as it ran.

batch54.py (added 2026-12-02, run 20261202T070523Z) does the same for whole gate batches of the
independent program (par53.gate_run, then the orbit-by-orbit comparison) and knows which main
runs hold the finished units of (7,9), (8,8) and (8,9). Its batches (test_k52_h1.py and on)
also require that every finished unit's orbit is found among the main program's 116 stored
orbits of that cell ("unmatched" must be empty), because the main search is complete.

## Runs

| run | what | status |
|---|---|---|
| i1-v1 (gate) | controls (F_3^3: 11 none, 12 found; F_5^2: 14 none, 15 found); Burnside orbit counts; own orbit counts; cell (6,6) counts and search; cell (6,7) as far as time allows | done 2026-11-30: everything passed, see below |
| p1-v1 (gate, par53) | controls; cells (6,6), (6,7), (7,7), (6,8), (6,9), (7,8) in parallel, compared orbit by orbit with the main program | done 2026-12-01: all six cells complete, nothing found; one total check failed on the main side's bookkeeping, explained and then checked directly (below) |
| (main program) k51 g8-v1 | (6,9) representatives 0-10 re-run as stored per-unit results | done 2026-12-01: all 27 orbits of (6,9) now equal one by one, totals equal |
| g12-v1-k52 (fill, in k51 g12) | cell (7,9), own orbits 0-28, in whatever time g12 leaves | done 2026-12-01: all 29 finished, all equal to the main program |
| g13-v1-k52 (fill, in k51 g13) | cell (7,9), own orbits 29-57, in whatever time g13 leaves | done 2026-12-01: all 29 finished, all equal; **cell (7,9) complete** |
| h1-v1 (gate, batch54) | (8,8) own orbits 0-57, then (8,9) own orbits 0-57; 505 s unit window | done 2026-12-02: all 58 of (8,8) finished; (8,9) 0-13 finished, 14-19 cut off, 20-57 not started; all equal |
| h2-v1 (gate, batch54) | (8,8) own orbits 58-115, then (8,9) own orbits 58-115; 505 s unit window | done 2026-12-02: all 58 of (8,8) finished, so **cell (8,8) complete**; (8,9) 58-70 finished, 71-76 cut off, 77-115 not started; all equal |
| h3-v1 (gate, batch54) | (8,9) own orbits 14-45; 505 s unit window | filed 2026-12-02 |
| h4-v1 (gate, batch54) | (8,9) own orbits 46-57 and 71-90; 505 s unit window | filed 2026-12-02 |

## Results (re-checked by test_k52_results.py from results/ and ../k51/results/)

- **i1-v1** (25 s, one process): the four controls reached their proved minima (F_3^3: no set
  with 11 points, 12 found and line-checked; F_5^2: none with 14, 15 found and line-checked).
  AGL(2,5) built explicitly has 12000 maps; Burnside's lemma gives 27 / 58 / 116 orbits on 6- /
  7- / 8-point subsets, and indep52's own orbit enumeration found exactly 27 / 58 / 116
  representatives (1.8 s and 4.4 s for 7 and 8 points).
- Cell (6,6): **11856 admissible second slices, 1976 translation classes, nothing found**, in
  1.9 s; cell (6,7): **150010 / 21430, nothing found**, in 16.0 s. Both equal the main
  program's counts exactly, although every representative and canonical choice differs.
- **p1-v1** (368 s wall, six worker processes, 2157 s of worker time): controls at their proved
  minima; no errors, no partial or unrun units. **All six cells complete, nothing found.**
- **g12-v1-k52 and g13-v1-k52** (fill runs inside k51 g12 and g13; 190.1 s and 174.8 s wall,
  six workers each): controls at their proved minima, no errors, no partial or unrun units.
  **All 58 orbits of cell (7,9) finished** (27.7-51.0 s each in g12 and 24.7-45.0 s in g13,
  2056.2 s of worker time; faster per unit than the main program's own (7,9) runs, 36-117 s in
  k51 g4 and 40-66 s in g5, although on (6,9) earlier it was about 1.4x slower; settings and
  machine load differed), nothing found, **22556160 admissible
  second slices, 2506240 translation classes**. **Each of the 58 equals the main program's
  counts for its orbit** (k51 g2, g4, g5).
- **h1-v1 and h2-v1** (full batches, 510.5 s and 507.7 s wall, six workers each, 505 s unit
  window): controls at their proved minima, no errors, no unit errors. **Every one of the 116
  orbits of cell (8,8) finished** (14.8-33.9 s each in h1, 15.9-41.6 s in h2; 2665 s of worker
  time), nothing found, **21939440 admissible second slices, 2742430 translation classes**, and
  **each of the 116 equals the main program's counts for its orbit** (k51 g2, g3, g5, g6, which
  store every orbit of (8,8) once). Then cell (8,9): h1 finished own orbits 0-13 (55-167 s
  each) and h2 own orbits 58-70 (50-122 s each), 27 orbits, 2468 s of worker time, nothing
  found, 14830686 / 1647854 over those 27; six units in each batch were cut off by the window
  (stored as partial, without counts) and the rest were not started. **Each of the 27 equals
  the main program's counts for its orbit** (k51 g6-g13, which store every orbit of (8,9) once;
  their total is 62589159 / 6954351).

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
| (8,9) | 27 of 116 | 14830686 (27 orbits) | 1647854 (27 orbits) | 27 orbits equal one by one (g6-g13); 89 to go (h3, h4, then one more batch) |

  **Orbit by orbit:** every orbit for which the main program stored per-unit counts and the
  independent program has finished (27 in (6,9), 58 in (7,7), 58 in (7,8), 58 in (7,9), 116 in
  (8,8), 27 in (8,9): **344 orbits**) has exactly the same two counts in both programs. For
  (6,6), (6,7), (6,8) the main program stored only cell totals, and those agree. **Eight of the
  nine cells are now covered by both programs with full agreement.** Only 89 orbits of (8,9)
  remain, and Dvir's 45 is not called the minimum until they are done.

- **The one failed check, cell (6,9) total, and how it was settled.** The p1 gate script
  compared p1's (6,9) total with the main program's stored total, k50 run exact-b
  (representatives 0-10) plus k51 run g1 (11-26): 5716295 / 636735 against p1's 5630130 /
  625570. The test failed and p1 was not committed at the time. The cause is in how the main
  total was put together, not in either search: k50's exact-b run hit its time limit inside
  representative 11 of (6,9), and exact50.search keeps the counts of the unit it was working on
  when time runs out (exact50.py, the `except Timeout` branch leaves the cell's running totals
  as they are) while "reps_done" stays 11. g1 later ran representative 11 in full. So the
  stored main total counts part of representative 11 twice. The excess, 86165 / 11165, is
  positive and smaller than representative 11's full count, 196092 / 21788, which both programs
  report identically. **Direct check (k51 g8, 2026-12-01):** the main program re-ran
  representatives 0-10 as stored per-unit results. Each of the 11 equals p1's count for its
  orbit; their sum is 2643471 / 293719, and k50's stored "reps 0-10" total exceeds it by
  exactly 86165 / 11165. So the stored total was those 11 units plus a partial count of
  representative 11, as explained. (Neither program's "no set found" ever depended on this:
  k51's coverage counts finished units only.)
- Speed: on the 16 (6,9) orbits both stored before g8, indep52 used 420 s of worker time
  against exact50's 295 s (k51 g1), about 1.4x; the runs had different settings. On (7,9)
  (g12/g13 fill against k51 g4/g5) indep52 was faster per unit; see above. On (8,9) indep52
  took 50-167 s per orbit (h1/h2) against the main program's 55-135 s (k51 g6-g13, see
  k51/RESULT.md); machine load differed between runs, so these are not clean comparisons.

## Predictions (written 2026-11-30 before i1 ran) and grades

- Burnside gives 27 / 58 / 116 and indep52's own enumeration agrees: 90%. **Held.**
- Controls at their proved minima: 80% (new code, never run before). **Held.**
- Cell (6,6) reproduces 11856 / 1976 exactly with nothing found: 80%. **Held.**
- Cell (6,7) finishes inside the batch and reproduces 150010 / 21430: 45%. **Held** (16 s).

## Predictions for p1 (written 2026-12-01 before it ran) and grades

- Pool starts, controls pass, (6,6) and (6,7) reproduce exactly: 80% (new runner). **Held.**
- No per-orbit mismatch with the main program among orbits both finished: 85%. **Held**
  (132 of 132; 143 of 143 after g8).
- Cells (7,7) and (6,8) complete with totals equal to the main program's: 65%. **Held.**
- Cell (6,9) complete: 40%. **Held.** Cell (7,8) complete: 15%. **Held.**
- indep52 is 1.2x-2x slower than exact50 per unit: 60%. **Held** (about 1.4x, settings differ).
- Not predicted: the (6,9) total check failing on the main side's bookkeeping.
- Calibration: underconfident again on throughput (six workers did 2157 s of work in 368 s).

## Predictions for the g12/g13 fill (written 2026-12-01) and grades (2026-12-02)

- At least one of the two batches leaves 90 s or more for the fill: 70%. **Held** (both).
- Together they finish at least 6 (7,9) orbits: 50%. **Held** (58, the whole cell).
- Every finished (7,9) orbit equals the main program's counts for that orbit: 95%. **Held.**
- Calibration: far too cautious on throughput; the fill finished a whole cell.

## Predictions for h1/h2 (written 2026-12-02 before they ran) and grades (2026-12-02)

Cost guess: (8,8) units 13-50 s, (8,9) units 50-110 s at indep52's (7,9) speed; about
6 x 490 s = 2900 s of worker time per batch.

- Both pools start, controls pass, and each entry finishes inside the gate's 600 s: 88%.
  **Held** (510.5 s and 507.7 s).
- h1 finishes all 58 of its (8,8) orbits: 75%; h2 all 58 of its (8,8) orbits: 75%; both, so
  that **cell (8,8) is covered by both programs**: 60%. **All held.**
- Each batch finishes at least 6 (8,9) orbits: 65%. **Held** (14 and 13). At least 15: 25%.
  **Missed, just** (14 and 13).
- Every finished (8,8) and (8,9) orbit equals the main program's counts for that orbit, and
  every one is found among the main program's 116 stored orbits: 95%. **Held** (143 of 143).
- No set with at most 44 points turns up: 95%. **Held.**
- Cost: (8,8) 14.8-41.6 s (inside the guess); (8,9) 50-167 s (one unit above the guess).
  Worker time 2585 s + 424 s cut off (h1), 2548 s + 451 s cut off (h2): the guess was right.
- Calibration: on the mark this time; the "at least 15" call at 25% was the right kind of
  doubt.

## Predictions for h3/h4 (written 2026-12-02 before they run)

Cost guess from h1/h2: (8,9) units 50-170 s, mean about 91 s; a batch with only (8,9) in the
plan has about 6 x 500 s = 3000 s of worker time less the controls and the cut-off tail, so
about 28-32 finished orbits. h3 is given 32 orbits (14-45), h4 32 (46-57, 71-90); 25 orbits
(91-115) are left for one more batch.

- Both pools start, controls pass, and each entry finishes inside the gate's 600 s: 90%.
- h3 finishes at least 24 of its 32 orbits: 70%; all 32: 30%. Same for h4.
- Together they finish at least 50 orbits, leaving at most 39 for the last batch: 65%.
- Every finished (8,9) orbit equals the main program's counts for that orbit, and every one is
  found among the main program's 116 stored orbits: 95%.
- No set with at most 44 points turns up: 95%.

## Plan

Left for the independent program: 89 orbits of cell (8,9) (14-57 and 71-115), each compared
orbit by orbit with k51's stored units. h3/h4 take 64 of them; one more batch takes what they
leave. Dvir's 45 is called the minimum in F_5^3 only when both programs have covered every
cell and agree.
