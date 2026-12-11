#!/usr/bin/env python3
"""s2 L turn (green-field fork, 2026-12-11): the county's "whole region" file, made by re-numbering both exports.

    python3 -I gen/make_region.py --donnees samples/bibliotheque/donnees --out samples/bibliotheque/donnees/export_region.mrc

Reads export_marc21.mrc and export_unimarc.mrc, keeps every record that ends with a record terminator (the truncated
last county record is dropped), and writes 12 copies of each (≈ 39,600 records, ≈ 16 MB) in which only the 001
control number differs: the character 7 places from its end (always '0' in both exports) becomes 0-9, A, B. Leader,
directory and lengths stay valid because the 001 length does not change. Deterministic, no randomness.
Not committed (> 5 MB); the sha256 is in MANIFEST.json.
"""
import argparse, os

MARK = "0123456789AB"


def recs(path):
    data = open(path, "rb").read()
    parts = data.split(b"\x1d")
    return [p + b"\x1d" for p in parts[:-1]]          # the tail after the last terminator is a cut-off record


def renumber(rec, k):
    base = int(rec[12:17])
    d = 24
    while rec[d:d + 1] != b"\x1e":
        tag, ln, off = rec[d:d + 3], int(rec[d + 3:d + 7]), int(rec[d + 7:d + 12])
        if tag == b"001":
            s = base + off
            cn = rec[s:s + ln - 1]
            i = len(cn) - 7
            assert cn[i:i + 1] == b"0", cn
            cn = cn[:i] + MARK[k].encode() + cn[i + 1:]
            return rec[:s] + cn + rec[s + ln - 1:]
        d += 12
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--donnees", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    src = recs(os.path.join(a.donnees, "export_marc21.mrc")) + recs(os.path.join(a.donnees, "export_unimarc.mrc"))
    n = 0
    with open(a.out, "wb") as fh:
        for k in range(len(MARK)):
            for r in src:
                fh.write(renumber(r, k))
                n += 1
    print("region records", n)


if __name__ == "__main__":
    main()
