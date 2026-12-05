# k68: the T-point question for T = 48 ... 52 (Apache-2.0)

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
Computer-assisted; **not checked by a human mathematician**. No claim is made by this folder
until a full run of both routes is stored with a passing test.

## The question

How small can a Kakeya set in F_5^3 be? Known: at least 47 (this repository, v1.56.0, two
independent routes); at most 53 (AlphaEvolve, arXiv:2511.02864). Full runs of both routes at
T = 47 (no hit) are being stored as k48; T = 48 jobs (k67) are queued.

**One value of T is enough.** Adding points to a Kakeya set keeps it Kakeya, so "no Kakeya set
with exactly T points" means "none with T or fewer", i.e. K(5,3) >= T + 1. The reduction only
uses the almost Kakeya minimum 45, not the result at T - 1. So an empty search at T = 49 gives
K(5,3) >= 50, and an empty search at **T = 52 would give K(5,3) = 53: the AlphaEvolve set would
be optimal.** A hit at any T would be a set smaller than 53.

## Files

- `kak68.py` - route 1 at any T in 48..52 (on k64/kak64.py, unchanged). A Kakeya set is a union
  of lines U (an almost Kakeya set, >= 45 points) plus k = T - |U| <= T - 45 points. The new
  finishing step `plus_k` works for any k: take the first horizontal direction with no full
  line yet; the full line K must have in that direction lies in a slice t >= 2, and all of its
  missing points belong to the added set; add them and recurse. `plus_generic` is the bare
  recursion (down to k = 0). Hand-derived cell lists for T = 48, 49, 50, 52 are checked
  against kak58.cells58. `--sample N --unit-cap S` gives a cost sample (no claim).
- `route2_t.py` - route 2 at any T: k65/route48.py (built only on k50/exact50.py) imported
  unchanged with KMAX = T - 45; its finishing step is plain brute force.
- `test_k68_a.py` - plus_k and plus_generic against brute force at k = 4 and against k67's
  plus_three at k = 3 on 12 random configurations; thresholds and cells at T = 49..52 in both
  routes; Burnside orbit counts for a = 3..9; the new k = 4 control (F_5^2 at 19, closure of
  hits against brute force over all 19-subsets) in both routes.
- `container/` - the scripts of the sealed compute jobs (fetch.py downloads the published,
  unchanged modules and checks their sha256; run_job.py runs one route and packs the output).

## Thresholds and cells (hand-derived)

thr(T) = ceil((31 T + 6 T (T - 1)) / 31): 485, 505, 525, 545, 566 for T = 48..52. A cell (a, b)
survives when a b >= 25, T - a - b >= 3 b and a^2 + b^2 + (largest square sum of three slices
>= b with the remaining points) >= thr. T = 49: 24 cells (533 first-slice orbits), new
(5,11) and (6,10). T = 52: 30 cells, including (9,9), whose AGL(2,5) orbits are counted at run
time and checked by Burnside's lemma.

## Jobs filed 2026-12-05

T = 49 in both routes, each split into two jobs (cells (7,*) and (8,8); the rest), and a cost
sample at T = 52 and T = 50 (first and last orbit of every cell, 900 s / 600 s per unit).
