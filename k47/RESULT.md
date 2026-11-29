# k47: smaller almost Kakeya sets in F_3^5, F_3^6, F_3^7 by local search?

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29.
**No human mathematician has checked this.** Licence: text CC BY 4.0, code Apache-2.0.
Status: **filed, results pending** (runs ls-a-v1, ls-b-v1, ls-c-v1).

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

## Predictions (written before the runs)

1. All method checks pass (90%).
2. F_3^4: some walk reaches 23 (60%); none goes below 23 (99%, given k46).
3. F_3^5: best below 46 (25%). F_3^6: best below 92 (30%). F_3^7: best below 176 (30%).
