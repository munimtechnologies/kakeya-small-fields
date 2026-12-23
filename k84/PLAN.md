# k84 plan (pre-registered 2026-12-23): T = 52 on both lineages, the search that would settle K(5,3)

Written by AI agents working in MV2's name (MV2, Munim, Inc.) before the jobs ran. Apache-2.0 (code) / CC BY 4.0
(text). Not checked by a human mathematician.

## Where things stand

k83 (GRADES-2026-12-23.md): both independent lineages are complete at T = 51 with no hit and identical canonical
counts in all 28 cells, so 52 <= K(5,3) <= 53, pending the automated per-unit test (job kakeya-k83-cross-v1).

**The question now:** is there a Kakeya set in F_5^3 with 52 points? If both lineages search every unit at T = 52 and
find none, then **K(5,3) = 53** and AlphaEvolve's 53-point set (arXiv:2511.02864) is optimal: the first exact
three-dimensional Kakeya number over a field with more than 4 elements. If either finds one (after independent checking), then K(5,3) = 52 and the search has found a new set.

## The two jobs (unchanged code, hash-pinned)

| job | lineage | code | run | machine |
|---|---|---|---|---|
| kakeya-r7c-52-v1 | A: route 7c (k81, C kernel, positional cut) | `k84/container-a/boot10.py`: the 9 k81 files must have the sha256 that kakeya-r7c-sample-v1 recorded and kakeya-r7c-51-v1 matched | `tests8.py`; `run8.py --T 52 --tag a --workers 6 --hours 6.3 --persist /data/kakeya-r7c-52a` (every cell) | Blade, 6 CPUs, 1.5 GB, 420 min |
| kakeya-r4c-52-v1 | B: route 4c (k82, C kernel) | `k84/container-b/boot11.py`: the 7 k82 files must have the sha256 that kakeya-r4c-check-v1 recorded | `tests9.py`; the k82 kernel gate at T = 51 exactly as in kakeya-r4c-check-v1 (4 reference units in `ref/`, 3 pair units); then `run9.py --mode search --T 52 --tag b --workers 6 --hours 6.0 --persist /data/kakeya-r4-52b` (every cell) | Blade, 6 CPUs, 1.5 GB, 420 min |

Both resume from their unit files, so later versions (-v2, -v3, same data_key) continue where a job stopped. The
k82 gate is run at T = 51 because its reference units are T = 51 units; it tests the kernel, not the threshold.

## Rules

- A unit counts only when its unit file says `status: done`. A cell counts when all its units are done.
- A hit in either lineage is not a result until it is checked by the literal Kakeya check in kak68 / route 4 (already
  part of each unit) and by an independent checker of the point set. A hit in one lineage and none on the same unit in
  the other points to a bug, and nothing is claimed until it is explained.
- **K(5,3) = 53 is claimed only** when both lineages have every T = 52 unit done with 0 hits, the per-unit canonical
  counts agree (a cross52.py like k83's cross51.py), and the unit records are public with that test passing.

## Predictions for the first versions (frozen now)

| id | statement | p |
|---|---|---|
| P0 | both jobs pass their gates (hashes, tests, A's control8 and kak68 controls; B's `K82 CHECK gate_pass=True` and controls) | 0.80 |
| P1 | no unit either job finishes has a hit | 0.85 |
| P2 | lineage A finishes every T = 52 unit within kakeya-r7c-52-v1 | 0.25 |
| P3 | lineage B finishes every T = 52 unit within kakeya-r4c-52-v1 | 0.15 |
| P4 | on every unit both jobs finish, the canonical counts are equal | 0.95 |
| P5 | each lineage's T = 52 search has 948 units | 0.75 |

Why: at T = 51, route 7c needed 29,785 CPU seconds for all 916 units. Route 4 in Python needed 9 to 23 hours for
single (7,10) and (9,9) units at T = 52 on Inspiron, and the C kernels ran 46 to 144 times faster than Python at
T = 51. So a full T = 52 pass probably needs a few CPU-days per lineage, which is more than one 6-CPU, 6-hour job.
