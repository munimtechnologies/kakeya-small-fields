# k70: what the 50-point and 52-point searches cost, and a profile prune (Apache-2.0)

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
Computer-assisted; **not checked by a human mathematician**. This folder makes **no claim**
about K(5,3): it stores a timed cost sample and the design of a sharper search.

Known: 49 <= K(5,3) <= 53 (k69: no 48-point Kakeya set in F_5^3; 53: AlphaEvolve
arXiv:2511.02864). One empty search at T = 52 would give K(5,3) = 53.

## 1. The cost sample (sealed job kakeya-est52-v1, MV2's own machine, 2026-12-07)

Route 1 (k68/kak68.py), 4 workers, `--sample 1` (the first and the last first-slice orbit of
every cell), `--unit-cap` 900 s at T = 52 and 600 s at T = 50. Archives:
`kakeya-r1-52est.tar.gz`, `kakeya-r1-50est.tar.gz`, check files beside them. All 12 controls
passed in both runs; no hit anywhere (a sample proves nothing either way).

| T | cells | units sampled | done | over the cap | cells whose sampled units ran over |
|---|---|---|---|---|---|
| 52 | 30 | 60 | 47 | 13 | (6,10) one, (6,11), (7,9), (7,10), (8,8), (8,9), (9,9) both |
| 50 | 25 | 50 | 46 | 4 | (8,8), (8,9) both |

Seconds for the same unit at T = 50 and T = 52 (first slice orbit #i of cell (a,b)):

| unit | T = 50 | T = 52 | ratio |
|---|---|---|---|
| (7,8) #0 | 19 | 62 | 3.3 |
| (7,8) #57 | 11 | 48 | 4.4 |
| (6,10) #0 | 70 | 205 | 2.9 |
| (6,9) #26 | 64 | 324 | 5.1 |
| (5,11) #0 | 136 | 428 | 3.1 |
| (5,11) #10 | 43 | 216 | 5.0 |
| (7,9) #0 | 326 | > 900 | > 2.8 |
| (7,9) #57 | 208 | > 900 | > 4.3 |
| (6,10) #26 | 531 | > 900 | > 1.7 |

So a unit costs about 3 to 5 times more for every two points of T (about x2 per point), and
the cells that appear at larger T are the expensive ones. For comparison the complete T = 48
run (k69) took 15,022 CPU-seconds (4.2 CPU-hours) for route 1 and 3.3 CPU-hours for route 2.

Estimates (route 1, unchanged code):

- T = 49 (24 cells, 533 units): about 10 to 15 CPU-hours.
- T = 50 (25 cells, 649 units): the 232 units of (8,8) and (8,9) each exceed 600 s, so more
  than 39 CPU-hours for those two cells alone; about 50 to 120 CPU-hours in all.
- T = 52 (30 cells, 948 units): the six heavy cells hold 27 + 58 + 58 + 116 + 116 + 207 = 582
  units, every sampled one over 900 s, so more than 145 CPU-hours as a floor; if a typical
  heavy unit takes 1 to 3 hours, 600 to 1,800 CPU-hours for those cells. On the 22 CPU threads
  MV2's sealed jobs can use, that is one to three months per route. Too slow as it stands.

## 2. A sharper search: the profile prune (k71/kak71.py)

Both routes enumerate unions of 25 lines (one per non-horizontal direction) through the two
smallest slices A and B, cutting a partial union only when the summed lower bounds on its
upper slices exceed T - a - b. The square-sum condition that defines the frame (slice square
sum >= thr(T), every upper slice >= b) is applied only to finished hits. But it also bounds
every upper slice of any union: the final set K has a profile (a, b, s_2, s_3, s_4), sorted
upper part admissible for the cell, and U_t <= K_t slice by slice, so the sorted lower bounds
of a partial union must be dominated componentwise by some admissible profile. kak71 adds
exactly that test inside the enumeration (kak58.leaves replaced by leaves71; nothing else
changes), so the 12 controls of kak68 test the pruned search against brute force.

Admissible profiles (s_2 <= s_3 <= s_4, each >= b, sum T - a - b, a^2 + b^2 + sum s^2 >= thr):

| T | cell | thr | admissible profiles | budget rule alone allowed e.g. |
|---|---|---|---|---|
| 52 | (9,9) | 566 | (9,9,16), (9,10,15) | (11,11,12) |
| 52 | (8,9) | 566 | (9,9,17), (9,10,16), (9,11,15), (9,12,14), (10,10,15) | (11,12,12) |
| 52 | (7,10) | 566 | (10,10,15), (10,11,14) | (11,12,12) |
| 52 | (6,11) | 566 | (11,11,13), (11,12,12) | same two: no gain |
| 52 | (8,8) | 566 | 20 profiles, smallest <= 11, middle <= 13 | (12,12,12) |
| 52 | (7,9) | 566 | 10 profiles, smallest <= 11, middle <= 13 | (12,12,12) |
| 52 | (6,10) | 566 | all 7 budget-feasible triples | no gain |
| 50 | (8,9) | 525 | (9,9,15) only | (11,11,11) |
| 50 | (8,8) | 525 | 9 profiles, smallest <= 9, middle <= 13 | (11,11,12) |
| 49 | (8,8) | 505 | (8,8,17) ... (8,12,13), (9,9,15), (9,10,14) | (11,11,11) |
| 48 | (8,8) | 485 | (8,8,16), (8,9,15), (8,10,14), (9,9,14) | (10,11,11) |

In the worst cell (9,9) at T = 52 two of the three upper slices may hold at most 9 and 10
points, so the 25 lines must pass through at most 9 distinct points of one upper plane: a
strong restriction that the old budget rule never saw. How much time it saves is measured, not
guessed: the sealed job kakeya-prune71-v1 runs (i) the controls and the full T = 48 search
with the prune, which must agree with k69 (no hit, the same admissible and canonical
second-slice counts per cell, no more leaves than k69's 926), then (ii) the first and last
orbit of the six heavy cells at T = 52 with the prune and (iii) without it, each unit capped at
3,600 s. Until that job reports, k71 is untested code and makes no claim.
