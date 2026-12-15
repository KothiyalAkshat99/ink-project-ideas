#!/usr/bin/env python3
"""Derive check-ready truth files from truth/*.json and the generated samples (stdlib only, deterministic).

The hidden checks compare product text with these files:
  truth/check/<pair>_old.txt / _new.txt  non-empty paragraph texts, one per line (plain-paragraph pairs only)
  truth/check/diff.json                  per pair: texts only on the old side / only on the new side
  truth/check/styles_lease.xml           word/styles.xml of the s1 lease drafts (untouched parts must stay byte-identical)

Usage: python3 -I gen/derive_check_truth.py --assets .   (run after gen_redline.py, incl. --big 200)
"""
import argparse
import json
import os
import zipfile


def load(assets, name):
    with open(os.path.join(assets, "truth", name), encoding="utf-8") as f:
        return json.load(f)


def only(a, b):
    """texts of a that are not equal to, nor a substring of, any text of b (non-empty, order kept, unique)"""
    out = []
    for x in a:
        x = x.strip()
        if x and x not in out and not any(x in y for y in b):
            out.append(x)
    return out


def write_lines(path, items):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for x in items:
            for ln in x.split("\n"):
                if ln.strip():
                    f.write(ln.strip() + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", default=".")
    a = ap.parse_args()
    out = os.path.join(a.assets, "truth", "check")
    os.makedirs(out, exist_ok=True)
    pairs = {}   # name -> (old, new)
    s1 = load(a.assets, "truth_s1.json")
    for k, v in s1.items():
        pairs[k] = (v["old"], v["new"])
    sp = load(a.assets, "truth_s1_enrich.json")["lease_special"]
    pairs["lease_special"] = (sp["old"], sp["new"])
    s2 = load(a.assets, "truth_s2.json")
    pairs["spa_v3_v4"] = (s2["old"], s2["new"])
    e2 = load(a.assets, "truth_s2_enrich.json")["v4A_v5"]
    pairs["spa_v4A_v5"] = (e2["old"], e2["new"])
    for k, v in load(a.assets, "truth_s3.json").items():
        pairs[k] = (v["old"], v["new"])
    for k in ("dist_total", "dist_reorder", "dist_emptyrow"):
        v = load(a.assets, "truth_s3_enrich.json")[k]
        pairs[k] = (v["old"], v["new"])
    for k, v in load(a.assets, "truth_s4.json").items():
        pairs[k] = (v["old"], v["new"])
    for k in ("spa_firm2", "spa_link"):
        v = load(a.assets, "truth_s4_enrich.json")[k]
        pairs[k] = (v["old"], v["new"])
    for k, v in load(a.assets, "truth_s5.json").items():
        pairs[k] = (v["old"], v["new"])
    for k in ("spa_moved_edit", "spa_swap", "lease_cellmove"):
        v = load(a.assets, "truth_s5_enrich.json")[k]
        pairs[k] = (v["old"], v["new"])
    for k, v in load(a.assets, "truth_s6.json").items():
        pairs[k] = (v["old"], v["new"])
    e6 = load(a.assets, "truth_s6_enrich.json")
    for k in ("legal_xref", "lists"):
        pairs[k] = (e6[k]["old"], e6[k]["new"])
    for k, v in load(a.assets, "truth_s7.json").items():
        pairs[k + "_accepted"] = (v["ours"], v["theirs_accepted"])
        pairs[k + "_rejected"] = (v["ours"], v["theirs_rejected"])
    for k, v in load(a.assets, "truth_s8.json").items():
        pairs[k] = (v["old"], v["new"])
    for k in ("spa_defs_en", "spa_defs_lint"):
        v = load(a.assets, "truth_s8_enrich.json")[k]
        pairs[k] = (v["old"], v["new"])
    mp = load(a.assets, "truth_s9_enrich.json")["minimal_pair"]
    pairs["minimal"] = (mp["old"], mp["new"])
    big = os.path.join(a.assets, "truth", "truth_s9_big.json")
    if os.path.exists(big):
        b = load(a.assets, "truth_s9_big.json")
        pairs["big"] = (b["old"], b["new"])
    diff = {k: {"old_only": only(o, n), "new_only": only(n, o)} for k, (o, n) in sorted(pairs.items())}
    with open(os.path.join(out, "diff.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(diff, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    # whole-document line files for plain-paragraph pairs (no tables, no field results in the body)
    for k in ("lease_local2", "lease_rent", "lease_deposit", "lease_city", "lease_delete", "lease_empty",
              "lease_special", "spa_v3_v4", "spa_v4A_v5", "minimal", "big"):
        if k in pairs:
            write_lines(os.path.join(out, f"{k}_old.txt"), pairs[k][0])
            write_lines(os.path.join(out, f"{k}_new.txt"), pairs[k][1])
    with zipfile.ZipFile(os.path.join(a.assets, "samples", "docs", "s1", "lease_local2_v1.docx")) as z:
        with open(os.path.join(out, "styles_lease.xml"), "wb") as f:
            f.write(z.read("word/styles.xml"))


if __name__ == "__main__":
    main()
