#!/usr/bin/env python3
"""Simulated GenBank-style downloads for treebuild (own work, deterministic, stdlib only).

usage: python3 -I gen/sim_genbank.py --out samples/genbank [--seed 61]

Writes the four files of Tomás's genbank/ folder in NCBI FASTA style (70 columns, NCBI-like titles):
  eupsophus_coi.fasta   175 COI partial cds (11 Eupsophus taxa, ragged lengths 571-658, a few IUPAC codes, 1-base slips)
  batrachyla_coi.fasta  137 COI partial cds (2 Batrachyla species, mostly 594 bp, N runs and IUPAC codes)
  eupsophus_cytb.fasta   60 cyt b partial cds (first 4 flagged UNVERIFIED_CONTAM and drawn from a foreign
                        lineage; one 933 bp voucher record; 611 bp isolates; reading frames vary by record)
  telmatobufo_coi.fasta  1 Telmatobufo COI region, the outgroup (about 79 % identity to Eupsophus COI)

Nothing is downloaded: sequences evolve on a fixed genus/species tree from a random protein-coding ancestor under
the vertebrate mitochondrial code (table 2) with codon-position rates and transition bias; substitutions that
would create a stop codon in frame are rejected, so every record has exactly one stop-free frame. Accessions
(QV/QW/QX/QY/QZ + 6 digits) and isolate/voucher codes are invented.
"""
import argparse
import os
import random

BASES = "TCAG"
AAS = "FFLLSSSSYY**CCWWLLLLPPPPHHQQRRRRIIMMTTTTNNKKSS**VVVVAAAADDEEGGGG"   # table 2 (AGA/AGG stop, TGA W, ATA M)
CODE = {a + b + c: AAS[16 * i + 4 * j + k] for i, a in enumerate(BASES) for j, b in enumerate(BASES)
        for k, c in enumerate(BASES)}
STOPS = {c for c, a in CODE.items() if a == "*"}
PI = {"A": 0.27, "C": 0.27, "G": 0.16, "T": 0.30}
TS = {"A": "G", "G": "A", "C": "T", "T": "C"}
POS_RATE = (0.30, 0.12, 2.58)          # relative rates of codon positions 1, 2, 3 (mean 1)
KAPPA = 8.0

EUP_COI = [("vertebralis", 3), ("insularis", 6), ("migueli", 7), ("altor", 5), ("sp.", 20), ("septentrionalis", 11),
           ("nahuelbutensis", 10), ("contulmoensis", 7), ("roseus", 51), ("calcaratus", 54), ("emiliopugini", 1)]
BAT_COI = [("leptopus", 129), ("taeniata", 8)]
EUP_CYTB = [("insularis", 6), ("vertebralis", 4), ("calcaratus", 1), ("nahuelbutensis", 10), ("emiliopugini", 3),
            ("migueli", 7), ("altor", 7), ("septentrionalis", 12), ("contulmoensis", 3), ("roseus", 3), ("sp.", 4)]


def rand_cds(rng, ncod):
    sense = [c for c in CODE if c not in STOPS]
    w = [PI[c[0]] * PI[c[1]] * PI[c[2]] for c in sense]
    return "".join(rng.choices(sense, w, k=ncod))


def mutate(rng, seq, d):
    """About d substitutions per site (Poisson-ish count), codon-position rates, ts/tv bias, no new stops."""
    s = list(seq)
    L = len(s)
    n = sum(1 for _ in range(L) if rng.random() < min(d, 0.95)) if d < 0.05 else int(round(rng.gauss(d * L, (d * L) ** 0.5)))
    weights = [POS_RATE[i % 3] for i in range(L)]
    done = 0
    while done < max(n, 0):
        i = rng.choices(range(L), weights)[0]
        b = s[i]
        if rng.random() < KAPPA / (KAPPA + 2):
            nb = TS[b]
        else:
            nb = rng.choice([x for x in "ACGT" if x != b and x != TS[b]])
        c0 = i - i % 3
        cod = "".join(s[c0:c0 + 3])
        cod = cod[:i % 3] + nb + cod[i % 3 + 1:]
        if cod in STOPS:
            continue
        s[i] = nb
        done += 1
    return "".join(s)


def ident(a, b):
    return sum(x == y for x, y in zip(a, b)) / min(len(a), len(b))


def wfasta(path, recs):
    with open(path, "w", newline="\n") as f:
        for k, v in recs:
            f.write(">" + k + "\n")
            for i in range(0, len(v), 70):
                f.write(v[i:i + 70] + "\n")


def code_for(rng, genus, sp):
    loc = "".join(rng.choice("ABCDEFGHILMNOPRSTUV") for _ in range(2))
    return f"{genus[0]}{sp[0].upper() if sp != 'sp.' else 'X'}{loc}{rng.randint(100, 1399)}"


def sprinkle(rng, s, n, codes):
    s = list(s)
    for _ in range(n):
        i = rng.randrange(20, len(s) - 20)
        s[i] = rng.choice(codes)
    return "".join(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples/genbank")
    ap.add_argument("--seed", type=int, default=61)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    os.makedirs(a.out, exist_ok=True)

    # --- COI: 517 codons; family ancestor -> genera -> species -> individuals
    coi_root = rand_cds(rng, 517)
    eup = mutate(rng, coi_root, 0.10)
    bat = mutate(rng, coi_root, 0.12)
    tel = mutate(rng, coi_root, 0.16)
    eup_sp = {sp: mutate(rng, eup, rng.uniform(0.035, 0.07)) for sp, _ in EUP_COI}
    bat_sp = {sp: mutate(rng, bat, rng.uniform(0.03, 0.05)) for sp, _ in BAT_COI}

    acc = [182000]

    def next_acc(prefix):
        acc[0] -= rng.randint(1, 3)
        return f"{prefix}{acc[0]:06d}.1"

    title = "cytochrome oxidase subunit I (COI) gene, partial cds; mitochondrial"
    recs = []
    lens = [648] * 103 + [583] * 41 + [658] * 28 + [572] * 3
    rng.shuffle(lens)
    order = [sp for sp, n in EUP_COI for _ in range(n)]
    rng.shuffle(order)
    for n, (sp, L) in enumerate(zip(order, lens)):
        ind = mutate(rng, eup_sp[sp], 0.006)
        st = 40 + rng.randint(0, 12)
        s = ind[st:st + L]
        if n % 29 == 5:
            s = sprinkle(rng, s, 1, "RYW")
        if n % 31 == 9:                 # a sequencing slip: one base lost (breaks the codon frame)
            s = s[:300] + s[301:]
        kind = "voucher" if rng.random() < 0.13 else "isolate"
        name = f"Eupsophus {sp}" + (" TBC-2024" if sp == "sp." else "")
        recs.append((f"{next_acc('QX')} {name} {kind} {code_for(rng, 'Eupsophus', sp)} {title}", s))
    wfasta(os.path.join(a.out, "eupsophus_coi.fasta"), recs)

    acc[0] = 509000
    recs = []
    order = [sp for sp, n in BAT_COI for _ in range(n)]
    rng.shuffle(order)
    for n, sp in enumerate(order):
        ind = mutate(rng, bat_sp[sp], 0.005)
        L = 645 if n == 40 else 605 if n == 90 else 594
        st = 52 + rng.randint(0, 4)
        s = ind[st:st + L]
        if n % 23 == 7:
            i = rng.randrange(100, 500)
            s = s[:i] + "N" * 3 + s[i + 3:]
        if n % 45 == 11:
            s = sprinkle(rng, s, 1, "RYW")
        if n % 37 == 20:
            s = s[:250] + s[251:]
        kind = "voucher" if n in (3, 77) else "isolate"
        recs.append((f"{next_acc('QY')} Batrachyla {sp} {kind} {code_for(rng, 'Batrachyla', sp)} {title}", s))
    wfasta(os.path.join(a.out, "batrachyla_coi.fasta"), recs)

    # outgroup: one 648 bp COI region at ~79 % identity to an Eupsophus record
    ref_e = mutate(rng, eup_sp["roseus"], 0.006)[46:46 + 648]
    t = tel[46:46 + 648]
    while ident(t, ref_e) > 0.80:
        t = mutate(rng, t, 0.01)
    wfasta(os.path.join(a.out, "telmatobufo_coi.fasta"),
           [("QV000417.1:5466-6113 Telmatobufo venustus COI region (extracted from complete mitochondrial genome, "
             "strand +)", t)])

    # --- cyt b: 380 codons; contaminants from a foreign lineage
    cyt_root = rand_cds(rng, 380)
    cyt_eup = mutate(rng, cyt_root, 0.08)
    cyt_sp = {sp: mutate(rng, cyt_eup, rng.uniform(0.04, 0.08)) for sp, _ in EUP_CYTB}
    foreign = mutate(rng, cyt_root, 0.6)
    ctitle = "cytochrome b (cytb) gene, partial cds; mitochondrial"

    def window(seq, L, frame):
        """L bases whose reading frame starts at 0-based offset `frame`; retry starts until one frame is stop-free."""
        for tries in range(200):
            st = 3 * rng.randint(4, (len(seq) - L - 6) // 3) - frame if L < len(seq) - 30 else 3 - frame
            st = max(st, 0)
            s = seq[st:st + L]
            free = [f for f in range(3) if not any(CODE.get(s[j:j + 3], "X") == "*"
                                                     for j in range(f, len(s) - 5, 3))]
            if free == [frame]:
                return s
        raise SystemExit("no window with a single stop-free frame")

    recs = []
    acc[0] = 389151
    for sp, L in (("insularis", 296), ("vertebralis", 296), ("calcaratus", 296), ("nahuelbutensis", 290)):
        acc[0] -= 2
        s = window(mutate(rng, foreign, 0.01), L, rng.randint(0, 2))
        recs.append((f"QW{acc[0]:06d}.1 UNVERIFIED_CONTAM: Eupsophus {sp} {ctitle}", s))
    long_seq = mutate(rng, cyt_sp["emiliopugini"], 0.005)
    recs.append((f"QZ378965.1 Eupsophus emiliopugini voucher {code_for(rng, 'Eupsophus', 'emiliopugini')} {ctitle}",
                 window(long_seq, 933, 1)))
    block = [("vertebralis", 2), ("emiliopugini", 2), ("insularis", 2), ("migueli", 2), ("altor", 2),
             ("septentrionalis", 2), ("nahuelbutensis", 2), ("contulmoensis", 2), ("roseus", 3), ("vertebralis", 1)]
    num = 301155
    k = 0
    for sp, n in block:
        for _ in range(n):
            frame = 2 if k == 5 else rng.randint(0, 2)      # k == 5 is the in-frame reference record QZ301150.1
            s = window(mutate(rng, cyt_sp[sp], 0.006), 611, frame)
            if k in (3, 12):
                i = rng.randrange(60, 540)
                s = s[:i] + "N" + s[i + 1:]
            if k == 16:
                s = sprinkle(rng, s, 2, "KM")
            pre = "QZ" if k < 19 else "QX"
            this = num if k < 19 else 180950
            recs.append((f"{pre}{this:06d}.1 Eupsophus {sp} isolate {code_for(rng, 'Eupsophus', sp)} {ctitle}", s))
            num -= 1
            k += 1
    assert len(recs) == 25 and recs[10][0].startswith("QZ301150.1"), [r[0][:12] for r in recs]
    rest = [("insularis", 4), ("vertebralis", 1), ("nahuelbutensis", 8), ("emiliopugini", 0), ("migueli", 5),
            ("altor", 5), ("septentrionalis", 7), ("contulmoensis", 1), ("sp.", 4)]
    acc[0] = 180990
    for sp, n in rest:
        for _ in range(n):
            s = window(mutate(rng, cyt_sp[sp], 0.006), 611, rng.randint(0, 2))
            if rng.random() < 0.12:
                i = rng.randrange(60, 540)
                s = s[:i] + "NN" + s[i + 2:]
            name = f"Eupsophus {sp}" + (" TBC-2024" if sp == "sp." else "")
            recs.append((f"{next_acc('QX')} {name} isolate {code_for(rng, 'Eupsophus', sp)} {ctitle}", s))
    assert len(recs) == 60, len(recs)
    wfasta(os.path.join(a.out, "eupsophus_cytb.fasta"), recs)
    print("wrote", a.out, "telmatobufo identity %.3f" % ident(t, ref_e))


if __name__ == "__main__":
    main()
