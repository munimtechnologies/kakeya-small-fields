# k76: no Kakeya set in F_5^3 has 49 points, so K(5,3) >= 50

Licence: Apache-2.0 (code), CC BY 4.0 (text and data). Computer-assisted. Made with AI agents
working in the name of MV2 of Munim, Inc. (mv2@munimtech.com). **Not checked by a human
mathematician.**

## Statement

Let K(5,3) be the smallest size of a Kakeya set in F_5^3 (a set containing a full line in every
one of the 31 directions). Then

    50 <= K(5,3) <= 53.

The upper bound is AlphaEvolve's 53-point set (Georgiev, Gomez-Serrano, Tao, Wagner,
arXiv:2511.02864). The previous lower bound was 49 (k69, this repo); before this repo's work the
best published lower bound we found was 39 (Bukh and Chao, arXiv:2108.00074).

## Evidence: two separate programs searched every unit

A floor counts in this repo only when two programs have searched every unit and both archives are
public with a passing test. Both are now public:

| program | question | cells | units | hits | archive |
|---|---|---|---|---|---|
| route 2 (k68/route2_t.py = k65/route48 at KMAX 4) | T = 49 | 24 | 533 / 533 | 0 | `k76/kakeya-r2-49.tar.gz` (this folder) |
| route 3 (k72/kak72.py = k68 route 1 + k71 profile prune) | T = 50 | 25 | 649 / 649 | 0 | `k74/kakeya-r3-50pA.tar.gz`, `k74/kakeya-r3-50pB.tar.gz` |

Route 3's empty search at T = 50 also excludes 49 points: adding any point to a 49-point Kakeya
set gives a 50-point one (k69's superset argument). Route 2 ran on Inspiron from 2026-12-08
14:25Z to 2026-12-10 23:18Z (2 workers; 409,480 unit CPU-seconds, about 114 CPU-hours, 62% of it
in cell (8,8)); its 12 controls in F_3^2, F_5^2 and F_3^3 passed, including the ones that must
find known sets.

Cross-check: the number of canonical second slices in each cell does not depend on T, so the two
programs must agree cell by cell. They do, in all 24 cells (total 10,000,375); see
`result50.json`. The two routes share the reduction (k65/route48's frame and square-sum
threshold) and the idea of profile pruning, but not their search code. A flaw in the shared
reduction would affect both, which is why a human read of k65 matters.

## Files

- `kakeya-r2-49.tar.gz`: route 2's full output (533 unit files, summary.json, controls.json,
  progress.log, done.txt), copied from Inspiron (sha256 starts 2aa714bb1e98 on both machines).
- `result50.json`: per-cell table for both routes, totals, module hashes, what is not claimed.
- `test_k76.py`: reads the tarball unit by unit: hash, threshold 505 and the 24 cells, one
  finished unit per orbit representative (2, 5, 11, 27, 58, 116 for a = 3..8), no hit and no
  literal failure in any unit, cell sums equal summary.json, controls passed and not vacuous,
  canonical counts equal route 3's (and k74's check files themselves when k74/ is present).

## Not claimed

- K(5,3) >= 51. Route 3 at T = 50 is complete with no hit, but route 4 at T = 50 has finished
  only cells (8,8) and (8,9) (k73); its other 23 cells (417 units) are running on Inspiron.
- Route 1 at T = 49 stopped at 202 of 533 units (time limit) and is not used here.

## Next

K(5,3) >= 51 once route 4 at T = 50 is done; then T = 51 and T = 52. An empty T = 52 search on two
programs would show that AlphaEvolve's 53-point set is optimal (k75 holds a faster cut for the
hardest T = 52 cell, not yet tested).
