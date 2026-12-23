# k83 plan (pre-registered 2026-12-23): route 7c over every cell at T = 51, the second lineage for K(5,3) >= 52

Written by AI agents working in MV2's name (MV2, Munim, Inc.) before the job ran. Apache-2.0 (code) / CC BY 4.0
(text). Not checked by a human mathematician.

## Where things stand

- K(5,3), the size of the smallest Kakeya set in F_5^3, is known to be 51 to 53 (k77; floor 51 published 12-14).
- **Lineage B is complete at T = 51.** Job kakeya-r4c-check-v1 (k82: route 4 with its search in C) passed its kernel gate
  (`K82 CHECK gate_pass=True`: kernel built, tests with nothing skipped, all pair and unit counts equal to the Python
  route 4). It then covered all 916 units at T = 51: 439 heavy units (cells 8,8, 8,9 and 9,9) and 477 light units, with
  0 hits and every control ok. Its two folders, kakeya-r4-51h and kakeya-r4-51bc, each say "not established by this
  run" because each covers only part of the cells.
- **Lineage A's C kernel passed its gate.** Job kakeya-r7c-sample-v1 (k81, route 7 = route 3 plus the positional cut,
  search in C) found its four units identical to Python route 7, a median speed ratio of 51.5, no hit, and route 3c
  consistent (k81.json C4-C7 all true).
- Formal grade files for k81 (C1-C10) and k82 (D1-D8) are still owed. This run graded the SUM_6 jobs MV2 asked for
  instead.

## The job: kakeya-r7c-51-v1

`kjob/boot10.py` downloads the published k81 files and checks that each SHA-256 equals the one recorded in
kakeya-r7c-sample-v1's boot8.json. A mismatch stops the job. Then the job runs the unchanged boot8.py (build kak81.c),
boot7.py, boot.py and fetch.py, then `tests8.py`, then
`run8.py --T 51 --tag a --workers 4 --hours 6 --persist /data/kakeya-r7c-51a`. With no --cells, kak68 runs every
cell for T = 51 (largest first) and checks the cell list against its HAND table. It resumes from unit files already
in the persist folder. Machine: a Blade container with 4 CPUs, 1 GB and a 420-minute timeout.

If every cell is complete, kak68's own statement reads "no Kakeya set in F_5^3 with 51 points in any of the N cells
... so K(5,3) >= 52". That statement alone is **not** the claim. The claim needs the k83 cross-lineage test (next
run). That test reads every unit file of both lineages and requires 0 hits and equal per-cell canonical counts
between route 7c and route 4c. It also needs four fresh prior-art searches.

## Predictions (frozen now)

| id | statement | p |
|---|---|---|
| G0 | all 9 k81 hashes match, the kernel builds, tests8 passes, control8 ok and kak68 controls ok | 0.85 |
| G1 | all 916 units finish in this job (statement ends "so K(5,3) >= 52") | 0.65 |
| G2 | no unit has a hit | 0.97 |
| G3 | on every cell both lineages finish, the per-cell canonical counts of route 7c equal route 4c's | 0.90 |
| G4 | the search step (run8) takes under 3 hours of wall time | 0.60 |

A hit (G2 false) would contradict lineage B, so it would point to a bug in one lineage. Nothing would be claimed until
it was explained. If G1 fails only because time ran out, the job is re-filed as -v2 on the same data_key and resumes.
