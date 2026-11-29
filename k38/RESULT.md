# A 174-point Kakeya set in F_8^3, below the 176-point Kopparty-Saraf-Sudan set

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-28/29.
Computer-assisted; no human mathematician has checked it. Licence: text CC BY 4.0, code
Apache-2.0.

## Result

There is a Kakeya set in F_8^3 with **174 points**: a set containing a full line in each of the
73 directions. The smallest one known to us before was the Kopparty-Saraf-Sudan (KSS) set for
even q, with q^3/4 + 3q^2/4 = 176 points (Saraf and Sudan, arXiv:0808.2499). So the KSS set is
**not optimal in F_8^3**, although it is optimal in F_4^3, where K(3, 4) = 28 (our exhaustive
result, k34/RESULT.md and k34b/RESULT.md). The bounds for F_8^3 are now

  146  <=  K(3, 8)  <=  174,

where 146 is Bukh and Chao's lower bound q^n / (2 - 1/q)^(n-1) = 145.6... (arXiv:2108.00074,
evaluated by us at n = 3, q = 8); Dvir's original bound C(q + 2, 3) gives 120.

The set is inclusion-minimal: no point can be removed (verify3.py checks every point).

## The set

`results/ils-v1.json`, key `runs.q8_random.best_points`: 174 triples (x, y, z). Field F_8 =
F_2[x]/(x^3 + x + 1); an element is coded by the integer c0 + 2 c1 + 4 c2 of its coefficients,
so x = 2, x^2 = 4, x^3 = x + 1 = 3. The same run lists `best_choice`: for each of the 73
directions, the line of the set used for it (decoding in ils38.py). Points per height z = 0..7:
26, 19, 21, 23, 20, 24, 19, 22. Unlike KSS it contains no full plane (no height has more than 26
of the 64 points). 71 directions have exactly one line in the set, one direction has 4 and one
has 5 (`results/verify3-174.json`).

## How it was found

`ils38.py` (iterated local search over unions of one line per direction, run ils-v1, seed 8001)
found it 0.07 s after a random start, within 60 s of search; from the KSS start (seed 8002,
160 s) the search never left 176. At q = 4 the same search reaches 28 = K(3, 4) and never goes
below it (a control).

## Run ils-v2: a longer search at q = 3, 4, 5, 7, 8, 16 (results/ils-v2.json)

`ils2.py` (iterated local search and simulated annealing, any of these fields), about 6 minutes
in all; every best set re-checked and pruned by verify3.py (`test_k38_ils2.py`; re-checked again
from the committed file by `test_k38_ils2_results.py`).

| q | runs | best | reference |
|---|------|------|-----------|
| 3 | ILS, annealing | 13 | 13 = K(3, 3), exact (control) |
| 4 | ILS, annealing | 28 | 28 = K(3, 4), exact (control) |
| 5 | ILS, annealing | 53 | 53, AlphaEvolve (arXiv:2511.02864) |
| 7 | ILS, annealing | 131 | 129, the Station (arXiv:2608.23691) |
| 8 | 3 ILS + 2 annealing, random starts | 174 (three of five runs), 176 (two) | 174 (ils-v1), 176 (KSS) |
| 16 | ILS and annealing from random starts; ILS from KSS | 1730, 1775; 1216 | 1216 (KSS) |

So: at q = 8, three independent searches reached 174 again and none went below it. At q = 16
unrestricted local search is far from the KSS set and says nothing yet about whether KSS can be
beaten there. At q = 5 and q = 7 it does not beat the best known constructions (AlphaEvolve's
53 and the Station's 129 for primes p = 3 mod 4).

## How it was checked

1. `kcheck38.py` (table-free field arithmetic, every direction against every base point):
   Kakeya, and a greedy prune removes nothing (run ils-v1).
2. `verify3.py` (written later, no shared code: field built from coefficient lists with every
   axiom checked exhaustively, directions found by normalising all non-zero vectors, every line
   of every direction collected): Kakeya, 174 distinct points, 0 removable points, and three
   random affine images are again Kakeya (`test_k38_174.py`).
3. By hand: the lines (7, 6, t), (1 + t, 3, t), (7 + x t, 0, t), (t, 1, 3) and (4, t, 7),
   t in F_8, of directions (0, 0, 1), (1, 0, 1), (x, 0, 1), (1, 0, 0) and (0, 1, 0), are in the set
   (also asserted in the test).

## Next (filed 2026-11-29)

* `kstruct.py` / `test_k38_struct.py` (run struct-v1): the AGammaL(3, 8) stabiliser of each
  174-point set and whether the four 174-point sets found so far are equivalent; controls: the
  five classes of k34c must get their stabiliser orders 2, 4, 4, 6, 576.
* `gsearch.py` / `test_k38_gsearch_a.py`, `test_k38_gsearch_b.py` (runs gsearch-a, gsearch-b):
  local search restricted to sets invariant under a group of affine maps, at q = 3, 4, 5, 7, 8,
  11, 13 and 16.

## Limits

* Two computer checkers and a partial hand check; no human mathematician has checked the full
  set. Anyone can re-check it in seconds with any Kakeya checker.
* 174 is only an upper bound.
* We do not yet have a structural description or a general construction behind the set.

## Prior work (searched 2026-11-28 and again 2026-11-29)

KSS 176 (Saraf-Sudan 0808.2499); Kyureghyan-Muller-Wang (arXiv:1302.5591), whose Gold-function
and x^4 + x^3 constructions give 220 and more points at n = 3, q = 8 by our count; Lund-Saraf-Wolf
(arXiv:1609.01048), exact three-dimensional values open; AlphaEvolve (Georgiev, Gomez-Serrano,
Tao, Wagner, arXiv:2511.02864), three-dimensional constructions for primes p = 1 mod 4; the
Station (arXiv:2608.23691, 2026), a new three-dimensional family for primes p = 3 mod 4 and
finite benchmarks over prime fields only; Dover-Mellinger and Blokhuis-De Boeck-Mazzocca-Storme,
planar only. We found no Kakeya set in F_8^3 with fewer than 176 points in any of them.
