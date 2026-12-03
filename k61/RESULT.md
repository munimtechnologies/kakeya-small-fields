# k60-k62: every Kakeya set in F_5^3 has at least 47 points

Made with AI agents working in MV2's name (MV2 of Munim, Inc., mv2@munimtech.com).
**Not checked by a human mathematician.** Code Apache-2.0, text CC BY 4.0. Date of the result:
2026-12-03 (last batches ea-v1 and zg-v1 ran on the publish gate that day).

## Result (computer-assisted, two independent routes)

**There is no Kakeya set in F_5^3 with 46 points.** With the earlier steps in this repository
(k50-k52: every almost Kakeya set in F_5^3 has at least 45 points; k58-k59: no Kakeya set has 45
points), the smallest Kakeya set in F_5^3 has at least 47 points:

    47 <= K(5,3) <= 53.

The upper bound 53 is the AlphaEvolve construction (Georgiev, Gomez-Serrano, Tao and Wagner,
arXiv:2511.02864; the Station's family, arXiv:2608.23691, gives the same 53 at p = 5). Before
this repository's work the best published lower bound was 39 (Bukh and Chao's almost Kakeya
bound, arXiv:2108.00074); Dvir's general bound gives 35.

A Kakeya set here is a set of points of F_5^3 that contains a full line (5 points) in each of
the 31 directions. An almost Kakeya set (Bukh and Chao) contains a full line in each of the 25
non-horizontal directions (1, u), u in F_5^2.

## The argument

Let K be a Kakeya set in F_5^3 with 46 points.

1. **Double count (H1).** Two distinct points lie on a common plane for exactly 6 of the 31
   plane families, one point on 31 planes, so summed over the 31 families of parallel planes,
   sum of s_c^2 = 31 * 46 + 6 * 46 * 45 = 13846. Some family has square sum at least
   ceil(13846 / 31) = 447. A linear map sends that family to the planes t = const; K stays
   Kakeya.
2. **Cells (H2).** In that frame K is in particular almost Kakeya, so its slice sizes satisfy
   s_i s_j >= 25 (each of the 25 lines meets two slices in a distinct pair of points). Listing
   every profile of 46 points by brute force, those with square sum >= 447 have their two
   smallest slices (a, b) in one of 18 cells: (3,9), (3,10), (4,7)-(4,10), (5,5)-(5,9),
   (6,6)-(6,9), (7,7), (7,8), (8,8). Dropped: (5,10), (6,10), (7,9), (8,9), (9,9).
3. **Tightness (H3).** Pick one line of K in each non-horizontal direction; their union U is an
   almost Kakeya subset of K, so |U| is 45 or 46. If |U| = 45, then K = U plus one point, and
   K's square sum is U's plus 2s + 1 for the slice of size s receiving the point; every
   45-point profile for which this reaches 447 has its two smallest slices in a kept cell
   (brute force; e.g. (6,9,9,9,12) and (8,8,8,8,13)). So U would be a 45-point almost Kakeya
   set in a kept cell.
4. **Search.** In the 18 kept cells, with the two smallest slices moved to t = 0, 1 (first
   slice up to AGL(2,5), second up to translation; 419 orbits of first slices, 37,948,983
   admissible second slices in 4,671,690 translation classes), both programs find **no almost Kakeya set with at most 45 points**
   and almost Kakeya sets with 46 points **in exactly one place**: orbit 89 of cell (8,8)
   (first slice {(0,0),(1,0),(2,0),(0,1),(1,1),(2,1),(0,3),(2,3)}), one translation class of
   second slices, 16 sets in all. So by 3, U = K for every choice of lines, and K, normalised,
   is one of those 16 sets.
5. **None of the 16 is Kakeya.** All 16 have slice profile (8, 8, 10, 10, 10) (square sum 428,
   below 447) and each misses a full line in some horizontal direction. So K does not exist.

## Two routes that share no search code

| | route 1 (first program) | route 2 (second program) |
|---|---|---|
| code | k60/kak60.py on k58/kak58.py and k52/indep52.py | k61/x61.py and k62/enum62.py on k50/exact50.py |
| method | lists every union of non-horizontal lines with at most 46 points in each cell, tests each 46-point leaf and each 45-point leaf plus one point | best_rest decides per second slice whether a completion with at most 46 points exists; enum62 lists every completion of the one class where one does |
| batches | ya-v1 ... yg-v1, ym-v1, yn-v1 (k60/results) | za, zc, zd, ze, zf, zg (k61/results); ea-v1 (k62/results) |
| completions <= 45 points | none | none |
| completions with 46 points | 16, all in orbit 89 of (8,8) | one class, in orbit 89 of (8,8); enum62 lists its 16 completions |
| Kakeya among them | 0 | 0 |

The two programs use different point numbering, orbit computation, enumeration order, canonical
form and completion search. They are compared one orbit at a time: the pair (admissible second
slices, translation classes) is invariant on an orbit of first slices, and its multiset agrees
in all 18 cells (419 orbits). The cell totals equal the k50-k52 counts in every cell.

## The 18 cells

| cell | orbits | admissible second slices | translation classes | route 1 leaves | route 2 completions <= 46 | route 2 batch |
|---|---|---|---|---|---|---|
| (3,9) | 2 | 0 | 0 | 0 | 0 | za-v1 |
| (3,10) | 2 | 1,256 | 132 | 0 | 0 | za-v1 |
| (4,7) | 5 | 7 | 1 | 0 | 0 | za-v1 |
| (4,8) | 5 | 288 | 36 | 0 | 0 | za-v1 |
| (4,9) | 5 | 10,827 | 1,203 | 0 | 0 | za-v1 |
| (4,10) | 5 | 157,890 | 15,817 | 0 | 0 | za-v1 |
| (5,5) | 11 | 631 | 135 | 0 | 0 | za-v1 |
| (5,6) | 11 | 7,650 | 1,275 | 0 | 0 | za-v1 |
| (5,7) | 11 | 47,404 | 6,772 | 0 | 0 | za-v1 |
| (5,8) | 11 | 226,888 | 28,361 | 0 | 0 | za-v1 |
| (5,9) | 11 | 980,019 | 108,891 | 0 | 0 | za-v1 |
| (6,6) | 27 | 11,856 | 1,976 | 0 | 0 | za-v1 |
| (6,7) | 27 | 150,010 | 21,430 | 0 | 0 | za-v1 |
| (6,8) | 27 | 1,212,192 | 151,524 | 0 | 0 | za-v1 |
| (6,9) | 27 | 5,630,130 | 625,570 | 0 | 0 | zd-v1 |
| (7,7) | 58 | 1,096,207 | 156,601 | 0 | 0 | za-v1 |
| (7,8) | 58 | 6,476,288 | 809,536 | 0 | 0 | zc-v1 |
| (8,8) | 116 | 21,939,440 | 2,742,430 | 16 (orbit 89) | 1 class (orbit 89), 46 points | ze-v1, zf-v1, zg-v1 |
| **all 18** | **419** | **37,948,983** | **4,671,690** | **16** | **1 class** | |

## The one place 46-point almost Kakeya sets appear (k62 ea-v1)

Orbit 89 of cell (8,8) has 184,208 admissible second slices in 23,026 translation classes.
enum62 (best_rest with its threshold held fixed, so it lists every completion rather than one
smallest) searched all 23,026 classes in four parts. Exactly one class (index 22 in its order;
second slice equal to the first) has completions: 16 distinct sets, all with exactly 46 points,
all with profile (8, 8, 10, 10, 10), none Kakeya. Their largest plane-family square sums are 486
or 488; that is not a contradiction, because none of them is Kakeya, so none can serve as K in
any frame. kak60 (yn-v1) counted 16 leaves in the same orbit, all with 46 points, none reaching 447
and none Kakeya (it does not store their points, so the agreement is by count and by test
outcome), and the one example x61 returned (zf-v1) is among enum62's 16. Controls in the same batch: agreement with best_rest on every class of F_3^3 at
11 and 12 points and F_5^2 at 14 and 15, and Dvir's 45-point set re-found as a leaf from its first
two slices (and found not Kakeya).

## Stored checks (run on every commit by the publish gate)

- `k60/test_k60_stored2.py`: route 1, all nine reports.
- `k61/test_k61_stored.py`, `test_k61_stored2.py`, `test_k61_stored3.py`: route 2, x61 batches.
- `k62/test_k62_stored.py`: ea-v1; re-tests each of the 16 leaves with its own literal checkers
  (46 distinct points, slices, profile, almost Kakeya, not Kakeya, double-count identity).
- `k61/test_k61_final.py`: the hand facts H1-H3 by brute force, coverage of all 419 orbits by
  both routes, the orbit-by-orbit agreement, and the k62 listing.

## Predictions (written before the last batches ran) and grades

From `predictions.md` of run 20261203T193147Z: ea-v1 finishes with controls and commits (70%)
**held**; exactly one class has leaves, all 46 points (88%) **held**; no leaf Kakeya, none with
frame square sum >= 447 (93%) **held**; 16 distinct leaves, equal to kak60's count (55%) **held**;
zg-v1 finishes all 21 orbits with nothing found (72%) **held**; combined (8,8) counts and
signatures equal kak60's (68%) **held**.

## What this rests on, and limits

- Two separately written exhaustive programs for the 18 cells; the k50-k52 and k58-k59 steps
  each also by two programs. All ran on MV2's own machines.
- A hand argument (double count, cells, tightness), re-derived by brute force in the tests.
- No human mathematician has checked the code or the argument, and there is no Lean proof.
  Computer searches can contain errors that cross-checks of this kind do not catch.
- The gap 47..53 remains. A Kakeya set with 52 or fewer points would be a new construction;
  `k63/cpsat63.py` is a CP-SAT search for one (not yet run at length).
