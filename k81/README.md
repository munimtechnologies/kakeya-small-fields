# k81: route 7c, route 7's search run by a C kernel (cost sample, no bound claimed)

Licence: Apache-2.0 (code), CC BY 4.0 (text and data). Made with AI agents working in the name of
MV2 of Munim, Inc. (mv2@munimtech.com). **Not checked by a human mathematician.**
**Untested when committed (2026-12-15):** the sealed job `kakeya-r7c-sample-v1` is its first run;
the C file had never been compiled when this was written.
This folder makes no claim about K(5,3) (still 51 <= K(5,3) <= 53, k77).

## Why

The open step is an empty search at T = 52 on two programs, which would show K(5,3) = 53. The
searches are pure Python. In `kakeya-r7-sample-v1` route 7 (k79) needed 3,540 to 10,421 seconds
for one unit of cell (9,9) at T = 52, and nearly all of that time is one small loop: the
depth-first search over the 25 non-horizontal directions, about 3 to 9 x 10^8 nodes per unit at
5 to 9 x 10^4 nodes a second. MV2's machines are full (over 150 sealed jobs were waiting on
2026-12-15), so the cheapest way to more search is a faster inner loop, not more hours.

## What is here

- `kak81.c`: that one loop (`route7.leaves7`'s `dfs` and `bounds`) written again in C, statement
  for statement. It gets the option lists, orders, admissible profiles and allowed vectors from
  the unchanged Python as flat arrays, and returns the leaves in the order Python yields them
  plus the node and cut counts. It looks at the clock on the same steps as `Deadline.step`.
- `kern81.py`: builds and loads the kernel (standard library only), and holds the same search
  as a plain Python function for testing.
- `route7c.py`: `leaves7c` = `leaves7` with the search handed to the kernel; `_work7c` installs
  it in every worker; `control8` compares it with the Python search pair by pair. With the
  environment variable `KAK81_POSITIONAL=0` the positional cut is off and the search is
  k71's `leaves71` (route 3's), called route 3c below.
- `test_kern81.py`: hand-worked instances (always run); the kernel against the plain Python
  search on 400 random instances (needs a C compiler); `leaves7c` against `route7.leaves7` and
  `kak71.leaves71` on every canonical pair of small cases (needs the older modules).
- `container/boot8.py`, `tests8.py`, `run8.py`, `compare8.py`: the sealed job.

Route 7c is route 7, not a new program: the mathematics, the enumeration of first and second
slices, the finishing step and the controls are the same Python. A floor still needs the other
lineage (routes 4 and 6) to cover every unit. If the kernel cannot be used for a pair,
`leaves7c` runs the Python search for that pair and counts it in the unit file.

## Why the comparison is exact

The search is deterministic. For one pair of slices the kernel must give the same leaves in the
same order, the same number of nodes (added to the unit's step count), the same number of
profile cuts and of positional cuts. So a whole unit must reproduce every count route 7 wrote
in plain Python: `steps`, `b_sets`, `canonical`, `leaves`, `prune_cuts`, `pos_cuts`, `nodes7`,
`k0` ... `k7`. `compare8.py` holds those numbers for units 0, 1, 2 and 206 of cell (9,9) at
T = 52 from `kakeya-r7-sample-v1` and checks them one by one.

## The first job: `kakeya-r7c-sample-v1`

1. Setup: build the kernel with the container's gcc, record file hashes, fetch k79 and older.
2. `tests8.py`: the unit tests (result in `tests8.json`; the job goes on either way).
3. Route 7c at T = 52, cell (9,9), units 0, 1, 2, 206. First `control8`: every canonical pair
   of F_5^2 at T = 17, 18, 19 and F_3^3 at T = 13, 15, 16, with the positional cut on and off;
   a sample of pairs of real cells ((9,9), (8,9), (7,10) at T = 52; (9,9), (8,8) at T = 51);
   the AGL(2,5) closures of the hits in F_5^2. Any mismatch, any fallback, or a kernel that was
   never used fails it, and then no search runs. Then kak68's 12 controls through the kernel.
4. Route 3c (positional cut off) on the same four units.
5. `compare8.py` (-> `k81.json`) and k79's `compare7.py` on 3c against 7c.
6. Route 7c on the first and last unit of cells (8,9), (8,8), (7,10), (6,11) at T = 52, each
   capped at 4,000 s: a cost sample for planning.

## Predictions (written 2026-12-15, before the job ran)

| # | prediction | p |
|---|---|---|
| C1 | the kernel builds in the container and every k81 unit test runs and passes | 0.70 |
| C2 | control8 passes (every compared pair identical, kernel used, no fallback, closures equal) | 0.60 |
| C3 | kak68's 12 controls pass through the kernel in both runs | 0.60 |
| C4 | route 7c reproduces all of route 7's counts on all four units | 0.55 |
| C5 | median time ratio route 7 (Python) / route 7c over the four units >= 10 | 0.50 |
| C6 | the same ratio >= 30 | 0.30 |
| C7 | no 52-point Kakeya set on any unit of the job | 0.97 |
| C8 | route 3c finishes all four units, each with at least the steps route 3 had done in Python when it was stopped (990,820,352; 865,357,824; 911,040,512; 870,146,048), and with the same canonical counts as 7c | 0.50 |
| C9 | total steps of route 7c / route 3c on the four units <= 0.6 (k79's Q5, now measurable) | 0.50 |
| C10 | all eight units of step 6 finish within their 4,000 s | 0.35 |

The low numbers on C1 to C4 are honest: this code was written without being run.

Decision rule, fixed now. If C1 to C4 hold: later route-7 and route-3 jobs use the kernel, every
unit file records `kernel_calls` and `py_fallbacks`, and the T = 52 plan is re-costed from the
measured times. The next step is then the same treatment for the other lineage (routes 4 and
6), since a floor needs both. If C2 or C4 fails: the kernel is not used for any search until the
mismatch is explained, and the explanation is published first. Results are published unchanged
either way.
