#!/usr/bin/env python3
"""Flatten truth/truth.json into truth/checks.json: dot-free keys the check specs name (grids as one text block,
north row first, rows joined by newlines). Usage: python3 -I gen/check_truth.py --assets <assets dir>"""
import argparse
import json
import os

ap = argparse.ArgumentParser()
ap.add_argument("--assets", required=True)
a = ap.parse_args()
T = json.load(open(os.path.join(a.assets, "truth", "truth.json"), encoding="utf-8"))
C = {}
blk = "\n".join
for k in ("proto_01", "proto_04", "proto_05", "proto_06"):
    C["s1_grid_" + k] = blk(T["s1"]["grids"][k])
names = {"w1-01@180/30": "w1_01", "w1-03@137.5/25": "w1_03", "w1-04@241.3/18.5": "w1_04", "w1-06@200/12": "w1_06",
         "w1-08@160/40": "w1_08", "w1-02@98/9": "w1_02", "h-01@150/22": "h01_a", "h-01@228/35": "h01_b"}
for k, n in names.items():
    C["s2_shadow_" + n] = blk(T["s2"]["cases"][k]["grid"])
for t, v in T["s3"]["sun_table"].items():
    C["s3_sun_%s_az" % t.replace(":", "")] = v["az"]
    C["s3_sun_%s_el" % t.replace(":", "")] = v["el"]
C["s4_edited_grid"] = blk(T["s4"]["edited_w1-06"]["grid"])
for rot, v in T["s5"]["rot_cases"].items():
    C["s5_rot_%s" % rot] = blk(v["grid"])
for k, v in T["s6"]["sun"].items():
    d, t = k.split(" ")
    C["s6_sun_%s_%s_az" % (d.replace("-", ""), t.replace(":", ""))] = v["az"]
    C["s6_sun_%s_%s_el" % (d.replace("-", ""), t.replace(":", ""))] = v["el"]
C["s6_june_0630_grid"] = blk(T["s6"]["june_0630_grid"]["grid"])
for lid, v in T["s8"]["demo"].items():
    C["s8_count_" + lid.replace("-", "_")] = v["solutions"]
for lid, v in T["s8"]["world2"].items():
    C["s8_count_" + lid.replace("-", "_")] = v["solutions"]
C["s8_count_h_solve"] = T["s8"]["h-solve"]["solutions"]
for lid, v in T["s9"]["big"].items():
    C["s9_count_" + lid.replace("-", "_")] = v["solutions"]
C["s9_count_h_big"] = T["s9"]["h-big"]["solutions"]
C["s10_pack_ids"] = ['"%s"' % x["id"] for x in T["s10"]["pack_levels"]]
with open(os.path.join(a.assets, "truth", "checks.json"), "w", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(C, indent=2, ensure_ascii=False) + "\n")
