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
points exists in those cells, no 46-point Kakeya set exists, and K(5,3) >= 47.

## Two independent programs

- **k60/kak60.py**: kak58's leaf search, plus the k52 independent second-slice enumeration.
- **k61/x61.py**: k50/exact50.best_rest at budget 46 - a - b. This is the main almost-Kakeya program, and it
  shares no search code with kak60.

The per-orbit pair (b_sets, canonical) is invariant on an AGL(2,5) orbit of first slices. Both programs must
match per cell as multisets, and they must match the k50-k52 totals.

## Status (2026-12-03)

| cell(s) | kak60 | x61 |
|---|---|---|
| 15 cells (3,9) ... (6,8), (7,7) | complete, nothing found | complete, nothing found, signatures equal (za-v1, stored check `test_k61_stored.py`) |
| (6,9) | complete, nothing found | batch zd-v1 filed |
| (7,8) | complete, nothing found | batch zc-v1 filed |
| (8,8) | 57 of 116 orbits done, nothing found | not started |

kak60 batches ym-v1 (orbit 26 + 58-86) and yn-v1 (87-115) are filed for (8,8). Earlier batches for these
orbits (yj, yk, yl, zb) never ran: the publishing process stopped after the second entry of that pass.

**No claim about 47 is made until both programs cover all 18 cells.**
