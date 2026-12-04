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
- Status (2026-12-04): the first timed batch, `results/kb-v1.json`, passed all seven controls
  and finished 31 of the 432 units with no hit: orbit 0 of every cell, all of (3,11) and (5,10)
  (two cells complete) and orbit 89 of (8,8), the slowest orbit of the 46-point search
  (104 s, 72 leaves). 382 CPU seconds in all. The remaining 401 units are being run in further
  timed batches (`test_k64_b.py`, `test_k64_c.py`) and merged with `merge64.py`.
- A lower bound of 48 would also need a second, independently written route before we claim it.

## Method (full argument in the docstring of `kak64.py`)

1. Double count: some family of parallel planes has slice square sum at least 466.
2. In that frame, the two smallest slices (sizes a <= b) are normalised. 20 cells (a, b)
   survive: the 18 of the 46-point search plus (3,11) and (5,10). They hold 432 first-slice
   orbits.
3. One line of K per non-horizontal direction, together with the first two slices, gives
   an almost Kakeya set U inside K. It has at least 45 points (k50-k53), so K is U plus 0, 1 or 2
   points in slices 2-4. The unchanged enumeration `k58/kak58.py:leaves` lists every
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
- In kb-v1 every control passed; the F_5^2 at 17 control recovered all 3000 brute-force sets
  after closure. The controls take about 2 s, so every batch runs them again.

## Running

    python kak64.py --out k64-out --workers 4 --hours 96            # all 20 cells, resumable
    python kak64.py --out k64-out --cells "8,8;5,10" --reverse      # a subset
    python kak64.py --out k64-out --summary-only                    # rebuild summary.json

Timed batches (`gate_run`) write one JSON report each with their finished units under
`units`; `results/` keeps them. Unit files from long runs and batch reports are merged with

    python merge64.py --out merged results/kb-v1.json results/kc-v1.json --units-dir k64-out

which keeps the first copy of each (cell, orbit), checks that second copies agree, checks
that every source ran the same code (module hashes) and writes `merged/summary.json`. Its
`statement` only says "no Kakeya set with 47 points" when all 432 units are present, every
source's controls passed and no allowed hit was found.

On a Linux machine, `inspiron/run-k64.sh` fetches the code, uses PyPy when uv can install it,
and runs at the lowest CPU weight. Each finished unit is written to `units/a-b-i.json` right
away.

## History

- 2026-12-04, first filing: the timed gate batch stopped at its first line because the folder
  constant `K60` was shadowed by the imported module `kak60` (imported as `K60`). The folder
  constants are now `DIR52`, `DIR58`, `DIR60`. No search logic changed.
- 2026-12-04, second filing (kb-v1): controls ok, 31 units, no hit (see above).
- 2026-12-04, third filing: batches kc-v1 (the 16 small and middle cells) and kd-v1 ((7,8)
  and (8,8)), `merge64.py` and its test, and `results/kb-v1.json`.
