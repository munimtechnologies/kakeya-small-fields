# k51: finishing the exact search in F_5^3 (is Dvir's 45 the minimum?)

Made with AI agents working in MV2's name (MV2 of Munim, Inc.). Not checked by a human
mathematician. Code Apache-2.0, text CC BY 4.0.

## Status (2026-12-02): the main program's search is complete

**One program (k50/exact50.py, run by k50 and k51) has now searched every case and found no
almost Kakeya set in F_5^3 with at most 44 points.** Dvir's construction has 45 points and
Bukh and Chao's lower bound is 39 (arXiv:2108.00074), so if this search is right, the minimum
is 45. We do not call it the minimum yet: a second, independently written program
(../k52/indep52.py) must agree first. It agrees, orbit by orbit, on 7 of the 9 cells; cells
(8,8) and (8,9) are being re-run by it (see ../k52/RESULT.md).

## Where k50 left it

k50 (../k50/RESULT.md) proved with a complete exact search that an almost Kakeya set in
F_5^3 with at most 44 points cannot have a slice with at most 5 points. Left: smallest slice
a = 6 (cell (6,9), representatives 11-26), a = 7 (cells (7,7), (7,8), (7,9)) and a = 8 (cells
(8,8), (8,9)), where a cell is (smallest slice, second smallest slice) with a + 4b <= 44.
A smallest slice of 9 or more is impossible: 9 + 4 * 9 = 45 > 44.

## Method

driver51.py runs exactly the inner loop of k50/exact50.py (same functions, unchanged file,
SHA-256 recorded in every output) as work units (a, b, i): the i-th AGL(2,5)-orbit
representative of a-point first slices, every admissible second slice of b points, and the
exact branch and bound for the other three slices, with the target 44 held fixed. Every set
found is re-built point by point and line-checked. Units are independent, so they can be run
at the publish gate in timed batches, in a sealed container, or by parallel workers, and
merged.

par51.py (added 2026-11-30) runs the same units in worker processes at lowered CPU priority.
The parent computes the representatives once and sends each worker the representative's bit
mask; every parallel batch also re-runs all 27 units of cell (6,6) and must reproduce k50's
counts (11856 B-sets, 1976 canonical) exactly.

par52.py (added 2026-11-30, run 20261130T202446Z) can cut one unit into K sub-units for the
heaviest cell (8,9): every sub-unit walks the same enumeration and counts every second slice,
but runs the slow completion step only on the canonical slices whose position is k mod K. A
unit counts as finished only if all K sub-units finished, report identical totals, and their
shares add up to the canonical count. Each par52 batch re-runs cell (6,6) cut into K = 2 and
must again reproduce 11856 / 1976.

From g12 on, a batch whose main units finish early hands the rest of its window to the
independent program (../k52/fill53.py), which runs its own units and compares them orbit by
orbit with this program's stored results. That part imports nothing from k50/k51.

| run | what | status |
|---|---|---|
| g1-v1 (gate) | controls; reproduce k50's counts for cells (6,6), (6,7) exactly; (6,9) reps 11-26; then (7,7) | done: all passed, (6,9) and (7,7) complete, nothing found |
| g2-v1 (gate) | timed cost probes of (7,8), (7,9), (8,8), (8,9), spread representatives | done: 15 units finished, nothing found |
| g3-v1 (gate, parallel) | (6,6) reproduction; (7,8) 48 remaining reps; (8,8) 111 remaining reps | done: (6,6) reproduced, **(7,8) complete**, (8,8) 43 more units, nothing found |
| g4-v1 (gate, parallel) | (6,6) reproduction; (7,9) reps 1-57; (8,9) from rep 0 | done: (6,6) reproduced, (7,9) 40 more units, (8,9) not reached, nothing found |
| g5-v1 (gate, parallel) | (6,6) reproduction; (7,9) reps 41-57; (8,8) reps 47-77 | done: (6,6) reproduced, **(7,9) complete**, (8,8) 31 more units, nothing found |
| g6-v1 (gate, par52) | (6,6) split K = 2; (8,9) rep 0 split K = 6; (8,8) reps 79-115 | done: (6,6) reproduced with K = 2, **(8,8) complete**, (8,9) rep 0 finished, all sub-unit checks passed, nothing found |
| g7-v1 (gate, par52) | (6,6) split K = 2; (8,9) reps 1-40 as whole units | done: (6,6) reproduced, 14 more (8,9) units, nothing found |
| g8-v1 (gate, par52) | (6,6) split K = 2; (6,9) reps 0-10 per unit (for the orbit-by-orbit check with k52); (8,9) reps 14-16, 18-40 | done: (6,9) 0-10 all equal to the independent program orbit by orbit, 16 more (8,9) units, nothing found |
| g9-v1 (gate, par52) | (6,6) split K = 2; (8,9) reps 41-80 | done: 17 more (8,9) units, nothing found |
| g10-v1 (gate, par52) | (6,6) split K = 2; (8,9) reps 31-40, 58-87; 520 s window | done: 23 more (8,9) units, nothing found |
| g11-v1 (gate, par52) | (6,6) split K = 2; (8,9) reps 88-115; 520 s window | done: 20 more (8,9) units, nothing found |
| g12-v1 (gate, par52 + k52 fill) | (6,6) split K = 2; (8,9) reps 71-83; 490 s main window; then k52 on (7,9) orbits 0-28 | done: all 13 units finished, nothing found; k52 finished all 29 of its (7,9) orbits, all equal to this program's |
| g13-v1 (gate, par52 + k52 fill) | (6,6) split K = 2; (8,9) reps 84-87, 108-115; 490 s main window; then k52 on (7,9) orbits 29-57 | done: all 12 units finished, **(8,9) complete, so the main search is complete**, nothing found; k52 finished its other 29 (7,9) orbits, all equal |
| full (compete lane) | all nine cells, 4 workers | filed 2026-11-30, never started; no longer needed |

A cell is finished when the union of finished units (any run) covers every representative.
Before Dvir's 45 is called the minimum, a second, independently written program must agree;
that program is k52/indep52.py (see ../k52/RESULT.md).

## Results (graded 2026-12-02; re-checked by test_k51_results.py from results/)

- **g1-v1** (464 s): controls at their proved minima; k50's counts reproduced exactly
  ((6,6): 11856 / 1976, (6,7): 150010 / 21430, no set). Cell (6,9) representatives 11-26
  finished (10-50 s each), so with k50's 0-10 **cell (6,9) is complete**. All 58
  representatives of **cell (7,7) finished** (1-4 s each). Nothing found.
- **g2-v1** (450 s): (7,8) 10 of 58 representatives (5.5-14 s each); (7,9) 1 of 58 (67 s);
  (8,8) 5 of 116 (18-45 s); (8,9) representative 0 still running after 100 s (2.5 million
  nodes). Nothing found.
- **g3-v1** (466 s, 6 worker processes): (6,6) reproduced exactly. (7,8) representatives
  1-16, 20-35, 39-54 finished, so with g2 **cell (7,8) is complete**. (8,8) representatives 2-38
  and 41-46 finished; 47-52 were cut off (partial, not counted). Nothing found.
- **g4-v1** (465 s, 6 workers): (6,6) reproduced exactly. (7,9) representatives 1-40 finished
  (36-117 s each); 41-45 partial; (8,9) never started. Nothing found.
- **g5-v1** (356 s, 6 workers, pool up in 0.21 s): controls passed, (6,6) reproduced exactly.
  All 17 units of (7,9) representatives 41-57 finished (40-66 s each), so with g2 and g4
  **cell (7,9) is complete**. All 31 units of (8,8) representatives 47-77 finished (23-67 s).
  No partial units, no errors. Nothing found.
- **g6-v1** (326 s, 6 workers, par52): controls passed; cell (6,6) cut into K = 2 sub-units per
  unit reproduced 11856 / 1976 exactly. All 37 units of (8,8) representatives 79-115 finished
  (24-64 s), so with g2, g3 and g5 **cell (8,8) is complete**. (8,9) representative 0, cut into
  6 sub-units, finished: all six reported the same totals (612180 admissible second slices,
  68020 canonical), their shares (11337 each) add up to 68020, 3,030,385 search nodes, 47-62 s
  per sub-unit (323 s of worker time). No inconsistent unit. Nothing found.
- **g7-v1** (400 s, 6 workers, par52, pool up in 0.25 s): controls passed; (6,6) cut into K = 2
  reproduced 11856 / 1976. (8,9) representatives **1-13 and 17 finished** (14 units, 103-226 s
  each, mean 135 s, 1896.7 s of worker time; 535410-576153 admissible second slices and
  59490-64017 canonical per unit). Representatives 14, 15, 16, 18, 19, 20 were cut off at the
  deadline (partial, not counted); 21-40 never started. No errors, no inconsistent unit.
  Nothing found.
- **g8-v1** (460.5 s, 6 workers, par52, pool up in 0.42 s): controls passed; (6,6) cut into
  K = 2 reproduced 11856 / 1976. **Cell (6,9) representatives 0-10 finished as stored
  per-unit results** (17-40 s each, 249.8 s of worker time), and **each equals the
  independent program's count for its orbit** (11 of 11; k52/results/p1-v1.json, matched by
  orbit key). With g1's 11-26 the per-unit cell total is **5630130 / 625570, equal to the
  independent program's**, over 27 distinct orbits. k50's stored "reps 0-10" total
  (2729636 / 304884) exceeds these 11 units' sum (2643471 / 293719) by exactly
  **86165 / 11165**, the excess found in k52's p1 check: k50's timed-out run did keep a
  partial count of representative 11, as explained in ../k52/RESULT.md, now checked directly.
  (8,9) representatives **14-16 and 18-30 finished** (16 units, 101.8-174.1 s each, mean
  130.1 s, 2082.4 s of worker time; 532359-552447 admissible second slices, 59151-61383
  canonical per unit). 31-35 were cut off (partial, not counted); 36-40 never started. No
  errors, no inconsistent unit. Nothing found.
- **g9-v1** (460.3 s, 6 workers, par52, pool up in 0.74 s): controls passed; (6,6) reproduced
  with K = 2. (8,9) representatives **41-57 finished** (17 units, 99.6-167.0 s each, mean
  133.3 s, 2266.5 s of worker time; 532341-539496 admissible second slices, 59149-59944
  canonical). 58-63 were cut off (partial, not counted); 64-80 never started. No errors, no
  inconsistent unit. Nothing found.
- **g10-v1** (520.1 s, 6 workers, par52, pool up in 0.17 s): controls passed; (6,6) reproduced
  with K = 2. (8,9) representatives **31-40 and 58-70 finished** (23 units, 72.6-188.9 s each,
  mean 104.7 s, 2408.1 s of worker time; 528453-553104 admissible second slices, 58717-61456
  canonical). 71-76 were cut off (partial, not counted); 77-87 never started. No errors, no
  inconsistent unit. Nothing found.
- **g11-v1** (520.2 s, 6 workers, par52, pool up in 0.22 s): controls passed; (6,6) reproduced
  with K = 2. (8,9) representatives **88-107 finished** (20 units, 105.1-162.9 s each, mean
  130.7 s, 2614.8 s of worker time; 529551-542808 admissible second slices, 58839-60312
  canonical). 108-113 were cut off (partial, not counted); 114-115 never started. No errors,
  no inconsistent unit. Nothing found.
- **g12-v1** (main part 226.9 s, whole test 417.6 s, 6 workers, par52, pool up in 0.2 s):
  controls passed; (6,6) reproduced with K = 2. (8,9) representatives **71-83 all finished**
  (13 units, 55.1-124.6 s each, mean 88.6 s, 1152.12 s of worker time). Nothing cut off, no
  errors, no inconsistent unit. Nothing found. The remaining time (190.1 s) went to the
  independent program: see ../k52/RESULT.md.
- **g13-v1** (main part 195.4 s, whole test 372.0 s, 6 workers, par52): controls passed; (6,6)
  reproduced with K = 2. (8,9) representatives **84-87 and 108-115 all finished** (12 units,
  70.8-100.8 s each, mean 85.9 s, 1030.39 s of worker time). Nothing cut off, no errors, no
  inconsistent unit. Nothing found. The remaining time (174.8 s) went to the independent
  program.

**What is now shown (one program, not human-checked):** with k50 part a, the union of finished
units covers every representative of every one of the nine cells (6,6)-(6,9), (7,7)-(7,9),
(8,8), (8,9), and none of them contains an almost Kakeya set with at most 44 points. So **this
program finds no almost Kakeya set in F_5^3 with at most 44 points**; if it is right, Dvir's
45-point construction is the smallest. Before g12/g13 it had already shown that such a set
would need exactly 44 points and slices 8, 9, 9, 9, 9; cell (8,9) was the last case, and it is
empty too.

**Independent check:** k52/indep52.py, which shares no code with this program, has covered
seven cells ((6,6), (6,7), (6,8), (6,9), (7,7), (7,8), (7,9)) and agrees **orbit by orbit on
all 201 orbits** compared ((6,9): 27, (7,7): 58, (7,8): 58, (7,9): 58), with all seven cell
totals equal. Cells (8,8) and (8,9) (116 orbits each) are being run by it in full batches.

Cost of an (8,9) unit at the gate: g7-g11 measured 72.6-226 s per whole unit (means 135, 130,
133, 105, 131 s); g12 and g13 were cheaper (means 88.6 and 85.9 s), with the batch only running
13 or 12 units and the fill afterwards.

## Predictions (written 2026-11-30 before any k51 run) and grades

- Controls pass and the (6,6), (6,7) counts match k50 exactly: 95%. **Held.**
- g1 finishes cell (6,9): 75%. **Held.** Also finishes cell (7,7): 35%. **Held.**
- Some (8,9) unit takes over 60 s at the gate: 50%. **Held** (representative 0 > 100 s).
- No set with at most 44 points turns up anywhere: 85%. **Held** (search complete, 2026-12-02).

## Predictions for g3/g4 and grades

- Worker processes start and the (6,6) counts reproduce exactly in both batches: 85%. **Held.**
- g3 finishes cell (7,8): 85%. **Held.** Also finishes cell (8,8): 40%. **Failed.**
- g4 finishes cell (7,9): 50%. **Failed** (40 of 57). At least 10 units of (8,9): 25%. **Failed.**

## Predictions for g5/g6 (written 2026-11-30 before they ran) and grades

- g5: pool starts and (6,6) reproduces exactly: 90%. **Held.** Finishes (7,9): 80%. **Held.**
  Finishes all of (8,8) reps 47-77: 60%. **Held.**
- g6: the split runner reproduces (6,6) with K = 2 and all sub-unit checks pass: 80%. **Held.**
  All six sub-units of (8,9) representative 0 finish within 400 s: 45%. **Held** (max 62 s).
  All of (8,8) reps 79-115 finish: 30%. **Held** (later representatives were cheaper).
- Calibration note: after two batches where costs were underestimated, these five were all
  held, three of them at 60% or less. The (8,8) budget had been set from the slowest units.

## Predictions for g7 (written 2026-12-01 before it ran) and grades

- Pool starts, controls pass, (6,6) reproduces with K = 2: 92%. **Held.**
- An (8,9) unit (K = 1) costs 80-200 s of worker time on average: 70%. **Held** (mean 135 s).
- At least 12 of representatives 1-40 finish: 60%. **Held** (14). At least 20: 25%. **Failed.**
  All 40: 5%. **Failed.**
- No set with at most 44 points turns up in g7: 88%. **Held** for g7; the cell is still open.

## Predictions for g8/g9 (written 2026-12-01 before they ran) and grades

- Both pools start, controls pass, (6,6) reproduces with K = 2: 92%. **Held.**
- g8: all 11 units of (6,9) representatives 0-10 finish: 90%. **Held.** Each equals the
  independent program's count for its orbit, and with g1 the cell total equals p1's
  5630130 / 625570: 85%. **Held** (11 of 11; totals equal).
- g8: at least 12 (8,9) units finish: 65%. **Held** (16). At least 18: 20%. **Failed.**
- g9: at least 14 (8,9) units finish: 65%. **Held** (17). At least 20: 15%. **Failed.**
- No set with at most 44 points turns up in g8 or g9: 90%. **Held.**
- Calibration: the throughput estimates were right this time (16 and 17 units against the
  12-18 and 14-20 ranges), after earlier runs where they were too low.

## Predictions for g10/g11 (written 2026-12-01 before they ran) and grades

- Both pools start, controls pass, (6,6) reproduces with K = 2, and each entry finishes
  inside the gate's 600 s: 90%. **Held** (520.1 s and 520.2 s).
- g10: at least 17 (8,9) units finish: 65%. **Held** (23). At least 22: 15%. **Held.**
- g11: at least 17 (8,9) units finish: 65%. **Held** (20). At least 22: 15%. **Failed.**
- Mean cost per (8,9) unit stays within 110-160 s: 80%. **Failed for g10** (104.7 s: its
  representatives 31-40 and 63-65 were cheaper than any batch so far); held for g11 (130.7 s).
- No set with at most 44 points turns up in g10 or g11: 90%. **Held.**
- Calibration: the miss was on the cheap side. Costs per representative vary about 2.6-fold
  (72.6-188.9 s within g10 alone), so a batch mean is less predictable than the count of units.

## Predictions for g12/g13 (written 2026-12-01 before they ran) and grades (2026-12-02)

- Both pools start, controls pass, (6,6) reproduces with K = 2, and each entry finishes
  inside the gate's 600 s: 88% (each test now runs two pools in a row). **Held** (417.6 s and
  372.0 s for the whole tests).
- g12 finishes all 13 of its (8,9) representatives: 75%. **Held.** g13 finishes all 12: 78%.
  **Held.** Both, so that cell (8,9) and with it the main program's search are complete: 60%.
  **Held.**
- No set with at most 44 points turns up in g12 or g13: 92%. **Held.**
- At least one batch hands 90 s or more to the independent program: 70%. **Held** (both did:
  190.1 s and 174.8 s). Together they finish at least 6 (7,9) orbits of k52: 50%. **Held**
  (all 58). Every finished k52 (7,9) orbit equals the main program's counts for that orbit:
  95%. **Held** (58 of 58).
- Calibration: the "main part in roughly 300-450 s" estimate was too high again; it took 227 s
  and 195 s, because these units averaged 86-89 s against 105-135 s in g7-g11. The 50% call on
  the fill was much too low: the independent program finished a whole cell in the spare time.
  Both misses were on the cheap side, which still counts as a miss.
