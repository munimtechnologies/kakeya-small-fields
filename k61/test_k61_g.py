# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k61 gate batch zg-v1: cell (8,8), orbits 95-115 of 116 (the 21 that zf-v1 left partial or
not run when its 515 s limit hit), searched with the main program k50/exact50.py at 46
points.  ze-v1 finished orbits 0-57 and zf-v1 orbits 58-94 (both stored in k61/results).

After the run, the report also gets "combined88": the done units of ze, zf and zg merged,
their orbit coverage, summed counts against k50-k52's (21939440, 2742430), the per-orbit
signature multiset against kak60's for (8,8), and found per orbit.  Recorded, not asserted.

Predictions (2026-12-03, before the run): all 21 units finish inside 515 s (75%); found = 0 in
all 21 (95%); combined88 covers all 116 orbits with counts and signatures equal (72%).
Writes gate-out/k61/zg-v1.json in run 20261203T193147Z's folder before asserting."""
import json
import os
import sys
import unittest
from collections import Counter

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
os.environ["K61_OUT"] = os.path.join(r"E:\MV2-Pursuit\work", "20261203T193147Z-mathematics",
                                     "gate-out", "k61")

import run61 as R  # noqa: E402

PLAN = [(8, 8, list(range(95, 116)))]
_ORIG = R.X.gate_run


def _gate_run_longer(label, plan, controls=True, k60_reports=(), **kw):
    kw.setdefault("unit_seconds", 500.0)
    kw.setdefault("stop_seconds", 515.0)
    return _ORIG(label, plan, controls=controls, k60_reports=k60_reports, **kw)


def combined88(rep):
    out = {"sources": {}}
    units = {}
    for lab in ("ze-v1", "zf-v1"):
        path = os.path.join(_HERE, "results", lab + ".json")
        try:
            with open(path) as fh:
                r = json.load(fh)
            out["sources"][lab] = R.X.sha256_of(path)
        except Exception as exc:
            out["sources"][lab] = repr(exc)
            continue
        for u in r.get("units", []):
            if u.get("status") == "done" and (u["a"], u["b"]) == (8, 8):
                units.setdefault(u["rep_index"], []).append((lab, u))
    for u in rep.get("units", []):
        if u.get("status") == "done" and (u["a"], u["b"]) == (8, 8):
            units.setdefault(u["rep_index"], []).append((rep["label"], u))
    out["orbits_done"] = len(units)
    out["duplicates"] = sorted(i for i, v in units.items() if len(v) > 1)
    out["missing"] = sorted(set(range(116)) - set(units))
    one = {i: v[0][1] for i, v in units.items()}
    out["b_sets"] = sum(u["b_sets"] for u in one.values())
    out["canonical"] = sum(u["canonical"] for u in one.values())
    out["known_equal"] = (out["b_sets"], out["canonical"]) == R.X.KNOWN[(8, 8)]
    sig61 = Counter((u["b_sets"], u["canonical"]) for u in one.values())
    k60, _ = R.load_k60()
    sig60, done60 = R.X.k60_signatures(k60)
    out["k60_orbits_done"] = len(done60.get("8,8", ()))
    out["signature_equal_k60"] = sig61 == sig60.get("8,8")
    out["found_by_orbit"] = {str(i): u["found"] for i, u in sorted(one.items()) if u["found"]}
    out["best_by_orbit"] = {str(i): u["best"] for i, u in sorted(one.items()) if u["found"]}
    out["found_examples_kakeya"] = [f.get("kakeya_literal") for u in one.values()
                                    for f in u.get("found_examples", [])]
    out["complete"] = (not out["missing"] and out["orbits_done"] == 116)
    return out


class TestK61G(unittest.TestCase):
    def test_batch_g(self):
        R.X.gate_run = _gate_run_longer
        try:
            rep = R.run_batch("zg-v1", PLAN, controls=False)
        finally:
            R.X.gate_run = _ORIG
        try:
            rep["combined88"] = combined88(rep)
        except Exception as exc:
            rep["combined88"] = {"error": repr(exc)}
        with open(os.path.join(R.OUT, "zg-v1.json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        R.assert_integrity(self, rep, controls=False)


if __name__ == "__main__":
    unittest.main()
