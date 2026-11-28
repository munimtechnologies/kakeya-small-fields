# A 174-point Kakeya set in F_8^3, below the 176-point Kopparty-Saraf-Sudan set

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-28.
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
of the 64 points).

## How it was found

`ils38.py` (iterated local search over unions of one line per direction, run ils-v1, seed 8001)
found it 0.07 s after a random start, within 60 s of search; from the KSS start (seed 8002,
160 s) the search never left 176. At q = 4 the same search reaches 28 = K(3, 4) and never goes
below it (a control).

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

## Limits

* Two computer checkers and a partial hand check; no human mathematician has checked the full
  set. Anyone can re-check it in seconds with any Kakeya checker.
* 174 is only an upper bound. Run ils-v2 (`test_k38_ils2.py`) searches longer, at q = 3, 4, 5,
  7, 8 and 16, to see how far down it goes and whether KSS also loses at q = 16.
* We do not yet have a structural description or a general construction behind the set.

## Prior work (searched 2026-11-28)

KSS 176 (Saraf-Sudan 0808.2499); Kyureghyan-Muller-Wang (arXiv:1302.5591), whose Gold-function
and x^4 + x^3 constructions give 220 and more points at n = 3, q = 8 by our count; Lund-Saraf-Wolf
(arXiv:1609.01048), exact three-dimensional values open; AlphaEvolve (Georgiev, Gomez-Serrano,
Tao, Wagner, arXiv:2511.02864), three-dimensional constructions for primes p = 1 mod 4 only;
Dover-Mellinger and Blokhuis-De Boeck-Mazzocca-Storme, planar only. We found no Kakeya set in
F_8^3 with fewer than 176 points in any of them.
