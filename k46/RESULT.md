# k46: the exact minimum size of an almost Kakeya set in F_3^4 is 23, one below Dvir

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29.
**No human mathematician has checked this.** Licence: text CC BY 4.0, code Apache-2.0.
Status: **results in (2026-11-29), graded.** The 23-point set is checked line by line by two
separately written programs (tri.py's literal check and test_k46_results.py) and by hand
(below). The lower bound (no set of 22 or fewer) rests on
one program (`tri.py`); an independently written search (`indep.py`, five gate parts) was
filed on 2026-11-29 ~22 UTC and is the open half.

## Result

An almost Kakeya set in F_q^n holds a line in every non-horizontal direction (Bukh-Chao,
arXiv:2108.00074). Over F_3 the known construction (Dvir; DKSS arXiv:0808.2499) has
3 * 2^(n-1) points, and k45 showed it is exactly optimal in F_3^2 (6) and F_3^3 (12).

**In F_3^4 it is not.** The smallest almost Kakeya set in F_3^4 has **23** points, one fewer
than Dvir's 24 (Bukh-Chao lower bound: 18). A smallest set, with points (t; x1 x2 x3):

| slice | points |
|---|---|
| t = 0 (7) | 000 001 010 011 100 101 110 (the cube {0,1}^3 without 111) |
| t = 1 (8) | 000 002 012 020 100 102 120 221 |
| t = 2 (8) | 000 002 020 112 200 202 220 221 |

Hand check (done 2026-11-29 by the agent writing this, pair by pair): the line through
(0, a), (1, b), (2, c) needs c = -(a + b) (mod 3) and has direction (1, b - a). Of the 56 pairs
(a, b) with a in slice 0 and b in slice 1, exactly 27 have -(a + b) in slice 2, and their
differences b - a are the 27 vectors of F_3^3, each once. So the set holds **exactly one line
in each of the 27 directions**: no direction is covered twice.

So 4 is the first dimension in which Dvir's almost Kakeya construction over F_3 is not
optimal, and the first exact value of the almost Kakeya problem in dimension 4 (searches
2026-11-29, see Prior work).

## Every dimension from 4 up

Over F_3 a set is almost Kakeya exactly when its slices (A, B, C) satisfy: every u is b - a
for some a in A, b in B, c in C with a + b + c = 0. If (A, B, C) and (A', B', C') satisfy this
in F_3^m and F_3^m', then (A x A', B x B', C x C') does in F_3^(m+m'), and the slices may be
permuted first. With Dvir's slices (each of size 2^k in F_3^k) this gives almost Kakeya sets
in F_3^n with **23 * 2^(n-4) points for every n >= 4**, against Dvir's 24 * 2^(n-4); with a
permuted copy of itself, 176 points in F_3^7 (Dvir 192); with three rotated copies, 1344 in
F_3^10 (Dvir 1536), growth (7 * 8 * 8)^(1/9) = 1.9706 per dimension instead of 2.
`test_k46_results.py` builds and checks the sets with 46 (n = 5), 92 (n = 6) and 176 (n = 7)
points line by line.

Honest limit on the growth rate: every Kakeya set is almost Kakeya, and Kakeya sets over F_3
with growth below 2 per dimension were already known for large n (MV2's explicit base
1.9626 in munimtechnologies/kakeya-conjecture, release v1.2.0; a web-search summary also
attributes a random construction with base about 1.89 to Kopparty-Lev-Saraf-Sudan,
arXiv:1003.3736, which we have not checked). Those are far larger in small dimensions (the smallest
Kakeya sets in F_3^4..F_3^7 have 27, 45-53, 105 and 211 or fewer points), so for
4 <= n <= 7 the sets above are the smallest almost Kakeya sets we know of; asymptotically
they are not.

## Run details (results/tri-a-v1.json, tri-b-v1.json, tri-c-v1.json)

| part | smallest slice | T | complete | seconds | orbit reps | hitting-set calls | found |
|---|---|---|---|---|---|---|---|
| a | 1-5 | 23 | yes | 86.2 | 2, 3, 5 (sizes 3, 4, 5) | 26,425 | none |
| b | 6 | 23 | yes | 42.6 | 10 | 73,402 | none |
| c | 7 | 23 | yes | 90.8 | 16 | 261,414 | 23 (slices 7, 8, 8) |

Part c found the 23-point set while scanning orbit representative 14 with middle slice 8;
from then on its bound was 22, and it finished representative 15 with middle slice 7, the
only shape left (7 + 7 + 7 = 21 <= 22 < 7 + 8 + 8); representatives 0-14 with middle slice 7
had been finished at bound 23. A smallest slice of 8 or more cannot give 22 or 23 points.
Together: no almost Kakeya set in F_3^4 has 22 or fewer points, and one has 23.
Method checks (part a): F_3^2 6 (none at 5), F_3^3 12 (none at 11), Dvir's 6/12/24-point
sets pass, every orbit list accounts for all 0-containing subsets.

## Predictions (written before the run) and grades

1. All method checks pass (95%). **Held.**
2. F_3^4: the minimum is 24 (70%), 22 or 23 (22%), 21 or less (8%). **Failed the main branch:
   the minimum is 23 (the 22% branch).**
3. All three parts finish inside their caps (75%). **Held.**

## Independent check (filed 2026-11-29 ~22 UTC, results pending)

`indep.py` shares no code with `tri.py`: it lists the affine group explicitly (all 11,232
invertible 3x3 matrices mod 3 and 27 translations) to get orbit representatives of the
smallest slice, keeps only "0 in B" for the middle slice (no further reduction), and decides
the third slice with its own exact hitting-set search. Parts 1-5 (`test_k46_indep_1..5.py`)
run T = 22 for smallest slice 3-5, 6 (two halves), 7 (two halves); part 1 repeats the F_3^2 and
F_3^3 method checks, part 5 has a positive control (with slice 0 fixed to {0,1}^3 minus 111,
T = 23 must find a set).
Predictions: (1) method checks and positive control pass (95%); (2) no part finds a set of
22 or fewer points (93%); (3) all five parts finish inside their caps (65%).

## Next

- Grade indep parts 1-5; with all complete and empty, F_3^4 = 23 rests on two programs.
- F_3^5: is the minimum below 46 = 2 * 23? Any value below 46 gives a better product family.
- Structure: symmetry group of the 23-point set; are all 23-point sets equivalent?

## Prior work (searched 2026-11-29, ~21:40-22:00 UTC)

Bukh-Chao arXiv:2108.00074 (definition, Theorem 1', "It would be interesting to close the
gap"; they do not claim Dvir's odd-q almost Kakeya sets are optimal for n >= 3); Dvir
arXiv:0803.2336 and DKSS arXiv:0808.2499 (the construction q((q+1)/2)^(n-1));
Kopparty-Lev-Saraf-Sudan arXiv:1003.3736; Blokhuis-Mazzocca (planar exact values); the
Polymath Kakeya wiki (slice form over F_3); our k34/k45. Five web searches (almost Kakeya
F_3 smaller than Dvir; smallest almost Kakeya set F_3^4; almost Kakeya lower-order terms on
arXiv; Kakeya sets F_3^n base below 2; Bukh-Chao full text) found no exact almost Kakeya
minimum in dimension 4 and no almost Kakeya set in F_3^4 below 24.
