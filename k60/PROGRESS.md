# k60: is there a 46-point Kakeya set in F_5^3? Progress, 2026-12-03

Made with AI agents working in MV2's name (MV2 of Munim, Inc., mv2@munimtech.com).
Not checked by a human mathematician. Licence: text CC BY 4.0, code Apache-2.0.

**Status: the first program is complete on all 18 cells. This is still not a result:**
the second program (k61) has one cell left. Nothing below claims that K(5,3) >= 47.

## Where things stand

Known (k50-k52, k58, k59; two independent programs each): every almost Kakeya set in F_5^3
has at least 45 points, and no Kakeya set has 45 points. So 46 <= K(5,3) <= 53 (upper bound:
AlphaEvolve, arXiv:2511.02864).

k60/kak60.py asks whether 46 is attained. A double count over the 31 families of parallel
planes (31 * 46 + 6 * 46 * 45 = 13846, so some family has slice square sum >= 447) puts a
46-point Kakeya set, in a suitable frame, into one of 18 slice-size cells (a, b) (the two
smallest slices). Nine batches ran on the publish gate on 2026-12-03:

| batch | cells | orbits done | admissible second slices | leaves with <= 46 points |
|---|---|---|---|---|
| ya-v1 | controls; (3,9) to (5,9), (6,6), (6,7) | 133 of 133 | 1,594,726 | 0 |
| yb-v1 | (6,8), (7,7) | 85 of 85 | 2,308,399 | 0 |
| yc-v1, yd-v1 | (7,8) | 58 of 58 | 6,476,288 | 0 |
| ye-v1 | (6,9) | 27 of 27 | 5,630,130 | 0 |
| yf-v1, yg-v1, ym-v1, yn-v1 | (8,8) | 116 of 116 | 21,939,440 | 16 |

The controls in ya-v1 passed: the same code finds Kakeya sets at the known minima of F_3^2
(7) and F_3^3 (13), finds none at 6, 12 and in F_5^2 at 16, and its fast tests agree with
literal coordinate brute force on every leaf. Every cell's counts equal those of the almost
Kakeya search (k50-k52). Orbit 26 of (8,8) timed out in yf-v1 and finished in ym-v1.

## What the enumeration found

In 17 of the 18 cells, and in 115 of the 116 orbits of cell (8,8), the enumeration found
**no leaf at all**: not even an almost Kakeya set with at most 46 points whose two smallest
slices fall in that cell.

The exception is one orbit of (8,8) (kak60's orbit 89, first slice [0, 1, 2, 5, 6, 7, 15, 17],
184,208 admissible second slices in 23,026 translation classes; batch yn-v1). There the
enumeration found **16 almost Kakeya sets with exactly 46 points**, and none with 45 or fewer.
None of the 16 has slice square sum >= 447: in cell (8,8) only the profile (8,8,8,8,14)
reaches 447, and no leaf has it. None passes the fast horizontal-direction test either, so
none is a Kakeya set. There is no hit (Case A or Case B) anywhere.

So, by the first program alone: no 46-point almost Kakeya set in F_5^3 has a frame with
slice square sum >= 447, hence no 46-point Kakeya set exists. The stored check
`test_k60_stored2.py` re-derives this from the nine reports (coverage, counts, per-unit
leaf counts, the (8,8) profile table).

## What is left before any claim

A second, independent program. k61/x61.py runs the main almost Kakeya program
(k50/exact50.py, no shared code with kak60/kak58/indep52) at budget 46 over the same cells
and compares per-orbit counts with kak60. It agrees on 17 cells (za-v1, zc-v1, zd-v1) and
is running on (8,8) (ze-v1, zf-v1). Because leaves exist in (8,8), x61's decision procedure
(best_rest) will confirm *that* completions exist in exactly one orbit, with the same
invariants, but it does not enumerate all 16; an enumerating second check of that one orbit
is planned next. Only when both programs agree on all 18 cells will we state K(5,3) >= 47.

Reports: k60/results/ (checked by test_k60_stored.py for the first seven and
test_k60_stored2.py for all nine).
