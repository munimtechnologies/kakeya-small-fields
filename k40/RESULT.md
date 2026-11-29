# k40: splitting the full plane of the Kopparty-Saraf-Sudan Kakeya set (q even)

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29.
Computer-assisted; the hand arguments below have not been checked by a human mathematician.
Licence: text CC BY 4.0, code Apache-2.0. Status: **results in** (runs exact-v1 and search-v1,
`results/`), re-checked by `test_k40_results.py` (its own checker). The general family that
these numbers led to is in `../k41/RESULT.md`.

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
set smaller than KSS.** W*(q) is the same with u != 0 only.

## Results

| q | KSS | split part | exact W, W* | search (best completion) | total | below KSS by |
|---|-----|-----------|-------------|--------------------------|-------|--------------|
| 4 | 28 | 24 | 4, 4 (complete) | - | 28 | 0 |
| 8 | 176 | 160 | 14, 14 (complete; 28 optimal c each) | 14 (52 runs, every run) | **174** | 2 |
| 16 | 1216 | 1152 | - | 56 (16 runs, every run) | **1208** | 8 |
| 32 | 8960 | 8704 | - | 216 (5 runs, every run) | **8920** | 40 |

Every set was checked by `kcheck40.py` and again by `test_k40_results.py`. At q = 8 the exact
search shows that this family gives exactly 174 (our k38 record) and nothing smaller: a
structured explanation of the 174-point sets. At q = 16 and 32 the sets are, as far as we can
find, the first Kakeya sets in F_q^3 below the KSS size for these q.

The witness at q = 8 is c = (0, 0, 2, 2, 4, 4, 6, 6), an F_2-linear map. The q = 16 and 32
search optima have exactly the sizes predicted by the explicit family of k41 (c(u) = u^2 +
lam u + Tr(u) delta, size KSS - (q/4)(N - 1)/2 with N a Kloosterman-type count), if the best
N is 5 at q = 16 and 11 at q = 32; k41's run family-v1 computes N for every delta.

## Predictions (written before any result) and how they did

1. Controls W(4) = W*(4) = 4: **correct**.
2. W(8) is 13 or 14, guess 14 (the family reproduces 174): **correct** (W(8) = 14, exact).
3. W*(8) at least 12, guess 13: **wrong** (W*(8) = 14).
4. At q = 16 and 32 any saving would be small and linear in q: **wrong, in the good
   direction**: savings 8 and 40, growing like q^2/32 (k41).

## Hand facts (unchecked)

Pairs {u, u'} with slope z = (c(u) + c(u'))/(u + u') add up to C(q, 2). At q = 8, W <= 12 would
need all 28 slopes in the four values with Tr = 1, i.e. the graph of c would determine at most 4
directions, which the direction theorem (Ball, Blokhuis, Brouwer, Storme, Szonyi 1999; Ball 2003)
rules out; so W(8) >= 13, and the exact search gives 14.

## Prior work (searched 2026-11-29)

KSS (Saraf-Sudan, arXiv:0808.2499); Kyureghyan-Muller-Wang (arXiv:1302.5591), even q, larger at
n = 3; Bukh-Chao (arXiv:2108.00074), lower bound q^3/(2 - 1/q)^2 and the size q^3/4 + 3q^2/4 of
the even-q KSS sets; Lund-Saraf-Wolf (arXiv:1609.01048). We found no construction below KSS in
F_q^3 for even q other than our own.
