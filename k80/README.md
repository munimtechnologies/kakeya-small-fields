# k80: does PyPy make the Kakeya searches cheaper? (cost sample, no claim)

Licence: Apache-2.0 (code), CC BY 4.0 (text and data). Made with AI agents working in the name of
MV2 of Munim, Inc. (mv2@munimtech.com). **Not checked by a human mathematician.**
Written 2026-12-15, before the job `kakeya-pypy-sample-v1` ran. No claim about K(5,3)
(still 51 <= K(5,3) <= 53, k77).

## Why

The open step is an empty search at T = 52 on two programs, which would show K(5,3) = 53. Its
cost estimate is in the thousands of CPU-hours on MV2's own machines. At T = 51 the costliest
cell (9,9) already takes route 3 about 2,360 CPU-seconds per unit (62 units in
`kakeya-t51-r3-v2`) and route 4 about 660-1,180 (`kakeya-t51-r4h-v1`). All search modules are
pure Python. PyPy, a JIT-compiling Python, often runs such integer and set code several times
faster. If it does here, every later job gets faster with no change to the published
mathematics code.

## What the job does

1. Setup (`container/pypy_setup.py`): download the official PyPy 3.12 v8.1.1 Linux x86-64
   release from downloads.python.org inside the sealed python:3.12 container, record its sha256
   (and whether it equals the one pypy.org lists), then run the unchanged k73 bootstrap, which
   fetches and hash-checks the published search modules.
2. `python -m unittest -v test_comparepy`.
3. Under PyPy: route 4 (`run_job.py --route 4`) at T = 51, cell (9,9), units 0-12 and the last
   (`--sample 13`), each capped at 2,400 s, after route 4's 12 controls.
4. Under PyPy: route 3 at T = 51, cell (9,9), units 0, 1, 2 and the last (`--sample 3`), each
   capped at 5,400 s, after route 3's controls.
5. `comparepy.py`: pairs every finished unit with the same unit run under CPython 3.12 on the
   same machine (the Blade, 4 workers) in `kakeya-t51-r4h-v1` (units 4-12) and
   `kakeya-t51-r3-v2` (units 0-2), and compares seconds and canonical counts.

Same machine, same worker count, but not the same moment: other jobs shared the Blade in both
runs, so the speed ratio is a rough measure, not a benchmark.

## Predictions (written before the job ran)

| # | prediction | p |
|---|---|---|
| PY1 | PyPy installs, and both routes' controls pass under it | 0.75 |
| PY2 | every paired unit has the same canonical count under PyPy as under CPython | 0.97 |
| PY3 | median CPython/PyPy time ratio over the paired units >= 2 | 0.60 |
| PY4 | the same median >= 4 | 0.25 |
| PY5 | no 51-point Kakeya set found on these units | 0.99 |

Decision rule, fixed now: if PY1, PY2 and PY3 hold, later search jobs run their unchanged,
hash-checked modules under PyPy, every unit log records the interpreter, and the T = 52 cost
plan is divided by the measured ratio. A floor still counts only when two programs cover every
unit with a passing test; the interpreter is not a program. If PY2 fails, PyPy is not used and
the mismatch is investigated before anything else, since the search code is meant to be
deterministic.

## Files

- `comparepy.py`, `test_comparepy.py`: the comparison and its standard-library tests.
- `container/pypy_setup.py`: the setup step.
