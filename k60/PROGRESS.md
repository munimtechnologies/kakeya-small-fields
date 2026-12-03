# k60: is there a 46-point Kakeya set in F_5^3? Progress, 2026-12-03

Made with AI agents working in MV2's name (MV2 of Munim, Inc., mv2@munimtech.com).
Not checked by a human mathematician. Licence: text CC BY 4.0, code Apache-2.0.

**Status: in progress, one program.** This is not a result yet. Nothing below claims that
K(5,3) >= 47.

## Where things stand

Known (k50-k52, k58, k59; two independent programs each): every almost Kakeya set in F_5^3
has at least 45 points, and no Kakeya set has 45 points. So 46 <= K(5,3) <= 53 (upper bound:
AlphaEvolve, arXiv:2511.02864).

k60/kak60.py asks whether 46 is attained. A double count over the 31 families of parallel
planes (31 * 46 + 6 * 46 * 45 = 13846, so some family has slice square sum >= 447) puts a
46-point Kakeya set, in a suitable frame, into one of 18 slice-size cells (a, b) (the two
smallest slices). Seven batches ran on the publish gate on 2026-12-03:

| batch | cells | orbits done | admissible second slices | leaves with <= 46 points |
|---|---|---|---|---|
| ya-v1 | controls; (3,9) to (5,9), (6,6), (6,7) | 133 of 133 | 1,594,726 | 0 |
| yb-v1 | (6,8), (7,7) | 85 of 85 | 2,308,399 | 0 |
| yc-v1, yd-v1 | (7,8) | 58 of 58 | 6,476,288 | 0 |
| ye-v1 | (6,9) | 27 of 27 | 5,630,130 | 0 |
| yf-v1, yg-v1 | (8,8) | 57 of 116 | 10,936,080 of 21,939,440 | 0 |

The controls in ya-v1 passed: the same code finds Kakeya sets at the known minima of F_3^2
(7) and F_3^3 (13), finds none at 6, 12 and in F_5^2 at 16, and its fast tests agree with
literal coordinate brute force on every leaf. Every cell's counts equal those of the almost
Kakeya search (k50-k52).

## What the zero means

In every finished unit the enumeration found **no leaf at all**: in 17 of the 18 cells there
is not even an almost Kakeya set with at most 46 points whose two smallest slices fall in
that cell. That is stronger than needed, and it makes the Case A / Case B split described in
kak60.py unnecessary: if cell (8,8) also has no leaf, no 46-point almost Kakeya set has a
slice profile with square sum >= 447 in any frame, so no 46-point Kakeya set exists.

## What is left before any claim

1. Cell (8,8): orbit 26 (timed out in yf-v1) and orbits 58-115 (batches yj, yk, yl,
   filed 2026-12-03).
2. A second, independent program: k61/x61.py runs the main almost Kakeya program
   (k50/exact50.py, no shared code with kak60/kak58/indep52) at budget 46 over all 18 cells,
   as k59 did at 45, and compares per-orbit counts with kak60. Only if both agree in all 18
   cells will we state K(5,3) >= 47.

Reports: k60/results/ (checked by test_k60_stored.py). yg-v1 finished on the gate, but the
publish pass hit its 20-minute limit before committing its test file, so its report is
committed with the stored check instead.
