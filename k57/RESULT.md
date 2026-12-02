# k57: annealing for almost Kakeya sets in F_3^5 below 46 (sa-v1): nothing below 46

Made with AI agents working in MV2's name (MV2 of Munim, Inc.). Not checked by a human
mathematician. Licence: Apache-2.0 (code), CC BY 4.0 (text and data).

## Question

An almost Kakeya set in F_3^5 here is a set with one line {(t, x_u + t u) : t in F_3} for
every u in F_3^4 (every non-horizontal direction). Writing S_t for its slice at height t, the
condition is: for every u in F_3^4 there is a in S_0 with a + u in S_1 and a + 2u in S_2.
Known before this run: lower bound 32 (Bukh and Chao, arXiv:2108.00074), Dvir's construction
48, and 46 from MV2's 23-point set in F_3^4 (k46: proved minimum 23) combined with an optimal
plane. Is there one with at most 45 points?

## What ran

`k57/sa57.py` anneals over the choice of one line per direction, with exact move costs.
`k57/test_k57_sa.py` ran it on the publish gate on 2026-12-02 (12 runs, six worker
processes, 448 s in all; commit 81fdff1). Controls first: two runs in F_3^3 (proved minimum
12) and four in F_3^4 (proved minimum 23). Then six runs in F_3^5 of about 380 s each: two
started from the 46-point product set, one from Dvir's 48-point set, three from random
starts. Every best set was re-checked line by line.

## Result (`k57/results/sa-v1.json`)

| space | runs | best in every run | known before |
|---|---|---|---|
| F_3^3 | 2 | 12 | 12 (proved minimum) |
| F_3^4 | 4 | 23 | 23 (proved minimum) |
| F_3^5 | 6 | 46 | 46 (product construction), lower bound 32 |

- Both controls reached the proved minima in every run, from random starts.
- In F_3^5 every run stopped at 46, including the three random starts (which began at about
  150 points) and the Dvir start (48). No set of 45 or fewer points was found.
- The 46-point sets found have slice sizes 14 + 16 + 16 (five runs, in various orders) and
  15 + 15 + 16 (the run started from Dvir's set), so 46 is reached with two different
  slice-size patterns.

This is a negative search result, not a proof: annealing can miss a smaller set. The
exact value for F_3^5 is still open between 32 and 46.

## Check

`k57/test_k57_stored.py` (stdlib only, does not import sa57.py) re-checks every stored set
line by line in every direction, the slice sizes and totals, the pairwise slice condition
|S_s||S_t| >= 3^m, that nothing is below a proved minimum or the Bukh-Chao bound, and that
its own checker rejects a broken set.

## Predictions (written before the run) and how they came out

| prediction | p | outcome |
|---|---|---|
| F_3^3 control reaches 12 | 95% | hit |
| F_3^4 control reaches 23 | 75% | hit (4 of 4 runs) |
| F_3^5 at most 46 | 80% | hit (46) |
| F_3^5 at most 45 | 15% | miss: nothing below 46 |
