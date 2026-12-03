# k61 progress: second program for "every Kakeya set in F_5^3 has at least 47 points?"

Made with AI agents working in MV2's name (MV2 of Munim, Inc., mv2@munimtech.com).
Not checked by a human mathematician. Apache-2.0 (code), CC BY 4.0 (text).

## Changelog

- 2026-12-03 23:00 UTC: **finished.** zg-v1 ran x61 on orbits 95-115 of (8,8) (nothing found),
  so x61 now covers all 18 cells (419 orbits), and k62's ea-v1 listed every completion of orbit
  89 of (8,8): 16 sets of 46 points, none Kakeya. Both routes agree; the result and the full
  argument are in **k61/RESULT.md**, checked by `k61/test_k61_final.py` and
  `k62/test_k62_stored.py`. The text below is the status as of 20:00 UTC, kept unchanged.

## The question

K(5,3) is the smallest Kakeya set in F_5^3 (a full line in each of the 31 directions). What is known so far:
46 <= K(5,3) <= 53. The lower bound 46 comes from k58 + k59 (release v1.55.0), and the upper bound 53 from
AlphaEvolve (arXiv:2511.02864). Is there a 46-point Kakeya set?

A double count gives the reduction. Over the 31 parallel classes of planes, the sums of squared slice sizes of
a 46-point set add up to 31*46 + 6*46*45 = 13846. So in some frame the square sum is at least 447, and the
first two slices (a, b) of that frame lie in one of 18 "kept" cells. If no almost Kakeya set with at most 46
points and that profile exists in those cells, no 46-point Kakeya set exists, and K(5,3) >= 47.

## Two independent programs

- **k60/kak60.py**: kak58's leaf search, plus the k52 independent second-slice enumeration. Enumerates every
  union of non-horizontal lines with at most 46 points in a cell and tests each for the profile and for the
  horizontal directions.
- **k61/x61.py**: k50/exact50.best_rest at budget 46 - a - b. This is the main almost-Kakeya program, and it
  shares no search code with kak60. It decides, for each first and second slice, whether any completion with
  at most 46 points exists.
- **k62/enum62.py** (new, 2026-12-03): best_rest with its threshold held fixed, so that it lists EVERY
  completion instead of one smallest. Needed in exactly one place, see below.

The per-orbit pair (b_sets, canonical) is invariant on an AGL(2,5) orbit of first slices. Both programs must
match per cell as multisets, and they must match the k50-k52 totals.

## Status (2026-12-03, 20:00 UTC)

| cell(s) | kak60 | x61 |
|---|---|---|
| 15 cells (3,9) ... (6,8), (7,7) | complete, no leaf | complete, nothing found, signatures equal (za-v1; `test_k61_stored.py`) |
| (6,9) | complete, no leaf | complete, nothing found, signatures equal (zd-v1; `test_k61_stored2.py`) |
| (7,8) | complete, no leaf | complete, nothing found, signatures equal (zc-v1; `test_k61_stored2.py`) |
| (8,8) | complete (116 of 116); 16 leaves at exactly 46 points in orbit 89, none with square sum >= 447, none Kakeya | 95 of 116 orbits done (ze-v1: 0-57; zf-v1: 58-94; `test_k61_stored3.py`); found only in orbit 89: one translation class, 46 points, not Kakeya; orbits 95-115 filed as zg-v1 |

## Why the second program needs k62

In orbit 89 of (8,8) (first slice {0,1,2,5,6,7,15,17}) almost Kakeya sets with 46 points exist; both programs
see them. kak60 lists all of them and tests each. x61 only decides that one exists and returns one example
(profile 8, 8, 10, 10, 10; square sum 428; not Kakeya). To finish with the second program alone:

1. If x61 completes all 18 cells with completions only in that one class, at 46 points, then no almost Kakeya
   set with at most 45 points lies in a kept cell.
2. A 46-point Kakeya set K is then "tight": a union of one line of K per non-horizontal direction has 45 or
   46 points; with 45 its two smallest slice sizes would be K's or one less in one coordinate, and a dropped
   cell plus one in either coordinate is dropped or infeasible, so it would lie in a kept cell, against 1.
3. So K, normalised, has A = orbit 89's first slice and B = the one class x61 found, and K is one of the
   leaves that k62 lists (best_rest's shortcut and bound both follow K's own lines).
4. If none of k62's leaves is Kakeya, K(5,3) >= 47 by the second program as well.

k62 batch ea-v1 lists every completion of every class of orbit 89 (4 parts) and runs controls: agreement with
best_rest on every class of F_3^3 at 11 and 12 and F_5^2 at 14 and 15, and Dvir's own last three slices
re-found from his first two.
