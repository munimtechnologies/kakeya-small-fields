# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k39 run comp-v1: can the Station's planar completion be beaten?

For every odd prime p up to 71 (the primes of the d = 3 benchmarks), with kcomp.py:
  * the value of the Station's completion (checked against (3p^2 - 2p + 3)/8 or
    (3p^2 - 2p - 1)/8) and its full 3-dimensional set (checked against the published size);
  * iterated local search for completion(p): one run from the Station's choice, then many
    short runs from random choices;
  * an exact branch and bound for p = 3, 5, 7 (and time-limited for p = 11, 13);
  * the structure of the best completion found, and a full Kakeya check of
    piece 1 + best completion for p <= 31.
A completion below the Station's gives a Kakeya set in F_p^3 below the Station family at that p.
Asserts only correctness (recounts, Kakeya checks, the trivial lower bound), never luck.
Output: OUT/comp-v1.json (written before any assertion)."""
import json
import os
import random
import sys
import time
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import kcomp  # noqa: E402

OUT = os.environ.get("K39_OUT") or r"E:\MV2-Pursuit\work\20261129T040548Z-mathematics\gate-out\k39"
PRIMES = [3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71]
EXACT_FULL = (3, 5, 7)
EXACT_LIMITED = {11: 80.0, 13: 30.0}
CHECK3D_MAX = 31
DEADLINE = 500.0
# Best sizes listed by the Station's verification notebook, Table 3.1
# (https://dualverse.ai/station/math/finite-field-kakeya/, read 2026-11-29); p = 17 is not listed
# there, so its family value is used.
RECORD = {3: 13, 5: 53, 7: 128, 11: 437, 13: 697, 17: 1481, 19: 2030, 23: 3504, 29: 6833,
          31: 8288, 37: 13861, 41: 18701, 43: 21495, 47: 27889, 53: 39677}


def ils_budget(p):
    return min(18.0, 2.0 + 0.22 * p)


def run_prime(p, T0, log):
    cp = kcomp.Comp(p, seed=p)
    rec = {"p": p, "p_mod_4": p % 4, "station_formula": kcomp.station_formula(p),
           "piece1": kcomp.piece1_size(p),
           "station_completion_formula": kcomp.station_completion_formula(p),
           "bm_lower_bound": kcomp.bm_lower_bound(p),
           "trivial_lower_bound": kcomp.trivial_lower_bound(p)}
    st = kcomp.station_choice(p)
    rec["station_choice"] = st
    rec["station_completion_value"] = cp.value(st)
    rec["station_matches_formula"] = rec["station_completion_value"] == rec[
        "station_completion_formula"]
    budget = ils_budget(p)
    t = time.time()
    cp.rng = random.Random(1000 * p + 1)
    r0 = cp.ils(st, budget * 0.35)
    best_v, best_c = r0["best_value"], r0["best_choice"]
    runs = [{"start": "station", "best_value": r0["best_value"],
             "found_after_s": r0["found_after_s"], "iterations": r0["iterations"]}]
    hist = {}
    short = max(0.4, budget / 12.0)
    i = 0
    while time.time() - t < budget and time.time() - T0 < DEADLINE - 60:
        i += 1
        cp.rng = random.Random(1000 * p + 100 + i)
        r = cp.ils(cp.random_choice(), short)
        hist[r["best_value"]] = hist.get(r["best_value"], 0) + 1
        if r["best_value"] < best_v:
            best_v, best_c = r["best_value"], r["best_choice"]
    rec["ils"] = {"budget_s": round(budget, 1), "short_run_s": round(short, 2),
                  "station_start": runs[0], "random_runs": i,
                  "random_run_best_histogram": {str(k): hist[k] for k in sorted(hist)}}
    rec["best_completion"] = best_v
    rec["best_choice"] = best_c
    rec["found_by"] = "ils"
    return cp, rec


def finish(cp, rec):
    p = rec["p"]
    rec["best_total"] = rec["piece1"] + rec["best_completion"]
    rec["below_station"] = rec["best_total"] < rec["station_formula"]
    rec["saving_vs_station"] = rec["station_formula"] - rec["best_total"]
    rec["record_before"] = RECORD.get(p)
    rec["below_record"] = p in RECORD and rec["best_total"] < RECORD[p]
    rec["gap_to_bm_bound"] = rec["best_completion"] - rec["bm_lower_bound"]
    rec["structure"] = cp.describe(rec["best_choice"])


class TestK39Completion(unittest.TestCase):
    def test_completion(self):
        T0 = time.time()
        out = {"label": "comp-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "question": "is the Station's completion of the quadratic-residue Kakeya set in "
                           "F_p^3 (arXiv:2608.23691, Section 6.1) optimal among all completions "
                           "by p + 1 lines in one plane x = const?",
               "primes": {}, "errors": {}, "log": []}
        cps = {}
        for p in PRIMES:
            if time.time() - T0 > DEADLINE - 60:
                out["log"].append("deadline before p=%d" % p)
                break
            try:
                cp, rec = run_prime(p, T0, out["log"])
                cps[p] = cp
                out["primes"][str(p)] = rec
            except Exception:
                out["errors"]["p%d" % p] = traceback.format_exc()[-2500:]
        # exact searches
        for p in list(EXACT_FULL) + sorted(EXACT_LIMITED):
            rec = out["primes"].get(str(p))
            if rec is None:
                continue
            limit = 60.0 if p in EXACT_FULL else EXACT_LIMITED[p]
            limit = min(limit, max(1.0, DEADLINE - 40 - (time.time() - T0)))
            try:
                ex = kcomp.exact_min(cps[p], rec["best_completion"], limit)
                rec["exact"] = ex
                if ex["improved_on_upper"]:
                    rec["best_completion"] = ex["min_found"]
                    rec["best_choice"] = ex["witness"]
                    rec["found_by"] = "exact"
                if ex["complete"]:
                    rec["completion_exact_minimum"] = ex["min_found"]
            except Exception:
                out["errors"]["exact%d" % p] = traceback.format_exc()[-2500:]
        for p, cp in cps.items():
            try:
                finish(cp, out["primes"][str(p)])
            except Exception:
                out["errors"]["finish%d" % p] = traceback.format_exc()[-2500:]
        # 3-dimensional checks
        for p in PRIMES:
            rec = out["primes"].get(str(p))
            if rec is None or p > CHECK3D_MAX or time.time() - T0 > DEADLINE:
                continue
            try:
                Ks = kcomp.full_set(p, rec["station_choice"])
                rs = kcomp.kakeya_report(p, sorted(Ks))
                rs["matches_published_size"] = rs["size"] == rec["station_formula"]
                rec["check3d_station"] = rs
                Kb = kcomp.full_set(p, rec["best_choice"])
                rb = kcomp.kakeya_report(p, sorted(Kb))
                rec["check3d_best"] = rb
                if rec["below_station"]:
                    rec["best_points"] = [list(x) for x in sorted(Kb)]
            except Exception:
                out["errors"]["check3d%d" % p] = traceback.format_exc()[-2500:]
        summ = []
        for p in PRIMES:
            rec = out["primes"].get(str(p))
            if rec is None or "best_total" not in rec:
                continue
            summ.append({"p": p, "station": rec["station_formula"], "best": rec["best_total"],
                         "saving": rec["saving_vs_station"],
                         "record_before": rec.get("record_before"),
                         "below_record": rec.get("below_record"),
                         "completion": rec["best_completion"],
                         "station_completion": rec["station_completion_value"],
                         "bm_bound": rec["bm_lower_bound"],
                         "exact": rec.get("completion_exact_minimum")})
        out["summary"] = summ
        out["seconds_total"] = round(time.time() - T0, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "comp-v1.json"), "w") as fh:
            json.dump(out, fh, indent=1)
        # ---- correctness only
        self.assertEqual(out["errors"], {})
        for ps, rec in out["primes"].items():
            p = int(ps)
            cp = cps[p]
            self.assertEqual(cp.value(rec["best_choice"]), rec["best_completion"], p)
            self.assertGreaterEqual(rec["best_completion"], rec["trivial_lower_bound"], p)
            self.assertEqual(len(rec["best_choice"]), p + 1)
            if "check3d_best" in rec:
                self.assertTrue(rec["check3d_best"]["kakeya"], p)
                self.assertEqual(rec["check3d_best"]["size"], rec["best_total"], p)
            if "check3d_station" in rec:
                self.assertTrue(rec["check3d_station"]["kakeya"], p)


if __name__ == "__main__":
    unittest.main()
