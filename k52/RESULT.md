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

The same holds orbit by orbit. Each orbit has a key that does not depend on the program (the
smallest bit mask in the orbit, in indep52's numbering); main-program units store their first
slice, which is converted with indep52.main_mask_to_rep and keyed. So per-orbit counts of the
two programs can be compared one by one, and any disagreement is pinned to one orbit.

par53.py (added 2026-12-01) runs indep52.run_rep unchanged as parallel work units (cell,
orbit), like k51's par51, and test_k52_p1.py compares every finished orbit and every completed
cell with the main program's stored outputs (it reads k50/k51 result files, never their code).

## Runs

| run | what | status |
|---|---|---|
| i1-v1 (gate) | controls (F_3^3: 11 none, 12 found; F_5^2: 14 none, 15 found); Burnside orbit counts; own orbit counts; cell (6,6) counts and search; cell (6,7) as far as time allows | done 2026-11-30: everything passed, see below |
| p1-v1 (gate, par53) | controls; cells (6,6), (6,7), (7,7), (6,8), (6,9), (7,8) in parallel, compared orbit by orbit with the main program | filed 2026-12-01 |

## Results (re-checked by test_k52_results.py from results/i1-v1.json)

- **i1-v1** (25 s, one process): the four controls reached their proved minima (F_3^3: no set
  with 11 points, 12 found and line-checked; F_5^2: none with 14, 15 found and line-checked).
  AGL(2,5) built explicitly has 12000 maps; Burnside's lemma gives 27 / 58 / 116 orbits on 6- /
  7- / 8-point subsets, and indep52's own orbit enumeration found exactly 27 / 58 / 116
  representatives (1.8 s and 4.4 s for 7 and 8 points).
- Cell (6,6): **11856 admissible second slices, 1976 translation classes, nothing found**, in
  1.9 s; cell (6,7): **150010 / 21430, nothing found**, in 16.0 s. Both equal the main
  program's counts exactly, although every representative and canonical choice differs.

## Predictions (written 2026-11-30 before i1 ran) and grades

- Burnside gives 27 / 58 / 116 and indep52's own enumeration agrees: 90%. **Held.**
- Controls at their proved minima: 80% (new code, never run before). **Held.**
- Cell (6,6) reproduces 11856 / 1976 exactly with nothing found: 80%. **Held.**
- Cell (6,7) finishes inside the batch and reproduces 150010 / 21430: 45%. **Held** (16 s).

## Predictions for p1 (written 2026-12-01 before it runs)

- Pool starts, controls pass, (6,6) and (6,7) reproduce exactly: 80% (new runner).
- No per-orbit mismatch with the main program among orbits both finished: 85%.
- Cells (7,7) and (6,8) complete with totals equal to the main program's: 65%.
- Cell (6,9) complete: 40%. Cell (7,8) complete: 15%.
- indep52 is 1.2x-2x slower than exact50 per unit: 60%.

## Plan

After p1: the remaining light cells, then the heavy ones (7,9), (8,8), (8,9) in batches, each
compared orbit by orbit. Dvir's 45 is called the minimum in F_5^3 only when both programs
have covered every cell and agree.
