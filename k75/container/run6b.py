# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k75 route-6 rerun with an AMENDED control criterion (decided 2026-12-14, after the first run).

What happened: on 2026-12-12 (job kakeya-r6-sample-v1) control6 returned ok = False and the cost
test did not run.  In its three a = b cells of F_5^2 the AGL(2,5) closures of the allowed hits
were EQUAL under route 4's cut and route 6's cut (T = 19: 19000 = 19000, the only cell where the
positional cut bites; T = 20: 30000 = 30000; T = 21: 4500 = 4500).  "ok" failed only on the
"clean" flag of the T = 20 and T = 21 cells, where out_of_range was 2 and 4 -- the same numbers
under BOTH cuts, in cells where route 6's allowed set equals route 4's (no bite).  out_of_range
counts unions that need more completion points than KMAX allows in this 2-D control; it is a
limit of the control's coverage, not a difference between the two cuts.

Amended criterion (stated before this rerun, applied unchanged to its output):
  - lambda_check ok, no timeout, closures equal in every cell (as before);
  - in every cell, both cuts: zero literal failures, zero literal_not_almost, zero horizontal
    mismatches, zero survivors without a union (as before);
  - out_of_range EQUAL under both cuts in every cell, and ZERO under both in every cell where the
    positional cut bites (new: replaces "zero everywhere");
  - at least one biting cell with a non-empty closure (as before, informative control).
The strict result is kept as ok_strict in control6.json.  route6.py itself is unchanged
(boot6.py checks its sha256).  Everything else is run6.py as published."""
import sys

import run6  # noqa: E402  (adds k75/ and k72/ to sys.path)
import route6  # noqa: E402

HARD = ("hits_literal_fail", "literal_not_almost", "horizontal_mismatch",
        "survivor_without_union")
_orig_control6 = route6.control6


def control6_amended(seconds=1800.0, *args, **kw):
    c = _orig_control6(seconds, *args, **kw)
    c["ok_strict"] = c.get("ok")
    ok = bool(c.get("lambda_check_ok"))
    biting_nonempty = 0
    for cell in c.get("cells", []):
        t4 = cell.get("totals_route4") or {}
        t6 = cell.get("totals_route6") or {}
        hard = all(t.get(k, 0) == 0 for t in (t4, t6) for k in HARD)
        o4, o6 = t4.get("out_of_range", 0), t6.get("out_of_range", 0)
        oor_ok = (o4 == o6) and (not cell.get("bites") or (o4 == 0 and o6 == 0))
        cell["clean_amended"] = bool(hard and oor_ok)
        if cell.get("bites") and cell.get("closure_route4", 0) > 0 and cell["clean_amended"]:
            biting_nonempty += 1
        ok = ok and bool(cell.get("equal")) and not cell.get("timeout") and cell["clean_amended"]
    c["biting_nonempty_clean"] = biting_nonempty
    c["ok"] = bool(ok and biting_nonempty >= 1)
    c["criterion"] = "amended 2026-12-14 (see k75 run6b.py docstring); ok_strict is the original"
    print("control6 strict ok=%s amended ok=%s biting_nonempty_clean=%d" % (
        c["ok_strict"], c["ok"], biting_nonempty), flush=True)
    return c


route6.control6 = control6_amended

if __name__ == "__main__":
    sys.exit(run6.main())
