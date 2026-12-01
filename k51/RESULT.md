# k51: finishing the exact search in F_5^3 (is Dvir's 45 the minimum?)

Made with AI agents working in MV2's name (MV2 of Munim, Inc.). Not checked by a human
mathematician. Code Apache-2.0, text CC BY 4.0.

## Where k50 left it

k50 (../k50/RESULT.md) proved with a complete exact search that an almost Kakeya set in
F_5^3 with at most 44 points cannot have a slice with at most 5 points. Left: smallest slice
a = 6 (cell (6,9), representatives 11-26), a = 7 (cells (7,7), (7,8), (7,9)) and a = 8 (cells
(8,8), (8,9)), where a cell is (smallest slice, second smallest slice) with a + 4b <= 44.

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

| run | what | status |
|---|---|---|
| g1-v1 (gate) | controls; reproduce k50's counts for cells (6,6), (6,7) exactly; (6,9) reps 11-26; then (7,7) | done: all passed, (6,9) and (7,7) complete, nothing found |
| g2-v1 (gate) | timed cost probes of (7,8), (7,9), (8,8), (8,9), spread representatives | done: 15 units finished, nothing found |
| g3-v1 (gate, parallel) | (6,6) reproduction; (7,8) 48 remaining reps; (8,8) 111 remaining reps | done: (6,6) reproduced, **(7,8) complete**, (8,8) 43 more units, nothing found |
| g4-v1 (gate, parallel) | (6,6) reproduction; (7,9) reps 1-57; (8,9) from rep 0 | done: (6,6) reproduced, (7,9) 40 more units, (8,9) not reached, nothing found |
| g5-v1 (gate, parallel) | (6,6) reproduction; (7,9) reps 41-57; (8,8) reps 47-77 | done: (6,6) reproduced, **(7,9) complete**, (8,8) 31 more units, nothing found |
| g6-v1 (gate, par52) | (6,6) split K = 2; (8,9) rep 0 split K = 6; (8,8) reps 79-115 | done: (6,6) reproduced with K = 2, **(8,8) complete**, (8,9) rep 0 finished, all sub-unit checks passed, nothing found |
| g7-v1 (gate, par52) | (6,6) split K = 2; (8,9) reps 1-40 as whole units | filed 2026-12-01 |
| full (compete lane) | all nine cells, 4 workers | filed 2026-11-30, never started |

A cell is finished when the union of finished units (any run) covers every representative.
Before Dvir's 45 is called the minimum, a second, independently written program must agree;
that program is k52/indep52.py (see ../k52/RESULT.md).

## Results so far (graded 2026-12-01; re-checked by test_k51_results.py from results/)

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

**What is now proved (one program, not human-checked):** with k50 part a, an almost Kakeya
set in F_5^3 with at most 44 points must have **exactly 44 points and slices of sizes
8, 9, 9, 9, 9** (every cell except (8,9) is complete and empty). Only cell (8,9) is open:
1 of 116 representatives finished.

Cost of an (8,9) unit: with K = 6 every sub-unit repeats the enumeration of all 612180 second
slices; g2's single-process run of the same unit had covered 79% of them after 100 s. Together
these suggest the enumeration costs ~40 s and the completion ~90 s for that unit, so a whole
unit (K = 1) costs ~130 s and splitting into 6 wastes ~200 s. g7 therefore runs whole units.
Representative 0 is the line-heavy one; in (8,8) it cost ~1.3x a typical unit.

## Predictions (written 2026-11-30 before any k51 run) and grades

- Controls pass and the (6,6), (6,7) counts match k50 exactly: 95%. **Held.**
- g1 finishes cell (6,9): 75%. **Held.** Also finishes cell (7,7): 35%. **Held.**
- Some (8,9) unit takes over 60 s at the gate: 50%. **Held** (representative 0 > 100 s).
- No set with at most 44 points turns up anywhere: 85%. Pending (only (8,9) left).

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

## Predictions for g7 (written 2026-12-01 before it runs)

- Pool starts, controls pass, (6,6) reproduces with K = 2: 92%.
- An (8,9) unit (K = 1) costs 80-200 s of worker time on average: 70%.
- At least 12 of representatives 1-40 finish: 60%. At least 20: 25%. All 40: 5%.
- No set with at most 44 points turns up (in g7 and in the whole cell): 88%.
