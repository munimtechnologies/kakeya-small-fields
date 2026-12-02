# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k52 helper for the last batches of cell (8,9) (h5, h6) and their status check.

Written in run 20261202T140843Z.  The gate that runs a listed test holds only the listed
files, but the h5/h6 tests need the unchanged k52 program (indep52.py, par53.py,
batch54.py), the main program's stored units (k51/results) and the earlier k52 batch
reports (h1-h4).  build_tree() takes each file from the repo checkout this module sits in
when it is there (a full clone), and otherwise looks for it on the machine: in earlier runs'
publish manifests (ship/publish.json) and gate-out folders.  Candidates are ranked by the
repo's git blob hash (recorded below from the GitHub API on 2026-12-02) and, for
indep52.py, by the sha256 that h1-h4 recorded for the program that produced them.  The
chosen files are copied into a temporary repo tree, and every choice (path, hashes, whether
they matched) goes into the batch report.

Also here: the split of the remaining (8,9) orbits between h5 and h6, run_part() (one
batch through the located, unchanged batch54.run_batch), the cell (8,9) summary over h1-h6
(orbit by orbit against the main program) and its Markdown rendering.  The counting itself
is done only by the unchanged indep52.py; this module moves files and adds up results."""
import hashlib
import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
WORK = r"E:\MV2-Pursuit\work"
RUN_ID = "20261202T140843Z-mathematics"
GATE_OUT = os.path.join(WORK, RUN_ID, "gate-out", "k52")
H34_OUT = os.path.join(WORK, "20261202T083917Z-mathematics", "gate-out", "k52")

CELL = (8, 9)
CELL_ORBITS = 116
MADE_WITH = "AI agents working in MV2's name; not checked by a human mathematician"

# git blob sha1 and size of the committed files (GitHub contents API, 2026-12-02).
EXPECTED = {
    "k52/__init__.py": ("e69de29bb2d1d6434b8b29ae775ad8c2e48c5391", 0),
    "k52/indep52.py": ("d2175723b04b5bd6e034e75e06a1bec65d4c0850", 13510),
    "k52/par53.py": ("1026ed8622f6456399fa3846a2393380fbf28785", 8126),
    "k52/batch54.py": ("0ce2f49fec6ed76c74c2f12383ad22dd695ec48c", 4435),
    "k52/fill53.py": ("a22c669578f88d43657439a089320aa672e85fcc", 3771),
    "k52/results/h1-v1.json": ("12f350d02e1b2a87289587c9df308133c30a7d47", 41365),
    "k52/results/h2-v1.json": ("a0fe3736d39801307d503a6ee20f609920728680", 41095),
    "k51/results/g1-v1.json": ("70a486d7b3b9e7273554678d2c04ca3aa58ad6aa", 15829),
    "k51/results/g2-v1.json": ("0e3e16cf63986864b99ed9a3a1b4c78a2a577b56", 4840),
    "k51/results/g3-v1.json": ("ee1734618cd7ca9bd8977bb81baa90ea9de6a5f0", 30288),
    "k51/results/g4-v1.json": ("29ab69e1dcb3665b47f1e69e6e6eec1ebfc86d31", 17743),
    "k51/results/g5-v1.json": ("d2b047859bf155e7462598a61c0d7e897876f5e2", 14485),
    "k51/results/g6-v1.json": ("6a7420143e6cead9a7fe0e27a3e2b98060f0ce7e", 24407),
    "k51/results/g7-v1.json": ("7af758f3e5ee791452607991ca870d33609d2f2c", 15252),
    "k51/results/g8-v1.json": ("e714d23d82fecfd238b0ef7cb91ffe8f2661a241", 21304),
    "k51/results/g9-v1.json": ("434342fd4c6d965ab5c6caa9d37cc71107e953d0", 16444),
    "k51/results/g10-v1.json": ("2cf7662b9ccba7c54b1276ad7380765a6899c2b0", 18573),
    "k51/results/g11-v1.json": ("3b865bb0709fec168910c7c0b333b6c406e39d08", 15010),
    "k51/results/g12-v1.json": ("817f2c012564921895fff7249364c974ee56825e", 25621),
    "k51/results/g13-v1.json": ("13e522ab7c7c6bbed09aa7faf745a8b4971ec399", 25147),
}
MODULES = ["k52/__init__.py", "k52/indep52.py", "k52/par53.py", "k52/batch54.py",
           "k52/fill53.py"]
REQUIRED_MODULES = ["k52/indep52.py", "k52/par53.py", "k52/batch54.py"]
MAIN_FILES = ["k51/results/g%d-v1.json" % i for i in range(1, 14)]
REQUIRED_MAIN = ["k51/results/g%d-v1.json" % i for i in range(6, 14)]  # batch54 MAIN_RUNS (8,9)


def required_ok(setup):
    """The program and the main (8,9) results were all found, and indep52.py is the program
    that produced the earlier reports (sha256 recorded in them) or the committed version."""
    f = setup["files"]
    if any(rp not in f for rp in REQUIRED_MODULES + REQUIRED_MAIN):
        return False
    ind = f["k52/indep52.py"]
    rec = setup["indep52_sha256_recorded"]
    if len(rec) == 1:
        return ind["sha256"] == rec[0]
    return ind["blob_ok"]

# Batch plans as committed (h1/h2: whole cells (8,8)+(8,9) over orbit ranges; not checked
# here, their reports are committed and checked by test_k52_results.py).
H_PLANS = {
    "h3-v1": [[8, 9, list(range(14, 46))]],
    "h4-v1": [[8, 9, list(range(46, 58)) + list(range(71, 91))]],
}


def blob_sha1(data):
    return hashlib.sha1(b"blob %d\x00" % len(data) + data).hexdigest()


def _read(path):
    with open(path, "rb") as fh:
        return fh.read()


def _runs():
    try:
        names = os.listdir(WORK)
    except OSError:
        return []
    return sorted((n for n in names if n.endswith("-mathematics")), reverse=True)


_MANIFEST = None


def _manifest():
    """{repo path: [source paths, newest run first]} from earlier publish manifests."""
    global _MANIFEST
    if _MANIFEST is not None:
        return _MANIFEST
    m = {}
    for run in _runs():
        pj = os.path.join(WORK, run, "ship", "publish.json")
        if not os.path.isfile(pj):
            continue
        try:
            d = json.loads(_read(pj).decode("utf-8"))
        except Exception:
            continue
        commits = d.get("commits", []) if isinstance(d, dict) else []
        for c in commits if isinstance(commits, list) else []:
            if not isinstance(c, dict) or "kakeya-small-fields" not in str(c.get("repo", "")):
                continue
            files = c.get("files")
            if not isinstance(files, dict):
                continue
            for rp, src in files.items():
                if not isinstance(src, str) or not isinstance(rp, str):
                    continue
                if not os.path.isabs(src):
                    src = os.path.join(WORK, run, src)
                m.setdefault(rp.replace("\\", "/"), []).append(src)
    _MANIFEST = m
    return m


def _paths(rp, first=()):
    parts = rp.split("/")
    yield os.path.join(REPO, *parts)
    for p in first:
        yield p
    for p in _manifest().get(rp, []):
        yield p
    for run in _runs():
        base = os.path.join(WORK, run)
        if len(parts) == 3 and parts[1] == "results":
            yield os.path.join(base, "gate-out", parts[0], parts[2])
        yield os.path.join(base, *parts)


def choose(rp, validate=None, prefer_sha256=None, first=()):
    """Best existing candidate for repo path rp, or None.

    Rank 0: blob hash matches (and sha256 too, when one is preferred); 1: preferred sha256
    only; 2: blob hash only; 3: size only; 4: anything else that passes validate.
    Earlier candidates win ties (repo checkout, then given paths, then newest runs)."""
    exp = EXPECTED.get(rp)
    seen = set()
    best = None
    tried = 0
    for p in _paths(rp, first):
        key = os.path.normcase(os.path.abspath(p))
        if key in seen:
            continue
        seen.add(key)
        if not os.path.isfile(p):
            continue
        try:
            data = _read(p)
        except OSError:
            continue
        tried += 1
        if validate is not None and not validate(data):
            continue
        b = blob_sha1(data)
        s = hashlib.sha256(data).hexdigest()
        blob_ok = exp is not None and b == exp[0]
        sha_ok = prefer_sha256 is not None and s == prefer_sha256
        size_ok = exp is not None and len(data) == exp[1]
        if blob_ok and (sha_ok or prefer_sha256 is None):
            rank = 0
        elif sha_ok:
            rank = 1
        elif blob_ok:
            rank = 2
        elif size_ok:
            rank = 3
        else:
            rank = 4
        if best is None or rank < best["rank"]:
            best = {"rank": rank, "path": p, "data": data, "blob_sha1": b, "sha256": s,
                    "size": len(data), "blob_ok": blob_ok, "sha256_ok": sha_ok,
                    "expected_blob": exp[0] if exp else None}
            if rank == 0:
                break
    if best is not None:
        best["candidates_read"] = tried
    return best


def report_validator(label, plan=None):
    def ok(data):
        try:
            d = json.loads(data.decode("utf-8"))
        except Exception:
            return False
        if not isinstance(d, dict) or d.get("label") != label or d.get("errors") != {}:
            return False
        if not isinstance(d.get("units"), list):
            return False
        return plan is None or d.get("plan") == plan
    return ok


def _json_ok(data):
    try:
        return isinstance(json.loads(data.decode("utf-8")), dict)
    except Exception:
        return False


def build_tree(tmp, labels):
    """Locate the program, the main results and the reports `labels`; copy them under tmp.

    Returns {"files": {rp: info}, "missing": [rp], "reports": {label: dict},
    "indep52_sha256_recorded": [...]}."""
    files, missing, reports = {}, [], {}
    datas = {}
    for label in labels:
        rp = "k52/results/%s.json" % label
        first = [os.path.join(H34_OUT, label + ".json"), os.path.join(GATE_OUT, label + ".json")]
        c = choose(rp, validate=report_validator(label, H_PLANS.get(label)), first=first)
        if c is None:
            missing.append(rp)
            continue
        datas[rp] = c
        reports[label] = json.loads(c["data"].decode("utf-8"))
    recorded = sorted({r.get("indep52_sha256") for r in reports.values()
                       if r.get("indep52_sha256")})
    prefer = recorded[0] if len(recorded) == 1 else None
    for rp in MODULES:
        c = choose(rp, prefer_sha256=prefer if rp == "k52/indep52.py" else None)
        if c is None:
            missing.append(rp)
        else:
            datas[rp] = c
    for rp in MAIN_FILES:
        c = choose(rp, validate=_json_ok)
        if c is None:
            missing.append(rp)
        else:
            datas[rp] = c
    for rp, c in datas.items():
        dst = os.path.join(tmp, *rp.split("/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as fh:
            fh.write(c["data"])
        files[rp] = {k: v for k, v in c.items() if k != "data"}
    return {"files": files, "missing": missing, "reports": reports,
            "indep52_sha256_recorded": recorded}


def mirror(setup, labels, out_dir):
    """Byte-identical copies of located reports, for a later commit."""
    os.makedirs(out_dir, exist_ok=True)
    for label in labels:
        info = setup["files"].get("k52/results/%s.json" % label)
        if info is None:
            continue
        data = _read(info["path"])
        if blob_sha1(data) != info["blob_sha1"]:
            continue
        with open(os.path.join(out_dir, label + ".json"), "wb") as fh:
            fh.write(data)


def _finished(rep):
    return [u for u in rep.get("units", [])
            if (u.get("a"), u.get("b")) == CELL and u.get("status", "done") == "done"
            and "b_sets" in u and "canonical" in u]


def remaining(reports):
    done = set()
    for rep in reports.values():
        for u in _finished(rep):
            done.add(u["rep_index"])
    return [i for i in range(CELL_ORBITS) if i not in done]


def split(reports, part):
    """h5 (part 0) takes every other remaining orbit starting with the first, h6 the rest."""
    return remaining(reports)[part::2]


def _order(label):
    return int(label[1:].split("-")[0])


def summarize(reports, compare):
    """Cell (8,9) over the given reports; compare(rep) is batch54.compare_main (recomputed)."""
    per = {}
    dup_disagree = []
    batches = {}
    mism = unmatched = found = row_bad = 0
    labels = sorted(reports, key=_order)
    tagged = [(label, u) for label in labels for u in _finished(reports[label])]
    # One comparison over every finished (8,9) unit of every batch (so the main program's
    # (8,9) units, k51 g6-g13, are read once); compare_main appends one row per unit, in
    # order, so rows[i] belongs to tagged[i] (checked below by orbit key and counts).
    vs = compare({"units": [u for _, u in tagged]}).get("%d,%d" % CELL) if tagged else None
    rows = list(vs["rows"]) if vs is not None else []
    main_total = vs.get("main_cell_total") if vs is not None else None
    main_loaded = vs.get("main_orbits_loaded") if vs is not None else None
    if len(rows) != len(tagged):
        row_bad += abs(len(tagged) - len(rows))
    per_batch = {label: [0, 0] for label in labels}  # mismatches, unmatched
    for i, (label, u) in enumerate(tagged):
        found += len(u.get("found") or [])
        row = rows[i] if i < len(rows) else None
        if (row is None or row.get("rep_index") != u["rep_index"]
                or row.get("orbit_key") != u["orbit_key"]
                or row.get("indep") != [u["b_sets"], u["canonical"]]):
            row_bad += 1
        elif row.get("main") is None:
            per_batch[label][1] += 1
        elif row["main"] != [[u["b_sets"], u["canonical"]]]:
            per_batch[label][0] += 1
        entry = [u["rep_index"], u["orbit_key"], u["b_sets"], u["canonical"], label]
        old = per.get(u["rep_index"])
        if old is None:
            per[u["rep_index"]] = entry
        elif old[1:4] != entry[1:4]:
            dup_disagree.append([old, entry])
    if vs is not None and (len(vs["mismatches"]) != sum(v[0] for v in per_batch.values())
                           or len(vs["unmatched"]) != sum(v[1] for v in per_batch.values())):
        row_bad += 1
    for label in labels:
        rep = reports[label]
        fin = _finished(rep)
        b_m, b_u = per_batch[label]
        mism += b_m
        unmatched += b_u
        batches[label] = {
            "finished": sorted(u["rep_index"] for u in fin),
            "partial": sorted(u["rep_index"] for u in rep.get("partial", [])
                              if (u.get("a"), u.get("b")) == CELL),
            "not_run": sorted(t[2] for t in rep.get("not_run", [])
                              if (t[0], t[1]) == CELL),
            "mismatches": b_m, "unmatched": b_u,
            "seconds": rep.get("seconds"), "total_seconds": rep.get("total_seconds"),
        }
    done = sorted(per)
    keys = set(json.dumps(per[i][1], sort_keys=True) for i in done)
    total = [sum(per[i][2] for i in done), sum(per[i][3] for i in done)]
    complete = done == list(range(CELL_ORBITS))
    s = {
        "cell": list(CELL), "orbits_in_cell": CELL_ORBITS, "made_with": MADE_WITH,
        "batches": batches,
        "orbits_done": len(done), "remaining": [i for i in range(CELL_ORBITS) if i not in per],
        "distinct_orbit_keys": len(keys),
        "indep_sum_over_done": total,
        "main_orbits_loaded": main_loaded, "main_cell_total": main_total,
        "complete": complete,
        "totals_equal": bool(complete and main_total is not None and total == list(main_total)),
        "mismatches": mism, "unmatched": unmatched, "row_checks_failed": row_bad,
        "found": found,
        "duplicate_disagreements": dup_disagree,
        "per_orbit": [per[i] for i in done],
    }
    return json.loads(json.dumps(s))


EARLIER = ("h1-v1", "h2-v1", "h3-v1", "h4-v1")


def run_part(label, part, out_dir, extra_labels=()):
    """Locate everything, run this part of the remaining (8,9) orbits, and (when
    extra_labels names the sibling batch) summarize the cell over all reports.

    Returns (report, summary or None).  The plan comes from h1-h4 only, so h5 and h6
    split the same list whatever order they run in."""
    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix="mv2-k52-%s-" % label,
                                     ignore_cleanup_errors=True) as tmp:
        setup = build_tree(tmp, EARLIER + tuple(extra_labels))
        earlier = {k: v for k, v in setup["reports"].items() if k in EARLIER}
        plan_idx = split(earlier, part)
        loc = {"files": setup["files"], "missing": setup["missing"],
               "reports_found": sorted(setup["reports"], key=_order),
               "indep52_sha256_recorded": setup["indep52_sha256_recorded"],
               "required_ok": required_ok(setup),
               "remaining_before": remaining(earlier), "part": part,
               "setup_seconds": round(time.time() - t0, 1)}
        try:
            mirror(setup, ("h3-v1", "h4-v1"), os.path.join(out_dir, "mirror"))
        except OSError as exc:
            loc["mirror_error"] = repr(exc)
        if not loc["required_ok"] or not plan_idx:
            rep = {"label": label, "made_with": MADE_WITH, "locator": loc,
                   "errors": {"setup": "required files missing or nothing left to run"}}
            return rep, None
        sys.path.insert(0, os.path.join(tmp, "k52"))
        import batch54 as B  # the located, unchanged copy
        extra = max(0.0, time.time() - t0 - 5.0)
        # h6 also summarizes afterwards (one compare_main, ~5-10 s): give it 20 s less.
        unit = (485.0 if extra_labels else 505.0) - extra
        rep = B.run_batch(label, [(8, 9, plan_idx)], unit_seconds=unit,
                          stop_seconds=unit + 15.0)
        rep["locator"] = loc
        rep["unit_seconds_used"] = round(unit, 1)
        summary = None
        if extra_labels:
            reports = {k: v for k, v in setup["reports"].items()}
            reports[label] = json.loads(json.dumps(rep))
            try:
                summary = summarize(reports, lambda r: B.compare_main(r, root=tmp))
            except Exception as exc:  # recorded; never hides the batch itself
                rep["summary_error"] = repr(exc)[-2000:]
        return rep, summary


def check_batch(tc, rep):
    """The assertions of the h3/h4 gate tests, plus the program-identity check."""
    tc.assertTrue(rep["locator"]["required_ok"], rep["locator"]["missing"])
    tc.assertEqual(rep["errors"], {})
    tc.assertEqual(rep["unit_errors"], [])
    tc.assertEqual(rep["mode"], "parallel")
    tc.assertTrue(rep["controls_ok"], rep["controls"])
    tc.assertEqual(rep["group_order"], 12000)
    tc.assertEqual(rep["orbit_reps"], {"8": 116})
    rec = rep["locator"]["indep52_sha256_recorded"]
    tc.assertIn(rep["indep52_sha256"],
                rec or [rep["locator"]["files"]["k52/indep52.py"]["sha256"]])
    for u in rep["units"]:
        tc.assertEqual((u["a"], u["b"]), (8, 9))
        for f in u["found"]:
            tc.assertTrue(f["literal_ok"])
            tc.assertGreaterEqual(f["size"], 39)
    for cell, e in rep["vs_main"].items():
        tc.assertEqual(e["main_orbits_loaded"], 116, cell)
        tc.assertEqual(e["main_duplicates_disagree"], 0, cell)
        tc.assertEqual(e["mismatches"], [], cell)
        tc.assertEqual(e["unmatched"], [], cell)


def render(s):
    """Markdown status page, generated only from the summary s."""
    yn = lambda v: "yes" if v else "no"  # noqa: E731
    L = []
    L.append("# k52 cell (8,9): status after batches %s (generated)" %
             ", ".join(sorted(s["batches"], key=_order)))
    L.append("")
    L.append("Generated by `k52/locate55.py` (`render`) from `k52/results/status89-v1.json`, "
             "which `k52/test_k52_h6.py` wrote and `k52/test_k52_status89.py` recomputed. "
             "Made with AI agents working in MV2's name; not checked by a human mathematician.")
    L.append("")
    L.append("Cell (8,9) is the last of the nine cells of the exact F_5^3 almost-Kakeya search "
             "with target 44 points (slice sizes 8, 9, 9, 9, 9; see `k52/RESULT.md`). Each "
             "row below is a batch of the independent program `k52/indep52.py`; every "
             "finished orbit was compared with the main program's stored units "
             "(`k51/results`) by orbit key, recomputed when this page was made.")
    L.append("")
    L.append("| batch | (8,9) orbits finished | partial | not run | mismatches | unmatched | seconds |")
    L.append("|---|---|---|---|---|---|---|")
    for label in sorted(s["batches"], key=_order):
        b = s["batches"][label]
        L.append("| %s | %d | %d | %d | %d | %d | %s |" % (
            label, len(b["finished"]), len(b["partial"]), len(b["not_run"]),
            b["mismatches"], b["unmatched"],
            b["total_seconds"] if b["total_seconds"] is not None else b["seconds"]))
    L.append("")
    L.append("- Orbits finished: %d of %d (distinct orbit keys among them: %d)" % (
        s["orbits_done"], s["orbits_in_cell"], s["distinct_orbit_keys"]))
    L.append("- Orbits still to run: %s" % (s["remaining"] if s["remaining"] else "none"))
    L.append("- Independent program, sum over finished orbits (admissible second slices / "
             "translation classes): %d / %d" % tuple(s["indep_sum_over_done"]))
    mt = s["main_cell_total"]
    L.append("- Main program, cell total over its %s stored orbits: %s" % (
        s["main_orbits_loaded"], "%d / %d" % tuple(mt) if mt else "not available"))
    L.append("- Cell complete: %s. Totals equal: %s." % (
        yn(s["complete"]), yn(s["totals_equal"]) if s["complete"] else "not applicable yet"))
    L.append("- Orbit mismatches: %d. Unmatched orbits: %d. Disagreeing duplicates: %d. "
             "Sets of at most 44 points found by the independent program in this cell: %d." % (
                 s["mismatches"], s["unmatched"], len(s["duplicate_disagreements"]),
                 s["found"]))
    L.append("")
    clean = (s["mismatches"] == 0 and s["unmatched"] == 0 and s["row_checks_failed"] == 0
             and not s["duplicate_disagreements"])
    if s["complete"] and s["totals_equal"] and clean and s["found"] == 0:
        L.append("**Cell (8,9) is now covered by both programs, orbit by orbit, with equal "
                 "counts and nothing found.** Together with the eight cells already compared "
                 "in `k52/RESULT.md`, the two independently written exhaustive programs agree "
                 "on every cell: neither finds an almost Kakeya set in F_5^3 with at most 44 "
                 "points. This is a computer-assisted result that no human mathematician has "
                 "checked yet.")
    elif s["found"]:
        L.append("**The independent program reports a set of at most 44 points in this cell.** "
                 "It must be line-checked by hand and against the main program before anything "
                 "is said about it.")
    elif not clean:
        L.append("**At least one orbit disagrees between the two programs.** No conclusion is "
                 "drawn until the cause is found and published.")
    else:
        L.append("The cell is not finished yet: the orbits listed above still have to run. "
                 "Every orbit finished so far agrees with the main program.")
    L.append("")
    return "\n".join(L)
