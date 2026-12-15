# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k82 job driver (sealed container, files fetched by boot9.py into /work).

--mode check   (1) the kernel builds; (2) pair control: on real units at --T, for the first
               --pair-count canonical second slices B of each --pair-units unit, route 4's
               Python best_rest4 and the C version give the same (result, clock ticks, cuts);
               (3) whole-unit reproduction: every --units unit is run by route 4c (route 4
               with the C kernel) and its record must equal the published Python unit file
               in --refdir on every count (b_sets ... horizontal_mismatch, k0 ... k7, rep,
               by_total, nodes, prune_cuts, status).  Writes OUT/k82-check.json with
               gate_pass = all of these and tests9.json passing with nothing skipped.
--mode search  only when OUT/k82-check.json says gate_pass: runs k72/container/run_job.py
               --route 4 with route 4c installed (same arguments as the Python jobs), so
               unit files land in the same kind of resumable folder, each marked
               "kernel": "k82".  Without the gate it writes OUT/<name>-refused.json and stops.
Always exits 0."""
import argparse
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "k82"), os.path.join(HERE, "k72"), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

COMPARE_KEYS = ("b_sets", "canonical", "survivors", "survivor_without_union", "unions",
                "states", "k0", "k1", "k2", "k3", "k4", "k5", "k6", "k7", "out_of_range",
                "candidates", "hits_total", "hits_allowed", "hits_literal_fail",
                "literal_not_almost", "horizontal_mismatch", "rep", "by_total", "nodes",
                "prune_cuts", "status", "a", "b", "rep_index", "T", "thr")
MADE = "AI agents working in MV2's name; not checked by a human mathematician"


def write_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(obj, fh, indent=1)
    os.replace(tmp, path)


def load(path):
    try:
        with open(path) as fh:
            return json.load(fh)
    except Exception:
        return None


def parse_units(s):
    out = []
    for part in s.replace(";", "+").split("+"):   # "+" keeps ";" off the shell line
        part = part.strip()
        if part:
            a, b, i = (int(v) for v in part.split(","))
            out.append((a, b, i))
    return out


def pair_unit(RC, sp, a, b, i, A, T, count, cap):
    """Python best_rest4 and the C version side by side on the first `count` canonical B."""
    E, R4 = RC.E, RC.R4
    N = sp.N
    A_els = E.bits(A)
    budget = T - a - b
    need = []
    for u in range(N):
        mk = 0
        for x in A_els:
            mk |= 1 << sp.add[x][u]
        need.append(mk)
    rec = {"a": a, "b": b, "rep_index": i, "rep": A_els, "T": T, "b_sets": 0, "canonical": 0,
           "pairs": 0, "mismatch": 0, "non_none": 0, "py_seconds": 0.0, "c_seconds": 0.0,
           "py_nodes": 0, "c_nodes": 0, "examples": [], "stopped": None}
    t_stop = time.time() + cap
    for B in E.enum_B(N, b, need, E.Clock(float("inf"))):
        rec["b_sets"] += 1
        if not E.canonical_translate(sp, B):
            continue
        rec["canonical"] += 1
        c0 = R4.STATE["cuts"]
        cp = E.Clock(float("inf"))
        t0 = time.time()
        want = RC.ORIG_BEST(sp, A_els, B, budget, b, cp)
        t1 = time.time()
        c1 = R4.STATE["cuts"]
        cc = E.Clock(float("inf"))
        got = RC.best_rest4c(sp, A_els, B, budget, b, cc)
        t2 = time.time()
        c2 = R4.STATE["cuts"]
        rec["py_seconds"] += t1 - t0
        rec["c_seconds"] += t2 - t1
        rec["py_nodes"] += cp.nodes
        rec["c_nodes"] += cc.nodes
        rec["pairs"] += 1
        if want is not None:
            rec["non_none"] += 1
        if (got, cc.nodes, c2 - c1) != (want, cp.nodes, c1 - c0):
            rec["mismatch"] += 1
            if len(rec["examples"]) < 5:
                rec["examples"].append({"B": B, "py": [want, cp.nodes, c1 - c0],
                                        "c": [got, cc.nodes, c2 - c1]})
        if rec["pairs"] >= count:
            rec["stopped"] = "count"
            break
        if time.time() > t_stop:
            rec["stopped"] = "cap"
            break
    rec["py_seconds"] = round(rec["py_seconds"], 2)
    rec["c_seconds"] = round(rec["c_seconds"], 2)
    return rec


def mode_check(a):
    out = {"made_with": MADE, "T": a.T, "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                                     time.gmtime()),
           "pair": [], "units": [], "errors": []}
    path = os.path.join(a.out_root, "k82-check.json")
    try:
        import kern82 as K
        lib = K.load()
        out["kernel"] = K.info()
        if lib is None:
            out["errors"].append("kernel not available")
            raise RuntimeError("kernel not available")
        import route4c as RC
        E, R4, R, R2 = RC.E, RC.R4, RC.R, RC.R2
        out["module_hashes"] = R2.module_hashes()
        out["route4_sha256"] = R4.module_hash()
        R2.patch(a.T)
        sp = E.Space(5, 2)
        gens = sp.gl_generators()
        thr = R.threshold(5, 3, a.T)
        out["thr"] = thr
        reps = {}
        want_a = sorted({u[0] for u in parse_units(a.units) + parse_units(a.pair_units)})
        for aa in want_a:
            reps[aa] = E.reps_with_zero(sp, aa, gens)
        out["reps_count"] = {str(k): len(v) for k, v in reps.items()}
        # (2) pair control
        for (aa, bb, i) in parse_units(a.pair_units):
            r = pair_unit(RC, sp, aa, bb, i, reps[aa][i], a.T, a.pair_count, a.pair_cap)
            out["pair"].append(r)
            print("pair %d,%d #%d pairs=%d mismatch=%d non_none=%d py=%.1fs c=%.1fs" % (
                aa, bb, i, r["pairs"], r["mismatch"], r["non_none"], r["py_seconds"],
                r["c_seconds"]), flush=True)
            write_json(path, out)
        # (3) whole-unit reproduction
        work = os.path.join(a.scratch, "k82-units")
        os.makedirs(os.path.join(work, "units"), exist_ok=True)
        deadline = time.time() + a.unit_hours * 3600.0
        tasks = []
        for (aa, bb, i) in parse_units(a.units):
            tasks.append(("unit", 5, 2, a.T, thr, aa, bb, i, reps[aa][i], deadline, work))
        res, info = R4.run_pool(tasks, a.workers, deadline + 30)
        out["pool"] = info
        got = {(r["a"], r["b"], r["rep_index"]): r for r in res}
        for (aa, bb, i) in parse_units(a.units):
            r = got.get((aa, bb, i)) or {"status": "missing"}
            ref = load(os.path.join(a.refdir, "%d-%d-%d.json" % (aa, bb, i))) or {}
            diffs = {}
            for k in COMPARE_KEYS:
                if r.get(k) != ref.get(k):
                    diffs[k] = [r.get(k), ref.get(k)]
            ent = {"a": aa, "b": bb, "rep_index": i, "ref_found": bool(ref),
                   "equal": bool(ref) and not diffs, "diffs": diffs,
                   "c_seconds": r.get("seconds"), "py_seconds": ref.get("seconds"),
                   "speedup": (round(ref["seconds"] / r["seconds"], 1)
                               if ref.get("seconds") and r.get("seconds") else None),
                   "kernel": r.get("kernel"), "kernel_c_calls": r.get("kernel_c_calls"),
                   "kernel_fallback": r.get("kernel_fallback"), "nodes": r.get("nodes"),
                   "error": (r.get("error") or "")[-800:] or None}
            out["units"].append(ent)
            print("unit %d,%d #%d equal=%s c=%ss py=%ss diffs=%s" % (
                aa, bb, i, ent["equal"], ent["c_seconds"], ent["py_seconds"],
                json.dumps(diffs)[:300]), flush=True)
    except Exception:
        out["errors"].append(traceback.format_exc()[-3000:])
    tests = load(os.path.join(a.out_root, "tests9.json")) or {}
    out["tests9"] = {k: tests.get(k) for k in ("ok", "run", "skipped", "failures", "errors")}
    pairs = sum(p["pairs"] for p in out["pair"])
    out["pair_total"] = pairs
    out["pair_mismatch_total"] = sum(p["mismatch"] for p in out["pair"])
    gate = {
        "kernel_ok": bool((out.get("kernel") or {}).get("available")),
        "tests_ok_nothing_skipped": bool(tests.get("ok")) and tests.get("skipped") == 0
        and (tests.get("run") or 0) > 0,
        "pairs_at_least_min": pairs >= a.pair_min,
        "pairs_all_equal": out["pair_mismatch_total"] == 0,
        "units_all_equal": bool(out["units"]) and all(u["equal"] for u in out["units"]),
        "no_errors": not out["errors"],
    }
    out["gate"] = gate
    out["gate_pass"] = all(gate.values())
    out["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    write_json(path, out)
    print("K82 CHECK gate_pass=%s %s" % (out["gate_pass"], json.dumps(gate)), flush=True)
    return 0


def mode_search(a):
    chk = load(os.path.join(a.out_root, "k82-check.json")) or {}
    name = "kakeya-r4-%d%s" % (a.T, a.tag)
    if not chk.get("gate_pass"):
        write_json(os.path.join(a.out_root, name + "-refused.json"),
                   {"job": name, "reason": "k82-check.json gate_pass is not true",
                    "gate": chk.get("gate"), "made_with": MADE})
        print("K82 SEARCH REFUSED %s: gate not passed" % name, flush=True)
        return 0
    try:
        import route4c  # noqa: F401  (installs the C search into route 4)
        import run_job
        sys.argv = ["run_job.py", "--route", "4", "--T", str(a.T), "--tag", a.tag,
                    "--workers", str(a.workers), "--hours", str(a.hours),
                    "--out-root", a.out_root]
        if a.cells:
            sys.argv += ["--cells", a.cells]
        if a.persist:
            sys.argv += ["--persist", a.persist]
        print("K82 SEARCH %s" % " ".join(sys.argv[1:]), flush=True)
        run_job.main()
    except Exception:
        print(traceback.format_exc()[-3000:], flush=True)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["check", "search"], required=True)
    ap.add_argument("--T", type=int, default=51)
    ap.add_argument("--out-root", default="/out")
    ap.add_argument("--scratch", default="/tmp")
    ap.add_argument("--refdir", default=os.path.join(HERE, "ref"))
    ap.add_argument("--units", default="")
    ap.add_argument("--unit-hours", type=float, default=2.0)
    ap.add_argument("--pair-units", default="")
    ap.add_argument("--pair-count", type=int, default=2000)
    ap.add_argument("--pair-cap", type=float, default=900.0)
    ap.add_argument("--pair-min", type=int, default=1000)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--tag", default="")
    ap.add_argument("--cells", default="")
    ap.add_argument("--hours", type=float, default=4.0)
    ap.add_argument("--persist", default="")
    a = ap.parse_args()
    os.makedirs(a.out_root, exist_ok=True)
    if a.mode == "check":
        return mode_check(a)
    return mode_search(a)


if __name__ == "__main__":
    sys.exit(main())
