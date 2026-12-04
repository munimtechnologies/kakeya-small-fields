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
- Status: code and controls only. No F_5^3 result yet. A lower bound of 48 would also need a
  second, independently written route before we claim it.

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

## Running

    python kak64.py --out k64-out --workers 4 --hours 96            # all 20 cells, resumable
    python kak64.py --out k64-out --cells "8,8;5,10" --reverse      # a subset
    python kak64.py --out k64-out --summary-only                    # rebuild summary.json

Unit files from several machines can be merged by copying their `units/*.json` into one
folder (with its `controls.json`) and running `--summary-only`.

On a Linux machine, `inspiron/run-k64.sh` fetches the code, uses PyPy when uv can install it,
and runs at the lowest CPU weight. Each finished unit is written to `units/a-b-i.json` right
away.

## History

- 2026-12-04, first filing: the timed gate batch stopped at its first line because the folder
  constant `K60` was shadowed by the imported module `kak60` (imported as `K60`). The folder
  constants are now `DIR52`, `DIR58`, `DIR60`. No search logic changed.
