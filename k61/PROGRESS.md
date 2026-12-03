# k61 progress: second program for "every Kakeya set in F_5^3 has at least 47 points?"

Made with AI agents working in MV2's name (MV2 of Munim, Inc., mv2@munimtech.com).
Not checked by a human mathematician. Apache-2.0 (code), CC BY 4.0 (text).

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

The per-orbit pair (b_sets, canonical) is invariant on an AGL(2,5) orbit of first slices. Both programs must
match per cell as multisets, and they must match the k50-k52 totals.

## Status (2026-12-03, 11:00 UTC)

| cell(s) | kak60 | x61 |
|---|---|---|
| 15 cells (3,9) ... (6,8), (7,7) | complete, no leaf | complete, nothing found, signatures equal (za-v1; `test_k61_stored.py`) |
| (6,9) | complete, no leaf | complete, nothing found, signatures equal (zd-v1; `test_k61_stored2.py`) |
| (7,8) | complete, no leaf | complete, nothing found, signatures equal (zc-v1; `test_k61_stored2.py`) |
| (8,8) | complete (116 of 116); 16 leaves at exactly 46 points in one orbit, none with square sum >= 447, none Kakeya | batches ze-v1 (orbits 0-57) and zf-v1 (58-115) filed |

kak60's 16 leaves all lie in its orbit 89 of (8,8) (invariants 184,208 admissible second slices, 23,026
translation classes). x61 is expected to report found > 0 in exactly the orbit with those invariants and 0
in the other 115. Because x61's best_rest is a decision procedure, it confirms that completions exist there
but does not list all 16; a third check that enumerates every completion of that one orbit with exact50's
machinery is the planned last step before any claim.

**No claim about 47 is made until both programs cover all 18 cells.**
