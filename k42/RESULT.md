# k42: Kakeya sets in F_q^n for even q with a much smaller second-order term (n >= 4)

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29.
The theorem and proof below are hand arguments that **no human mathematician has checked
yet**; run hdim-v1 (`test_k42_hdim.py`) built the sets literally from their lines and checked
them with an independently written checker (`kcheckn.py`). Licence: text CC BY 4.0, code
Apache-2.0. Status: **results in** (`results/hdim-v1.json`, `results/linsearch-v1.json`,
re-checked by `test_k42_results.py` with separate code). Follow-up: `k43/` (smaller lower-order
terms, and a proof that the q^(n-1) coefficient below is optimal for this method).

## Results (2026-11-29)

**hdim-v1:** all six sets are Kakeya (every one of the (q^n - 1)/(q - 1) directions has a full
line) and every size equals the formula. The largest check, (n, q) = (6, 8), took 14 s.

| n | q | ours (built = formula) | KSS | Bukh-Chao lower bound |
|---|---|------|-----|------------------------|
| 4 | 4 | 78 | 88 | 48 |
| 4 | 8 | 840 | 960 | 622 |
| 4 | 16 | 10,656 | 11,776 | 9,011 |
| 5 | 4 | 220 | 304 | 110 |
| 5 | 8 | 3,992 | 5,888 | 2,652 |
| 6 | 8 | 19,512 | 39,936 | 11,312 |

**linsearch-v1:** the product completion C_3 is *not* the best F_2-linear completion of the
slice x = s_3 in F_q^4. Exhaustive over all 65,536 linear maps at q = 4: best 14 new points
(36 maps) against 18; local search at q = 8 (6,703 restarts, 150 s): best 104 against 120. The
resulting sets, 74 points in F_4^4 and 824 in F_8^4, were built and checked (Kakeya, all 85 and
585 directions). The 74-point set is stored in the results file. k43 explains these numbers:
give each coordinate's parabola map a linear term, so the full rows of different coordinates
fall on different values of lam.

**Predictions, graded.** (1) All six sets Kakeya with sizes 78, 220, 840, 3992, 10656, 19512:
**right**. (2) The (6, 8) check finishes inside the budget (about 70% confident): **right**
(14 s). Our working expectation that k42's completion was the best linear one turned out
wrong (linsearch-v1 above).

## Background

For q = 2^h the Kopparty-Saraf-Sudan (KSS) Kakeya set in F_q^n (Saraf-Sudan, arXiv:0808.2499,
appendix) has, by Bukh-Chao's count (arXiv:2108.00074, Section 4),

    q^n / 2^(n-1) + (1 - 2^(1-n)) q^(n-1)

points. Bukh-Chao proved every Kakeya set has at least q^n / (2 - 1/q)^(n-1)
= q^n/2^(n-1) + ((n-1)/2^n) q^(n-1) + O(q^(n-2)) points, so the leading term is sharp and the
q^(n-1) coefficient is open between (n-1)/2^n and 1 - 2^(1-n) (they write "it would be
interesting to close the gap" for the analogous odd-q gap). For odd q, Bukh-Chao's
Proposition 11 gives the coefficient (n+1)/2^(n-1) - 2^(3-2n); AlphaEvolve
(arXiv:2511.02864, primes p = 1 mod 4) reports 19/32 (n = 4) and 47/128 (n = 5), the same values.

## Statement

Let q = 2^h >= 4, n >= 3, m = n - 1 <= q, Tr the absolute trace, T = {z : Tr z = 0}, and let
s_1, ..., s_m be distinct elements of F_q. Put

    Q   = union over a in F^m of the lines {(t, a_1(t+s_1) + a_1^2, ..., a_m(t+s_m) + a_m^2) : t in F}
    C_k = {(s_k, f_k1(d_1) + lam d_1, ..., f_k,k-1(d_{k-1}) + lam d_{k-1}, lam, 0, ..., 0) :
           d in F^(k-1), lam in F},   f_kj(u) = u^2 / (s_k + s_j)^2,    k = 2, ..., m
    K   = Q u C_2 u ... u C_m.

**Theorem.** K is a Kakeya set in F_q^n and

    |K| = (q + m)(q/2)^m + sum_{k=2}^{m} [ q^(k-1) - (q/2)^(k-1) + (q - 2)((q/2)^(k-1) - (q/4)^(k-1)) ].

So |K| = q^n/2^(n-1) + ((n+1)/2^(n-1) - 2^(4-2n)) q^(n-1) + O(q^(n-2)). Explicitly:

    n = 3:  q^3/4 + 3q^2/4                       (= KSS; k41 improves this case)
    n = 4:  q^4/8 + 9q^3/16 + 5q^2/8              (KSS: q^4/8 + 7q^3/8)
    n = 5:  q^5/16 + 23q^4/64 + 27q^3/32 + 5q^2/8  (KSS: q^5/16 + 15q^4/16)

The q^(n-1) coefficient drops from 1 - 2^(1-n) (which tends to 1) to (n+1)/2^(n-1) - 2^(4-2n),
within a factor 2(n+1)/(n-1) of the Bukh-Chao lower bound (n-1)/2^n, and slightly below the
best odd-q value we know (Bukh-Chao Prop. 11, (n+1)/2^(n-1) - 2^(3-2n)).

## Proof

1. **Parabola maps.** For r in F the map phi_r(a) = a^2 + r a is F_2-linear. phi_0 is a
   bijection. For r != 0 its kernel is {0, r} and its image is r^2 T (write a = r x:
   r^2 (x^2 + x), and x -> x^2 + x maps F onto T).
2. **Hyperplanes.** g T = {y : Tr(y/g) = 0}. Distinct g give distinct nonzero F_2-functionals,
   so g T = g' T iff g = g', and two different such hyperplanes meet in q/4 elements.
3. **Slices of Q.** The slice x = t of Q is the product of A_j(t) = {a(t + s_j) + a^2 : a}
   = phi_{t+s_j}(F), which is F if t = s_j and (t + s_j)^2 T (q/2 elements) otherwise. As the
   s_j are distinct, m slices have one full factor and q - m have none:
   |Q| = m q (q/2)^(m-1) + (q - m)(q/2)^m = (q + m)(q/2)^m.
4. **Kakeya.** Direction (1, a): a line of Q. Direction (0, d), d != 0: let k be the last index
   with d_k != 0 and scale d_k = 1. If k = 1 the line {(s_1, lam, 0, ..., 0)} lies in Q, since
   A_1(s_1) = F and 0 lies in every A_j(s_1). If k >= 2 the line of C_k with parameter
   (d_1, ..., d_{k-1}) has direction (0, d_1, ..., d_{k-1}, 1, 0, ..., 0).
5. **New points of C_k.** C_k lies in the slice x = s_k, the C_k for different k lie in
   different slices, and a point (s_k, y) of C_k is in Q iff y_j is in A_j(s_k) for all j. For
   j > k, y_j = 0 is in A_j(s_k); y_k = lam is in A_k(s_k) = F. For j < k put
   b_j = 1/(s_k + s_j)^2; the j-th coordinate b_j u^2 + lam u = b_j phi_{lam/b_j}(u) runs over
   R_j(lam) = F if lam = 0 and over (lam^2/b_j) T = lam^2 (s_k + s_j)^2 T if lam != 0, while
   A_j(s_k) = (s_k + s_j)^2 T. The row y_k = lam of C_k is the product of the R_j(lam), so by
   step 2 it adds q^(k-1) - (q/2)^(k-1) new points if lam = 0, none if lam = 1 (then
   R_j = A_j(s_k) for every j), and (q/2)^(k-1) - (q/4)^(k-1) if lam is not 0 or 1 (lam^2 != 1).
   Summing over lam gives the k-th term of the formula.
6. **Asymptotics.** (q + m)(q/2)^m = q^n/2^(n-1) + (n-1) q^(n-1)/2^(n-1); the term k = m is
   q^(n-1)(2^(2-n) - 2^(4-2n)) + O(q^(n-2)); the terms k < m are O(q^(n-2)).

## Why it works (the idea in one line)

KSS puts all n - 1 "full" parabola columns into the one slice x = 0, which then has to be the
whole hyperplane F^(n-1). Giving each coordinate its own shift s_j spreads them over n - 1
different slices, which makes Q the even-q analogue of Dvir's almost Kakeya set; the
remaining directions are then added slice by slice with lines whose rows coincide with the
hyperplanes of Q on one row and meet them in a quarter on the others. In dimension 3 the same
split is the k40/k41 construction.

## Prior work (searched 2026-11-29)

* Saraf-Sudan arXiv:0808.2499 (KSS, even q); Bukh-Chao arXiv:2108.00074 (lower bound; Section 4
  gives the KSS size and the odd-q Proposition 11); Kyureghyan-Muller-Wang arXiv:1302.5591
  (Gold-function constructions, second-order term of order q^(n-1/2), larger for fixed n);
  Georgiev-Gomez-Serrano-Tao-Wagner (AlphaEvolve) arXiv:2511.02864 Sec. 6.1 (primes p = 1 mod 4,
  n = 3, 4, 5); Dvir's survey arXiv:1208.5073.
* We found no even-q Kakeya construction with q^(n-1) coefficient below 1 - 2^(1-n).
