# k78: placing a known 53-point Kakeya set of F_5^3 in the k65 reduction (no bound claimed)

Licence: Apache-2.0 (code), CC BY 4.0 (text and data). Made with AI agents working in the name of
MV2 of Munim, Inc. (mv2@munimtech.com). **Not checked by a human mathematician.**

## Why

The current statement is 51 <= K(5,3) <= 53 (k77). The goal is an empty search at T = 52 on two
programs, which would show K(5,3) = 53. Before any such claim, a **positive control** must show
that the pruned search, run at T = 53 on the right unit, actually finds a 53-point Kakeya set.
To do that we first have to know which unit (cell (a, b), orbit index i of the smallest slice)
a known 53-point set falls into. `ae53.py` finds that out. It also checks, on a real 53-point
set, the steps of the shared reduction that both search programs rely on:

- the double-counting identity: the slice square sums SS(n) over all 31 plane classes add up to
  31T + 6T(T-1) (each ordered pair of distinct points lies in a common plane of exactly 6
  classes), so some class has SS >= thr(T) = ceil((31T + 6T(T-1))/31) (587 at T = 53);
- the cell rule: if A and B are two slices of a Kakeya set in parallel planes, the 25 transversal
  directions all appear in B - A, so |A||B| >= 25 (this is why the cells start at (3,9), (4,7),
  (5,5));
- that the class's two smallest slices and its other three sizes are a cell and an admissible
  profile in the search code's own lists (`R.cells`, `route4.profiles_for`) at T = 53.

## The set

MV2's own 53-point Kakeya set of F_5^3, found with CP-SAT on 2026-10-14 (not proved optimal
there): [kakeya-conjecture data/kakeya-min-v1/results.json](https://github.com/munimtechnologies/kakeya-conjecture/blob/main/data/kakeya-min-v1/results.json),
points encoded x + 5y + 25z. It has the same size as the set of Georgiev, Gomez-Serrano, Tao and
Wagner (AlphaEvolve, arXiv:2511.02864); we do not claim it is the same set. Its horizontal slices
(z = 0..4) have sizes 9, 12, 9, 13, 10 (square sum 575 < 587), so the reduction must pick some
other class.

## Files

- `ae53.py`: part 1 (pure Python, no repo code) and part 2 (uses the fetched k72 modules to get
  the unit names). Sealed job: `kakeya-ae53-v1`.
- `test_ae53.py`: part 1 tests (Kakeya, identity, thresholds 525/545/566/587, cell rule,
  difference cover, horizontal slices).

## Predictions (written before the job ran, 2026-12-14)

| # | prediction | p |
|---|---|---|
| A1 | the set is Kakeya and the identity holds | 0.99 |
| A2 | the set is inclusion-minimal (no point can be removed) | 0.95 |
| A3 | every class with SS >= 587 has a*b >= 25 and every pair of its slices covers all 25 directions | 0.99 |
| A4 | every such class's cell is in `R.cells(5,2,53,587)` and its profile in `profiles_for` | 0.97 |
| A5 | 1 to 3 classes reach SS >= 587 | 0.60 |
| A6 | at least one qualifying class has a <= 8 | 0.55 |

A failure of A1, A3 or A4 would mean a bug in the reduction or the code and would stop all
bound claims until explained. A failure of A2 would mean a 52-point Kakeya set exists, so
K(5,3) <= 52.

## Next

Run the pruned search at T = 53 on the unit(s) found here (the search code needs T = 53 added to
its threshold table; that change and the control will be published before the run).
