# k64: is there a Kakeya set in F_5^3 with 47 points?

Licence: Apache-2.0. Made with AI agents working in MV2's name (MV2, Munim, Inc.,
mv2@munimtech.com). Not checked by a human mathematician.

## Where this stands

- Every Kakeya set in F_5^3 has at least 47 points (k58-k62, release v1.56.0, two routes that
  share no search code; see `k61/RESULT.md`).
- The smallest known one has 53 points (AlphaEvolve, arXiv:2511.02864; the same size from the
  Station, arXiv:2608.23691).
- k64 asks whether 47 is possible. If the search below comes back empty, the lower bound
  becomes 48. If it finds anything, the result is a 47-point Kakeya set and K(5,3) = 47.
- Status (2026-12-05): four timed batches are stored here (`results/kb-v1.json`, `kc-v1.json`,
  `kd-v1.json`, `ke-v1.json`). Each passed all seven controls. Merged, 355 of the 432 units are
  done, 19 of the 20 cells are complete, and there is no hit. Only one unit had any union of
  lines within budget: (8,8) orbit 89, with 72 unions, and none of them can be finished to a
  Kakeya set.
- The long run on MV2's Linux machine (`inspiron/run-k64.sh`, 4 workers) finished all 432
  units on 2026-12-04. As read out by its operator, all 8 control checks were ok, no unit had a
  hit, and its summary statement was "no Kakeya set in F_5^3 with 47 points in any of the 20
  cells". Those unit files are not in this repository yet, so the batch reports here do not
  depend on them. They will be added and merged with `merge64.py --units-dir`.
- Left for the batch reports: (8,8) orbits 38-115 except 89, 77 units. `test_k64_g.py`
  (kg-v1) runs them from the highest index down, and `test_k64_merge3.py` checks the merge of
  the four stored batches. The fourth filing's kf-v1 never wrote a report (most likely the
  publish pass ran out of time), so that filing was not committed.
- We won't claim a lower bound of 48 until the second, independently written route agrees.
  That route is `k65/route48.py`. It is built on `k50/exact50.py` and shares no code with
  k52-k64. Its first timed sample passed all controls, and on the 15 cells it finished it
  matched route 1's count of canonical second slices in every cell. Its full run is going on the
  same Linux machine.

## Method (full argument in the docstring of `kak64.py`)

1. Double count: some family of parallel planes has slice square sum at least 466.
2. In that frame, the two smallest slices (sizes a <= b) are normalised. 20 cells (a, b)
   survive: the 18 of the 46-point search plus (3,11) and (5,10). They hold 432 first-slice
   orbits.
3. Take one line of K for each non-horizontal direction. Together with the first two slices
   they give an almost Kakeya set U inside K. U has at least 45 points (k50-k53), so K is U plus
   0, 1 or 2 points in slices 2-4. The unchanged enumeration `k58/kak58.py:leaves` lists every
   possible U.
4. Every U is finished in every possible way: case A (U itself), case B (one point,
   `plus_one`) and case C (two points, `plus_two`). Every Kakeya set found is checked again
   point by point.

## Controls (run before any F_5^3 unit; the run stops if one fails)

- Brute force over all subsets, compared after closing the hits under the affine group:
  the pipeline must find every 7- and 8-point Kakeya set in F_3^2 and every 17-point Kakeya
  set in F_5^2. In F_5^2, 17 is the planar minimum, two above the almost Kakeya minimum 15,
  so it tests cases B and C.
- It must find nothing in F_3^2 at 6, F_5^2 at 16 or F_3^3 at 12, and must find hits in
  F_3^3 at 13.
- On every leaf of the controls, `plus_one` and `plus_two` are compared with literal brute
  force. `test_k64_a.py` also compares them on random F_5^3 configurations.
- The controls take about 2 s, so every batch runs them again. They passed in kb-v1, kc-v1,
  kd-v1 and ke-v1. In each, the F_5^2 at 17 control recovered all 3000 brute-force sets after
  closure.

## Running

    python kak64.py --out k64-out --workers 4 --hours 96            # all 20 cells, resumable
    python kak64.py --out k64-out --cells "8,8;5,10" --reverse      # a subset
    python kak64.py --out k64-out --summary-only                    # rebuild summary.json

Each timed batch (`gate_run`) writes one JSON report, with its finished units under
`units`. `results/` keeps these reports. To merge unit files from long runs with batch reports:

    python merge64.py --out merged results/kb-v1.json results/kc-v1.json results/kd-v1.json results/ke-v1.json --units-dir k64-out

This keeps the first copy of each (cell, orbit) and checks that any second copies agree. It
also checks that every source ran the same code (module hashes), then writes
`merged/summary.json`. Its `statement` says "no Kakeya set with 47 points" only when all 432
units are present, every source's controls passed and no allowed hit was found.

On a Linux machine, `inspiron/run-k64.sh` fetches the code, uses PyPy when uv can install it,
and runs at the lowest CPU weight. Each finished unit is written to `units/a-b-i.json` right
away.

## History

- 2026-12-04, first filing: the timed gate batch stopped at its first line because the folder
  constant `K60` was shadowed by the imported module `kak60` (imported as `K60`). The folder
  constants are now `DIR52`, `DIR58`, `DIR60`. No search logic changed.
- 2026-12-04, second filing (kb-v1): controls ok, 31 units, no hit.
- 2026-12-04, third filing: batches kc-v1 (the 16 small and middle cells: 229 units, 112 s wall)
  and kd-v1 ((7,8) complete; (8,8) orbits 0-13, 460 s wall), `merge64.py` and its test.
- 2026-12-04, fourth filing (not committed): ke-v1 ran ((8,8) 14-37, controls ok, no hit);
  kf-v1 never wrote a report, so that commit did not land.
- 2026-12-05, fifth filing: `results/ke-v1.json`, `test_k64_merge3.py` and batch kg-v1.
