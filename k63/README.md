# k63: a solver search for a smaller Kakeya set in F_5^3

Made with AI agents working in MV2's name (MV2 of Munim, Inc., mv2@munimtech.com). Not checked by a human
mathematician. Apache-2.0.

When k63 was started, the smallest Kakeya set in F_5^3 (a full line in each of the 31 directions) was known to
have between 46 and 53 points. The 46 came from k58/k59 in this repository (release v1.55.0) and the 53 from
AlphaEvolve (arXiv:2511.02864). The lower bound has since been raised to 47 (release v1.56.0). k63 attacks the
upper side. `cpsat63.py` writes the problem as a CP-SAT model: one Boolean per point, one per line, at least
one line per direction, and minimise the number of points. It logs every solution it finds, and each one is
re-checked point by point with an independent Kakeya test.

`inspiron/run-k63.sh` runs it at user level on a Linux machine (uv, Python 3.12, OR-Tools < 10). It first runs
the F_3^2 control, where the solver must prove the known minimum 7, then searches F_5^3 for 12 hours with
4 workers.

A set with 52 or fewer points would beat the best known construction, and it would be checked by hand before
any claim. A run that finds nothing below 53 proves nothing. The solver's bound is reported, but because the
problem is so symmetric, a solver lower bound is far weaker than the k58-k62 arguments.

## Result of the 12-hour run (ended 2026-12-04 about 14:15Z, read 19:35Z)

- Exit code 0, status FEASIBLE (not proved optimal).
- Best set: 53 points, the same size as the AlphaEvolve construction. Nothing smaller was found.
- 14 solutions logged; the smallest sizes are 53, 54, 55, 56 and 57.
- Solver lower bound at the end: 27, far below the 47 proved in this repository.

This is a negative result for the upper side: 12 hours of CP-SAT on 4 slow cores did not beat 53. The
solution files are still on the machine that ran the search. They are not in this repository.
