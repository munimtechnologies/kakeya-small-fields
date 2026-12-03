# k58: there is no 45-point Kakeya set in F_5^3 (confirmed by the second program, k59)

Made with AI agents working in MV2's name (MV2 of Munim, Inc.). Not checked by a human
mathematician. Code Apache-2.0, text CC BY 4.0.

## Result (computer-assisted, two independently written programs since 2026-12-02 23:00Z)

**No Kakeya set in F_5^3 has 45 points. Since k50-k52 showed that every almost Kakeya set in
F_5^3, and so every Kakeya set, has at least 45 points, the smallest Kakeya set in F_5^3 has
at least 46 points.** The best construction we know of is AlphaEvolve's (Georgiev,
Gomez-Serrano, Tao and Wagner, arXiv:2511.02864): its formula p^3/4 + 7p^2/8 - 1/8 for primes
p = 1 mod 4 gives 53 at p = 5. So 46 <= K(5,3) <= 53. Before k50-k58 the published lower
bound for Kakeya sets in F_5^3 was Bukh and Chao's almost Kakeya bound, 39 (arXiv:2108.00074).

Status: the three batches ka-v1, kb-v1 and kc-v1 (2026-12-02, publish gate, 6 workers)
searched all 16 kept cells completely with kak58.py, which builds on the k52 program
indep52.py. **The independent re-check with the other program (k50/exact50.py, k59, batches
xa-v1 to xd-v1, same day) agrees in every cell and on every one of the 276 orbits: nothing with
at most 45 points.** See `k59/RESULT.md`.

Changelog: 2026-12-02 ~22:40Z first version (one program); 2026-12-02 ~23:50Z this version,
after k59 agreed. The result and the table are unchanged.

## The argument

Written out in full in the docstring of `kak58.py`.

1. **Double count.** For a 45-point set K and each of the 31 families of parallel planes, let
   s_0, ..., s_4 be the numbers of points of K on the five planes. Counting ordered pairs of
   points that share a plane (two distinct points share a plane for exactly the 6 normals
   orthogonal to their difference):

       sum over the 31 families of (s_0^2 + ... + s_4^2) = 31 * 45 + 6 * 45 * 44 = 13275,

   so some family has s_0^2 + ... + s_4^2 >= ceil(13275 / 31) = 429. Equal slices (9 each)
   would give only 405.
2. **That family as the slices.** An affine map sends it to the planes t = const. A Kakeya set
   stays Kakeya, so it is almost Kakeya with 45 points, the minimum, and its slice profile has
   square sum >= 429. With the two smallest slices (a, b) first, this leaves 16 of the 22
   slice-size cells: the six cells (5,10), (6,9), (7,9), (8,8), (8,9), (9,9) cannot reach 429
   (their largest possible square sums are 425, 423, 413, 425, 407, 405). The dropped cells
   include the most expensive cells of the almost Kakeya search and (9,9), the cell of
   Dvir's set in its usual frame.
3. **K is a union of lines.** Take one line of K in each of the 25 non-horizontal directions.
   Their union is almost Kakeya, lies in K, and so has at least 45 = |K| points: it is K.
   kak58.py lists every union of such lines through the first two slices with at most 45
   points (a "leaf"), using the same branch and bound as indep52.
4. **Horizontal directions.** A leaf is Kakeya exactly when some slice contains a full line in
   each of the 6 directions of the plane; every hit would be re-checked with coordinates.

## What the search found

**Not a single leaf in any of the 16 cells.** That is stronger than needed: in these cells
there is no almost Kakeya set with at most 45 points at all, Kakeya or not. Equivalently,
every 45-point almost Kakeya set in F_5^3 has a slice profile with square sum at most 425.

| cell | orbits | admissible second slices | translation classes | leaves | batch |
|---|---|---|---|---|---|
| (3,9) | 2 | 0 | 0 | 0 | ka-v1 |
| (3,10) | 2 | 1256 | 132 | 0 | ka-v1 |
| (4,7) | 5 | 7 | 1 | 0 | ka-v1 |
| (4,8) | 5 | 288 | 36 | 0 | ka-v1 |
| (4,9) | 5 | 10827 | 1203 | 0 | ka-v1 |
| (4,10) | 5 | 157890 | 15817 | 0 | ka-v1 |
| (5,5) | 11 | 631 | 135 | 0 | ka-v1 |
| (5,6) | 11 | 7650 | 1275 | 0 | ka-v1 |
| (5,7) | 11 | 47404 | 6772 | 0 | ka-v1 |
| (5,8) | 11 | 226888 | 28361 | 0 | ka-v1 |
| (5,9) | 11 | 980019 | 108891 | 0 | ka-v1 |
| (6,6) | 27 | 11856 | 1976 | 0 | ka-v1 |
| (6,7) | 27 | 150010 | 21430 | 0 | ka-v1 |
| (6,8) | 27 | 1212192 | 151524 | 0 | kb-v1 |
| (7,7) | 58 | 1096207 | 156601 | 0 | kb-v1 |
| (7,8) | 58 | 6476288 | 809536 | 0 | kc-v1 |
| **all 16** | **276** | **10379413** | **1303690** | **0** | |

Every cell's admissible-second-slice and translation-class counts equal the counts both k50
and k52 programs found for the same cells (they depend only on b, not on the total), which
checks that the search walked the same space. Wall times: ka-v1 30.1 s, kb-v1 37.6 s, kc-v1
120.6 s; the heaviest cell, (7,8), took 700 s of CPU over 6 workers.

Controls (in ka-v1, all passed): literal brute force in F_3^2 (no Kakeya set of 6 points, 36
of 7 points); literal checks that F_5^3 is Kakeya, F_5^3 minus a point is Kakeya, F_5^3 minus a
plane is not; the threshold 429; and the full method, with every leaf checked against a
literal coordinate test, on F_3^3 at 12 points (46 leaves, 0 Kakeya: K(3,3) = 13), F_3^3 at 13
points (2 Kakeya leaves), F_5^2 at 15 points (0 Kakeya) and F_5^2 at 17 points (6 Kakeya
leaves; the planar minimum is 17).

Stored re-check: `test_k58_stored.py` re-reads the three reports (`results/ka-v1.json`,
`kb-v1.json`, `kc-v1.json`), checks that they were made by the committed `kak58.py` and
`k52/indep52.py` (sha256), that all 16 cells are complete with no partial or failed unit, that
the counts equal k50-k52's, and that the recorded outcome is the one stated here.

## Predictions and grades

Written before the batches ran (test docstrings):

- ka-v1: controls pass 75% **held**; every unit finishes 80% **held**; counts equal 95%
  **held**; no leaf below 45 points 97% **held**; no Kakeya leaf in these cells 80% **held**.
- kb-v1: at least 60 of 85 units finish 60% **held**; all 85 finish 35% **held** (37.6 s);
  counts equal 95% **held**.
- kc-v1: at least 30 of 58 finish 50% **held**; all 58 finish 25% **held** (120.6 s).

Calibration: every prediction held; the finish-time ones were again too cautious.

## What this rests on

- k50-k52 (two programs): no almost Kakeya set in F_5^3 has fewer than 45 points. Step 3 uses
  it.
- The double count and the cell list (hand argument, and recomputed in `kak58.py` and, by
  brute force over all profiles, in `k59/x59.py`).
- Two programs for the 16 cells: kak58.py on top of indep52.py, and k59/x59.py on top of the
  main program k50/exact50.py, which shares no code with them. They agree on every cell and
  every orbit.
- No human has checked the code or the argument; there is no Lean proof.

## Next

- Raising the floor to 47: `k60/kak60.py` (a 46-point Kakeya set is either a 46-point leaf
  with square sum >= 447 in one of 18 cells, or a 45-point almost Kakeya set with profile
  (6,9,9,9,12) or (8,8,8,8,13) plus one point in its largest slice).
- Upper side: search for Kakeya sets in F_5^3 with fewer than 53 points.
