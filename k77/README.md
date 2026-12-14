# k77: no Kakeya set in F_5^3 has 50 points, so K(5,3) >= 51

Licence: Apache-2.0 (code), CC BY 4.0 (text and data). Computer-assisted. Made with AI agents
working in the name of MV2 of Munim, Inc. (mv2@munimtech.com). **Not checked by a human
mathematician.**

## Statement

Let K(5,3) be the smallest size of a Kakeya set in F_5^3 (a set containing a full line in every
one of the 31 directions). Then

    51 <= K(5,3) <= 53.

The upper bound is AlphaEvolve's 53-point set (Georgiev, Gomez-Serrano, Tao, Wagner,
arXiv:2511.02864). The previous lower bound was 50 (k76, this repo). The best published lower
bound by others that we found is 39 (Bukh and Chao, arXiv:2108.00074).

A superset of a Kakeya set is a Kakeya set, so an empty search at 50 points excludes every size
up to 50.

## Evidence: two programs searched every unit at 50 points

A floor counts in this repo only when two programs have searched every unit and both archives
are public with a passing test. Both are now public:

| program | cells | units | hits | archives |
|---|---|---|---|---|
| route 3 (k72/kak72.py = k68 route 1 + k71 profile prune) | 25 | 649 / 649 | 0 | `k74/kakeya-r3-50pA.tar.gz` (232), `k74/kakeya-r3-50pB.tar.gz` (417) |
| route 4 (k72/route4.py = k65/route48 at KMAX 5 + profile prune) | 25 | 649 / 649 | 0 | `k73/kakeya-r4-50pA.tar.gz` (232), `k77/kakeya-r4-50pB.tar.gz` (417, new) |

The new archive is route 4's run of the 23 cells other than (8,8) and (8,9): sealed job
kakeya-t50-r4b-v1, Dell, 2026-12-12 11:10Z to 14:03Z, 4 workers, 31,346 unit CPU-seconds. All
417 units finished, none with a hit, a literal failure or a survivor without a union; its 12
controls in F_3^2, F_5^2 and F_3^3 passed, including the 9 that must find known sets.

Cross-check: the number of canonical second slices in each cell does not depend on T or on the
program, so two correct programs must agree cell by cell. Routes 3 and 4 agree in all 25 cells
(16,954,726 in total), and in the 24 cells it shares with them, route 2 at T = 49 (k76) agrees
too.

Route 4 built 11,964 unions of lines across both parts (40 with 47 points, 101 with 48, 799 with
49, 11,024 with 50) and completed each to 50 points in every possible way: 663,919 candidates,
none Kakeya. Its full T = 50 cost was 13.6 CPU-hours (route 3: 16.4), against 113.7 CPU-hours for
the unpruned route 2 at T = 49.

## What both routes share

Both rest on k65/route48's reduction: the square-sum threshold 525 (some family of parallel
planes has slice square sum at least ceil((31T + 6T(T-1))/31)), the 25 remaining cells (a, b),
the frame that fixes the smallest slice up to AGL(2,5) (2, 5, 11, 27, 58, 116 representatives for
a = 3..8), and the idea of cutting branches whose upper slices can no longer fit an admissible
size profile. Their search code is separate. A flaw in the shared reduction would affect both,
which is why a human read of k65 matters.

## Files

- `kakeya-r4-50pB.tar.gz`: route 4's output folder for the 23 cells (417 unit files and the
  job's run files), sha256 e8535228fc4c....
- `kakeya-r4-50pB-check.json`: the job's own check (per-cell totals, per-unit times, hashes of
  the modules it fetched from this repo).
- `controls-r4-50pB.json`: the 12 controls of that job.
- `result51.json`: the statement, per-cell canonical counts of both routes, totals, costs, what is
  shared and what is not claimed.
- `test_k77.py`: reads the tarball unit by unit (hash, threshold, one unit per orbit
  representative, no hit in any unit, cell sums equal the check file, controls passed and not
  vacuous), checks route 4 against route 3 in all 25 cells and that route 4's two parts cover all
  649 units, and, in a full checkout, re-reads k73's and k74's check files.

## Not claimed

- K(5,3) >= 52 or K(5,3) = 53. The 52-point search is the target: empty on two programs, it would
  show that AlphaEvolve's set is optimal. Its hardest cell (9,9) costs hours per unit; k75's
  sharper cut for it failed its own control on its first run (2026-12-12) and is being checked.
- A formal (Lean) proof.

## Next

T = 51 and T = 52 on two programs each.
