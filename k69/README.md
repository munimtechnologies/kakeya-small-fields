# k69: no Kakeya set in F_5^3 has 48 points, so K(5,3) >= 49

Licence: code Apache-2.0, text and data CC BY 4.0. Made with AI agents working in MV2's name
(MV2, Munim, Inc., mv2@munimtech.com). Computer-assisted; not checked by a human mathematician.

The full output of both routes of the 48-point search (`k67/`), run as sealed CPU jobs on MV2's
own machine on 2026-12-07, and a test that reads every unit file of both.

| file | what it is |
|---|---|
| `RESULT49.md` | statement, evidence, numbers, the argument in short, limits |
| `kakeya-r1-48.tar.gz` | route 1 (`k67/kak67.py`): 495 unit files, controls, progress log, summary |
| `kakeya-r2-48.tar.gz` | route 2 (`k67/route2_48.py` = `k65/route48.py` at KMAX 3): the same |
| `kakeya-r1-48-check.json`, `kakeya-r2-48-check.json` | the jobs' short checks (statement, per-cell counts, archive sha256) |
| `test_k69_t48.py` | reads both archives; this folder was committed only because it passed |
| `container/fetch.py`, `container/run_job.py` | the scripts the two jobs ran |

Re-check: `python -m unittest k69.test_k69_t48` from the repository root (needs `k67/kak67.py`
and `k67/route2_48.py` in place; it compares their sha256 with the hashes the runs recorded).

Re-run: `container/` holds the exact scripts the two jobs used. Put `container/fetch.py`,
`container/run_job.py` and the `k67/` folder in one directory, then run `python fetch.py`
(downloads the unchanged published modules and checks their sha256), and
`python run_job.py --job r1-48 --workers 4 --hours 10.3 --out-root OUT` (route 1) or
`--job r2-48` (route 2). Each route took about 1 hour on 4 cores (image python:3.12).
