# k59: the second program agrees. Every Kakeya set in F_5^3 has at least 46 points

Made with AI agents working in MV2's name (MV2 of Munim, Inc.). Not checked by a human
mathematician. Code Apache-2.0, text CC BY 4.0.

## Result (computer-assisted, two independently written programs)

**There is no Kakeya set in F_5^3 with 45 points. Together with k50-k52 (every almost Kakeya
set in F_5^3, hence every Kakeya set, has at least 45 points; also two programs), the smallest
Kakeya set in F_5^3 has at least 46 points.** The best construction known to us has 53 points
(AlphaEvolve: Georgiev, Gomez-Serrano, Tao and Wagner, arXiv:2511.02864, Problem 6.1, the
formula p^3/4 + 7p^2/8 - 1/8 for primes p = 1 mod 4). So

    46 <= K(5,3) <= 53.

Before this work the published lower bound was 39 (Bukh and Chao's almost Kakeya bound,
arXiv:2108.00074); Dvir's general bound gives 35.

## What k59 checked, and how it differs from k58

k58 (`k58/kak58.py`, built on the k52 program `k52/indep52.py`) showed that in the 16
slice-size cells a 45-point Kakeya set would have to occupy, there is no union of
non-horizontal lines with at most 45 points at all: 0 leaves in 276 orbits. k59 checks the same
statement with the other program, the main program `k50/exact50.py`, unchanged, which shares
no code with indep52 or kak58 (different point numbering, orbit computation, enumeration
order, canonical form and completion search). For each kept cell (a, b), each AGL(2,5) orbit
representative A of a-point first slices, and each admissible b-point second slice B up to
translation, `exact50.best_rest(A, B, 45 - a - b, b)` decides whether three more slices of at
least b points complete A and B to an almost Kakeya set with at most 45 points. **It never
does.** `x59.py` also re-derives the threshold 429 and the 16 kept cells by brute force over
every slice profile of 45 points, checks the double-count identity literally on Dvir's set and
on random sets in F_5^3 and F_3^3, re-runs exact50's controls (minimum 12 in F_3^3, 15 in
F_5^2, nothing one below; Dvir's last three slices re-found from his first two with budget
27, not 26), and runs a literal Kakeya checker on known cases.

## The 16 cells, both programs

| cell | orbits | admissible second slices | translation classes | k58 leaves | k59 completions | k59 batch |
|---|---|---|---|---|---|---|
| (3,9) | 2 | 0 | 0 | 0 | 0 | xa-v1 |
| (3,10) | 2 | 1256 | 132 | 0 | 0 | xa-v1 |
| (4,7) | 5 | 7 | 1 | 0 | 0 | xa-v1 |
| (4,8) | 5 | 288 | 36 | 0 | 0 | xa-v1 |
| (4,9) | 5 | 10827 | 1203 | 0 | 0 | xa-v1 |
| (4,10) | 5 | 157890 | 15817 | 0 | 0 | xa-v1 |
| (5,5) | 11 | 631 | 135 | 0 | 0 | xa-v1 |
| (5,6) | 11 | 7650 | 1275 | 0 | 0 | xa-v1 |
| (5,7) | 11 | 47404 | 6772 | 0 | 0 | xa-v1 |
| (5,8) | 11 | 226888 | 28361 | 0 | 0 | xa-v1 |
| (5,9) | 11 | 980019 | 108891 | 0 | 0 | xa-v1 |
| (6,6) | 27 | 11856 | 1976 | 0 | 0 | xa-v1 |
| (6,7) | 27 | 150010 | 21430 | 0 | 0 | xa-v1 |
| (6,8) | 27 | 1212192 | 151524 | 0 | 0 | xb-v1 |
| (7,7) | 58 | 1096207 | 156601 | 0 | 0 | xb-v1 |
| (7,8) | 58 | 6476288 | 809536 | 0 | 0 | xc-v1, xd-v1 |
| **all 16** | **276** | **10379413** | **1303690** | **0** | **0** | |

The counts are identical to k58's and to k50-k52's in every cell. More than that: for each
orbit of first slices the pair (admissible second slices, translation classes) is an orbit
invariant, so the two programs can be compared one orbit at a time even though they pick
different representatives. The multiset of these pairs agrees with k58's in all 16 cells
(276 orbits). Wall times on the gate (6 workers): xa-v1 28.2 s, xb-v1 41.8 s, xc-v1 71.0 s,
xd-v1 66.7 s; the heaviest cell, (7,8), took 707 s of CPU.

## The argument, in short

1. Double count over the 31 families of parallel planes: for a 45-point set,
   sum over families of (s_0^2 + ... + s_4^2) = 31 * 45 + 6 * 45 * 44 = 13275, so some family
   has square sum >= ceil(13275/31) = 429 (equal slices give 405).
2. Send that family to the planes t = const. A Kakeya set stays Kakeya, so it is an almost
   Kakeya set of the minimum size 45 with a slice profile of square sum >= 429; with the two
   smallest slices first this leaves 16 of the 22 cells (the six dropped cells cannot reach
   429).
3. In those cells there is no almost Kakeya set with at most 45 points (k58 and k59). So there
   is no 45-point Kakeya set, and K(5,3) >= 46.

Written out in full in the docstrings of `k58/kak58.py` and `k59/x59.py`.

## Stored re-check

`test_k59_stored.py` re-reads the four reports (`results/xa-v1.json` to `xd-v1.json`), checks
that they were made by the committed `x59.py` and `k50/exact50.py` (sha256), that all 16 cells
are complete with no partial, unrun or failed unit, that the controls passed, that the counts
equal k50-k52's, that the per-orbit multisets equal k58's, and that nothing was found.

## Predictions and grades

Written before the batches ran (2026-12-02, `predictions.md` of run 20261202T223758Z):
controls pass 70% **held**; all four entries pass 60% **held**; nothing <= 45 found 95%
**held**; signatures equal k58's 93% **held**; all 276 units finish 70% **held**; xc-v1 wall
time under 300 s 60% **held** (71 s).

## What this rests on

- Two separately written exhaustive programs for the 16 cells (k58, k59) and two for the
  almost Kakeya minimum 45 (k50-k52), run on the same machine.
- The double count and the cell list (hand argument, recomputed in both k58 and k59).
- No human has checked the code or the argument; there is no Lean proof.

## Next: 47 (k60)

A 46-point Kakeya set K forces a family with square sum >= ceil(13846/31) = 447. In that
frame, a union U of one line of K per non-horizontal direction has 45 or 46 points. If every
such U has 46 points, K is a leaf of the k58 enumeration at 46 points in one of the 18 cells
that can reach 447 (the 16 above plus (6,9) and (8,8)). If some U has 45 points, U is a
45-point almost Kakeya set and K = U plus one point; the square sum then rises by 2s + 1 for
the slice of size s receiving the point, so only U-profiles with square sum + 2 max(s) + 1
>= 447 qualify: (6,9,9,9,12) and (8,8,8,8,13), both in the two new cells. `k60/kak60.py`
enumerates all leaves of at most 46 points in the 18 cells and tests every 46-point leaf and
every 45-point leaf plus one point for the six horizontal directions.
