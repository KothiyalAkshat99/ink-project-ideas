#!/usr/bin/env python3
"""Check-spec support for labelforge (2026-12-11), stdlib only, deterministic. Run after labelgen/enrich/ref2d*:
  python3 -I gen/check_truth.py --assets .
1. truth/checks.json: one flat key per value a spec compares (the generator's truth keeps symbols in lists).
2. check_inputs/ (outside samples/, never staged into the project): copies of the hidden check-time inputs from truth/hidden/ (order-sheet variants with a
   decimal and a negative quantity, the audit ZPL). They are inputs, not answers; the check host uses them, the
   tester does not put them in Marta's labels/ folder.
"""
import argparse, json, os, shutil


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", default=".")
    a = ap.parse_args()
    T = lambda f: json.load(open(os.path.join(a.assets, "truth", f), encoding="utf-8"))
    b, e, q, q2 = T("barcodes_1d.json"), T("enrich_2026-12-07.json"), T("barcodes_2d.json"), T("barcodes_2d_enrich.json")
    g = b["gs1_128"][0]
    qr0 = q2["qr_levels"][0]
    cr = e["s1"]["check_report"]["rows"]
    out = dict(
        s1=dict(ean13_gtin=b["ean13"][0]["gtin"], ean13_modules=b["ean13"][0]["modules"],
                ean8_code=b["ean8"][0]["code"], ean8_modules=b["ean8"][0]["modules"],
                upca_code=b["upca"][0]["code"], upca_modules=b["upca"][0]["modules"],
                added_check_input=cr[0]["code"], added_check_full=cr[0]["corrected"],
                wrong_check_input=cr[1]["code"], wrong_check_lines=[str(r["line"]) for r in cr]),
        s2=dict(code39_l24_modules=e["s2"]["code39"]["lots_txt"][0]["modules_ratio3"],
                code39_l24_modules_r2=e["s2"]["code39"]["lots_txt"][0]["modules_ratio2"],
                code39_l24_text=e["s2"]["code39"]["lots_txt"][0]["symbol_text"],
                best_before_texts=[r["label_text"] for r in e["s2"]["best_before"]],
                refused_lot="LAÑO-25-07"),
        s3=dict(order_labels=e["s3"]["order"]["labels"], pages=3),
        s4=dict(qr_text=qr0["text"], qr_m_matrix="\n".join(q["qr"][0]["matrix"]),
                qr_m_version=qr0["M"]["version"], qr_m_mask=qr0["M"]["mask"],
                qr_h_version=qr0["H"]["version"], qr_m_refused_version=qr0["M"]["forced_version_refused"]),
        s5=dict(label_dots=[800, 400], module_dots_x0375=3, module_dots_x033_300=4),
        s6=dict(sym1_hri=g["symbol1"]["hri"], sym1_opt_mm=g["symbol1"]["optimal_width_mm"],
                sym2_hri=g["symbol2_lot_last"]["hri"], sym2_opt_mm=g["symbol2_lot_last"]["optimal_width_mm"],
                itf14_gtin=e["s6"]["itf14"]["symbols"][0]["gtin14"],
                itf14_modules=e["s6"]["itf14"]["symbols"][0]["modules_ratio3"],
                check_ok_lines=[c["line"] for c in e["s6"]["check"] if c["ok"]],
                check_bad_lines=[c["line"] for c in e["s6"]["check"] if not c["ok"]]),
        s7=dict(ssccs=[s["sscc"] for s in b["sscc"]], price_eans=[p["ean13"] for p in e["s7"]["price_ean"] if p.get("ean13")],
                content_modules=e["s7"]["content_symbol"]["modules"]),
        s8=dict(grids={d["file"].split(".")[0]: d for d in e["s8"]["dm_grids"]},
                dm01_data=e["s8"]["dm_grids"][0]["data"]),
        s9=dict(bad_run_line=b["runs"]["run-2025-03-11.csv"]["bad_line"]),
        s10=dict(audit_left_quiet_x=e["s10"]["audit_muestra_zpl"]["symbols"][0]["left_quiet_X"],
                 run_0313_labels=sum(e["s9"]["runs"]["run-2025-03-13.csv"]["labels_per_template"].values())),
    )
    with open(os.path.join(a.assets, "truth", "checks.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    dst = os.path.join(a.assets, "check_inputs")
    os.makedirs(dst, exist_ok=True)
    for f in sorted(os.listdir(os.path.join(a.assets, "truth", "hidden"))):
        shutil.copyfile(os.path.join(a.assets, "truth", "hidden", f), os.path.join(dst, f))
    print("checks.json", {k: len(v) for k, v in out.items()})


if __name__ == "__main__":
    main()
