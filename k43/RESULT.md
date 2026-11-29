# k43: shifted completions, and why k42's q^(n-1) coefficient is the floor for its method

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-29.
The statements below are hand arguments that **no human mathematician has checked yet**. Run
shifted-v1 (`test_k43_shifted.py`) builds the new sets literally from their lines and checks
every direction with the independent checker `k42/kcheckn.py`. Licence: text CC BY 4.0, code
Apache-2.0. Status: **results in** (`results/shifted-v1.json`; all four predictions held, see
the end; `test_k43_results.py` re-checks the stored results with separately written code).

## Where this comes from

k42 (this repository) gives, for q = 2^h >= 4 and n >= 4, Kakeya sets in F_q^n of size
q^n/2^(n-1) + ((n+1)/2^(n-1) - 2^(4-2n)) q^(n-1) + O(q^(n-2)), against (1 - 2^(1-n)) q^(n-1) for
the Kopparty-Saraf-Sudan (KSS) sets (Saraf-Sudan, arXiv:0808.2499; size as counted by Bukh-Chao,
arXiv:2108.00074, Sec. 4). k42's run linsearch-v1 then asked whether k42's completion of the
slice x = s_3 in F_q^4 is the best F_2-linear one. It is not: an exhaustive search over all
65,536 linear maps at q = 4 found 14 new points instead of 18 (36 optimal maps), and local search
at q = 8 found 104 instead of 120, giving checked Kakeya sets of 74 points in F_4^4 and 824 in
F_8^4 (k42/results/linsearch-v1.json). The optimal q = 4 map stored in that file
(columns [0, 1, 4, 0]) is coordinatewise, c(d_1, d_2) = (d_1^2 + d_1, a d_2^2 + a^2 d_2) with
a^2 = a + 1: a parabola map plus a linear term in each coordinate. Coordinate 1 is full in row
lam = 1 and matches Q in row a + 1; coordinate 2 is the other way round. k43 explains both
numbers and extends the idea to all n.

## Setting (as in k42)

q = 2^h >= 4, m = n - 1 <= q, T = {z : Tr z = 0}, distinct shifts s_1, ..., s_m,
Q = union over a in F^m of the lines (t, a_j (t + s_j) + a_j^2)_j, and for k = 2, ..., m

    C_k = {(s_k, f_k1(d_1) + lam d_1, ..., f_k,k-1(d_{k-1}) + lam d_{k-1}, lam, 0, ..., 0)}.

Any choice of the f_kj gives a Kakeya set Q u C_2 u ... u C_m (k42, step 4). The slice x = s_k of
Q is H_k x F x (rest), H_k = prod_{j<k} g_j T with g_j = (s_k + s_j)^2.

## Theorem 1 (shifted completion)

Take f_kj(u) = b_j u^2 + r_j u. In row lam, coordinate j runs over the whole field if lam = r_j,
and otherwise over ((lam + r_j)^2 / b_j) T, which equals Q's hyperplane g_j T exactly when
lam = mu_j := r_j + sqrt(b_j g_j). So each coordinate has one **full row** r_j and one
**matched row** mu_j != r_j, and b_j = (mu_j + r_j)^2 / g_j can realise any pair. With
A = q/2, B = q/4 and N = k - 1, a row with f full and t matched coordinates adds

    q^f A^(N-f) - A^(f+t) B^(N-f-t)       new points

(two different hyperplanes of the form gT meet in q/4 points; k42 step 2). k42 put all full rows
on lam = 0 and all matched rows on lam = 1. For N >= 2 take distinct rows rho_1, ..., rho_N and

    coordinate 1:  r = rho_1, mu = rho_2;      coordinate j >= 2:  r = rho_j, mu = rho_1.

Then rho_1 adds A^N, rho_2 adds 2A^N - A^2 B^(N-2), each rho_j (j >= 3) adds 2A^N - A B^(N-1)
and each of the other q - N rows adds A^N - B^N. For N = 1 keep k42's C_2 (q^2/4 points).

**Sizes.** n = 4: q^4/8 + 9q^3/16 + 3q^2/8 (k42: ... + 5q^2/8). n = 5: q^5/16 + 23q^4/64 +
25q^3/64 + 3q^2/8 (k42: ... + 27q^3/32 + 5q^2/8). The leading two terms are k42's; the saving is
in the q^(n-2) term, (2^N - N - 2 + (N + 2) 2^(-N)) A^N points in C_k (1, 3.625, 7.25, ... in units
of A^N for N = 2, 3, 4).

| n | q | k43 (this) | k42 | KSS | Bukh-Chao lower bound |
|---|---|-----------|-----|-----|------------------------|
| 4 | 4 | 74 | 78 | 88 | 48 |
| 4 | 8 | 824 | 840 | 960 | 622 |
| 4 | 16 | 10,592 | 10,656 | 11,776 | 9,011 |
| 5 | 4 | 187 | 220 | 304 | 110 |
| 5 | 8 | 3,744 | 3,992 | 5,888 | 2,652 |
| 6 | 8 | 16,608 | 19,512 | 39,936 | 11,312 |
| 5 | 16 | 90,784 | 92,704 | 126,976 | 74,411 |

The n = 4 values 74 and 824 are exactly what linsearch-v1 found (exhaustive at q = 4), so in four
dimensions the shifted completion is the best linear completion at q = 4 and matches the best
found at q = 8.

## Proposition 2 (the q^(n-1) coefficient is optimal for linear one-slice completions)

Fix the slice sigma = s_m and suppose the directions (0, d, 1), d in F^N (N = m - 1 = n - 2), are
covered by lines in that slice. Every such line can be written {(sigma, c(d) + lam d, lam)}.
If c : F^N -> F^N is F_2-linear (true for k42 and k43), the number of points added is at least

    (1 - 2^(-N)) ( q^(N+1) / (2 - 1/q)^N - (2^N - 1) q^N ),

whose leading term (2^(2-n) - 2^(4-2n)) q^(n-1) is exactly the leading term of k42's and k43's C_m.

*Proof.* Row lam is R_lam = (c + lam I)(F^N), an F_2-subspace, and adds |R_lam \ H| points, H = H_m.
(i) Let V_lam be the preimage of H under c + lam I, of codimension e_lam. It contains the kernel,
so |R_lam meet H| = |V_lam| / |ker| = 2^(-e_lam) |R_lam|. (ii) e_lam is the rank of the N functionals
phi_j o (c + lam I), phi_j(y) = Tr(y_j / g_j). A dependency over a nonempty J forces
sum_{j in J} phi_j o c = (d -> Tr(lam sum_{j in J} d_j / g_j)); the right side is injective in lam, so
each J allows at most one lam, and e_lam = N for all but at most 2^N - 1 rows. (iii) The set
S = union of R_lam x {lam} in F^(N+1) contains the line {(c(d) + lam d, lam)} in every
non-horizontal direction (d, 1), i.e. it is an *almost Kakeya* set, so by Bukh and Chao's
Theorem 1' (arXiv:2108.00074, Sec. 3) sum_lam |R_lam| = |S| >= q^(N+1)/(2 - 1/q)^N. (iv) Rows with
e_lam = N add (1 - 2^(-N)) |R_lam|, and the at most 2^N - 1 other rows have |R_lam| <= q^N. QED

So within this method (k42's Q, one slice, linear lines) the second-order coefficient
(n+1)/2^(n-1) - 2^(4-2n) cannot be lowered; only the lower-order terms can (which is what k43
does). Beating it needs a different Q, non-linear completions or completions spread over several
slices. The same theorem bounds Q itself, |Q| >= q^n/(2 - 1/q)^(n-1) =
q^n/2^(n-1) + ((n-1)/2^n) q^(n-1) + ..., while k42's Q has (n-1)/2^(n-1): half of the remaining gap
to the Bukh-Chao bound sits in Q (k44 attacks exactly this part).

## What the run checks (shifted-v1)

Builds K for (n, q) = (4, 4), (4, 8), (4, 16), (5, 4), (5, 8), (6, 8), (5, 16), records size,
formula, the row-cost model per C_k, and k42 / KSS / Bukh-Chao sizes, checks every direction with
kcheckn.py (240 s cap at (5, 16)), stores the F_4 point lists, and searches all coordinatewise
designs (r_j, mu_j) exhaustively for N = 2, 3 under the row-cost model.

## Predictions (written before the run)

1. All seven sets are Kakeya and their sizes equal the formula (74, 824, 10592, 187, 3744, 16608,
   90784). (90% confident.)
2. The row-cost model equals the built C_k sizes in every case. (90%.)
3. Our design is optimal among coordinatewise designs for N = 2 and N = 3. (70%.)
4. The (5, 16) check finishes inside 240 s. (60%.)

## Results (run shifted-v1, 2026-11-29; `results/shifted-v1.json`)

All four predictions held.

1. **Held.** Every set is Kakeya (kcheckn.py found a line in all (q^n - 1)/(q - 1) directions,
   no timeout) and every size equals the formula: 74, 824, 10592, 187, 3744, 16608, 90784.
   Savings against k42: 4, 16, 64, 33, 248, 2904, 1920 points.
2. **Held.** The row-cost model equals the built part sizes for every C_k: (q = 4) C_2 = 4,
   C_3 = 14, C_4 = 41; (q = 8) 16, 104, 552, 2624; (q = 16) 64, 800, 8000.
3. **Held.** Under the row-cost model at q = 64 the exhaustive search over all coordinatewise
   designs gives a minimum of 49,664 for N = 2 (12 optimal designs) and 1,888,256 for N = 3
   (720 optimal designs); ours attains both.
4. **Held.** The (5, 16) direction check took 43.5 s (whole run 52.5 s).

The 74-point set in F_4^4 and the 187-point set in F_4^5 are stored as point lists in the
results file; `test_k43_results.py` re-checks them direction by direction with a hard-coded
F_4 multiplication table and recomputes every size from the row-cost formula written out again.

## Prior work (searched 2026-11-29)

Saraf-Sudan arXiv:0808.2499 (KSS); Bukh-Chao arXiv:2108.00074 (lower bound, Theorem 1' for almost
Kakeya sets, KSS count, odd-q Proposition 11); Kyureghyan-Muller-Wang arXiv:1302.5591; AlphaEvolve
arXiv:2511.02864 Sec. 6.1 (primes only); the Station arXiv:2608.23691 (primes only). We found no
even-q Kakeya construction below KSS in any dimension other than this repository's.
