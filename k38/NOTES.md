# k38: can a Kakeya set in F_8^3 beat the Kopparty-Saraf-Sudan set (176 points)?

Made with AI agents working in MV2's name (MV2, Munim, Inc.), 2026-11-28. Hand derivations below
have not been checked by a human mathematician or by a computer yet. Licence: text CC BY 4.0,
code Apache-2.0.

The smallest known Kakeya set in F_8^3 is the Kopparty-Saraf-Sudan (KSS) set, q^3/4 + 3q^2/4 = 176
points (see Saraf-Sudan, arXiv:0808.2499). The Gold-function and x^4 + x^3 constructions of
Kyureghyan, Muller and Wang (arXiv:1302.5591) are better only in high dimension (at n = 3, q = 8
they give 220 and 274 points by our count), and AlphaEvolve (arXiv:2511.02864) treated only primes
p = 1 mod 4. The best lower bound is Bukh-Chao's, about 146. Notation as in k34c/TRADE.md.

## 1. The trade family needs at least 17 extra points (hand lemma)

Write S = (KSS - H) + E with H a set of h plane points (z = 0) and E a set of points outside KSS
at heights z != 0, and suppose S is Kakeya. By Lemma 1 of TRADE.md each removed point u^2 is the
only KSS base of direction (u, 1), so S holds a replacement line l_u of direction u with base
u^2 + d_u, d_u != 0, and l_u leaves KSS exactly at the heights C(d_u). Those c_u = |C(d_u)| points
are in E. Here c_u = 4 if d_u is in {(e, 0), (0, e), (e, e)} and c_u = 6 otherwise (the two trace
conditions cut out a subspace of dimension 2 or 1). Let E' be the union of the extra points of all
l_u, e = |E'|, and let g_x be the number of points of E' at the height of x.

**Lemma.** If |S| < 176 (that is, |E| < h), then e >= 17 and h >= 18.

*Proof.* Lines of different directions share at most one point, so for x in E' the lines l_u
through x have disjoint sets of other extras, all at heights other than that of x:
the number r_x of lines through x satisfies 3 r_x <= e - g_x. Summing, with every c_u >= 4,

  4 h <= sum_u c_u = sum_x r_x <= sum_x floor((e - g_x) / 3),       (1)

and counting pairs of extras on a common line, 6 h <= C(e, 2) - sum over heights C(g, 2).  (2)

We need h >= e + 1.
* e <= 13: (2) gives h <= e (e - 1) / 12 <= e.
* e = 14 or 15: every term of (1) is at most 4, so 4 h <= 4 e < 4 (e + 1).
* e = 16, h = 17: the term floor((16 - g)/3) is 5 for g = 1 and at most 4 otherwise, and at most
  3 for g >= 5. With s singleton heights the right side of (1) is at most 64 + s minus the
  number of points in groups of size >= 5, and the 16 - s other points fill at most 7 - s
  heights. Reaching 68 forces s = 4 and three groups of 4, with equality everywhere: all
  c_u = 4, every point of a group of 4 lies on 4 lines and every singleton on 5, so every pair
  of extras at different heights lies on exactly one line. Take a singleton x. Its 5 lines
  cover all 12 group points; a line through x that holds another singleton holds at most 2
  group points, so some line through x holds one point of each group, and its height set,
  which is its C(d), is {z1, z2, z3, z(x)} (z1, z2, z3 the group heights). This holds for all 4
  singletons, giving 4 different sets C(d) that pairwise share 3 heights. But for rank-one d the
  set C(d) is {z : Tr(e / z^2) = 1}; with w = 1 / z^2 these are the 7 affine planes
  Tr(e w) = 1 of F_2^3 missing 0, and two of them meet in exactly 2 points. Contradiction. QED.

So a trade that beats KSS with no slice point removed needs at least 17 extra points on at least
18 replacement lines, almost a design. The family is larger once slice points are removed too:
a slice point at height z lies on the KSS lines of the 4 directions u + {0, z}^2, and it can go
when all 4 are replaced and no replacement line uses it. The lemma does not cover that case.

## 2. The search (ils-v1)

ils38.py searches all unions of one line per direction (73 directions, 64 lines each), which
contains every trade above, slice removals included, and much more. Moves are best responses
(move one line to the line of its direction that adds the fewest new points) plus random kicks,
half of them toward trade lines u^2 + d with rank-one d. kcheck38.py re-checks every best set
independently and prunes it greedily. Controls: the line tables reproduce KSS exactly at q = 4 and
8, KSS minus a plane point fails, and at q = 4 the search may never go below 28 = K(3, 4).
