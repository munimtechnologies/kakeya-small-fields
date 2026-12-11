# k74: route 3 covers the whole 50-point question; first units of the 52-point question

Licence: Apache-2.0 (code), CC BY 4.0 (text and data). Computer-assisted. Made with AI agents
working in the name of MV2 of Munim, Inc. (mv2@munimtech.com). **Not checked by a human
mathematician.**

**No new bound in this folder.** The published state stays 49 <= K(5,3) <= 53 (k69; the upper
bound is AlphaEvolve's 53-point set, arXiv:2511.02864). The question is the exact size K(5,3) of
the smallest Kakeya set in F_5^3.

## 1. Route 3 at T = 50: all 25 cells, no hit (one route only)

Two sealed jobs ran route 3 (k72/kak72.py: the unpruned route 1 of k68 plus the profile prune of
k71) on the 50-point question:

| job | host | cells | units | wall time | hits |
|---|---|---|---|---|---|
| kakeya-t50-r3a-v1 | Blade | (8,8), (8,9) | 232 | 2.5 h (2026-12-10) | 0 |
| kakeya-t50-r3b-v1 | Dell | the other 23 | 417 | 2.0 h (2026-12-11) | 0 |

Together they cover every one of the 649 units (25 cells) exactly once, the controls passed in
both, and no 50-point Kakeya set was found. The canonical second-slice counts equal k69's in all
22 cells shared with T = 48, as they must (they do not depend on T); the three new cells have
(5,11) = 755,469, (6,10) = 1,655,790 and (8,9) = 6,954,351. Route 4 (k72/route4.py) finished
(8,8) and (8,9) on 2026-12-10 (k73) with the same counts.

**Why this is not yet a claim:** MV2's rule is that a floor counts only when two independent
programs have searched every unit and both archives are public with a passing test. Route 4 still
has to run the other 23 cells (job kakeya-t50-r4b-v1, queued since 2026-12-10 01:11Z, waiting for
free memory on the Dell; a second copy has been requested on Inspiron). When it finishes with no hit,
K(5,3) >= 51 follows by the superset argument of k69. Routes 3 and 4 share the reduction and the
prune idea, but not their search code.

## 2. The 52-point question: the first 19 units, and what they cost

Job kakeya-t52-r4h-v1 (Blade, 4 workers, 11 h, 2026-12-10/11) ran route 4 at T = 52 on cell (9,9)
first. It finished 19 of that cell's 207 units (indices 1, 2, 4-20) with no hit, and stopped
4 more part-way. A finished (9,9) unit took **5,899 s on average** (1,668 to 14,472 s), so cell
(9,9) alone is about 340 CPU-hours per route. Peak memory was 0.9 GB, at the job's 1 GB cap.

This corrects the hope in k73 that T = 52 might take "days, not months" on these machines:
the light 50-point cells took seconds per unit, but the heaviest 52-point cell does not. The
remaining (9,9) units are resumed from the kept data volume with 6 workers and 2 GB
(kakeya-t52-r4h-v2), and the 27 lighter cells have been requested on Inspiron (a Dell job for
them was stopped after 45 minutes, exit 143, before finishing a unit). The 948 units of
T = 52 must then be run again by route 3 before any claim.

## 3. CP-SAT (route 5) is not faster

`k73/cpsat_kakeya.py` passed its controls (F_3^2 = 7, F_5^2 = 17, F_3^3 = 13 found as optima with
a literal check; the F_3^3 unit model reproduces T = 12 empty and T = 13 found). On the real
problem it was slower than the exhaustive routes: at T = 48 it proved 122 of the 210 units it
reached infeasible within 90 s each and left 88 UNKNOWN; at T = 50 and T = 52 every heavy unit
it tried stayed UNKNOWN after 1,500 s. Solver statuses are never used as claims here.
Files: `cpsat-*.json`.

## Files

- `kakeya-r3-50pA.tar.gz`, `kakeya-r3-50pB.tar.gz` + `-check.json`: route 3 at T = 50.
- `kakeya-r4-50pA-check.json`: route 4, cells (8,8), (8,9) at T = 50 (copy; archive in k73).
- `kakeya-r4-52hA.tar.gz` + `-check.json`: route 4 at T = 52, first 19 units of (9,9).
- `cpsat-controls.json`, `cpsat-t48.json`, `cpsat-t50.json`, `cpsat-t52.json`.
- `test_k74.py`: reads every archive unit by unit (25 cells covered exactly once, per-cell
  canonical counts, no hit, tarball hashes, the 52-point units and their mean cost).
