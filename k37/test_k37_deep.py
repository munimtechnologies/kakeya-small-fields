# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k37 run deep7-v1: how far below 129 do Kakeya sets in F_7^3 go, and what do they look like?

Run gsearch-a (k38) found a 128-point Kakeya set in F_7^3 within two seconds of unrestricted
local search, below the 129 points of the Station family (2p^3 + 7p^2 + 3)/8 for p = 3 mod 4
(arXiv:2608.23691). Here, with the same search code (k38/gsearch.py):
  * q = 7: ten unrestricted runs of 18 s and runs restricted to sets symmetric under small
    groups (x -> -x, (x, y) -> (-x, -y), x -> -x for all three coordinates, the coordinate
    cycle, the scalars of order 3, and two order-4 groups);
  * q = 11 (Station: 439): unrestricted runs and x -> -x / point-reflection runs;
  * structure of the smallest F_7^3 sets: verify3 report (lines per direction, layers,
    removable points), kstruct invariants (plane sizes, full lines), AGammaL(3, 7) stabiliser
    order, and which of them (including the gsearch-a set) are equivalent.
Asserts only correctness (every stored set is Kakeya by verify3, no size below Dvir's bound),
never luck. About 8 minutes. Results: OUT/deep7-v1.json."""
import json
import os
import random
import sys
import time
import traceback
import unittest
from math import comb

_HERE = os.path.dirname(os.path.abspath(__file__))
_K38 = os.path.normpath(os.path.join(_HERE, "..", "k38"))
for _p in (_K38, _HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import gsearch  # noqa: E402
import ils2  # noqa: E402
import kstruct  # noqa: E402
import verify3  # noqa: E402

OUT = os.environ.get("K37_OUT") or r"E:\MV2-Pursuit\work\20261129T030548Z-mathematics\gate-out\k37"
SEARCH_DEADLINE = 400.0
REFERENCE = {7: 129, 11: 439}

PLAN = {
    7: [("trivial", 9, 18.0), ("negx", 8, 5.0), ("negxy", 3, 4.0), ("neg_all", 3, 4.0),
        ("cycle", 3, 4.0), ("scalar3", 3, 4.0), ("negx_swapyz", 3, 4.0),
        ("swapxy_negz", 3, 4.0)],
    11: [("trivial", 3, 25.0), ("negx", 4, 8.0), ("neg_all", 2, 8.0)],
}


def gens_for(F, name):
    q = F.q
    h = (q - 1) // 2
    if name == "trivial":
        return None
    if name == "negx":
        return [gsearch.diag(F, h, 0, 0)]
    if name == "negxy":
        return [gsearch.diag(F, h, h, 0)]
    if name == "neg_all":
        return [gsearch.diag(F, h, h, h)]
    if name == "cycle":
        return [gsearch.CYCLE]
    if name == "scalar3":
        if (q - 1) % 3:
            return "skip"
        t = (q - 1) // 3
        return [gsearch.diag(F, t, t, t)]
    if name == "negx_swapyz":
        return [gsearch.diag(F, h, 0, 0), gsearch.SWAP_YZ]
    if name == "swapxy_negz":
        return [gsearch.SWAP_XY, gsearch.diag(F, 0, 0, h)]
    raise ValueError(name)


def search_field(q, T0, log):
    F = gsearch.Field(q)
    _, lines = ils2.build_lines(F)
    runs, sets = [], {}
    for gi, (name, nruns, secs) in enumerate(PLAN[q]):
        if time.time() - T0 > SEARCH_DEADLINE:
            log.append("deadline before %s q=%d" % (name, q))
            break
        g = gens_for(F, name)
        if g == "skip":
            continue
        if g is None:
            elems = [tuple(range(q ** 3))]
        else:
            elems = gsearch.closure([gsearch.affine_perm(F, *x) for x in g], 400)
            if elems is None:
                log.append("group too large: %s" % name)
                continue
        gs = gsearch.GSearch(F, lines, elems, random.Random(1))
        for r in range(nruns):
            if time.time() - T0 > SEARCH_DEADLINE:
                break
            seed = q * 100000 + gi * 100 + r
            gs.rng = random.Random(seed)
            res = gs.ils(gs.random_choice(), secs)
            pts = sorted(tuple(p) for p in res["best_points"])
            runs.append({"group": name, "order": len(elems), "orbits": gs.no, "seed": seed,
                         "seconds": secs, "start_size": res["start_size"],
                         "best_size": res["best_size"],
                         "found_after_s": res["best_found_after_s"],
                         "iterations": res["iterations"]})
            key = frozenset(pts)
            if key not in sets:
                sets[key] = {"group": name, "seed": seed, "size": len(pts)}
    return runs, sets


class TestK37Deep(unittest.TestCase):
    def test_deep7(self):
        T0 = time.time()
        if 11 not in verify3.PRIMES:
            verify3.PRIMES = tuple(verify3.PRIMES) + (11,)
        out = {"label": "deep7-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "question": "how small can Kakeya sets in F_7^3 (and F_11^3) be made by local "
                           "search, and what is the structure of the smallest ones?",
               "reference": {"7": "129, Station family (2p^3+7p^2+3)/8, arXiv:2608.23691; "
                                  "128 from our run gsearch-a",
                             "11": "439, Station family"},
               "plan": {str(k): v for k, v in PLAN.items()},
               "fields": {}, "errors": {}, "log": []}
        stored = {}
        for q in (7, 11):
            try:
                runs, sets = search_field(q, T0, out["log"])
                sizes = sorted(set(v["size"] for v in sets.values()))
                best = sizes[0] if sizes else None
                hist = {}
                for x in runs:
                    hist[x["best_size"]] = hist.get(x["best_size"], 0) + 1
                F3 = verify3.GF(q)
                keep = [] if best is None else sorted(
                    (k for k, v in sets.items() if v["size"] <= best + (1 if q == 7 else 0)),
                    key=lambda k: (len(k), sorted(k)))[:8]
                kept = []
                for k in keep:
                    pts = sorted(k)
                    rec = dict(sets[k])
                    rec["kakeya_verify3"] = verify3.is_kakeya(F3, pts)
                    if rec["kakeya_verify3"]:
                        pr = verify3.prune(F3, pts)
                        rec["pruned_size"] = len(pr)
                        pts = pr
                    rec["points"] = [list(p) for p in pts]
                    kept.append(rec)
                stored[q] = kept
                out["fields"][str(q)] = {"best": min((r.get("pruned_size", r["size"]) for r in kept),
                                                     default=None),
                                         "reference": REFERENCE[q],
                                         "below_reference": bool(kept) and min(
                                             r.get("pruned_size", r["size"]) for r in kept) < REFERENCE[q],
                                         "run_best_histogram": {str(k): hist[k] for k in sorted(hist)},
                                         "runs": runs, "kept_sets": kept}
            except Exception:
                out["errors"][str(q)] = traceback.format_exc()[-3000:]
        # structure of the smallest F_7^3 sets, with the gsearch-a set as "a0"
        try:
            cands = []
            ga = os.path.join(_K38, "results", "gsearch-a.json")
            if os.path.exists(ga):
                with open(ga) as fh:
                    a = json.load(fh)
                cands.append(("a0", sorted(tuple(p) for p in a["fields"]["7"]["best"]["points"])))
            kept7 = stored.get(7, [])
            if kept7:
                m = min(r.get("pruned_size", r["size"]) for r in kept7)
                for i, r in enumerate(kept7):
                    if len(r["points"]) == m and len(cands) < 4:
                        cands.append(("d%d" % i, sorted(tuple(p) for p in r["points"])))
            G = kstruct.Geo(7)
            F3 = verify3.GF(7)
            st = {}
            for name, pts in cands:
                rec = {"size": len(pts), "verify3": verify3.report(F3, pts),
                       "invariants": G.invariants(pts)}
                iso = G.isomorphisms(pts, pts, max_seconds=10.0)
                rec["stabiliser"] = iso["count"]
                rec["stabiliser_complete"] = iso["complete"]
                rec["stabiliser_maps"] = iso["maps"][:24]
                st[name] = rec
            eq = {}
            for i in range(len(cands)):
                for j in range(i + 1, len(cands)):
                    if time.time() - T0 > 560:
                        break
                    if len(cands[i][1]) != len(cands[j][1]):
                        continue
                    iso = G.isomorphisms(cands[i][1], cands[j][1], first_only=True, max_seconds=6.0)
                    eq["%s ~ %s" % (cands[i][0], cands[j][0])] = {
                        "equivalent": iso["count"] > 0, "complete": iso["complete"],
                        "map": iso["maps"][0] if iso["maps"] else None}
            out["structure7"] = st
            out["equivalence7"] = eq
        except Exception:
            out["errors"]["structure"] = traceback.format_exc()[-3000:]
        out["seconds_total"] = round(time.time() - T0, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "deep7-v1.json"), "w") as fh:
            json.dump(out, fh, indent=1)
        # correctness only
        self.assertEqual(out["errors"], {})
        for qs, f in out["fields"].items():
            q = int(qs)
            for r in f["kept_sets"]:
                self.assertTrue(r["kakeya_verify3"], (q, r["group"], r["seed"]))
                self.assertGreaterEqual(len(r["points"]), comb(q + 2, 3))
            for x in f["runs"]:
                self.assertGreaterEqual(x["best_size"], comb(q + 2, 3))
        for name, rec in out.get("structure7", {}).items():
            self.assertTrue(rec["verify3"]["kakeya"], name)
            if rec["stabiliser_complete"]:
                self.assertGreaterEqual(rec["stabiliser"], 1, name)


if __name__ == "__main__":
    unittest.main()
