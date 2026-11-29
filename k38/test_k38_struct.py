# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k38 run struct-v1: what do the 174-point Kakeya sets of F_8^3 look like?

Runs ils-v1 and ils-v2 found 174-point Kakeya sets from four different random starts. Are they
the same set up to AGammaL(3, 8), and what are their symmetry groups (kstruct.py)? Also: are the
176-point local optima of ils-v2 the Kopparty-Saraf-Sudan (KSS) set?

Controls: (1) the five classes of 28-point Kakeya sets in F_4^3 (k34c, found by a different
program) must get their published stabiliser orders 2, 4, 4, 6, 576 and full-line / full-plane
counts; (2) a 174-point set moved by a random affine map, and then by the Frobenius map, must be
recognised as equivalent, and the map found must really carry one set onto the other.
Results go to OUT/struct-v1.json before any assertion."""
import json
import os
import random
import sys
import time
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import kstruct as k38struct  # noqa: E402
import verify3  # noqa: E402

OUT = os.environ.get("K38_OUT") or r"E:\MV2-Pursuit\work\20261129T013401Z-mathematics\gate-out\k38"
V1 = [os.path.join(_HERE, "results", "ils-v1.json"),
      r"E:\MV2-Pursuit\work\20261128T211520Z-mathematics\gate-out\k38\ils-v1.json"]
V2 = [os.path.join(_HERE, "results", "ils-v2.json"),
      r"E:\MV2-Pursuit\work\20261128T230804Z-mathematics\gate-out\k38\ils-v2.json"]
C4 = [os.path.join(_HERE, "..", "k34c", "results", "classes-q4.json"),
      r"E:\MV2-Pursuit\work\20261128T130947Z-mathematics\gate-out\k34c\classes-q4.json"]


def load(paths):
    for p in paths:
        if os.path.exists(p):
            with open(p) as fh:
                return json.load(fh)
    raise FileNotFoundError(paths[0])


def pts(run):
    return [tuple(p) for p in run["best_points"]]


class TestK38Struct(unittest.TestCase):
    def test_struct(self):
        t0 = time.time()
        v1, v2, c4 = load(V1), load(V2), load(C4)
        sets174 = {"ils-v1/q8_random": pts(v1["runs"]["q8_random"])}
        sets176 = {}
        for name in ("q8_ils_a", "q8_ils_b", "q8_ils_c", "q8_anneal_a", "q8_anneal_b"):
            r = v2["runs"][name]
            s = pts(r)
            (sets174 if len(s) == 174 else sets176)["ils-v2/" + name] = s
        out = {"label": "struct-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "group_order_AGammaL_3_8": 512 * (511 * 504 * 448) * 3}

        # control 1: the five F_4^3 classes
        G4 = k38struct.Geo(4)
        ctl = []
        for c in c4["classes"]:
            S = k38struct.decode_q4_mask(c["first_member"])
            iso = G4.isomorphisms(S, S, max_seconds=60.0)
            inv = G4.invariants(S)
            ctl.append({"id": c["id"], "published_stabiliser": c["stabiliser_order"],
                        "computed": iso["count"], "complete": iso["complete"],
                        "published_full_lines": c["invariants"]["full_lines"],
                        "computed_full_lines": inv["full_lines"],
                        "published_full_planes": c["invariants"]["full_planes"],
                        "computed_full_planes": inv["full_planes"],
                        "size": len(S), "kakeya_verify3": verify3.is_kakeya(verify3.GF(4), S)})
        out["control_q4_classes"] = ctl
        k4 = sorted(verify3.kss(verify3.GF(4)))
        out["control_q4_kss_stabiliser"] = G4.isomorphisms(k4, k4, max_seconds=60.0)["count"]

        # the F_8^3 sets
        G8 = k38struct.Geo(8)
        F8 = verify3.GF(8)
        kss8 = sorted(verify3.kss(F8))
        st = G8.isomorphisms(kss8, kss8, max_seconds=60.0)
        out["kss8"] = {"stabiliser": st["count"], "complete": st["complete"],
                       "checks": st["checks"], "seconds": st["seconds"],
                       "predicted_subgroup_order": 64 * 6 * 7 * 3,
                       "invariants": G8.invariants(kss8)}
        info = {}
        for name, S in sets174.items():
            st = G8.isomorphisms(S, S, max_seconds=20.0)
            col = G8.colours([set(S)])[0]
            classes = {}
            for p, cc in col.items():
                classes[cc] = classes.get(cc, 0) + 1
            info[name] = {"size": len(S), "stabiliser": st["count"], "complete": st["complete"],
                          "maps": st["maps"][:24], "seconds": st["seconds"],
                          "colour_class_sizes": sorted(classes.values(), reverse=True),
                          "invariants": G8.invariants(S),
                          "kakeya_verify3": verify3.is_kakeya(F8, S)}
        out["sets174"] = info
        names = sorted(sets174)
        pairs = {}
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                r = G8.isomorphisms(sets174[names[i]], sets174[names[j]], first_only=True,
                                    max_seconds=15.0)
                pairs[names[i] + " ~ " + names[j]] = {"equivalent": r["count"] > 0,
                                                      "complete": r["complete"],
                                                      "map": r["maps"][0] if r["maps"] else None}
        out["equivalence174"] = pairs
        e176 = {}
        for name, S in sets176.items():
            r = G8.isomorphisms(S, kss8, first_only=True, max_seconds=15.0)
            e176[name] = {"size": len(S), "equivalent_to_kss": r["count"] > 0,
                          "complete": r["complete"], "invariants": G8.invariants(S)}
        out["sets176_vs_kss"] = e176

        # control 2: a moved copy must be recognised
        S0 = sets174["ils-v1/q8_random"]
        rng = random.Random(8174)
        img = verify3.random_affine_image(F8, S0, rng)
        img = sorted(set((F8.mul(a, a), F8.mul(b, b), F8.mul(c, c)) for a, b, c in img))
        r = G8.isomorphisms(S0, img, first_only=True, max_seconds=30.0)
        moved_ok = bool(r["maps"]) and G8.apply(r["maps"][0], S0) == set(img)
        out["control_moved_copy"] = {"found": r["count"] > 0, "map_checks_out": moved_ok,
                                     "complete": r["complete"]}
        out["seconds_total"] = round(time.time() - t0, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "struct-v1.json"), "w") as fh:
            json.dump(out, fh, indent=1)

        for c in ctl:
            self.assertTrue(c["complete"], c["id"])
            self.assertEqual(c["computed"], c["published_stabiliser"], c["id"])
            self.assertEqual(c["computed_full_lines"], c["published_full_lines"], c["id"])
            self.assertEqual(c["computed_full_planes"], c["published_full_planes"], c["id"])
            self.assertTrue(c["kakeya_verify3"])
        self.assertEqual(out["control_q4_kss_stabiliser"], 576)
        self.assertTrue(moved_ok)
        for name, d in info.items():
            self.assertTrue(d["kakeya_verify3"], name)
            self.assertGreaterEqual(d["stabiliser"], 1, name)  # the identity
            for g in d["maps"]:
                self.assertEqual(G8.apply(g, sets174[name]), set(sets174[name]), name)


if __name__ == "__main__":
    unittest.main()
