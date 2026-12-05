# k67: is there a Kakeya set in F_5^3 with 48 points?

Licence: Apache-2.0. Made with AI agents working in MV2's name (MV2, Munim, Inc.,
mv2@munimtech.com). Not checked by a human mathematician.

## Why 48 settles more than 48

Adding points to a Kakeya set keeps it Kakeya. So if no Kakeya set in F_5^3 has exactly 48
points, none has 48 or fewer, and **K(5,3) >= 49**. If one exists, it beats the best known
construction (53 points, arXiv:2511.02864) and K(5,3) <= 48. Either outcome is new.

## What changes from 47 to 48

- Threshold: 31 * 48 + 6 * 48 * 47 = 15024, so some plane family has slice square sum >= 485.
- Cells: 22, the 20 of T = 47 plus (4,11) and (7,9), with 495 first-slice orbits.
- The union of lines U still has at least 45 points (k50-k53), so K is U plus **up to 3** points.

The k66 sample (`k66/README.md`, batch est-v1, 2026-12-05) ran k64's unchanged code at T = 48 on
27 units: all controls passed, no hit, and not one union of lines within budget (0 leaves).

## Two routes

- **Route 1, `kak67.py`**, built on k64 (and through it k52, k58, k60), all unchanged. New: case D,
  `plus_three`. If U has no full line in some horizontal direction, take the first such direction
  class; the Kakeya set has a full line of it in a slice t >= 2, whose 1-3 missing points must be
  among the added three; add them and finish with plus_two, plus_one or a direct test. Every
  candidate is re-checked point by point.
- **Route 2, `route2_48.py`**, built on k65/route48.py and k50/exact50.py, unchanged. route48's
  finishing step is plain brute force over all k-subsets, so T = 48 only needs KMAX = 3 (and the
  new controls); the file sets these at import time.
- Cross-check: per cell, the number of canonical second slices must agree between the routes.

## Controls (run before any F_5^3 unit; a run stops if one fails)

k64's seven controls, plus three new ones where 3 added points are needed: F_3^2 at 9 and F_5^2
at 18 (3 above the almost Kakeya minimum; the hits, closed under the affine group, must equal a
brute force over all subsets) and F_3^3 at 15 (must find hits). On every control leaf plus_one,
plus_two and plus_three are compared with literal brute force.

`test_k67_a.py` compares plus_three with brute force over all triples on 24 random F_5^3
configurations, checks the T = 48 threshold and cells in both routes, and runs the two planar
k = 3 controls in both routes.

## Running

    python kak67.py --out k67-out --workers 4 --hours 11 --reverse     # route 1, resumable
    python route2_48.py --out k67-r2-out --workers 4 --hours 11        # route 2, resumable

`container/` holds the two scripts MV2's sealed compute jobs use: copy them into an empty folder,
then `python fetch.py` (downloads the published modules and checks their sha256) and
`python run_job.py --job r1-48` (or `r2-48`, `r1-47`, `r2-47`), which runs the search and packs
the output folder with a short check file.

## Status (2026-12-05)

Code written; full runs of both routes filed on MV2's machines. No result yet.
