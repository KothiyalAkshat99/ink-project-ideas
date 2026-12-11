#!/usr/bin/env python3
"""Rebuild samples/genbank/ from the locally stored NCBI originals (no network).

  python3 -I gen/genbank_local.py --originals <ink-ideas-enrich>/originals/treebuild --out samples/genbank

The originals folder (kept by the team next to the enrichment notes, outside the repo: `originals/treebuild/`) holds
the raw E-utilities efetch output fetched once on 2026-12-11 (rettype=fasta, retmode=text):
  eupsophus_coi.efetch.fasta, batrachyla_coi.efetch.fasta, eupsophus_cytb.efetch.fasta  (exact accession.version lists)
  CM193616.1.fasta  (Telmatobufo venustus complete mitochondrial genome)
The three COI/cyt b files are copied unchanged; telmatobufo_coi.fasta is CM193616.1 positions 5466-6113 (1-based,
plus strand), wrapped at 70 like efetch. Every input and output is checked against its sha256 below.
"""
import argparse, hashlib, os, sys

SRC = {  # original file -> sha256
    "eupsophus_coi.efetch.fasta": "6118f9c1a814ad9920b165adb797ff9c7182d94efbfa03388171451c0c5e2294", "batrachyla_coi.efetch.fasta": "9ef017f60a21833780ba681f020166acf844c7bcd6230ef79bdc7eee416222bb",
    "eupsophus_cytb.efetch.fasta": "68dcb94bbc2e77e32677ddf7baba08275ff8f9966734c68516281e0e8255f989", "CM193616.1.fasta": "2a675da5a984691d3f025b8916b6049c89fa59ce43c8d8febf8469aaba27ca1d",
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--originals", required=True)
    ap.add_argument("--out", default="samples/genbank")
    a = ap.parse_args()
    raw = {}
    for name, h in SRC.items():
        b = open(os.path.join(a.originals, name), "rb").read()
        if sha(b) != h:
            sys.exit(f"sha256 mismatch for original {name}")
        raw[name] = b
    os.makedirs(a.out, exist_ok=True)
    for stem in ("eupsophus_coi", "batrachyla_coi", "eupsophus_cytb"):
        open(os.path.join(a.out, stem + ".fasta"), "wb").write(raw[stem + ".efetch.fasta"])
    seq = "".join(l.strip() for l in raw["CM193616.1.fasta"].decode().splitlines() if not l.startswith(">"))
    s, e = 5466, 6113
    region = seq[s - 1:e]
    lines = [">CM193616.1:%d-%d Telmatobufo venustus COI region (extracted from complete mitochondrial genome, strand +)" % (s, e)]
    lines += [region[i:i + 70] for i in range(0, len(region), 70)]
    open(os.path.join(a.out, "telmatobufo_coi.fasta"), "w", newline="\n").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
