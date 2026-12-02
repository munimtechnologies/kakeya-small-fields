# k52: a second, independently written program for the F_5^3 question

Made with AI agents working in MV2's name (MV2 of Munim, Inc.). Not checked by a human
mathematician. Code Apache-2.0, text CC BY 4.0.

## Status (2026-12-02, evening)

**Cell (8,9), the last and largest of the nine cells with smallest slice 6, 7 or 8, is now
covered by both programs, orbit by orbit, with equal counts and nothing found** (batches h1-h6;
generated page `STATUS89.md`, data `results/status89-v1.json`, re-checked by
`test_k52_status89.py`). So the two independently written exhaustive programs agree on all
nine cells (6,6)-(6,9), (7,7)-(7,9), (8,8), (8,9): 514 orbit representatives, 433 of them
compared one by one and the other 81 (cells (6,6), (6,7), (6,8)) by cell totals.

**One part is still single-program:** the eleven cells whose smallest slice has 3, 4 or 5
points ((3,9), (3,10), (4,7)-(4,10), (5,5)-(5,9); k50 run exact-a-v1, 124.8 s, nothing found)
were searched only by the main program. They are small (about 1.4 million admissible second
slices in all), and the independent program is being run on them now (batch pa-v1,
`test_k52_pa.py`, which also checks that these eleven cells plus the nine above are exactly the
complete case list `indep52.cell_sizes(5, 25, 44)`). Until pa-v1 is in, we say: the main
program finds no almost Kakeya set in F_5^3 with at most 44 points, and the independent
program confirms this on every case with smallest slice at least 6. Dvir's 45 is called the
minimum, as a computer-assisted result, only after pa-v1 agrees.

## Why

k50/k51 searched every case with one program (k50/exact50.py) and found no almost Kakeya set
in F_5^3 with fewer than 45 points; if that is right, Dvir's construction is optimal there
(Bukh and Chao's lower bound is 39; arXiv:2108.00074). A "no" from one exhaustive search rests
on that code being right. indep52.py is a second program that imports nothing from k50/k51 and
makes different choices at every step (point numbering, orbit computation, enumeration order,
canonical form, completion search); see the docstring of indep52.py. Both programs rest on the
same short reduction (slices S_0..S_4 of F_5^2, the two smallest slices moved to t = 0, 1 by an
affine change of the slice index, the first slice taken up to AGL(2,5), the second up to
translation); indep52.py re-derives it in its docstring.

## A built-in cross-check that does not depend on shared choices

For a first slice A, the number of admissible second slices B containing 0, and the number of
translation classes of admissible B, are invariant under the affine group (translating A
translates the admissible B; GL maps them bijectively). So, summed over a cell, they must
equal exact50's counts exactly although the two programs pick different representatives and
different canonical slices. The number of orbit representatives is checked against
Burnside's lemma (27, 58, 116 for 6, 7, 8 points).

The same holds orbit by orbit. Each orbit has a key that does not depend on the program (the
smallest bit mask in the orbit, in indep52's numbering); main-program units store their first
slice, which is converted with indep52.main_mask_to_rep and keyed. So per-orbit counts of the
two programs can be compared one by one, and any disagreement is pinned to one orbit.

par53.py runs indep52.run_rep unchanged as parallel work units (cell, orbit). fill53.py runs
par53 in the time a k51 gate batch leaves over. batch54.py runs whole gate batches and compares
every finished unit with the main program's stored units; from h1 on, every finished unit's
orbit must also be found among the main program's stored orbits of that cell. locate55.py
(h5, h6 and the status page) finds the unchanged program, the main program's units and the
earlier reports on the gate machine and records which file it used and its hashes; locate56.py
wraps it for h7/h8 and the status generator.

## Runs

| run | what | status |
|---|---|---|
| i1-v1 (gate) | controls; Burnside orbit counts; cells (6,6), (6,7) | done 2026-11-30: everything passed |
| p1-v1 (gate, par53) | cells (6,6), (6,7), (7,7), (6,8), (6,9), (7,8) | done 2026-12-01: all six complete, nothing found; one total check failed on the main side's bookkeeping, explained and checked directly (below) |
| (main) k51 g8-v1 | (6,9) representatives 0-10 re-run as stored per-unit results | done 2026-12-01: all 27 orbits of (6,9) equal one by one |
| g12/g13-v1-k52 (fill) | cell (7,9), 29 + 29 orbits | done 2026-12-01: all 58 equal; **cell (7,9) complete** |
| h1-v1, h2-v1 (gate, batch54) | (8,8) all orbits; (8,9) as far as time allows | done 2026-12-02: **cell (8,8) complete**, (8,9) 27 orbits, all equal |
| h3-v1, h4-v1 (gate, batch54) | (8,9) orbits 14-45; 46-57 and 71-90 | done 2026-12-02: 32 and 24 orbits finished (h4: 6 cut off, 2 not started), all equal |
| h5-v1, h6-v1 (gate, locate55) | the (8,9) orbits h1-h4 left, alternately | done 2026-12-02 (19:41-19:51Z): 17 and 16 finished, nothing cut off, all equal; **cell (8,9) complete** |
| status89-v1 (gate) | cell (8,9) over h1-h6, generated page | done: 116 of 116, totals equal, 0 mismatches, 0 found |
| h7-v1, h8-v1 (gate) | for orbits h5/h6 might leave | stopped at setup as designed: "nothing left to run in cell (8,9) after h1-h6" (not committed) |
| pa-v1 (gate, par53) | the eleven cells with smallest slice 3-5, against k50 exact-a-v1 | filed 2026-12-02 |

A note on 2026-12-02: the first attempts to run h5-h8 and the status generator ran zero tests
(their gate entries did not list `k52/__init__.py`), so their test files were committed
without having run; see `NOTE-2026-12-02-gate.md`. The h5/h6/status results above come from
the re-runs of 19:41-19:52Z, which did run (280 s and 314 s of wall time).

## Results (re-checked by test_k52_results.py and test_k52_status89.py)

- **i1-v1**: controls at their proved minima (F_3^3: none with 11 points, 12 found and
  line-checked; F_5^2: none with 14, 15 found); AGL(2,5) has 12000 maps; Burnside gives 27 / 58
  / 116 orbits on 6- / 7- / 8-point subsets, and indep52's own enumeration finds exactly those.
- **p1-v1, g12/g13 fill, h1/h2**: as reported before (cells (6,6)-(7,9) and (8,8) complete,
  every compared orbit equal, nothing found).
- **h3-v1** (478.1 s) and **h4-v1** (506.9 s): controls passed, no errors; 32 and 24 (8,9)
  orbits finished, every one equal to the main program's counts for its orbit.
- **h5-v1** (280.0 s) and **h6-v1** (313.8 s): controls passed, no errors, nothing cut off; 17
  and 16 orbits finished, every one equal.
- **Cell (8,9) over h1-h6** (STATUS89.md): 116 of 116 orbits finished, 116 distinct orbit
  keys, independent sum **62589159 admissible second slices / 6954351 translation classes,
  equal to the main program's cell total**; 0 mismatches, 0 unmatched orbits, 0 disagreeing
  duplicates, 0 sets with at most 44 points.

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
| **all nine** | **514** | **121661442** | **13969658** | **433 orbits one by one, 3 cells by totals; nothing found by either program** |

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

Earlier predictions (i1, p1, g12/g13 fill, h1/h2) and their grades are unchanged from the
previous version of this file (git history): all held except "at least 15 (8,9) orbits per
batch" in h1/h2 (14 and 13).

h3/h4 (written 2026-12-02 before they ran):
- Both pools start, controls pass, each entry inside the gate's 600 s: 90%. **Held.**
- h3 finishes at least 24 of its 32 orbits: 70%. **Held** (32). All 32: 30%. **Held.**
- h4 at least 24: 70%. **Held** (exactly 24). All 32: 30%. **Missed.**
- Together at least 50 orbits: 65%. **Held** (56).
- Every finished orbit equal to the main program and found among its 116: 95%. **Held.**
- Nothing with at most 44 points: 95%. **Held.**

h5/h6 (written in their tests before they first ran): each finishes every orbit of its plan:
70%. **Held** (17 of 17, 16 of 16). No orbit mismatches: 97%. **Held.** Nothing found: 97%.
**Held.** "h5 takes more than 300 s": 50%. **Missed** (280 s; these orbits were cheaper).

pa-v1 (written 2026-12-02 before it runs): every unit finishes inside the window: 85%; all
eleven cells equal the main program's counts: 93%; nothing found: 98%.

## Plan

Commit pa-v1's report with a stored check. If all eleven cells agree, both programs have
searched every case, and the result is stated as: no almost Kakeya set in F_5^3 has at most
44 points, so Dvir's 45-point construction is the smallest (computer-assisted, two
independently written programs, not checked by a human mathematician).
