# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Shared helpers for the k48 gate tests: run a list of (q, m, seconds, n_random) cases,
write the report before asserting, and the method checks every case must pass."""
import json
import os
import traceback
from fractions import Fraction

MADE = "AI agents working in MV2's name; not checked by a human mathematician"


def bukh_chao_floor(q, n):
    """Smallest integer >= q^n / (2 - 1/q)^(n-1) (Bukh-Chao, Theorem 1', almost Kakeya)."""
    v = Fraction(q ** n) / (Fraction(2) - Fraction(1, q)) ** (n - 1)
    f = v.numerator // v.denominator
    return f if f == v else f + 1


def run_cases(label, cases, out_dir, lsq):
    rep = {"label": label, "made_with": MADE, "runs": {}, "errors": {}}
    for q, m, secs, nrand in cases:
        key = "q%d_m%d" % (q, m)
        try:
            r = lsq.run(q, m, secs, nrand)
            r["bukh_chao_floor"] = bukh_chao_floor(q, m + 1)
            rep["runs"][key] = r
        except Exception:
            rep["errors"][key] = traceback.format_exc()[-2500:]
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, label + ".json"), "w") as fh:
        json.dump(rep, fh, indent=1)
    return rep


def check_case(tc, r, proved_floor=None):
    """Method checks only (never the unknown outcome)."""
    q, m = r["q"], r["m"]
    tc.assertEqual(r["dvir"], q * ((q + 1) // 2) ** m)
    w0 = r["walks"][0]
    tc.assertEqual(w0["start"], "dvir")
    tc.assertEqual(w0["start_size"], r["dvir"])
    for w in r["walks"]:
        tc.assertLessEqual(w["best"], w["start_size"], w["start"])
    tc.assertEqual(r["best_size_literal"], r["best"])
    tc.assertTrue(r["best_literal_ok"])
    tc.assertEqual(sum(r["best_slice_sizes"]), r["best"])
    tc.assertGreaterEqual(r["best"], r["bukh_chao_floor"])
    if proved_floor is not None:
        tc.assertGreaterEqual(r["best"], proved_floor)
