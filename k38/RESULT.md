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

**Also (run gsearch-a, 2026-11-29): a Kakeya set of 128 points in F_7^3.** Correction: an
earlier version of this file said this is below the best known. It is not: the Station's
verification notebook (Table 3.1, https://dualverse.ai/station/math/finite-field-kakeya/) already
lists a 128-point set at p = 7 (and 437 at p = 11). Ours ties it. See ../k37/RESULT.md.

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

| q | runs | best | reference |
|---|------|------|-----------|
| 3 | ILS, annealing | 13 | 13 = K(3, 3), exact (control) |
| 4 | ILS, annealing | 28 | 28 = K(3, 4), exact (control) |
| 5 | ILS, annealing | 53 | 53, AlphaEvolve (arXiv:2511.02864) |
| 7 | ILS, annealing | 131 | 128, the Station (notebook Table 3.1) |
| 8 | 3 ILS + 2 annealing, random starts | 174 (three of five runs), 176 (two) | 174 (ils-v1), 176 (KSS) |
| 16 | ILS and annealing from random starts; ILS from KSS | 1730, 1775; 1216 | 1216 (KSS) |

## Run struct-v1: symmetry of the 174-point sets (results/struct-v1.json)

`kstruct.py` computes AGammaL(3, q) stabilisers and equivalences (colour refinement, then every
affine semilinear map fixed by four base points). Controls passed: the five classes of 28-point
Kakeya sets of F_4^3 (k34c) get stabiliser orders 2, 4, 4, 576, 6 as published; the KSS set of
F_8^3 gets 8064 = 64 shears x 6 (GL_2(F_2)) x 7 scalings x 3 (Frobenius), as predicted; a moved
copy of a 174-point set is recognised.

* The four 174-point sets found from random starts (ils-v1 q8_random; ils-v2 q8_ils_a,
  q8_ils_b, q8_anneal_a) each have **trivial stabiliser** and are **pairwise inequivalent**,
  although they share the same invariants (largest plane 46 points, 80 full lines, 71
  directions with one line). So 174 is reached by at least four different sets.
* The two 176-point local optima of ils-v2 contain a full plane and 136 full lines like KSS, but
  kstruct finds no map onto the KSS set (one of them even has the same plane-size histogram).
  This needs a second check before anything is said about it.

## Runs gsearch-a and gsearch-b: symmetric search (results/gsearch-a.json, gsearch-b.json)

`gsearch.py`: local search over Kakeya sets invariant under a group G of affine maps (the union
of the G-orbits of one line per direction orbit), over a menu of groups, plus unrestricted
runs. Every best set re-checked by verify3.py, and again from the committed files by
`test_k38_gsearch_results.py` (a checker written from scratch, no shared code).
`results/gsearch-recheck.json` is that re-check's output.

| q | best | group of the best | best known before (Station notebook Table 3.1 for primes) |
|---|------|-------------------|------------------|
| 3 | 13 | (control) | 13 = K(3, 3), exact |
| 4 | 28 | (control) | 28 = K(3, 4), exact |
| 5 | 53 | | 53 |
| 7 | 128 | none (and also x -> -x) | 128 (ties) |
| 8 | 174 | Frobenius (order 3) | 174 (ours) |
| 11 | 449 | diag(l, l^2, l^2) | 437 |
| 13 | 722 | diag(l, l^2, l^2) | 697 |
| 16 | 1216 | KSS scalings | 1216, KSS |

* q = 7: an unrestricted run found 128 points after 1.9 s, and a run restricted to sets
  symmetric under x -> -x found 128 too. This ties the best known (k37/).
* q = 8: a 174-point set with a Frobenius symmetry exists (the earlier four had none).
* q = 11, 13: symmetric search stays above the best known. q = 16: no symmetric set below the
  KSS set.

## How the 174-point set was checked

1. `kcheck38.py` (table-free field arithmetic, every direction against every base point).
2. `verify3.py` (no shared code: field from coefficient lists, axioms checked exhaustively).
3. By hand: the lines (7, 6, t), (1 + t, 3, t), (7 + x t, 0, t), (t, 1, 3) and (4, t, 7).
4. `test_k38_gsearch_results.py`, written from scratch.

## Limits

* Computer checkers and a partial hand check; no human mathematician has checked the full sets.
  Anyone can re-check them in seconds with any Kakeya checker.
* 174 and 128 are only upper bounds.
* We do not yet have a structural description or a general construction behind the sets.

## Prior work (searched 2026-11-28 and 2026-11-29)

KSS 176 (Saraf-Sudan 0808.2499); Kyureghyan-Muller-Wang (arXiv:1302.5591), 220 and more points
at n = 3, q = 8 by our count; Lund-Saraf-Wolf (arXiv:1609.01048), exact three-dimensional values
open; AlphaEvolve (arXiv:2511.02864), three-dimensional constructions for primes p = 1 mod 4;
the Station (arXiv:2608.23691), a family for p = 3 mod 4, and its verification notebook
(Table 3.1: per-prime certificates for the 14 primes 3..53 except 17, e.g. 128 at p = 7);
Dover-Mellinger and Blokhuis-De Boeck-Mazzocca-Storme, planar only. The Station's benchmark is
primes only, so q = 8 is not in it.
