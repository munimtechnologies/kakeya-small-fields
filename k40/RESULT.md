# k40: splitting the full plane of the Kopparty-Saraf-Sudan Kakeya set (q even)

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29.
Computer-assisted; the hand arguments below have not been checked by a human mathematician.
Licence: text CC BY 4.0, code Apache-2.0. Status: **filed, results pending** (runs exact-v1 and
search-v1).

## The idea

For q = 2^h the KSS set in F_q^3 is the union of the lines (t, a t + a^2, b t + b^2). Its slice
x = t is A_t x B_t with A_t = B_t = {a t + a^2}, which has q/2 elements for t != 0 (the
fibres of a -> a^2 + a t have size 2) and q for t = 0. So the slice x = 0 is a full plane:
q^2 points, which also contain a line in each of the q + 1 directions (0, *, *). Size
q^3/4 + 3q^2/4 (28, 176, 1216, 8960 for q = 4, 8, 16, 32).

**Split:** use g(b) = b^2 + b in the third coordinate, so B's full column moves to t = 1:

    lines (t, a t + a^2, b t + b^2 + b),   slice 0 = F_q x T,   slice 1 = T x F_q,
    slice t = t^2 T x (t+1)^2 T otherwise,   T = {z : Tr(z) = 0},

which has q^3/4 + q^2/2 points (160 at q = 8), q^2/4 fewer than KSS. The price is that the
q + 1 directions (0, *, *) need new lines. In slice 0 the line of direction (0, 1, 0) at height
z = 0 is free, and each direction (0, u, 1) is a line y = u z + c(u), whose new points are those
with Tr(z) = 1. So

    total = q^3/4 + q^2/2 + W,    W(q) = min over c of  sum over Tr(z) = 1 of |{u z + c(u) : u}|.

c(u) = u^2 gives W = q^2/4: exactly the KSS size again. **Any c with W < q^2/4 gives a Kakeya
set smaller than KSS.** W*(q) is the same with u != 0 only (the u = 0 line, direction (0, 0, 1),
goes to slice 1, where it is free).

## What counting says (hand arguments, unchecked)

For a row z, let P_z be the number of pairs {u, u'} with u z + c(u) = u' z + c(u'), i.e. with
(c(u) + c(u'))/(u + u') = z. Every pair has exactly one such z, so the P_z add up to C(q, 2).
A row of size r forces a minimum number of pairs (fibres as equal as possible).

* q = 8, all u: the four rows have 8 entries; sizes (3, 3, 3, 3) need 4 x 7 = 28 = C(8, 2)
  pairs, and every other way to reach a sum <= 12 needs more than 28. So W(8) <= 12 would need
  every pair's slope to lie in the four-element set Z, i.e. the graph of c would determine at
  most 4 directions. By the direction theorem of Ball, Blokhuis, Brouwer, Storme and Szőnyi
  (1999; Ball 2003), a function on F_8 determines 1 direction (c affine, which puts all pairs in
  one row) or at least 5. Hence **W(8) >= 13**: this family cannot go below 173 points at q = 8.
* q = 8, u != 0: 21 pairs; sizes (3, 3, 3, 3) need 20, so counting allows **W*(8) = 12**, i.e.
  a 172-point Kakeya set, two below our 174. Whether it exists is what exact-v1 decides.

## Runs

* `test_k40_exact.py` (exact-v1): controls (the split part has q^3/4 + q^2/2 points; c = u^2
  gives the KSS size and a Kakeya set), then exact W and W* at q = 4 and 8 by depth-first search
  with pruning, the number of optimal c, the fibre profile of a witness, and the full set built
  from it, checked by `kcheck40.py` (separate field code, every direction against every point).
* `test_k40_search.py` (search-v1): local search over completions in which each of the q + 1
  lines chooses a plane x = t and an offset (planes {0}, {0, 1} or all), at q = 8, 16, 32.

## Predictions (written before any result)

1. Controls: W(4) = 4 and W*(4) = 4 (else K(3, 4) = 28 would be wrong).
2. W(8) is 13 or 14; our guess is 14, i.e. that this family reproduces 174.
3. W*(8) is at least 12; our guess is 13 (173 points, a new smallest size at q = 8). If it is
   12, the set has 172 points.
4. At q = 16 and 32 the search will not beat q^2/4 (64 and 256) by much; any saving would be
   linear in q.

## Prior work (searched 2026-11-29)

KSS (Saraf-Sudan, arXiv:0808.2499); Kyureghyan-Muller-Wang (arXiv:1302.5591), same density for
even q; Bukh-Chao (arXiv:2108.00074), lower bound q^3/(2 - 1/q)^2 (146 at q = 8); planar even q:
q(q+1)/2 is optimal (Blokhuis-Mazzocca). We found no construction below KSS in F_q^3 for even
q other than our own 174-point set (k38), and no study of moving the full columns apart.
