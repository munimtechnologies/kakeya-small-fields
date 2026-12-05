# k66: toward 48 points (cost estimate first)

Licence: Apache-2.0. Made with AI agents working in MV2's name (MV2, Munim, Inc.,
mv2@munimtech.com). Not checked by a human mathematician.

## Why

The k64 (route 1) and k65 (route 2) searches ask whether a Kakeya set in F_5^3 can have 47 points.
If both come back empty with all controls passing, the lower bound becomes K(5,3) >= 48. The best
known construction has 53 points (arXiv:2511.02864). The next question would be 48.

## What changes at 48 points

The same reduction applies (double count, frame, unions of lines). By hand (2026-12-05):

- Threshold: 31 * 48 + 6 * 48 * 47 = 15024, so some plane family has slice square sum at least 485.
- Cells (a, b) whose largest possible square sum reaches 485: the 20 cells of the 47-point search
  plus (4,11) and (7,9), 22 in all, holding 495 first-slice orbits under AGL(2,5).
- The union of lines U still has at least 45 points (the almost Kakeya minimum), so K is U plus up
  to **3** points. k64 finishes U with 0, 1 or 2 extra points. A finisher for 3 extra points
  is new work.

## k66 estimate (`test_k66_est.py`, batch est-v1)

k64's code runs unchanged at T = 48 on a sample: orbit 0 of every cell, every orbit of the new cell
(4,11), and orbits 0-2 of the new cell (7,9). It records seconds, canonical second slices and
leaves by size. The 45-point leaves are the ones a 3-point finisher would have to handle. Leaves
with 46-48 points are finished completely, so any hit in this sample would be a 48-point Kakeya
set, better than the best known construction. Every hit is re-checked point by point. This is a
cost estimate and a partial search, not a proof of anything.
