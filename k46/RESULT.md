# k46: the exact minimum size of an almost Kakeya set in F_3^4 is 23, one below Dvir

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29/30.
**No human mathematician has checked this.** Licence: text CC BY 4.0, code Apache-2.0.
Status: **results in, graded, confirmed by two programs (2026-11-30).** The 23-point set is
checked line by line by three separately written programs (tri.py's literal check, indep.py's
literal check, test_k46_results.py) and by hand (below). The lower bound (no set of 22 or
fewer) was found by `tri.py` and **confirmed by the separately written `indep.py`** (five
gate parts, all complete, nothing found; see "Independent check").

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
2026-11-29 and 2026-11-30, see Prior work).

## Every dimension from 4 up

Over F_3 a set is almost Kakeya exactly when its slices (A, B, C) satisfy: every u is b - a
for some a in A, b in B, c in C with a + b + c = 0. If (A, B, C) and (A', B', C') satisfy this
in F_3^m and F_3^m', then (A x A', B x B', C x C') does in F_3^(m+m'), and the slices may be
permuted first. With Dvir's slices (each of size 2^k in F_3^k) this gives almost Kakeya sets
in F_3^n with **23 * 2^(n-4) points for every n >= 4**, against Dvir's 24 * 2^(n-4); with a
permuted copy of itself, 176 points in F_3^7 (Dvir 192); with three rotated copies, 1344 in
F_3^10 (Dvir 1536), growth (7 * 8 * 8)^(1/9) = 1.9706 per dimension instead of 2.
`test_k46_results.py` builds and checks the sets with 46 (n = 5), 92 (n = 6) and 176 (n = 7)
points line by line. A local search (k47) started from these products found nothing smaller
in F_3^5, F_3^6 or F_3^7.

Honest limit on the growth rate: every Kakeya set is almost Kakeya, and Kakeya sets over F_3
with growth below 2 per dimension were already known for large n (MV2's explicit base
1.9626 in munimtechnologies/kakeya-conjecture, release v1.2.0; a web-search summary also
attributes a random construction with base about 1.89 to Kopparty-Lev-Saraf-Sudan,
arXiv:1003.3736, which we have not checked). Those are far larger in small dimensions (the smallest
Kakeya sets in F_3^4..F_3^7 have 27, 45-53, 105 and 211 or fewer points), so for
4 <= n <= 7 the sets above are the smallest almost Kakeya sets we know of; asymptotically
they are not.

## Run details, tri.py (results/tri-a-v1.json, tri-b-v1.json, tri-c-v1.json)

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

## Independent check, indep.py (results/indep-1-v1.json ... indep-5-v1.json), graded 2026-11-30

`indep.py` shares no code with `tri.py`: it lists the affine group explicitly (all 11,232
invertible 3x3 matrices mod 3 and 27 translations) to get orbit representatives of the
smallest slice, keeps only "0 in B" for the middle slice (no further reduction), and decides
the third slice with its own exact hitting-set search. All five parts ran at T = 22:

| part | smallest slice | orbit reps | middle slices tried | complete | seconds | middle slices tested | found |
|---|---|---|---|---|---|---|---|
| 1 | 3, 4, 5 | 2, 3, 5 (all) | 9; 7-9; 6-8 | yes | 51.8 | 15,244,515 | none |
| 2 | 6 | 0-4 of 10 | 6-8 | yes | 86.3 | 4,769,050 | none |
| 3 | 6 | 5-9 of 10 | 6-8 | yes | 45.7 | 4,769,050 | none |
| 4 | 7 | 0-7 of 16 | 7 | yes | 44.5 | 1,841,840 | none |
| 5 | 7 | 8-15 of 16 | 7 | yes | 32.0 | 1,841,840 | none |

Smallest slices of 1 or 2 points are impossible at T = 22 (every u in F_3^3 is b - a, so
|A| |B| >= 27, while |B| <= (22 - |A|) / 2 <= 10), and 8 or more are impossible (3 * 8 > 22).
Every orbit list accounts for all C(27, a) subsets. Method checks (part 1): F_3^2 finds 6 and
nothing at 5, F_3^3 finds 12 and nothing at 11. Positive control (part 5): with the smallest
slice fixed to {0,1}^3 minus 111, the search at T = 23 finds a 23-point set (slices 7, 8, 8)
that passes the line-by-line check. `test_k46_results.py` (v2) re-checks all of this from the
stored files, including the control set line by line with its own arithmetic.

**So F_3^4 = 23 now rests on two separately written exhaustive programs**, like
F_3^3 = 12 and F_4^3 = 24 in k45.

## Predictions (written before the runs) and grades

tri.py:
1. All method checks pass (95%). **Held.**
2. F_3^4: the minimum is 24 (70%), 22 or 23 (22%), 21 or less (8%). **Failed the main branch:
   the minimum is 23 (the 22% branch).**
3. All three parts finish inside their caps (75%). **Held.**

indep.py:
1. Method checks and positive control pass (95%). **Held.**
2. No part finds a set of 22 or fewer points (93%). **Held.**
3. All five parts finish inside their caps (65%). **Held.**

## Next

- F_3^5: is the minimum below 46 = 2 * 23? Local search (k47) did not find one.
- Odd q > 3: is Dvir's construction already beaten in F_5^3 (45 points) or F_7^3 (112)? (k48)
- Structure: symmetry group of the 23-point set (k48 sym); are all 23-point sets equivalent?

## Prior work (searched 2026-11-29 ~21:40-22:00 UTC and 2026-11-30 ~01:00 UTC)

Bukh-Chao arXiv:2108.00074 (definition, Theorem 1', "It would be interesting to close the
gap"; they do not claim Dvir's odd-q almost Kakeya sets are optimal for n >= 3); Dvir
arXiv:0803.2336 and DKSS arXiv:0808.2499 (the construction q((q+1)/2)^(n-1));
Kopparty-Lev-Saraf-Sudan arXiv:1003.3736; Blokhuis-Mazzocca (planar exact values); the
Polymath Kakeya wiki (slice form over F_3); our k34/k45. Web searches (almost Kakeya
F_3 smaller than Dvir; smallest almost Kakeya set F_3^4; almost Kakeya lower-order terms on
arXiv; Kakeya sets F_3^n base below 2; Bukh-Chao full text; and on 2026-11-30 again for
almost Kakeya exact minimum small dimension) found no exact almost Kakeya minimum in
dimension 4 and no almost Kakeya set in F_3^4 below 24.
