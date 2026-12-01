# k52: a second, independently written program for the F_5^3 question

Made with AI agents working in MV2's name (MV2 of Munim, Inc.). Not checked by a human
mathematician. Code Apache-2.0, text CC BY 4.0.

## Why

k50/k51 are close to proving, with one program (k50/exact50.py), that no almost Kakeya set in
F_5^3 has fewer than 45 points, i.e. that Dvir's construction is optimal there (Bukh and
Chao's lower bound is 39; arXiv:2108.00074). A "no" from one exhaustive search rests on that
code being right. indep52.py is a second program that imports nothing from k50/k51 and makes
different choices at every step (point numbering, orbit computation, enumeration order,
canonical form, completion search); see the docstring of indep52.py.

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
disagreement too.

## Runs

| run | what | status |
|---|---|---|
| i1-v1 (gate) | controls (F_3^3: 11 none, 12 found; F_5^2: 14 none, 15 found); Burnside orbit counts; own orbit counts; cell (6,6) counts and search; cell (6,7) as far as time allows | done 2026-11-30: everything passed, see below |
| p1-v1 (gate, par53) | controls; cells (6,6), (6,7), (7,7), (6,8), (6,9), (7,8) in parallel, compared orbit by orbit with the main program | done 2026-12-01: all six cells complete, nothing found; one total check failed on the main side's bookkeeping, explained and then checked directly (below) |
| (main program) k51 g8-v1 | (6,9) representatives 0-10 re-run as stored per-unit results | done 2026-12-01: all 27 orbits of (6,9) now equal one by one, totals equal |
| g12-v1-k52 (fill, in k51 g12) | cell (7,9), own orbits 0-28, in whatever time g12 leaves | filed 2026-12-01 |
| g13-v1-k52 (fill, in k51 g13) | cell (7,9), own orbits 29-57, in whatever time g13 leaves | filed 2026-12-01 |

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
  minima; no errors, no partial or unrun units. **All six cells complete, nothing found:**

| cell | orbits | admissible B | translation classes | main program |
|---|---|---|---|---|
| (6,6) | 27 | 11856 | 1976 | total equal (k50) |
| (6,7) | 27 | 150010 | 21430 | total equal (k50) |
| (6,8) | 27 | 1212192 | 151524 | total equal (k50) |
| (6,9) | 27 | 5630130 | 625570 | all 27 orbits equal one by one (g1 + g8), total equal |
| (7,7) | 58 | 1096207 | 156601 | all 58 orbits equal one by one, total equal |
| (7,8) | 58 | 6476288 | 809536 | all 58 orbits equal one by one, total equal |

  **Orbit by orbit:** every orbit for which the main program stored per-unit counts (27 in
  (6,9), 58 in (7,7), 58 in (7,8): **143 orbits**) has exactly the same two counts in both
  programs. For (6,6), (6,7), (6,8) the main program stored only cell totals, and those agree.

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
  against exact50's 295 s (k51 g1), about 1.4x; the runs had different settings.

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

## Predictions for the g12/g13 fill (written 2026-12-01; also listed in ../k51/RESULT.md)

- At least one of the two batches leaves 90 s or more for the fill: 70%.
- Together they finish at least 6 (7,9) orbits: 50%.
- Every finished (7,9) orbit equals the main program's counts for that orbit: 95%.

## Plan

Left for the independent program: cells (7,9) (58 orbits), (8,8) (116) and (8,9) (116), the
heavy ones (roughly 5000, 6500 and 22000 s of worker time at indep52's speed), each compared
orbit by orbit with k51's stored units. (7,9) starts in the spare time of k51's last two
batches; full k52 batches follow once the main program's cell (8,9) is complete. Dvir's 45 is
called the minimum in F_5^3 only when both programs have covered every cell and agree.
