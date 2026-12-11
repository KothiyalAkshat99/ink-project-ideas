#!/usr/bin/env python3
"""Flat truth for the stackr check specs (2026-12-11), derived from the generator's truth/sN*.json.

Specs address truth by dotted keys; the per-night truth keeps frames in lists. This writes truth/checks.json with one
flat key per value a spec compares (with both sign conventions where a shift can be reported either way).
Deterministic; run after every night was generated:  python3 -I gen/check_truth.py --assets .
"""
import argparse, json, os


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", default=".")
    a = ap.parse_args()
    T = lambda f: json.load(open(os.path.join(a.assets, "truth", f), encoding="utf-8"))
    s1, s1e = T("s1.json"), T("s1_enrich.json")
    f30 = s1["frames"][29]
    s2e = T("s2_enrich.json")
    s3e = T("s3_enrich.json")
    s4e = T("s4_enrich.json")
    s5, s5e = T("s5.json"), T("s5_enrich.json")
    flip = [f for f in s5["frames"] if f["rot"] == 180.0][0]
    alt = [f for f in s5["frames"] if f["file"].endswith("Petra_altaz_029.fits")][0]
    s7 = T("s7.json")
    s8, s8e = T("s8.json"), T("s8_enrich.json")
    s10 = T("s10.json")
    out = dict(
        s1=dict(frame30=f30["file"], frame30_dx=f30["dx"], frame30_dy=f30["dy"],
                frame30_dx_neg=-f30["dx"], frame30_dy_neg=-f30["dy"],
                double_x=[p[0] for p in s1["double_star"]], double_y=s1["double_star"][0][1],
                frame8=s1e["info_frame8"]["file"], frame8_long_string=s1e["info_frame8"]["long_string_full"],
                frame8_date_obs=s1e["info_frame8"]["DATE-OBS"].split(".")[0],
                ncombine=s1e["stack_header"]["NCOMBINE"], exptime_sum=s1e["stack_header"]["EXPTIME_sum_s"],
                exclude_ncombine=s1e["exclude_8_12"]["NCOMBINE"]),
        s2=dict(bias_level=s2e["bias_level_adu"], dark_300s=s2e["dark_current_300s_adu"],
                bin2_flat="bin2_2026-10-04_05-30-00_FLAT_-10.00_1.50s_0099.fits"),
        s3=dict(trail_files=[t["file"] for t in s3e["trails"]], frames=40),
        s4=dict(bad_files=[f for v in s4e["bad_by_kind"].values() for f in v], total=s4e["total"],
                frame41=s4e["frame41"]["file"]),
        s5=dict(flip_file=flip["file"].split("/")[-1], flip_rot=180.0, flip_rot_neg=-180.0,
                altaz_file=alt["file"].split("/")[-1], altaz_rot=alt["rot"], altaz_rot_neg=-alt["rot"],
                mirrored=s5e["mirrored"][0].split("/")[-1], east=s5e["pierside_counts"]["EAST"],
                west=s5e["pierside_counts"]["WEST"]),
        s7=dict(effective_pattern=s7["effective_pattern_top_down_read"]),
        s8=dict(bad_column=s8["bad_columns"][0], hot=s8e["counts"]["hot_unique"], cold=s8e["counts"]["cold_unique"],
                hot_cold_total=s8e["counts"]["hot_unique"] + s8e["counts"]["cold_unique"]),
        s10=dict(gain_darks=s10["gain_mismatch"]["darks"], mixed_odd=s10["mixed_sizes"]["odd_one"],
                 nfd_folder=s10["nfd"]["folder"]),
    )
    with open(os.path.join(a.assets, "truth", "checks.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    print("checks.json", {k: len(v) for k, v in out.items()})


if __name__ == "__main__":
    main()
