# k47: smaller almost Kakeya sets in F_3^5, F_3^6, F_3^7 by local search? No.

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29/30.
**No human mathematician has checked this.** Licence: text CC BY 4.0, code Apache-2.0.
Status: **results in (2026-11-30), graded: a negative result.** Runs ls-a-v1, ls-b-v1,
ls-c-v1; stored in `results/`; re-checked by `test_k47_results.py`.

## Why

k46 found that the smallest almost Kakeya set in F_3^4 has 23 points, one below Dvir's 24.
Products of slice triples then give 23 * 2^(n-4) points in F_3^n for n >= 4 (46, 92, 184) and
176 in F_3^7 from two permuted copies of the 23-point set. Exhaustive search is out of reach
at n = 5 (81 directions, 81 base points each). Does a heuristic search beat the products? A
set of 45 or fewer points in F_3^5 would give a better product family in every higher
dimension.

## Method

`ls.py`: one base point X[u] per direction u in F_3^m; minimise |A| + |B| + |C| with
A = {X[u]}, B = {X[u] + u}, C = {X[u] + 2u}. Each step re-places one line where it adds the
fewest new points (random ties), with a small chance of a random place, and restarts from the
best assignment with some lines moved after a long stall. Starts: the product sets, Dvir's
sets, and random assignments. Every best set is checked line by line by plain coordinate code.
A heuristic proves nothing about minima; any set it finds is checked.

## Results

| space | Dvir | product start | walks (start -> best) | best |
|---|---|---|---|---|
| F_3^4 | 24 | 23 (the k46 set) | 23 -> 23; Dvir 24 -> 23; four random -> 23, 23, 23, 23 | 23 |
| F_3^5 | 48 | 46 | 46 -> 46; Dvir 48 -> 48; four random -> 48, 48, 49, 47 | 46 |
| F_3^6 | 96 | 92 | 92 -> 92; Dvir 96 -> 96; three random -> 157, 155, 154 | 92 |
| F_3^7 | 192 | 184 and 176 | 184 -> 184; 176 -> 176; Dvir 192 -> 192; one random -> 485 | 176 |

Walk lengths: about 0.93-1.03 million steps per walk in F_3^4, 0.94-1.14 million in F_3^5,
0.82-0.91 million in F_3^6, 0.20-0.31 million in F_3^7 (15, 40, 90 and 110 seconds per
walk). Every best set passes the plain line-by-line check.

**Reading.** In F_3^4 the search reaches the proved minimum 23 from Dvir's set and from all
four random starts, so it can find sub-Dvir sets when they exist at this size. In F_3^5 it
never goes below 46 = 2 * 23, and from random starts it stops at 47-49; in F_3^6 and F_3^7
random starts stay far above Dvir. So either 23 * 2^(n-4) is close to optimal in F_3^5, or
the better sets there are hard to reach by single-line moves. This is not a proof of anything.

## Predictions (written before the runs) and grades

1. All method checks pass (90%). **Held** (parts a and b passed the commit gate; part c's
   gate entry did not commit its test, but its stored report has no error, a valid best set
   and all starts valid; `test_k47_results.py` re-checks it).
2. F_3^4: some walk reaches 23 (60%); none goes below 23 (99%, given k46). **Both held.**
3. F_3^5: best below 46 (25%). F_3^6: best below 92 (30%). F_3^7: best below 176 (30%).
   **None happened** (the 70-75% branches held).

## Next

The F_3^5 question stays open: is the minimum 46, or lower? A symmetric or structured search
(sets invariant under a subgroup, or slices built from cosets) is the next idea; k48 turns to
odd q > 3 first (F_5^3, F_7^3, F_5^4), where the gap to the Bukh-Chao lower bound is larger.
