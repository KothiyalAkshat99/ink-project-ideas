"""Write Piotr's sketches/ folder, the check-time inputs and the truth for the sketchmin card.

    python3 -I gen/make_all.py --out samples --truth truth --check-inputs check_inputs      (run from the asset dir)

Own work (CC0). Deterministic: no clocks, fixed zip timestamps, seeded perturbations; needs numpy (built with the
system numpy 2.3.5 on CPython 3.14). Takes a few minutes (the 412-constraint sketch is minimised twice).
"""
import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sketchlib as L  # noqa: E402
import sketches as S   # noqa: E402

R6 = lambda v: round(float(v), 6)  # noqa: E731


def prepare(res):
    s, change = res if isinstance(res, tuple) else (res, [])
    x, m, _ = L.solve(s)
    assert m < 1e-9, (s.label, m)
    s.set_x(x)
    for i, v in change:
        s.cons[i]["value"] = v
    return s


def info(s):
    return dict(label=s.label, freecad=s.version, geometry=len(s.geo), constraints=len(s.cons),
                types=[L.TNAME[c["type"]] for c in s.cons], names=[s.cname(i) for i in range(len(s.cons))],
                reference=[s.cname(i) for i, c in enumerate(s.cons) if not c["driving"]],
                inactive=[s.cname(i) for i, c in enumerate(s.cons) if not c["active"]])


def coords(s, x):
    off, _ = s.offsets()
    out = {}
    for gi, g in enumerate(s.geo):
        for p in {"line": [1, 2], "circle": [3], "arc": [1, 2, 3], "point": [1]}[g["type"]]:
            px, py = L._pt(s, off, x, gi, p)
            out["Edge%d.%s" % (gi + 1, {1: "start", 2: "end", 3: "center"}[p])] = [R6(px), R6(py)]
    return out


def moved(s, x):
    before, after = coords(s, s.x0()), coords(s, x)
    return {k: R6(math.hypot(after[k][0] - before[k][0], after[k][1] - before[k][1]))
            for k in after if math.hypot(after[k][0] - before[k][0], after[k][1] - before[k][1]) > 1e-6}


def witness_truth(s):
    w = L.minimize(s)
    w2 = L.minimize(s, reverse=True)
    assert w == w2, (s.label, w, w2)
    assert L.is_minimal(s, w), s.label
    return w


def single_fixes(s, cand):
    act = L.active(s)
    return [c for c in cand if L.solves(s, [i for i in act if i != c])]


def export_witness(s, w):
    """what a correct exporter writes: only the referenced geometry, GeoIds re-indexed, axes kept."""
    used = sorted({g for i in w for g in (s.cons[i]["first"], s.cons[i]["second"], s.cons[i]["third"]) if g >= 0})
    remap = {g: k for k, g in enumerate(used)}
    e = L.Sketch(s.label + "_witness", "1.0")
    e.geo = [dict(s.geo[g], v=list(s.geo[g]["v"])) for g in used]
    for i in w:
        c = dict(s.cons[i])
        for k in ("first", "second", "third"):
            if c[k] >= 0:
                c[k] = remap[c[k]]
        if not c["name"]:
            c["name"] = ""
        e.cons.append(c)
    return e, used


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--truth", required=True)
    ap.add_argument("--check-inputs", required=True)
    a = ap.parse_args()
    sk = os.path.join(a.out, "sketches")
    for d in ("customers", "own", "json", "pinned"):
        os.makedirs(os.path.join(sk, d), exist_ok=True)
    os.makedirs(a.truth, exist_ok=True)
    os.makedirs(a.check_inputs, exist_ok=True)
    T = {}

    def put(s, rel, **kw):
        L.write_fcstd(s, os.path.join(sk, rel), **kw)

    # ---------------- s1: read the sketch ----------------
    tri = prepare(S.triangle())
    bra = prepare(S.bracket())
    mp = prepare(S.mounting_plate())
    wg = prepare(S.wedge_guide())
    put(tri, "own/triangle.FCStd", created="2025-02-03T16:40:12Z", modified="2025-02-03T16:41:30Z",
        uid="0b9d6c1e-2f43-4a8e-9c71-5d2e8f0a1b34")
    put(bra, "customers/bracket.FCStd", created="2025-03-04T07:55:02Z", modified="2025-03-10T13:21:47Z",
        uid="a3f7c2d9-81b4-4e6a-b0c5-7e19d4f2a860")
    put(mp, "customers/mounting_plate.FCStd", created="2024-11-18T10:12:40Z", modified="2025-03-07T08:44:19Z",
        uid="5c0e8b71-d2a3-4f96-8e14-c3b7a9065d21")
    put(wg, "customers/wedge_guide.FCStd", created="2023-09-26T12:03:55Z", modified="2025-02-27T15:30:08Z",
        uid="e8a41f6b-7c25-4d03-9b8e-2f6d1c4a7e95")
    T["s1"] = {"triangle": info(tri), "bracket": info(bra), "mounting_plate": info(mp), "wedge_guide": info(wg),
               "wedge_angle_deg": 30.0, "wedge_angle_rad_stored": R6(math.radians(30))}
    for k, s in (("triangle", tri), ("bracket", bra), ("mounting_plate", mp), ("wedge_guide", wg)):
        T["s1"][k]["dof"] = L.dof_report(s)["dof"]
    T["s1"]["bracket_named"] = [c["name"] for c in bra.cons if c["name"]] + [bra.cname(len(bra.cons) - 1)]

    # ---------------- s2: solve good ones; stale stored geometry ----------------
    tri_rev = prepare((S.triangle(), [(7, 45.0)]))
    bra_rev = prepare((S.bracket(), [(next(i for i, c in enumerate(S.bracket().cons) if c["name"] == "szer_calk"), 95.0)]))
    put(tri_rev, "own/triangle_rev.FCStd", created="2025-02-03T16:40:12Z", modified="2025-03-12T09:05:44Z",
        uid="0b9d6c1e-2f43-4a8e-9c71-5d2e8f0a1b34")
    put(bra_rev, "customers/bracket_rev2.FCStd", created="2025-03-04T07:55:02Z", modified="2025-03-12T11:48:03Z",
        uid="a3f7c2d9-81b4-4e6a-b0c5-7e19d4f2a860")
    T["s2"] = {}
    for k, s in (("triangle", tri), ("triangle_rev", tri_rev), ("bracket", bra), ("bracket_rev2", bra_rev)):
        x, m, it = L.solve(s)
        T["s2"][k] = {"coords": coords(s, x), "moved": moved(s, x), "max_residual_below": 1e-9}
    # Kasia's hand-written JSON test sketches (the old test format, removed in s10)
    for name, s in (("triangle_kasia.json", tri), ("bracket_kasia.json", bra)):
        doc = {"format": "sketchmin-test", "version": 1, "label": s.label,
               "geometry": [], "constraints": []}
        for g in s.geo:
            if g["type"] == "line":
                doc["geometry"].append({"type": "line", "start": [R6(g["v"][0]), R6(g["v"][1])],
                                        "end": [R6(g["v"][2]), R6(g["v"][3])]})
            else:
                doc["geometry"].append({"type": "circle", "center": [R6(g["v"][0]), R6(g["v"][1])],
                                        "radius": R6(g["v"][2])})
        for c in s.cons:
            e = {"type": L.TNAME[c["type"]], "first": c["first"]}
            if c["firstpos"]:
                e["firstPos"] = c["firstpos"]
            if c["second"] != L.UNDEF:
                e["second"] = c["second"]
                if c["secondpos"]:
                    e["secondPos"] = c["secondpos"]
            if c["type"] in (6, 7, 8, 9, 11, 18):
                e["value"] = c["value"]
            if c["name"]:
                e["name"] = c["name"]
            doc["constraints"].append(e)
        # Kasia nudged the apex / the right edge by hand so the solver has something to do
        if name.startswith("triangle"):
            doc["geometry"][1]["end"] = [24.0, 31.0]
            doc["geometry"][2]["start"] = [24.0, 31.0]
        with open(os.path.join(sk, "json", name), "w", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=2)
            fh.write("\n")
    T["s2"]["triangle_kasia_apex"] = T["s2"]["triangle"]["coords"]["Edge2.end"]
    T["s2"]["triangle_apex"] = T["s2"]["triangle"]["coords"]["Edge2.end"]
    T["s2"]["triangle_rev_apex"] = T["s2"]["triangle_rev"]["coords"]["Edge2.end"]

    # ---------------- s3: conflicts and redundancy ----------------
    fl = prepare(S.flange_two_lengths())
    sp = prepare(S.spacer_redundant())
    bp = prepare(S.plate_radius_clash())
    fa = prepare(S.frame_angle())
    put(fl, "customers/flange.FCStd", created="2024-06-14T09:20:11Z", modified="2025-03-13T07:42:36Z",
        uid="71d3b09e-4a6c-4f28-a5e2-9c8b0d1f3e47")
    put(sp, "customers/spacer.FCStd", created="2025-01-09T14:05:51Z", modified="2025-03-13T10:16:22Z",
        uid="c46e2a8f-0b91-47d5-8c3a-61f9e7d2b058")
    put(bp, "customers/blanking_plate.FCStd", created="2022-10-21T11:33:09Z", modified="2025-03-13T12:58:40Z",
        uid="9f2b6d40-e83c-4a17-b6d9-0a5c4e8f2173")
    L.write_fcstd(fa, os.path.join(a.check_inputs, "frame_angle.FCStd"), created="2025-03-14T08:01:17Z",
                  modified="2025-03-14T08:09:52Z", uid="3e8c1a57-9d04-4b62-af31-7c5e2d9b0846")
    T["s3"] = {}
    for k, s in (("flange", fl), ("blanking_plate", bp), ("frame_angle", fa)):
        w = witness_truth(s)
        T["s3"][k] = {"conflicting": True, "witness": [s.cname(i) for i in w],
                      "named_in_witness": [s.cons[i]["name"] for i in w if s.cons[i]["name"]],
                      "lsq_max_residual": R6(L.solve(s)[1])}
    T["s3"]["spacer"] = {"conflicting": False, "redundant_group": [sp.cname(i) for i in L.redundant(sp)],
                         "dof": L.dof_report(sp)["dof"]}

    # ---------------- s4/s5: the 412-constraint file, hinge plate ----------------
    big = prepare(S.customer_412())
    put(big, "customers/customer-412.FCStd", created="2024-04-22T06:48:30Z", modified="2025-03-14T14:27:05Z",
        uid="d8b5e3a1-6f07-4c92-9e4d-25a0c7f1b863")
    wb = witness_truth(big)
    names_b = [big.cname(i) for i in wb]
    T["s4"] = {"customer_412": {"constraints": len(big.cons), "geometry": len(big.geo), "witness": names_b,
                                "witness_size": len(wb),
                                "witness_s4": [n for n, i in zip(names_b, wb) if big.cons[i]["type"] != L.T["Parallel"]],
                                "not_in_witness_examples": ["wys_calk", "gl_stopnia", "fi_perf", "r_rowka",
                                                            "Constraint5", "Constraint30", "Constraint300"]}}
    shuf = prepare(S.customer_412(shuffle=True))
    L.write_fcstd(shuf, os.path.join(a.check_inputs, "customer-412_resaved.FCStd"), created="2024-04-22T06:48:30Z",
                  modified="2025-03-17T09:12:44Z", uid="d8b5e3a1-6f07-4c92-9e4d-25a0c7f1b863")
    ws = witness_truth(shuf)
    hp = prepare(S.hinge_plate())
    put(hp, "customers/hinge_plate.FCStd", created="2025-01-30T13:14:15Z", modified="2025-03-17T07:58:26Z",
        uid="1a6f9c3d-b257-4e80-9d1c-84e2f0b7a536")
    wh = witness_truth(hp)
    par = next(i for i in wb if big.cons[i]["type"] == L.T["Parallel"])
    T["s5"] = {"hinge_plate": {"witness": [hp.cname(i) for i in wh],
                               "symmetric_members": [hp.cname(i) for i in wh if hp.cons[i]["type"] == 14],
                               "not_in_witness": [hp.cname(i) for i in range(len(hp.cons)) if i not in wh]},
               "customer_412_parallel_member": big.cname(par),
               "customer_412_resaved": {"witness": [shuf.cname(i) for i in ws],
                                        "parallel_member": shuf.cname(next(i for i in ws if shuf.cons[i]["type"] == 4))}}

    # ---------------- s6: repairs with pinned (driving) dimensions ----------------
    gb = prepare(S.gearbox_cover())
    put(gb, "customers/gearbox_cover.FCStd", created="2024-12-02T10:40:00Z", modified="2025-03-18T08:31:12Z",
        uid="6b0d4e92-c1a8-4f37-8e65-d29a3c7f0b14")
    pinned_big = ["szer_calk", "a_stopien", "c_stopien"]
    pinned_gb = ["fi_20"]
    with open(os.path.join(sk, "pinned", "customer-412_driving.txt"), "w", encoding="utf-8") as fh:
        fh.write("# customer-412 (pokrywa perforowana) - dimensions the customer says are driving, do not touch\n"
                 "# from the customer's e-mail of 2025-03-14, names as in the FreeCAD constraint list\n")
        fh.write("\n".join(pinned_big) + "\n")
    with open(os.path.join(sk, "pinned", "gearbox_cover_driving.txt"), "w", encoding="utf-8") as fh:
        fh.write("# gearbox_cover - bearing seat is fixed by the bearing (6004, 20 mm bore shaft), do not touch\n")
        fh.write("\n".join(pinned_gb) + "\n")
    with open(os.path.join(a.check_inputs, "customer-412_driving_typo.txt"), "w", encoding="utf-8") as fh:
        fh.write("# customer-412 - driving dimensions (typed by hand on the phone)\n"
                 "szer_calk\na_stopein\nc_stopien\n")
    fix_big = single_fixes(big, wb)
    act = L.active(gb)
    fix_gb = single_fixes(gb, act)
    wg1 = witness_truth(gb)
    # second conflict once the first witness's non-shared members are relaxed
    rest = [i for i in act if i not in [c for c in wg1 if gb.cons[c]["name"] != "fi_20"]]
    w2 = L.minimize(gb, rest)
    assert L.is_minimal(gb, w2)
    T["s6"] = {"customer_412": {"pinned": pinned_big, "single_fixes": [big.cname(i) for i in fix_big],
                                "single_fixes_unpinned": [big.cname(i) for i in fix_big
                                                          if big.cname(i) not in pinned_big]},
               "gearbox_cover": {"pinned": pinned_gb, "single_fixes": [gb.cname(i) for i in fix_gb],
                                 "single_fixes_unpinned": [gb.cname(i) for i in fix_gb if gb.cname(i) not in pinned_gb],
                                 "conflict_1": [gb.cname(i) for i in wg1], "conflict_2": [gb.cname(i) for i in w2],
                                 "pair_repairs_unpinned": sorted(
                                     [gb.cname(i), gb.cname(j)] for i in wg1 for j in w2
                                     if gb.cname(i) not in pinned_gb and gb.cname(j) not in pinned_gb and i != j)}}

    # ---------------- s7: under-constrained ----------------
    gl = prepare(S.cover_loose())
    bl = prepare(S.bracket_loose())
    put(gl, "customers/guard.FCStd", created="2025-03-18T12:00:41Z", modified="2025-03-19T07:15:09Z",
        uid="f0c7a2e5-3b98-4d16-a4f1-6e8d2b5c9a07")
    put(bl, "customers/bracket_draft.FCStd", created="2025-03-04T07:55:02Z", modified="2025-03-19T09:47:33Z",
        uid="b29e5f0a-7d13-4c84-9a6b-e1c3d8f40a72")
    T["s7"] = {}
    for k, s in (("guard", gl), ("bracket_draft", bl), ("bracket", bra), ("mounting_plate", mp)):
        r = L.dof_report(s)
        T["s7"][k] = {"dof": r["dof"], "conflicting": False,
                      "movable": sorted({"Edge%d" % (g + 1) for g, p in r["movable"]}),
                      "movable_points": ["Edge%d.%s" % (g + 1, p if isinstance(p, str) else
                                                         {1: "start", 2: "end", 3: "center"}[p]) for g, p in r["movable"]],
                      "fixed": sorted({"Edge%d" % (g + 1) for g in range(len(s.geo))} -
                                      {"Edge%d" % (g + 1) for g, p in r["movable"]})}

    # ---------------- s8: check a repair ----------------
    def verify(s, w, drop):
        di = next(i for i in range(len(s.cons)) if s.cname(i) == drop)
        red = [i for i in w if i != di]
        full = [i for i in L.active(s) if i != di]
        return {"removed": drop, "reduced_witness_solves": L.solves(s, red) if red else True,
                "full_original_solves": L.solves(s, full)}
    T["s8"] = {"customer_412_drop_b": verify(big, wb, "b_stopien"),
               "customer_412_drop_fi_perf": verify(big, wb, "fi_perf"),
               "gearbox_drop_r_otw2": verify(gb, wg1, "r_otw2"),
               "gearbox_drop_fi_20": verify(gb, wg1, "fi_20")}

    # ---------------- s9: tolerance-dependent conflicts ----------------
    na = prepare((S.nearly_collinear(60.0, "listwa_a"), [(4, 59.9999995)]))
    nb = prepare((S.nearly_collinear(60.0, "listwa_b"), [(4, 59.98)]))
    put(na, "customers/strip_a.FCStd", created="2025-03-20T10:22:31Z", modified="2025-03-20T10:31:02Z",
        uid="2d7a0c94-58e1-4b3f-9c26-a0f4e71b8d53")
    put(nb, "customers/strip_b.FCStd", created="2025-03-20T10:22:31Z", modified="2025-03-20T10:35:47Z",
        uid="8e3f1b26-c4d9-4a70-b582-3d6a9e0c1f74")
    T["s9"] = {}
    for k, s in (("strip_a", na), ("strip_b", nb)):
        T["s9"][k] = {"solves_at_1e-6": L.solves(s, L.active(s), tol=1e-6),
                      "solves_at_1e-10": L.solves(s, L.active(s), tol=1e-10),
                      "lsq_max_residual": float("%.3g" % L.solve(s)[1])}
    T["s9"]["strip_a"]["tolerance_dependent"] = True
    T["s9"]["strip_b"]["tolerance_dependent"] = False
    T["s9"]["strip_b"]["witness"] = [nb.cname(i) for i in witness_truth(nb)]
    T["s9"]["minimize_412_budget_s"] = 5

    # ---------------- s10: reproducer export ----------------
    ex, used = export_witness(big, wb)
    T["s10"] = {"customer_412_export": {"geometry": len(ex.geo), "constraints": len(ex.cons),
                                        "source_edges": ["Edge%d" % (g + 1) for g in used],
                                        "named": [c["name"] for c in ex.cons if c["name"]],
                                        "still_conflicting": not L.solves(ex, L.active(ex))},
                "json_input_removed": True}

    with open(os.path.join(a.truth, "sketches.json"), "w", encoding="utf-8") as fh:
        json.dump(T, fh, indent=1, sort_keys=True)
        fh.write("\n")


if __name__ == "__main__":
    main()
