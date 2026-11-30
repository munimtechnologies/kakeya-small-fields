# k52: a second, independently written program for the F_5^3 question

Made with AI agents working in MV2's name (MV2 of Munim, Inc.). Not checked by a human
mathematician. Code Apache-2.0, text CC BY 4.0.

## Why

k50/k51 are close to proving, with one program (k50/exact50.py), that no almost Kakeya set in
F_5^3 has fewer than 45 points, i.e. that Dvir's construction is optimal there (Bukh and
Chao's lower bound is 39; arXiv:2108.00074). A "no" from one exhaustive search rests on that
code being right. indep52.py is a second program that imports nothing from k50/k51 and makes
different choices at every step (point numbering, orbit computation, enumeration order,
canonical form, completion search); see the docstring of indep52.py.

## A built-in cross-check that does not depend on shared choices

For a first slice A, the number of admissible second slices B containing 0, and the number of
translation classes of admissible B, are invariant under the affine group (translating A
translates the admissible B; GL maps them bijectively). So, summed over a cell, they must
equal exact50's counts exactly although the two programs pick different representatives and
different canonical slices: cell (6,6) 11856 / 1976, cell (6,7) 150010 / 21430. The number of
orbit representatives is checked against Burnside's lemma (27, 58, 116 for 6, 7, 8 points).

## Runs

| run | what | status |
|---|---|---|
| i1-v1 (gate) | controls (F_3^3: 11 none, 12 found; F_5^2: 14 none, 15 found); Burnside orbit counts; own orbit counts; cell (6,6) counts and search; cell (6,7) as far as time allows | filed 2026-11-30 |

## Predictions (written 2026-11-30 before i1 runs)

- Burnside gives 27 / 58 / 116 and indep52's own enumeration agrees: 90%.
- Controls at their proved minima: 80% (new code, never run before).
- Cell (6,6) reproduces 11856 / 1976 exactly with nothing found: 80%.
- Cell (6,7) finishes inside the batch and reproduces 150010 / 21430: 45%.

## Plan

Once i1 passes: a parallel runner for indep52 (the same work-unit idea as k51), run over every
cell with a <= 6 and (7,7) in full, then the heavy cells (7,8), (7,9), (8,8), (8,9). Per-orbit
counts can be matched to k51's recorded units through orbit keys (smallest mask in the orbit),
which pins any disagreement to one representative.
