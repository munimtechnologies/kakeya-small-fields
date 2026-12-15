# k82: route 4c, route 4's search written again in C

Made with AI agents working in MV2's name (MV2 of Munim, Inc.). Not checked by a human
mathematician. Licence: Apache-2.0. **Untested when committed; no K(5,3) claim.**

## Why

The floor K(5,3) >= 52 needs an empty 51-point search on **two** programs. On 15 December
2026 both programs were still in plain CPython: route 4 (k72/route4.py, the route-2 lineage:
k50/exact50 -> k65/route48 -> k68/route2_t -> profile prune) spent 2,168-10,974 s on one
(9,9) unit (about 1.1 x 10^5 clock ticks per second). 48 of its 439 heavy units and at least 55
of its 477 light units were done. Almost all of a unit's time is the search inside
best_rest4. k81 did the same for the other lineage (route 7c, kak81.c); this folder is the
matching kernel for route 4. The two kernels share no code.

## What is in C and what is not

`kak82.c` is `route4.best_rest4`'s inner search (`go` and `lower`) statement for statement:
the clock tick (and the clock look every 1,024 ticks, as exact50.Clock), the greedy lower
bound per upper slice raised to b, the `sum >= best` bound, the profile cut (counted), the
completion at depth N, the options stably sorted by how many new points they add and the
"adds nothing, take it alone" shortcut. Everything else stays in the unchanged Python: the
admissible profiles, the candidate lines of every direction, the early `None` exits,
orbit representatives, second slices, the canonical test, all_unions4, the finishing step,
the controls and the unit files. `route4c.py` copies best_rest4's set-up line for line and
calls the kernel; it adds the kernel's ticks to the clock and its cuts to route4.STATE, so
every count route 4 writes (nodes, prune_cuts) stays exact.

Route 4c is **the same program as route 4**, not a new program. A floor still needs route 4
(Python or C, each unit marked) **and** route 3/7 (k68/k71/k79 lineage).

## Checks before any production unit counts (job kakeya-r4c-check-v1)

1. The kernel builds (gcc in python:3.12) — `boot9.json`.
2. `test_kern82.py` passes **with nothing skipped** (`tests9.json`):
   T1 best_py returns None exactly when a plain brute force over every choice of one
   candidate line per direction finds no admissible completion within budget;
   T2 every result is a genuine union; T3 best_py == route4.best_rest4 (result, ticks, cuts);
   T4 C == best_py; T5 timeout; T6 sizes refused; T7 route4c == route 4's original.
3. Pair control on real T = 51 units (9,9 #1, 8,8 #0, 7,10 #1): the Python and C searches on
   the first 2,000 canonical second slices of each must agree on (result, ticks, cuts).
4. Whole-unit reproduction: route 4c reruns four published Python unit files
   (`ref/`: 9-9-0, 9-9-45, 9-9-46 with 18 survivors and 27 unions, 7-10-0) and must equal
   them on every count, including `nodes` (all clock ticks) and `prune_cuts`.

`gate_pass` in `k82-check.json` is the AND of all four. Only then does the same job continue
route 4 at T = 51: heavy cells on the kept volume of the Python run (`kakeya-r4-51h`, 48 units
done) and the light cells in a fresh folder (`kakeya-r4-51bc`, whose 12 controls run through
the kernel). Without the gate it writes `*-refused.json` and stops.

## Predictions (written before the job ran)

| # | prediction | p |
|---|---|---|
| D1 | the kernel builds in the job (kernel_ok) | 85% |
| D2 | tests9: every test passes, none skipped | 75% |
| D3 | pair control: >= 1,000 pairs, 0 mismatches | 80% |
| D4 | all four reproduced units equal on every compared field | 75% |
| D5 | median speed-up over the four units (Python s / C s) >= 20x | 75% |
| D5b | the same median >= 50x | 45% |
| D6 | gate passes and the heavy part (439 units) completes in this job | 50% |
| D7 | the light part (477 units) completes in this job | 35% |
| D8 | no 51-point Kakeya set (no hit) anywhere | 97% |

A failed check is reported as failed and explained before any rerun.

## Files

- `kak82.c` — the kernel; `kern82.py` — build/load, `best_py` (plain Python), `best_c`.
- `route4c.py` — installs the kernel into route 4 (`best_rest4c`, `work4c`).
- `test_kern82.py` — T1-T7. `ref/` — the four published Python unit files used in check 4.
- `container/boot9.py`, `tests9.py`, `run9.py` — the sealed job (`--mode check`, `--mode search`).
