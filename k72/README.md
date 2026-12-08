# k72: the profile prune for the second route, and a start-method-safe pruned route 1 (Apache-2.0)

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
Computer-assisted; **not checked by a human mathematician**. **Untested when committed**
(2026-12-08): the sealed job `kakeya-route4-v1` is its first run. This folder makes **no claim**
about K(5,3) (still 49 <= K(5,3) <= 53, k69).

## Why

A floor is a result in this repository only when two routes that share no search code agree.
k71 added the profile prune to route 1 only (k70/COST.md: without a sharper search, T = 52
costs hundreds to thousands of CPU-hours per route). For T = 50 or T = 52 to become a result,
route 2 needs the same prune, coded separately. That is `route4.py`.

## route4.py (route 4 = route 2 + profile prune)

Route 2 (k68/route2_t.py = k65/route48.py at KMAX = T - 45, built only on k50/exact50.py)
decides each pair of smallest slices (A, B) with `exact50.best_rest` (does any union of one
line per non-horizontal direction fit the budget?) and, for survivors, `route48.all_unions`
(every such union). Route 4 replaces both by copies that add one cut: the vector of
per-slice lower bounds (raised to >= b) of a partial union, sorted, must be dominated
componentwise by an **admissible profile** of the cell (sorted upper slice sizes, each in
[b, 25], sum T - a - b, a^2 + b^2 + sum s^2 >= thr(T)). The soundness argument is in the
module docstring: K's own union satisfies U_t <= K_t slice by slice, every lower bound is
<= the final size, and sorting preserves componentwise order, so the path to K's union is
never cut. Everything else (orbits, second slices, canonical test, brute-force finishing,
literal checks, all 12 controls, unit files) is route2_t / route48 unchanged, and the controls
run through the pruned functions (F_5^2 at 17, 18, 19 have three upper slices, where the prune
bites; their hits closed under AGL(2,5) must still equal a separate brute force).

Route 4 shares the IDEA of the prune with k71 but no code: route 1 / k71 is built on
k52-k64, route 4 on k50/k65 only.

## kak72.py (route 3, any start method)

k71 installs its prune when imported; kak68's pool runs kak68._work. Under `fork` (the
sealed containers, Python 3.12) the workers inherit the patch. Under `forkserver` (the Linux
default from Python 3.14) or `spawn`, a worker would import kak68 afresh and silently run the
**unpruned** search (correct but slow, and its timing mislabelled). kak72 replaces
kak68._work by a function in its own module that re-installs the prune in every worker and
marks every unit record `pruned`.

## The job (container/)

`kakeya-route4-v1`: route 4 (1) full T = 48, which must agree with k69's route 2 (no hit;
the same admissible and canonical second-slice counts per cell; no more survivors or unions);
(2) the first and last orbit of cells (8,9) and (8,8) at T = 50, capped at 1,800 s per unit;
(3) the first and last orbit of the six heavy cells at T = 52, capped at 3,600 s, to compare
with route 3 in `kakeya-prune71-v1`. Partial units go to `partial/`, never `units/`.
