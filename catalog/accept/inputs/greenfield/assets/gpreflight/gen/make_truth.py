"""Compute truth/s1.json .. truth/s10.json from the samples with the QA reference interpreter (gen/gref.py).

python3 -I gen/make_truth.py --root .     (after make_samples.py and make_big.py; stdlib only)
Numbers are rounded to 4-5 decimals; units are the ones Ines reads them in (program units for extents,
machine units for overtravel, minutes for time, the setup sheet's units for clamps and depths).
"""
import argparse
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gref import IN, Machine, ToolLib, extents_report, load_toml, simulate  # noqa: E402


def main(root):
    S = os.path.join(root, "samples/shop") + "/"

    def mach(n):
        return Machine(load_toml(S + "machines/%s.toml" % n))

    T = ToolLib(S + "tools/tool_library.csv")
    R = load_toml(S + "rules/shop_rules.toml")["mill"]

    def run(prog, m=None, setup=None, tools=False, rules=False, **kw):
        return simulate(S + prog, machine=mach(m) if m else None,
                        setup=(S + "setups/%s.setup.toml" % setup) if setup else None,
                        tools=T if tools else None, rules=R if rules else None, **kw)

    def errs(e):
        return [{"line": ln, "code": c} for ln, c, _ in e.errors]

    def env(e, m):
        u = mach(m).u
        return {"%s%s" % (a.upper(), "+" if s == "hi" else "-"): {"first_line": v["first_line"], "over": round(v["worst"] / u, 4)}
                for (a, s), v in sorted(e.env.items())}

    def minutes(e):
        return round(sum(e.time.values()) / 60.0, 3)

    def per_tool(e):
        return {("T%d" % k): round(v / 60.0, 3) for k, v in sorted(e.time.items(), key=lambda kv: str(kv[0])) if k}

    out = {}
    # ---------------------------------------------------------------- s1
    s1 = {}
    for key, prog, unit in (("manifold", "posts/1042-17_manifold_op1.nc", "inch"),
                            ("bracket", "posts/2210-03_bracket_op1.nc", "mm"),
                            ("cover", "posts/1187-02_cover_op1.nc", "inch"),
                            ("fixture_plate", "posts/edited_at_control/O0815_FIXTURE_PLATE.nc", "inch")):
        e = run(prog)
        s1[key] = {"extents": extents_report(e, unit), "lint": errs(e)}
    s1["_notes"] = ("manifold feed X min 0.45 only from the full circles (end points at 1.45), X max 4.0 only from the "
                    "right semicircle of the obround (end points at 3.25); bracket Y min -10 only from the G91 deburr "
                    "lines; cover Z min -0.375 only with the standard G18 orientation (flipped: Z max +0.375)")
    out["s1"] = s1
    # ---------------------------------------------------------------- s2
    s2 = {}
    for key, prog, m, st in (("frame_vf2", "posts/3318-01_frame_op1.nc", "haas_vf2_m03", "3318-01_op1_M03"),
                             ("frame_vf4", "posts/3318-01_frame_op1.nc", "haas_vf4_m05", "3318-01_op1_M05"),
                             ("manifold_vf2", "posts/1042-17_manifold_op1.nc", "haas_vf2_m03", "1042-17_op1_M03"),
                             ("riser_vf2", "posts/4471-01_riser_op1.nc", "haas_vf2_m03", "4471-01_op1_M03"),
                             ("spacer_vf2", "posts/4475-02_spacer_op1.nc", "haas_vf2_m03", "4475-02_op1_M03"),
                             ("plate_metric_vf2", "posts/5560-01_plate_op1.nc", "haas_vf2_m03", "5560-01_op1_M03"),
                             ("bracket_dnm", "posts/2210-03_bracket_op1.nc", "doosan_dnm4500_m08", "2210-03_op1_M08")):
        e = run(prog, m, st)
        s2[key] = {"overtravel": env(e, m), "errors": errs(e)}
    s2["plate_metric_vf2"]["over_mm"] = round(s2["plate_metric_vf2"]["overtravel"]["X-"]["over"] * IN, 3)
    out["s2"] = s2
    # ---------------------------------------------------------------- s3
    s3 = {}
    for key, prog, m, unit in (("o1207", "library/O1207_PUMP_COVER.NC", None, "inch"),
                               ("o2231", "library/O2231_CAM_PLATE.NC", None, "inch"),
                               ("o3050_dnm", "library/O3050_DOOSAN_BASE.NC", "doosan_dnm4500_m08", "mm"),
                               ("o4410", "library/O4410_BOSS.NC", None, "inch")):
        e = run(prog, m)
        s3[key] = {"extents": extents_report(e, unit), "lint": errs(e)}
    e = run("library/O3050_DOOSAN_BASE.NC", "doosan_dnm4500_m08", "3050_base_M08")
    s3["o3050_check"] = {"overtravel": env(e, "doosan_dnm4500_m08"), "errors": errs(e)}
    out["s3"] = s3
    # ---------------------------------------------------------------- s4
    s4 = {}
    for key, prog, m, st, night in (("housing", "posts/6120-01_housing_op1.nc", "haas_vf2_m03", "6120-01_op1_M03", False),
                                    ("mold_night", "posts/7002-01_mold_base_op1.nc", "haas_vf4_m05", "7002-01_op1_M05", True),
                                    ("gusset", "posts/edited_at_control/O0816_GUSSET.nc", "haas_vf2_m03", "O0816_gusset_M03", False),
                                    ("manifold", "posts/1042-17_manifold_op1.nc", "haas_vf2_m03", "1042-17_op1_M03", False),
                                    ("bracket_dnm", "posts/2210-03_bracket_op1.nc", "doosan_dnm4500_m08", "2210-03_op1_M08", False)):
        e = run(prog, m, st, tools=True, rules=True, night=night)
        s4[key] = {"errors": errs(e), "warnings": [{"line": ln, "code": c} for ln, c, _ in e.warnings],
                   "minutes": minutes(e), "per_tool_minutes": per_tool(e)}
    out["s4"] = s4
    # ---------------------------------------------------------------- s5
    s5 = {}
    for key, prog, m, st, unit in (("manifold_op2", "posts/1042-17_manifold_op2.nc", "haas_vf2_m03", "1042-17_op2_M03", "inch"),
                                   ("bracket_op2_dnm", "posts/2210-03_bracket_op2_DNM.nc", "doosan_dnm4500_m08", "2210-03_op2_M08", "mm"),
                                   ("housing_op2", "posts/6120-01_housing_op2.nc", "haas_vf2_m03", "6120-01_op2_M03", "inch")):
        e = run(prog, m, st, tools=True, rules=True)
        s5[key] = {"errors": errs(e), "minutes": minutes(e), "per_tool_minutes": per_tool(e),
                   "holes": {("T%d" % k): v for k, v in e.holes.items()}, "extents": extents_report(e, unit),
                   "overtravel": env(e, m)}
    e = run("posts/1042-17_manifold_op1.nc", "haas_vf2_m03", "1042-17_op1_M03", tools=True, cell=0.02 * IN)
    stck = e.SU.stock
    c = e.hm_cell
    vol = sum((stck["max"][2] - h) * c * c for row in e.hm for h in row)
    deepest = min(min(r) for r in e.hm)
    s5["preview_manifold_op1"] = {"cell_in": 0.02, "width_px": e.hm_nx, "height_px": e.hm_ny,
                                  "removed_in3": round(vol / IN ** 3, 4), "removed_cm3": round(vol / 1000.0, 3),
                                  "deepest_in": round(deepest / IN, 4),
                                  "_notes": "reference: cell centres inside the tool disc along the path sampled at "
                                            "half a cell; other honest samplings land within ~10 %"}
    out["s5"] = s5
    # ---------------------------------------------------------------- s6
    s6 = {}
    for key, prog, m, st in (("bushing", "lathe/8801-04_bushing_op1.nc", "haas_st20_l01", "8801-04_op1_L01"),
                             ("flange_st20", "lathe/8803-02_flange_op1.nc", "haas_st20_l01", "8803-02_op1_L01"),
                             ("pin", "lathe/8802-01_pin_op1.nc", "doosan_puma2600_l02", "8802-01_op1_L02"),
                             ("shaft_g71", "lathe/O0301_SHAFT_G71.NC", "doosan_puma2600_l02", "8802-01_op1_L02")):
        e = run(prog, m, st)
        unit = mach(m).units
        ext = extents_report(e, unit, lathe=True)
        for k in ext:
            ext[k].pop("y", None)
        s6[key] = {"extents_x_diameter": ext, "errors": errs(e), "overtravel_radius": env(e, m), "minutes": minutes(e)}
    s6["flange_st20"]["over_diameter"] = round(s6["flange_st20"]["overtravel_radius"]["X+"]["over"] * 2, 4)
    out["s6"] = s6
    # ---------------------------------------------------------------- s7
    s7 = {}
    e = run("dmg/9104-01_HOUSING_OP1.MPF", "dmg_dmc635v_m14", "9104-01_op1_M14", tools=True)
    s7["housing_dmg"] = {"extents": extents_report(e, "mm"), "errors": errs(e), "overtravel": env(e, "dmg_dmc635v_m14"),
                         "minutes": minutes(e), "per_tool_minutes": per_tool(e),
                         "holes": {("T%d" % k): v for k, v in e.holes.items()},
                         "holes_by_name": {"NCSPOT_12": e.holes.get(24, 0), "DRILL_6_8": e.holes.get(17, 0)}}
    s7["dialects_required"] = ["haas", "fanuc", "sinumerik"]
    out["s7"] = s7
    # ---------------------------------------------------------------- s8
    s8 = {}
    for key, prog, m, st in (("valve_g99", "posts/5120-02_valve_body_op1_DNM.nc", "doosan_dnm4500_m08", "5120-02_op1_M08"),
                             ("valve_g98", "posts/5120-02_valve_body_op1_DNM_rev2.nc", "doosan_dnm4500_m08", "5120-02_op1_M08"),
                             ("yoke", "posts/5121-01_yoke_op1.nc", "haas_vf2_m03", "5121-01_op1_M03"),
                             ("housing_op2_dmg", "dmg/9104-02_HOUSING_OP2.MPF", "dmg_dmc635v_m14", "9104-02_op2_M14")):
        e = run(prog, m, st, tools=True)
        su = e.SU
        s8[key] = {"clamp_hits": [{"line": ln, "clamp": cn, "depth": round(d / su.u, 4)}
                                  for (ln, cn), d in sorted(e.clamp_hits.items())],
                   "errors": errs(e), "overtravel": env(e, m)}
    out["s8"] = s8
    # ---------------------------------------------------------------- s9
    s9 = {}
    for key, prog, st in (("manifold_op1", "posts/1042-17_manifold_op1.nc", "1042-17_op1_M03"),
                          ("manifold_op2", "posts/1042-17_manifold_op2.nc", "1042-17_op2_M03"),
                          ("housing_op3", "posts/6120-01_housing_op3.nc", "6120-01_op3_M03"),
                          ("housing_op3_parallels", "posts/6120-01_housing_op3.nc", "6120-01_op3_parallels_M03")):
        e = run(prog, "haas_vf2_m03", st, tools=True)
        s9[key] = {"deepest": {("T%d" % k): {"z": round(v[0] / IN, 4), "line": v[1], "x": round(v[2] / IN, 4),
                                             "y": round(v[3] / IN, 4)} for k, v in e.deepest.items()},
                   "breakthrough": {} if e.SU.through_ok else
                   {("T%d" % k): {"below": round(v[0] / IN, 4), "line": v[1]} for k, v in e.breakthrough.items()}}
    out["s9"] = s9
    # ---------------------------------------------------------------- s10
    s10 = {}
    big = "surfacing/7710-01_insert_finish.nc"
    if os.path.exists(S + big):
        e = run(big, "haas_vf4_m05", "7710-01_op1_M05", tools=True, rules=True)
        s10["insert_finish"] = {"lines": e.lines, "extents": extents_report(e, "inch"), "errors": errs(e),
                                "overtravel": env(e, "haas_vf4_m05"), "minutes": minutes(e)}
        rows = []
        for d in sorted(glob.glob(S + "dnc/outgoing/*")):
            mn = os.path.basename(d)
            for f in sorted(glob.glob(d + "/*.nc")):
                rel = os.path.relpath(f, S)
                st_path = f[:-3] + ".setup.toml"
                e = simulate(f, machine=mach(mn), setup=st_path, tools=T, rules=R)
                problems = [(ln, c) for ln, c, _ in e.errors]
                problems += [(v["first_line"], "OVERTRAVEL_%s%s" % (a.upper(), "+" if s == "hi" else "-")) for (a, s), v in e.env.items()]
                problems += [(ln, "CLAMP_" + cn) for (ln, cn) in e.clamp_hits]
                problems.sort()
                rows.append({"program": os.path.basename(f)[:-3], "machine": mn,
                             "status": "FAIL" if problems else "PASS", "problems": len(problems),
                             "first_line": problems[0][0] if problems else None,
                             "codes": sorted(set(c for _, c in problems)), "minutes": minutes(e), "path": rel})
        s10["dnc"] = {"programs": len(rows), "fail": [r["program"] for r in rows if r["status"] == "FAIL"],
                      "rows": rows}
    out["s10"] = s10
    os.makedirs(os.path.join(root, "truth"), exist_ok=True)
    for k, v in out.items():
        with open(os.path.join(root, "truth", k + ".json"), "w", encoding="utf-8") as f:
            json.dump(v, f, indent=1, sort_keys=True)
            f.write("\n")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    a = ap.parse_args()
    o = main(a.root)
    print("truth:", ", ".join("%s(%d keys)" % (k, len(v)) for k, v in o.items()))
