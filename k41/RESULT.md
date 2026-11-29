# k41: Kakeya sets in F_q^3 below Kopparty-Saraf-Sudan for every q = 2^h >= 8

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29.
The theorem and proof below are hand arguments that **no human mathematician has checked
yet**; the runs family-v1 (`test_k41_family.py`) and linear-v1 (`test_k41_linear.py`) check
them by computer, and `test_k41_results.py` re-checks the stored results with separate code.
Licence: text CC BY 4.0, code Apache-2.0. Status: **results in** (`results/family-v1.json`,
`results/linear-v1.json`); the formula held for every q tested, 4 to 4096.

## Statement

Let q = 2^h, Tr the absolute trace F_q -> F_2, T = {z : Tr(z) = 0}. Fix lam with Tr(lam) = 1
and delta with Tr(delta) = 1, and put

    c(u) = u^2 + lam u + Tr(u) delta                      (an F_2-linear map F_q -> F_q)
    Q = union over a, b in F_q of the lines {(t, a t + a^2, b t + b^2 + b) : t in F_q}
    C = union over u in F_q of the lines {(0, u z + c(u), z) : z in F_q}
    K = Q u C.

**Theorem.** K is a Kakeya set in F_q^3 and

    |K| = q^3/4 + 3q^2/4 - (q/4) (N - 1)/2,   N = N(delta) = #{u : Tr(u) = 1, Tr(delta/u) = 1},

and N = (q + Kl(delta))/4 with the Kloosterman sum Kl(delta) = sum over x in F_q of
(-1)^Tr(x + delta/x) (with delta/0 := 0). N is odd.

**Corollary.** For every h >= 3 some delta with Tr(delta) = 1 has N >= q/4 + 1, so

    K(3, q) <= q^3/4 + (23/32) q^2,

below the Kopparty-Saraf-Sudan size q^3/4 + (3/4) q^2 by at least q^2/32 (2 at q = 8, 8 at
q = 16, 32 at q = 32). By the Weil bound |Kl| <= 2 sqrt(q) the family cannot save more than
q (q + 2 sqrt(q) - 4)/32.

At q = 8 this is the 174-point set (k38, k40); at q = 4 it gives 28 = K(3, 4), the exact value
(k34), so nothing is lost there.

## Proof

1. **Kakeya.** Direction (1, a, b): a line of Q. Direction (0, u, 1): a line of C. Direction
   (0, 1, 0): the line {(0, s, 0)} lies in Q, because (step 2) the slice x = 0 of Q is F_q x T
   and 0 is in T.
2. **|Q|.** For s in F_q the map a -> a^2 + s a is F_2-linear with kernel {0, s}; for s != 0
   its image is s^2 T (write a = s x: s^2 (x^2 + x), and x -> x^2 + x maps onto T). The slice
   x = t of Q is A_t x B_t with A_t = {a t + a^2} and B_t = {b (t + 1) + b^2}. So it is
   F_q x T for t = 0, T x F_q for t = 1 and has q^2/4 points otherwise:
   |Q| = q^2 + (q - 2) q^2/4 = q^3/4 + q^2/2.
3. **The completion.** C lies in the plane x = 0, where Q already holds every point with
   z in T. So |K| = |Q| + sum over Tr(z) = 1 of |R_z|, R_z = {u z + c(u) : u}. R_z is the image
   of the F_2-linear map L_z = c + z, so |R_z| = q / |ker L_z|.
4. **Kernels.** Put w = z + lam; z -> w maps {Tr = 1} onto T. L_z(u) = u^2 + w u + Tr(u) delta.
   For u in T this is u (u + w), zero iff u in {0, w}. For u not in T it is zero iff
   u^2 + w u + delta = 0.
   * w = 0: the only possible root is sqrt(delta), and Tr(sqrt(delta)) = Tr(delta) = 1, so
     |ker| = 2.
   * w != 0: the roots of X^2 + w X + delta, if any, are two, with sum w in T, so both or none
     lie outside T. So |ker| = 4 if the roots exist and have trace 1, else |ker| = 2.
   With x2 = number of w in T \ {0} with |ker| = 4:
   sum |R_z| = q/2 + (q/2 - 1 - x2) q/2 + x2 q/4 = q^2/4 - x2 q/4.
5. **x2 = (N - 1)/2.** Let S = {u : Tr(u) = 1, Tr(delta/u) = 1, u != sqrt(delta)}. For u in S
   put w = u + delta/u: Tr(w) = 0, w != 0 (as u^2 != delta), and u is a trace-1 root of
   X^2 + w X + delta, whose other root is delta/u (also in S). Conversely a trace-1 root u of
   X^2 + w X + delta with w in T \ {0} has delta/u = u + w, so Tr(delta/u) = 1, and u^2 != delta.
   So S splits into pairs {u, delta/u}, one for each w counted by x2, and sqrt(delta) is the one
   element of the set in N outside S. Hence N = 2 x2 + 1 (odd) and |K| = KSS - (q/4)(N - 1)/2.
6. **Kloosterman form.** With chi(x) = (-1)^Tr(x),
   4N = sum over u != 0 of (1 - chi(u))(1 - chi(delta/u)) = (q - 1) + 1 + 1 + (Kl(delta) - 1).
7. **Averaging.** Sum over Tr(delta) = 1 of N(delta) = sum over Tr(u) = 1 of #{delta : Tr(delta) = 1,
   Tr(delta/u) = 1}. For u != 1 the two functionals are different, giving q/4; u = 1 occurs
   only when Tr(1) = 1 (h odd) and gives q/2. The average of N over the q/2 values of delta is
   q/4 (h even) or q/4 + 1/2 (h odd). N is odd and q/4 is even for h >= 3, so some delta has
   N >= q/4 + 1, i.e. x2 >= q/8 and the saving (q/4) x2 >= q^2/32.

## Results (run family-v1, Dell, 2026-11-29; results/family-v1.json)

| q | best N | Kakeya set size | KSS | saving | q^2 coefficient |
|---|--------|-----------------|-----|--------|-----------------|
| 4 | 1 | 28 | 28 | 0 | 0.75 |
| 8 | 3 | 174 | 176 | 2 | 0.71875 |
| 16 | 5 | 1,208 | 1,216 | 8 | 0.71875 |
| 32 | 11 | 8,920 | 8,960 | 40 | 0.710938 |
| 64 | 19 | 68,464 | 68,608 | 144 | 0.714844 |
| 128 | 37 | 536,000 | 536,576 | 576 | 0.714844 |
| 256 | 71 | 4,241,216 | 4,243,456 | 2,240 | 0.71582 |
| 512 | 139 | 33,742,208 | 33,751,040 | 8,832 | 0.716309 |
| 1024 | 271 | 269,187,328 | 269,221,888 | 34,560 | 0.717041 |
| 2048 | 533 | 2,150,493,184 | 2,150,629,376 | 136,192 | 0.717529 |
| 4096 | 1055 | 17,191,912,448 | 17,192,452,096 | 539,648 | 0.717834 |

* The direct row count of step 3 equals the formula for the best delta at every q (4 ... 4096)
  and for every delta at q <= 64 (0 mismatches).
* The Kloosterman identity 4N = q + Kl(delta) holds for every delta, q <= 2048 (0 failures);
  the averaging identity holds at every q.
* The full point sets for q = 4 ... 64 are Kakeya by the independent checker kcheck41.py
  (68,464 points and 4,161 directions at q = 64).
* The q^2 coefficient equals 23/32 - (Kl - 4)/(32 q) for the best delta; with Kl near
  2 sqrt(q) (Weil bound) it approaches 23/32 = 0.71875 from below.

## Is the family the best completion of this kind? (run linear-v1; results/linear-v1.json)

* Exhaustive over all F_2-linear completions: q = 8 (512 maps) minimum W = 14, q = 16 (65,536
  maps) minimum W = 56 (480 maps reach it). Both equal the family.
* Local search over linear completions at q = 32, 64, 128 (60 s each) and over arbitrary
  completions at q = 16 and 32: best W = 216, 880, 3520, 56, 216, all equal to the family.
* Counting lower bound for one-plane completions: W >= 12, 46, 176, 696 at q = 8, 16, 32, 64.

## Predictions (written before the runs) and how they did

1. family-v1 confirms the formula and the sizes 174, 1208, 8920 (best N = 3, 5, 11): **right**.
2. The best linear completion at q = 16 is below the family (W <= 52 < 56): **wrong**. The
   exhaustive search shows the family is the best linear completion at q = 16 (and q = 8).
3. Local search over arbitrary c at q = 16 does not beat the best linear c: **right**.

## Prior work (searched 2026-11-29)

* Saraf-Sudan, arXiv:0808.2499 (the even-q construction with Kopparty, size q^3/4 + 3q^2/4 by
  Bukh-Chao's count); Bukh-Chao, arXiv:2108.00074 (lower bound q^3/(2 - 1/q)^2, i.e. leading
  term q^3/4 is sharp; second-order term open); Kyureghyan-Muller-Wang, arXiv:1302.5591
  (even-q constructions from Gold functions; larger at n = 3); Lund-Saraf-Wolf,
  arXiv:1609.01048; Blokhuis-Mazzocca (planar case, q(q+1)/2 for even q).
* We found no Kakeya set in F_q^3, q even, below q^3/4 + 3q^2/4 except our own k38/k40 sets,
  and no use of Kloosterman sums or of moving the full columns apart.
* Higher dimensions: see k42 (the same column-splitting idea, all n >= 4).
