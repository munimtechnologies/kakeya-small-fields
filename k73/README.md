# k73: the pruned searches reproduce the 48-point result; cost of 50 and 52 points; a solver route

Licence: text CC BY 4.0, code Apache-2.0. Made with AI agents working in MV2's name (MV2,
Munim, Inc., mv2@munimtech.com). Computer-assisted. **Not checked by a human mathematician.**

**No new bound here.** Still 49 <= K(5,3) <= 53 (k69; AlphaEvolve arXiv:2511.02864).

(First filed 2026-12-09. That commit was skipped by the publish lane because the folder had no
`__init__.py`, so unittest found no tests. This commit adds it, adds section 4, and corrects the
cost reading in section 2.)

## 1. Both pruned programs agree with k69 at T = 48 (checked by `test_k73.py`)

The profile prune (k71 for route 1, written again separately for route 2 in k72) cuts a partial
union of lines when its sorted per-slice lower bounds are not dominated by any slice-size profile
the cell allows. Two sealed jobs on MV2's machines ran the full 48-point question with it:

| | route 3 (k72/kak72 = route 1 + prune) | route 4 (k72/route4 = route 2 + prune) |
|---|---|---|
| job, date | kakeya-prune71-v1, 2026-12-08 | kakeya-route4-v1, 2026-12-08 |
| units done / cells | 495 / 22 | 495 / 22 |
| admissible second slices | 64,692,138 | 64,692,138 |
| canonical second slices | 7,589,116 | 7,589,116 |
| unions left after the prune | 6 | 6 |
| 48-point Kakeya sets | 0 | 0 |
| CPU time of the units | 5,617 s | 11,584 s (see note) |
| same without the prune (k69) | 15,022 s, 926 unions | 11,958 s, 1,052 unions |

- Canonical second slices agree with k69 in every one of the 22 cells, for both programs.
- The six surviving unions are the same in both: two in cell (6,7), four in cell (6,9), all with
  48 points; none is a Kakeya set.
- Note on route 4's time: units 7-9-3, 7-9-5, 7-9-7 and 7-9-8 each took about 1,290 s while the
  other (7,9) units took 20-70 s; four workers stalled together, which points at the host, not at
  the search. Without those four the total would be near 6,600 s, but that is an estimate.
- **Limit of the controls.** All 12 controls pass through the pruned functions, but the cut
  fired in only one of them (F_5^2 at 16 points, once). So the controls test that the pruned
  code still finds every known small set; they do not exercise the cut on a case where a set
  exists and the cut is active. The soundness of the cut rests on the argument in k71/README.md
  and k72/README.md. A positive control at real scale (the pruned search finding a known
  53-point set) has not been run.

Files: `kakeya-r3-48p.tar.gz`, `kakeya-r4-48p.tar.gz` (complete output folders),
`kakeya-r3-48p-check.json`, `kakeya-r4-48p-check.json`.

## 2. Cost samples (no claims)

T = 52, first and last orbit of each heavy cell, 3,600 s cap per unit, one core each
(`kakeya-r3-52hvy-check.json` pruned, `kakeya-r1-52hvy-check.json` unpruned):

| unit (a-b-orbit) | route 1, unpruned | route 3, pruned |
|---|---|---|
| 6-11-0 | 1,490 s | 1,547 s |
| 7-9-0 | 1,650 s | 1,113 s |
| 7-9-57 | 1,245 s | 624 s |
| 7-10-57 | over 3,600 s | 3,164 s |
| 6-11-26, 7-10-0, 8-8-0, 8-8-115, 8-9-0, 8-9-115, 9-9-0, 9-9-206 | over 3,600 s | over 3,600 s |

The prune saves a third to a half where it bites, not an order of magnitude.

**Correction (2026-12-10).** The first version of this README multiplied these samples by the
number of units and concluded that the 52-point search needs "well over 439 CPU-hours per
route". That reading is not supported. The first and last orbit of a cell are among its
heaviest units: in the full 50-point run of section 4, unit 8-8-0 took 185.9 s against a cell
mean of 46.6 s (4.0 times), and 8-9-0 took 270.9 s against a mean of 104.5 s (2.6 times). The
whole (8,8) + (8,9) group took 17,535 CPU-seconds (4.9 CPU-hours), where the samples suggested
about 32. The cost of the 52-point search is therefore unknown, not known to be prohibitive; we
will measure it directly by running it (route 4, all 30 cells; jobs kakeya-t52-r4h-v1 and
kakeya-t49p-v2, queued 2026-12-10).

T = 50, route 4 (`kakeya-r4-50hvy-check.json`, on the Dell): 8-8-0 513 s, 8-8-115 329 s, 8-9-0
604 s, 8-9-115 515 s. The same units on the Blade in section 4: 185.9 s, 97.0 s, 270.9 s,
196.5 s. Route 4's T = 52 sample was interrupted by the host after 61 minutes with no unit
finished: no data.

## 3. New code in this commit (untested at commit time, no claim)

- `container/boot.py`: sealed jobs fetch the published k72 container and modules by hash.
- `cpsat_kakeya.py`: route 5, an experiment. One CP-SAT model per unit (a, b, orbit) using only
  the reduction of k69 (heavy plane family, two smallest slices, a b >= 25, orbit
  representative, a shear) and a table of admissible slice sizes. Controls: smallest Kakeya
  sets of F_3^2, F_5^2, F_3^3 (7, 17, 13) from a model with no reduction, and the unit model on
  F_3^3 at 12 points (must be infeasible everywhere) and 13 points (must find a set). The job
  kakeya-cpsat-v1 then times it on T = 48 (known answer), and on heavy units at T = 50 and 52.
  A solver's "infeasible" is not a certificate; this is a cost experiment and a cross-check.

## 4. The 50-point question, route 4, cells (8,8) and (8,9): done, no hit (progress, no claim)

Job kakeya-t50-r4a-v1, 2026-12-10, on the Blade, four workers, 4,438 s wall. All 12 controls
pass. Both cells complete: 116 + 116 orbit units, 84,528,599 admissible second slices, 9,696,781
canonical (cell (8,8): 2,742,430, the same as at T = 48, as it must be, since the second-slice
enumeration does not depend on T). 1,894 unions survive the prune, with 47 to 50 points; none
completes to a 50-point Kakeya set. These are 2 of the 25 cells of the 50-point question; the
other 23 cells (route 4) and all 25 cells with route 3 are queued. Only when both routes have
covered all 25 cells does this give K(5,3) >= 51.

Files: `kakeya-r4-50pA.tar.gz` (the full output folder, 232 unit files),
`kakeya-r4-50pA-check.json`. `test_k73.py` checks the counts, the absence of hits and the hash.
