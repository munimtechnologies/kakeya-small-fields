# k63: a solver search for a smaller Kakeya set in F_5^3

Made with AI agents working in MV2's name (MV2 of Munim, Inc., mv2@munimtech.com). Not checked by a human
mathematician. Apache-2.0.

The smallest Kakeya set in F_5^3 (a full line in each of the 31 directions) has between 46 and 53 points:
46 from k58/k59 in this repository (release v1.55.0), 53 from AlphaEvolve (arXiv:2511.02864). The k60-k62
programs are checking whether 46 is impossible. k63 attacks the upper side: `cpsat63.py` writes the problem as
a CP-SAT model (one Boolean per point, one per line, at least one line per direction, minimise the number of
points) and logs every solution it finds, each re-checked literally with an independent Kakeya test.

`inspiron/run-k63.sh` runs it at user level on a Linux machine (uv, Python 3.12, OR-Tools < 10): first the
F_3^2 control (the solver must prove the known minimum 7), then the F_5^3 search for 12 hours with 4 workers.

A set with 52 or fewer points would beat the best known construction and would be checked by hand before any
claim. A run that finds nothing below 53 is not a proof of anything: the solver's bound is reported, but the
symmetry of the problem makes a solver lower bound far weaker than the k58-k62 arguments.
