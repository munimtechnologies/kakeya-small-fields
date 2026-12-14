# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k78 prep: where does a known 53-point Kakeya set of F_5^3 sit in the k65 reduction at T = 53?

Why: before any claim K(5,3) = 53 (an empty search at T = 52 on two programs), a positive control
must show that the pruned search, run at T = 53 on the right unit, FINDS a 53-point Kakeya set.
This script finds that unit.  It is also an independent check of the reduction on a real
53-point set: the double-counting identity, the square-sum threshold, the cell rule a*b >= 25 and
the pairwise difference cover that the search relies on.

The set: MV2's own 53-point Kakeya set of F_5^3 (CP-SAT, 2026-10-14), points encoded
x + 5y + 25z, from munimtechnologies/kakeya-conjecture data/kakeya-min-v1/results.json.  The same
size as AlphaEvolve's set (arXiv:2511.02864); it is not claimed to be the same set.

Part 1 (pure Python, no repo code): Kakeya check, inclusion-minimality, slices of all 31 plane
classes, the identity sum_n SS(n) = 31T + 6T(T-1), the classes with SS >= thr(53) = 587, their
cells (a, b) and profiles, a*b >= 25, the difference cover of every pair of slices, and for every
choice of smallest slice A the canonical form of A under AGL(2,5) (lexicographically smallest
member containing 0 of its orbit).
Part 2 (repo code, fetched by boot.py): R.threshold, R.cells and route4.profiles_for at T = 53,
and the index of A's orbit in E.reps_with_zero, i.e. the unit name a-b-i.

Usage: python ae53.py --out /out     (writes ae53.json; exits 0 when part 1 passes)"""
import argparse
import itertools
import json
import os
import sys
import time
import traceback

Q = 5
T53 = 53
POINTS53 = [0, 1, 2, 3, 4, 10, 14, 22, 24, 25, 27, 30, 34, 35, 36, 37, 40, 43, 45, 47, 49, 50,
            51, 62, 63, 65, 69, 70, 71, 72, 75, 77, 79, 80, 81, 83, 84, 85, 86, 92, 94, 97, 98,
            100, 104, 105, 107, 108, 116, 119, 120, 121, 123]
SOURCE = ("https://github.com/munimtechnologies/kakeya-conjecture/blob/main/"
          "data/kakeya-min-v1/results.json")
HERE = os.path.dirname(os.path.abspath(__file__))


def dec(i):
    return (i % Q, (i // Q) % Q, i // (Q * Q))


def enc(c):
    return c[0] + Q * c[1] + Q * Q * c[2]


def proj_points():
    """The 31 points of PG(2,5): nonzero vectors whose first nonzero coordinate is 1."""
    out = []
    for c in itertools.product(range(Q), repeat=3):
        if c == (0, 0, 0):
            continue
        first = [x for x in c if x][0]
        if first == 1:
            out.append(c)
    return out


DIRS = proj_points()


def has_line(S, d):
    for i in S:
        p = dec(i)
        if all(enc(tuple((p[k] + s * d[k]) % Q for k in range(3))) in S for s in range(Q)):
            return True
    return False


def missing_dirs(pts):
    S = set(pts)
    return [d for d in DIRS if not has_line(S, d)]


def threshold(T):
    """ceil((31 T + 6 T (T - 1)) / 31) for F_5^3: (q^2+q+1) classes, (q+1) through each pair."""
    num = (Q * Q + Q + 1) * T + (Q + 1) * T * (T - 1)
    den = Q * Q + Q + 1
    return -(-num // den)


def dot(n, p):
    return sum(n[k] * p[k] for k in range(3)) % Q


def slices(pts, n):
    s = [[] for _ in range(Q)]
    for i in pts:
        s[dot(n, dec(i))].append(i)
    return s


def det3(r0, r1, r2):
    return (r0[0] * (r1[1] * r2[2] - r1[2] * r2[1])
            - r0[1] * (r1[0] * r2[2] - r1[2] * r2[0])
            + r0[2] * (r1[0] * r2[1] - r1[1] * r2[0])) % Q


def frame(n):
    """Two coordinates j1 < j2 with (e_j1, e_j2, n) invertible: (x, y, t) = (p_j1, p_j2, n.p)."""
    E = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    for j1, j2 in itertools.combinations(range(3), 2):
        if det3(E[j1], E[j2], n):
            return j1, j2
    raise RuntimeError("no frame for %s" % (n,))


GL2 = [(a, b, c, d) for a in range(Q) for b in range(Q) for c in range(Q) for d in range(Q)
       if (a * d - b * c) % Q]


def orbit_zero(A2):
    """All members containing 0 of the AGL(2,5) orbit of the 2-D set A2 (as sorted tuples of
    indices x + 5y), and the lexicographically smallest one."""
    orbit = set()
    for (a, b, c, d) in GL2:
        img = [((a * x + b * y) % Q, (c * x + d * y) % Q) for (x, y) in A2]
        for (sx, sy) in img:
            orbit.add(tuple(sorted(((x - sx) % Q) + Q * ((y - sy) % Q) for (x, y) in img)))
    return orbit, min(orbit)


def diff_cover(Si, Sj, n, ci, cj):
    """Every transversal direction d (n.d != 0), scaled so n.(lambda d) = cj - ci, is a
    difference y - x with x in slice ci and y in slice cj (needed if K is Kakeya)."""
    diffs = set()
    for i in Si:
        p = dec(i)
        for j in Sj:
            r = dec(j)
            diffs.add(tuple((r[k] - p[k]) % Q for k in range(3)))
    for d in DIRS:
        nd = dot(n, d)
        if nd == 0:
            continue
        lam = ((cj - ci) * pow(nd, Q - 2, Q)) % Q
        if tuple((lam * d[k]) % Q for k in range(3)) not in diffs:
            return False
    return True


def part1(pts, T):
    res = {"T": T, "n_points": len(pts), "distinct": len(set(pts)) == len(pts)}
    res["missing_directions"] = [list(d) for d in missing_dirs(pts)]
    res["kakeya"] = not res["missing_directions"]
    res["minimal"] = all(missing_dirs([q for q in pts if q != p]) for p in pts)
    thr = threshold(T)
    res["thr"] = thr
    res["thr_50_51_52_53"] = [threshold(t) for t in (50, 51, 52, 53)]
    classes, ss_total = [], 0
    for n in DIRS:
        sl = slices(pts, n)
        sizes = [len(s) for s in sl]
        ss = sum(z * z for z in sizes)
        ss_total += ss
        rec = {"normal": list(n), "sizes_by_t": sizes, "sorted": sorted(sizes), "ss": ss,
               "qualifies": ss >= thr}
        if ss >= thr:
            srt = sorted(sizes)
            a, b = srt[0], srt[1]
            rec["cell"] = [a, b]
            rec["profile"] = srt[2:]
            rec["ab_ge_25"] = a * b >= 25
            rec["pair_cover_all"] = all(diff_cover(sl[ci], sl[cj], n, ci, cj)
                                        for ci in range(Q) for cj in range(Q) if ci != cj)
            j1, j2 = frame(n)
            choices = []
            for cA in range(Q):
                if sizes[cA] != a:
                    continue
                A2 = [(dec(i)[j1], dec(i)[j2]) for i in sl[cA]]
                orb, canon = orbit_zero(A2)
                for cB in range(Q):
                    if cB != cA and sizes[cB] == b:
                        choices.append({"tA": cA, "tB": cB, "canon": list(canon),
                                        "orbit_zero_size": len(orb)})
            rec["choices"] = choices
        classes.append(rec)
    res["ss_total"] = ss_total
    res["ss_identity"] = ss_total == 31 * T + 6 * T * (T - 1)
    res["classes"] = classes
    q = [c for c in classes if c["qualifies"]]
    res["qualifying"] = len(q)
    res["part1_ok"] = bool(res["distinct"] and res["kakeya"] and res["ss_identity"] and q
                           and all(c["ab_ge_25"] and c["pair_cover_all"] for c in q))
    return res


def as_tuple(rep):
    if isinstance(rep, int):
        return tuple(i for i in range(Q * Q) if rep >> i & 1)
    return tuple(sorted(rep))


def part2(res):
    """Repo code: thresholds, cells, profiles, and the unit index of every choice."""
    out = {}
    sys.path.insert(0, os.path.join(HERE, "k72"))
    import route4  # noqa: E402
    R, E = route4.R, route4.E
    T = res["T"]
    out["R_threshold"] = R.threshold(Q, 3, T)
    out["threshold_agrees"] = out["R_threshold"] == res["thr"]
    cells = [tuple(c) for c in R.cells(Q, 2, T, out["R_threshold"])]
    out["R_cells"] = [list(c) for c in cells]
    try:
        out["THR_table"] = {str(k): v for k, v in sorted(route4.R2.THR.items())}
    except Exception:
        out["THR_table"] = None
    sp = E.Space(Q, 2)
    gens = sp.gl_generators()
    reps_cache, units = {}, []
    for c in res["classes"]:
        if not c["qualifies"]:
            continue
        a, b = c["cell"]
        c["in_R_cells"] = (a, b) in cells
        profs = [tuple(p) for p in route4.profiles_for(Q, 2, a, b, T)]
        c["in_profiles"] = tuple(c["profile"]) in profs
        c["n_profiles"] = len(profs)
        if a not in reps_cache:
            t0 = time.time()
            reps_cache[a] = [as_tuple(r) for r in E.reps_with_zero(sp, a, gens)]
            out["reps_%d" % a] = {"count": len(reps_cache[a]),
                                  "seconds": round(time.time() - t0, 1)}
        reps = reps_cache[a]
        for ch in c["choices"]:
            canon = tuple(ch["canon"])
            # orbit of canon (same orbit as A); a rep is in it iff it is in this set
            pts2 = [(i % Q, i // Q) for i in canon]
            orb, _ = orbit_zero(pts2)
            idx = [k for k, r in enumerate(reps) if r in orb]
            ch["rep_index"] = idx[0] if idx else None
            ch["reps_in_orbit"] = len(idx)
            ch["rep_is_lex_min"] = bool(idx) and reps[idx[0]] == canon
            if idx:
                units.append("%d-%d-%d" % (a, b, idx[0]))
    out["units"] = sorted(set(units))
    try:
        out["ORBITS25"] = R.ORBITS25 if not isinstance(R.ORBITS25, dict) else {
            str(k): v for k, v in R.ORBITS25.items()}
    except Exception:
        out["ORBITS25"] = None
    return out


def selftest():
    """Sanity checks that do not depend on the set."""
    assert len(DIRS) == 31
    assert len(GL2) == 480
    assert [threshold(t) for t in (50, 51, 53)] == [525, 545, 587]
    full = list(range(Q ** 3))
    assert not missing_dirs(full)
    plane = [i for i in full if dec(i)[2] == 0]          # z = 0 misses every direction with z != 0
    assert len(missing_dirs(plane)) == 25
    orb, canon = orbit_zero([(0, 0), (1, 0), (2, 0)])     # three collinear points
    assert canon == (0, 1, 2)
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/out")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    res = {"what": "k78 prep: the 53-point Kakeya set of F_5^3 inside the k65 reduction at T=53",
           "source": SOURCE, "points": POINTS53,
           "made_with": "AI agents working in MV2's name; not checked by a human mathematician"}
    res["selftest"] = selftest()
    res.update(part1(POINTS53, T53))
    print("part1 ok=%s kakeya=%s minimal=%s thr=%d qualifying=%d ss_identity=%s" % (
        res["part1_ok"], res["kakeya"], res["minimal"], res["thr"], res["qualifying"],
        res["ss_identity"]), flush=True)
    for c in res["classes"]:
        if c["qualifies"]:
            print("class n=%s sorted=%s ss=%d cell=%s profile=%s ab25=%s cover=%s choices=%d" % (
                c["normal"], c["sorted"], c["ss"], c["cell"], c["profile"], c["ab_ge_25"],
                c["pair_cover_all"], len(c["choices"])), flush=True)
    try:
        res["part2"] = part2(res)
        print("part2 units=%s threshold_agrees=%s" % (res["part2"]["units"],
                                                      res["part2"]["threshold_agrees"]),
              flush=True)
        for c in res["classes"]:
            if c["qualifies"]:
                print("  cell=%s in_R_cells=%s in_profiles=%s reps_idx=%s" % (
                    c["cell"], c.get("in_R_cells"), c.get("in_profiles"),
                    [ch.get("rep_index") for ch in c["choices"]]), flush=True)
    except Exception:
        res["part2_error"] = traceback.format_exc()[-3000:]
        print(res["part2_error"], flush=True)
    res["seconds"] = round(time.time() - t0, 1)
    with open(os.path.join(a.out, "ae53.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=str)
    print("AE53 part1_ok=%s part2=%s seconds=%s" % (
        res["part1_ok"], "error" if "part2_error" in res else "ok", res["seconds"]), flush=True)
    return 0 if res["part1_ok"] else 3


if __name__ == "__main__":
    sys.exit(main())
