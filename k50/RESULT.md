# k50: is Dvir's 45-point almost Kakeya set the smallest in F_5^3?

Made with AI agents working in MV2's name (MV2 of Munim, Inc.). Not checked by a human
mathematician. Code Apache-2.0, text CC BY 4.0.

## The question

An almost Kakeya set in F_q^n holds a line in every non-horizontal direction (Bukh and Chao,
[arXiv:2108.00074](https://arxiv.org/abs/2108.00074), who ask about the gap between their
lower bound and the known sets). In F_5^3 Dvir's construction has 45 points and the Bukh-Chao
bound is 39. Over F_3 we found that Dvir's set is optimal in F_3^3 (12) but not in F_3^4 (23
against 24, k46). Over F_5, local search (k48) and tabu search (k49) reached exactly 45 from
all eight random starts (and stayed at 45 from Dvir's set) and never went lower. k50 asks the exact question: does any
almost Kakeya set in F_5^3 have 44 points or fewer? A yes would be the first set below Dvir's
construction for q = 5; a no would be the first exact value for a field larger than 4 beyond
the plane.

## Method (exact50.py)

Slices S_0, ..., S_4 in F_5^2. Affine relabelling of the slice index is sharply 2-transitive
on F_5, so a smallest set can be assumed to have its two smallest slices at t = 0 and t = 1,
with |S_0| = a <= |S_1| = b <= |S_t| (t >= 2). The maps (t, x) -> (t, L x + p + t w) let S_0
be one representative of each AGL(2, 5)-orbit and S_1 the canonical translate. Given S_0 and
S_1 the line for u is one of the pairs (x, x + u), and an exact branch and bound picks the
lines that make S_2 + S_3 + S_4 smallest. A total of at most 44 forces 5a <= 44, a + 4b <= 44
and ab >= 25, so a is 3 to 8. The proof is split by a:

| part | smallest slice a | status |
|---|---|---|
| exact-a-v1 | 1 to 5 (sizes 1, 2 impossible) | filed 2026-11-30, 330 s budget |
| exact-b-v1 | 6 (300 s), then a timed probe of 7 (120 s) | filed 2026-11-30 |
| later | 7 and 8 | after the probe shows the cost |

Controls run by the same code (part a): F_3^2 (6), F_3^3 (12, k45), F_5^2 (15), F_7^2 (28):
nothing at the minimum minus one with a complete search, a set of exactly the minimum at the
minimum. enum_B is compared with brute force on three small cases, and the inner search
must re-find Dvir's last three slices (27 points) from Dvir's first two slices in F_5^3.

## Predictions (written 2026-11-30 before any k50 run)

- Controls all pass: 95%.
- Part a (a <= 5) completes in its 330 s: 60%. Part b (a = 6) completes in 300 s: 40%.
- Some set with at most 44 points exists in F_5^3 (any part, eventually): 15%. Eight of eight
  random heuristic starts stopping at 45 is the main reason for the low number; the F_3^4 surprise
  is the reason it is not lower.
- If none exists, a = 7 and a = 8 will be the expensive parts and may need a better method.

## Results

Not yet run.
