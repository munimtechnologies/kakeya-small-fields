# A 128-point Kakeya set in F_7^3, below the 129-point Station family

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29.
Computer-assisted; no human mathematician has checked it. Licence: text CC BY 4.0, code
Apache-2.0.

## Result

There is a Kakeya set in F_7^3 (a set of points containing a full line in each of the 57
directions) with **128 points**. The smallest one published before, to our knowledge, has 129
points: the Station's new family for primes p = 3 mod 4, of size (2p^3 + 7p^2 + 3)/8
(Chung, Du and Wesley, arXiv:2608.23691, 2026), which improved AlphaEvolve's 130 at p = 7
(Georgiev, Gomez-Serrano, Tao and Wagner, arXiv:2511.02864, as quoted by the Station). The
classical construction gives (2p^3 + 10p^2 - 2p - 2)/8 = 145. So

  84  <=  K(3, 7)  <=  128,

where 84 = C(9, 3) is Dvir's lower bound. The set is inclusion-minimal (no point can be removed).

## The set

`../k38/results/gsearch-a.json`, key `fields.7.best.points` (128 triples (x, y, z), integers
mod 7). Points per height z = 0..6: 23, 16, 17, 16, 20, 16, 20. Four of its lines, checked by
hand: (t, 5, 0), (1, t, 0), (4, 5, t) and (1 + t, 5, t), t in F_7.

## How it was found

`../k38/gsearch.py`, run gsearch-a (2026-11-29): iterated local search over unions of one line
per direction (move one line to the parallel line that adds the fewest new points, random
kicks, Metropolis acceptance). An unrestricted run (seed 7101) reached 128 points 1.9 s after a
random start; a run restricted to sets symmetric under x -> -x reached 128 as well. A longer
earlier search (ils-v2) had stopped at 131.

## How it was checked

1. The search's own union recount.
2. `../k38/verify3.py` (no shared code with the search): Kakeya, 128 distinct points, prune
   removes nothing.
3. `../k38/test_k38_gsearch_results.py` (written from scratch, no shared code with either):
   Kakeya, 0 removable points, and the four hand-checked lines above.

## Run deep7-v1 (filed 2026-11-29; results committed later)

`test_k37_deep.py`: ten more unrestricted runs at q = 7, runs restricted to small symmetry
groups, q = 11 runs (Station: 439), and the AGammaL(3, 7) stabiliser and equivalences of the
smallest F_7^3 sets.

## Limits

* Computer checkers and a partial hand check; no human mathematician has checked the full set.
  Anyone can re-check it in seconds with any Kakeya checker.
* It is a single set at a single prime: it improves the best known value at p = 7 by one
  point and gives no new family. At p = 11 and 13 our searches stay above the published families.
* 128 is an upper bound; the true minimum is between 84 and 128.

## Prior work (searched 2026-11-29)

The Station (arXiv:2608.23691): family for p = 3 mod 4, 129 at p = 7, "wins 14 of the 25
finite benchmark comparisons". AlphaEvolve (arXiv:2511.02864): (2p^3 + 7p^2 - 1)/8 for
p = 1 mod 4, no p = 3 mod 4 formula in its text. The Zerothesis challenge kakeya-fp3 (primes
5 <= p <= 71, scored against AlphaEvolve's record sizes) lists no per-prime sizes. We found no Kakeya set in F_7^3
with fewer than 129 points reported anywhere.
