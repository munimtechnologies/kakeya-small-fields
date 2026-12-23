# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k83 cross-lineage test at T = 51 (pure standard library).

Reads the published records of the two independent searches for a 51-point Kakeya set in
F_5^3 and requires, from the frozen k83 plan (k83/PLAN.md):

  lineage A  route 7c (k81, job kakeya-r7c-51-v1):   results/r7c-51a/
  lineage B  route 4/4c (k72/k82, job kakeya-r4c-check-v1 and the earlier route-4 run in
             the same folders):                         results/r4c-51/kakeya-r4-51h/ and
                                                       results/r4c-51/kakeya-r4-51bc/

  X1  each lineage's progress logs record exactly 916 distinct units, the same 916
  X2  every unit of both lineages has hits=0, and every summary has hits_total 0
  X3  per unit, the canonical b-set count of A equals that of B
  X4  per cell, the canonical counts summed from the logs equal each summary's cell
      canonical count, and every one of the 28 cells is complete in A and in B (h or bc)
  X5  A's summary statement is the full-search statement; A's controls are ok, B's kernel
      gate (k82-check.json) passed

Prints one line 'CROSS51 pass=<bool> ...' and writes cross51.json next to this file when
--write is given. Exit 0 if every check passes, else 1."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
UNIT = re.compile(r"unit (\d+),(\d+) #(\d+) done \S+ .*?canonical=(\d+).*?hits=(\d+)")
N_UNITS = 916
N_CELLS = 28


def load(path):
    with open(path) as fh:
        return json.load(fh)


def units_from_log(path):
    """(a, b, rep) -> (canonical, hits), plus the number of repeated unit lines."""
    out, repeats = {}, 0
    with open(path) as fh:
        for line in fh:
            m = UNIT.search(line)
            if not m:
                continue
            a, b, i, can, hits = (int(x) for x in m.groups())
            key = (a, b, i)
            if key in out:
                repeats += 1
            out[key] = (can, hits)
    return out, repeats


def cell_sums(units):
    s = {}
    for (a, b, _), (can, _) in units.items():
        s["%d,%d" % (a, b)] = s.get("%d,%d" % (a, b), 0) + can
    return s


def run(res=RES):
    A_dir = os.path.join(res, "r7c-51a")
    B_dirs = [os.path.join(res, "r4c-51", d) for d in ("kakeya-r4-51h", "kakeya-r4-51bc")]
    rep = {"made_with": "AI agents working in MV2's name; not checked by a human mathematician",
           "T": 51}
    A, a_rep = units_from_log(os.path.join(A_dir, "progress.log"))
    B, b_rep = {}, 0
    for d in B_dirs:
        u, r = units_from_log(os.path.join(d, "progress.log"))
        b_rep += r
        overlap = set(u) & set(B)
        if overlap:
            rep.setdefault("b_overlap", []).extend(sorted("%d,%d,%d" % k for k in overlap))
        B.update(u)
    rep["units_A"], rep["units_B"] = len(A), len(B)
    rep["repeated_lines_A"], rep["repeated_lines_B"] = a_rep, b_rep
    rep["X1"] = len(A) == N_UNITS and len(B) == N_UNITS and set(A) == set(B)
    rep["only_A"] = sorted("%d,%d,%d" % k for k in set(A) - set(B))[:20]
    rep["only_B"] = sorted("%d,%d,%d" % k for k in set(B) - set(A))[:20]

    sA = load(os.path.join(A_dir, "summary.json"))
    sB = [load(os.path.join(d, "summary.json")) for d in B_dirs]
    unit_hits = sum(1 for v in list(A.values()) + list(B.values()) if v[1] != 0)
    sum_hits = [sA["totals"]["hits_total"]] + [s["totals"]["hits_total"] for s in sB]
    rep["units_with_hits"] = unit_hits
    rep["summary_hits"] = sum_hits
    rep["X2"] = unit_hits == 0 and all(h == 0 for h in sum_hits) and not sA.get("hits")

    diffs = [("%d,%d,%d" % k, A[k][0], B[k][0]) for k in sorted(set(A) & set(B))
             if A[k][0] != B[k][0]]
    rep["canonical_diffs"] = diffs[:20]
    rep["n_canonical_diffs"] = len(diffs)
    rep["X3"] = rep["X1"] and not diffs
    rep["canonical_total_A"] = sum(v[0] for v in A.values())
    rep["canonical_total_B"] = sum(v[0] for v in B.values())

    cA, cB = cell_sums(A), cell_sums(B)
    cells_A = dict((c, v) for c, v in sA["cells"].items() if v.get("complete"))
    cells_B = {}
    for s in sB:
        for c, v in s["cells"].items():
            if v.get("complete"):
                cells_B[c] = v
    bad_cells = []
    for c in set(cells_A) | set(cells_B) | set(cA) | set(cB):
        a_ok = c in cells_A and cells_A[c]["canonical"] == cA.get(c, 0)
        b_ok = c in cells_B and cells_B[c]["canonical"] == cB.get(c, 0)
        if not (a_ok and b_ok):
            bad_cells.append(c)
    rep["cells_complete_A"], rep["cells_complete_B"] = len(cells_A), len(cells_B)
    rep["bad_cells"] = sorted(bad_cells)
    rep["X4"] = (not bad_cells and len(cells_A) == N_CELLS and len(cells_B) == N_CELLS
                 and set(cells_A) == set(cells_B))
    rep["per_cell"] = dict((c, {"A": cA.get(c, 0), "B": cB.get(c, 0)}) for c in sorted(
        set(cA) | set(cB), key=lambda x: tuple(int(t) for t in x.split(","))))

    gate = load(os.path.join(res, "r4c-51", "k82-check.json")).get("gate_pass") is True
    ctrl = sA.get("controls_ok") is True
    stmt = sA.get("statement") or ""
    rep["statement_A"] = stmt
    rep["X5"] = gate and ctrl and stmt.endswith("so K(5,3) >= 52") and \
        sA["totals"].get("units_done") == N_UNITS
    rep["pass"] = all(rep[x] for x in ("X1", "X2", "X3", "X4", "X5"))
    return rep


def main(argv):
    rep = run()
    print("CROSS51 pass=%s X1=%s X2=%s X3=%s X4=%s X5=%s units=%d/%d canonical=%d/%d "
          "diffs=%d bad_cells=%d" % (rep["pass"], rep["X1"], rep["X2"], rep["X3"], rep["X4"],
                                     rep["X5"], rep["units_A"], rep["units_B"],
                                     rep["canonical_total_A"], rep["canonical_total_B"],
                                     rep["n_canonical_diffs"], len(rep["bad_cells"])))
    if "--write" in argv:
        with open(os.path.join(HERE, "cross51.json"), "w") as fh:
            json.dump(rep, fh, indent=1)
    return 0 if rep["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
