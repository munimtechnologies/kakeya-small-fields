# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k41 run linear-v1: how far below the family can the slice-0 completion go?

W(c) = sum over Tr z = 1 of |{u z + c(u) : u in F_q}|; total = q^3/4 + q^2/2 + W(c).
  * every F_2-linear c at q = 8 and 16 (exhaustive; for linear c, row z has q/|ker(c + z)|
    points and every u != 0 lies in the kernel of exactly one z, namely c(u)/u);
  * local search over F_2-linear c at q = 32, 64, 128 (seeded also with the family);
  * local search over arbitrary c at q = 16 and 32 (seeded with the best linear c);
  * the counting lower bound on W(q) (row z of size r forces at least P(r) pairs u, u' with
    slope (c(u) + c(u'))/(u + u') = z; the pairs sum to C(q, 2)), by dynamic programming.
The best c found at q = 16 and 32 is rebuilt and checked by kcheck41.py.
Asserts correctness only. Output OUT/linear-v1.json (written before any assertion)."""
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

import family  # noqa: E402
import kcheck41  # noqa: E402

OUT = os.environ.get("K41_OUT") or r"E:\MV2-Pursuit\work\20261129T070130Z-mathematics\gate-out\k41"
LIN_LOCAL = [(32, 60.0), (64, 60.0), (128, 60.0)]
GEN_LOCAL = [(16, 60.0), (32, 90.0)]
DEADLINE = 540.0


def lin_c(F, v):
    q = F.q
    c = [0] * q
    for u in range(1, q):
        low = u & -u
        c[u] = c[u ^ low] ^ v[low.bit_length() - 1]
    return c


def lin_w(F, c, Zmask):
    """W for an F_2-linear c via the eigenvalue tally."""
    q, exp, log = F.q, F.exp, F.log
    n = q - 1
    cnt = [0] * q
    for u in range(1, q):
        cu = c[u]
        if cu:
            cnt[exp[log[cu] + n - log[u]]] += 1
        else:
            cnt[0] += 1
    return sum(q // (1 + cnt[z]) for z in Zmask)


def family_c(F):
    N = family.n_all(F)
    best = max((d for d in range(F.q) if F.tr[d] == 1), key=lambda d: (N[d], -d))
    return family.c_map(F, family.default_lambda(F), best)


def pairs_min(q, r):
    k, rem = divmod(q, r)
    return rem * (k + 1) * k // 2 + (r - rem) * k * (k - 1) // 2


def counting_lb(q):
    """min sum of r_z over q/2 rows subject to sum P(r_z) <= C(q, 2)."""
    budget = q * (q - 1) // 2
    INF = 10 ** 9
    dp = [0] * (budget + 1)          # dp[b] = min sum over rows so far using <= b pairs
    for _ in range(q // 2):
        nd = [INF] * (budget + 1)
        for r in range(1, q + 1):
            p = pairs_min(q, r)
            if p > budget:
                continue
            for b in range(p, budget + 1):
                v = dp[b - p] + r
                if v < nd[b]:
                    nd[b] = v
        dp = nd
    return dp[budget]


def general_search(F, seeds, seconds, rng):
    q, mul = F.q, F.mul
    Z = [z for z in range(q) if F.tr[z] == 1]
    uz = [[mul(u, z) for z in Z] for u in range(q)]
    best_c, best_w = None, None
    T0 = time.time()
    si = 0
    restarts = 0
    while time.time() - T0 < seconds:
        if si < len(seeds):
            c = list(seeds[si])
            si += 1
        elif best_c is not None and rng.random() < 0.7:
            c = list(best_c)
            for _ in range(rng.randint(2, 4)):
                c[rng.randrange(1, q)] = rng.randrange(q)
        else:
            c = [0] + [rng.randrange(q) for _ in range(q - 1)]
        restarts += 1
        cnt = [[0] * q for _ in Z]
        for u in range(q):
            row = uz[u]
            for j in range(len(Z)):
                cnt[j][row[j] ^ c[u]] += 1
        cur = sum(sum(1 for x in cj if x) for cj in cnt)
        stall = 0
        while stall < 3 * q and time.time() - T0 < seconds:
            u = rng.randrange(1, q)
            row = uz[u]
            old = c[u]
            for j in range(len(Z)):
                cnt[j][row[j] ^ old] -= 1
            base = cur - sum(1 for j in range(len(Z)) if cnt[j][row[j] ^ old] == 0)
            bestg, cands = None, []
            for v in range(q):
                g = 0
                for j in range(len(Z)):
                    if cnt[j][row[j] ^ v] == 0:
                        g += 1
                if bestg is None or g < bestg:
                    bestg, cands = g, [v]
                elif g == bestg:
                    cands.append(v)
            v = rng.choice(cands)
            c[u] = v
            for j in range(len(Z)):
                cnt[j][row[j] ^ v] += 1
            new = base + bestg
            stall = 0 if new < cur else stall + 1
            cur = new
            if best_w is None or cur < best_w:
                best_w, best_c = cur, list(c)
    return {"best_w": best_w, "best_c": best_c, "restarts": restarts}


class TestK41Linear(unittest.TestCase):
    def test_linear(self):
        T0 = time.time()
        out = {"label": "linear-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "exhaustive_linear": {}, "local_linear": {}, "general": {}, "counting_lb": {},
               "checks": {}, "errors": {}}
        fields = {}
        best_overall = {}

        def F_of(q):
            if q not in fields:
                fields[q] = family.GF(q)
            return fields[q]

        # exhaustive over linear c
        for q in (8, 16):
            try:
                F = F_of(q)
                h = F.h
                Zs = [z for z in range(q) if F.tr[z] == 1]
                hist = {}
                bestw, bestv, nbest = None, None, 0
                v = [0] * h
                for code in range(q ** h):
                    x = code
                    for i in range(h):
                        v[i] = x % q
                        x //= q
                    w = lin_w(F, lin_c(F, v), Zs)
                    hist[w] = hist.get(w, 0) + 1
                    if bestw is None or w < bestw:
                        bestw, bestv, nbest = w, list(v), 1
                    elif w == bestw:
                        nbest += 1
                fc = family_c(F)
                rec = {"q": q, "maps": q ** h, "min_W": bestw, "count_min": nbest,
                       "witness_basis_images": bestv,
                       "witness_c": lin_c(F, bestv),
                       "witness_recount": family.rows_w(F, lin_c(F, bestv)),
                       "family_W": family.rows_w(F, fc),
                       "kss_W": q * q // 4,
                       "histogram": {str(k): hist[k] for k in sorted(hist)},
                       "total_min": family.piece1(q) + bestw, "kss": family.kss_size(q)}
                out["exhaustive_linear"][str(q)] = rec
                best_overall[q] = (bestw, lin_c(F, bestv), "linear-exhaustive")
            except Exception:
                out["errors"]["exh%d" % q] = traceback.format_exc()[-2500:]

        # local search over linear c
        for q, secs in LIN_LOCAL:
            if time.time() - T0 > DEADLINE - secs:
                out["local_linear"][str(q)] = {"skipped": "deadline"}
                continue
            try:
                F = F_of(q)
                h = F.h
                Zs = [z for z in range(q) if F.tr[z] == 1]
                rng = random.Random(4100 + q)
                fc = family_c(F)
                seed_v = [fc[1 << i] for i in range(h)]
                fam_w = family.rows_w(F, fc)
                best_w, best_v = lin_w(F, lin_c(F, seed_v), Zs), list(seed_v)
                t = time.time()
                restarts = 0
                while time.time() - t < secs:
                    restarts += 1
                    if restarts == 1:
                        v = list(seed_v)
                    elif rng.random() < 0.5:
                        v = list(best_v)
                        for _ in range(rng.randint(1, 3)):
                            v[rng.randrange(h)] ^= 1 << rng.randrange(h)
                    else:
                        v = [rng.randrange(q) for _ in range(h)]
                    cur = lin_w(F, lin_c(F, v), Zs)
                    stall = 0
                    while stall < 4 * h * h and time.time() - t < secs:
                        i, j = rng.randrange(h), rng.randrange(h)
                        v[i] ^= 1 << j
                        w = lin_w(F, lin_c(F, v), Zs)
                        if w <= cur:
                            stall = 0 if w < cur else stall + 1
                            cur = w
                        else:
                            v[i] ^= 1 << j
                            stall += 1
                        if cur < best_w:
                            best_w, best_v = cur, list(v)
                rec = {"q": q, "seconds": secs, "restarts": restarts, "best_W": best_w,
                       "best_basis_images": best_v,
                       "best_recount": family.rows_w(F, lin_c(F, best_v)),
                       "family_W": fam_w, "kss_W": q * q // 4,
                       "total_best": family.piece1(q) + best_w, "kss": family.kss_size(q)}
                out["local_linear"][str(q)] = rec
                if q not in best_overall or best_w < best_overall[q][0]:
                    best_overall[q] = (best_w, lin_c(F, best_v), "linear-local")
            except Exception:
                out["errors"]["lin%d" % q] = traceback.format_exc()[-2500:]

        # local search over arbitrary c
        for q, secs in GEN_LOCAL:
            if time.time() - T0 > DEADLINE - secs:
                out["general"][str(q)] = {"skipped": "deadline"}
                continue
            try:
                F = F_of(q)
                rng = random.Random(4200 + q)
                seeds = [family_c(F)]
                if q in best_overall:
                    seeds.insert(0, best_overall[q][1])
                r = general_search(F, seeds, secs, rng)
                rec = {"q": q, "seconds": secs, "restarts": r["restarts"], "best_W": r["best_w"],
                       "best_c": r["best_c"], "best_recount": family.rows_w(F, r["best_c"]),
                       "family_W": family.rows_w(F, family_c(F)), "kss_W": q * q // 4,
                       "total_best": family.piece1(q) + r["best_w"], "kss": family.kss_size(q)}
                out["general"][str(q)] = rec
                if q not in best_overall or r["best_w"] < best_overall[q][0]:
                    best_overall[q] = (r["best_w"], r["best_c"], "general-local")
            except Exception:
                out["errors"]["gen%d" % q] = traceback.format_exc()[-2500:]

        # counting lower bound
        for q in (8, 16, 32, 64):
            try:
                out["counting_lb"][str(q)] = {"W_lb": counting_lb(q),
                                              "total_lb_in_family": family.piece1(q) + counting_lb(q)}
            except Exception:
                out["errors"]["lb%d" % q] = traceback.format_exc()[-2500:]

        # rebuild and check the best c at q = 16 and 32
        for q in (16, 32):
            if q not in best_overall:
                continue
            try:
                w, c, src = best_overall[q]
                K = family.build_set(F_of(q), c)
                out["checks"][str(q)] = {"source": src, "W": w, "size": len(K),
                                         "size_formula": family.piece1(q) + w,
                                         "check": kcheck41.check(K, q)}
            except Exception:
                out["errors"]["chk%d" % q] = traceback.format_exc()[-2500:]

        out["seconds_total"] = round(time.time() - T0, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "linear-v1.json"), "w") as fh:
            json.dump(out, fh, indent=1)
        # ---- correctness only
        self.assertEqual(out["errors"], {})
        for rec in out["exhaustive_linear"].values():
            self.assertEqual(rec["witness_recount"], rec["min_W"])
        for part in ("local_linear", "general"):
            for rec in out[part].values():
                if "skipped" not in rec:
                    self.assertEqual(rec["best_recount"], rec["best_W"])
        for rec in out["checks"].values():
            self.assertTrue(rec["check"]["kakeya"])
            self.assertEqual(rec["size"], rec["size_formula"])


if __name__ == "__main__":
    unittest.main()
