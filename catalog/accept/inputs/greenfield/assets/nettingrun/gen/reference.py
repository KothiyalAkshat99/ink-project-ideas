#!/usr/bin/env python3
"""Independent reference readers for nettingrun (QA side only): parse every statement file of a month in its own
format (camt.053 .02/.08, MT940, BAI2), check balances, and assert line counts / closing balances / the planted
balance mismatch equal truth/nettingrun.json.     python3 -I gen/reference.py"""
import json, re, sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S = ROOT / "samples"


def camt(path):
    root = ET.parse(path).getroot()
    ns = {"c": root.tag[1:].split("}")[0]}
    st = root.find(".//c:Stmt", ns)
    acct = st.find("c:Acct/c:Id/c:IBAN", ns)
    acct = acct.text if acct is not None else st.find("c:Acct/c:Id/c:Othr/c:Id", ns).text
    bal = {}
    for b in st.findall("c:Bal", ns):
        v = Decimal(b.find("c:Amt", ns).text) * (1 if b.find("c:CdtDbtInd", ns).text == "CRDT" else -1)
        bal[b.find("c:Tp/c:CdOrPrtry/c:Cd", ns).text] = v
    lines = []
    for n in st.findall("c:Ntry", ns):
        v = Decimal(n.find("c:Amt", ns).text) * (1 if n.find("c:CdtDbtInd", ns).text == "CRDT" else -1)
        lines.append(v)
    pg = root.find(".//c:MsgPgntn", ns)
    return acct, bal, lines, (pg is not None and pg.find("c:LastPgInd", ns).text == "false")


def mt940(path):
    text = path.read_text().replace("\r\n", "\n")
    out = []
    for blk in text.split("\n-\n"):
        if ":20:" not in blk:
            continue
        acct = re.search(r":25:(\S+)", blk).group(1)
        amt = lambda s: Decimal(s.replace(",", ".").rstrip("."))   # noqa: E731
        o = re.search(r":60F:([CD])\d{6}[A-Z]{3}([\d,]+)", blk)
        c = re.search(r":62F:([CD])\d{6}[A-Z]{3}([\d,]+)", blk)
        lines = []
        for m in re.finditer(r":61:\d{6}(?:\d{4})?(RC|RD|C|D)([\d,]+)N", blk):
            sign = -1 if m.group(1) in ("D", "RC") else 1
            lines.append(sign * amt(m.group(2)))
        out.append((acct, {"OPBD": amt(o.group(2)) * (1 if o.group(1) == "C" else -1),
                           "CLBD": amt(c.group(2)) * (1 if c.group(1) == "C" else -1)}, lines))
    return out


def bai2(path):
    recs = [r.rstrip("/") for r in path.read_text().splitlines()]
    acct, bal, lines = None, {}, []
    ctl = 0
    for r in recs:
        f = r.split(",")
        if f[0] == "03":
            acct = f[1]
            # 010 opening ledger, 015 closing ledger (signed cents)
            for i in range(3, len(f) - 3, 4):
                if f[i] in ("010", "015"):
                    bal["OPBD" if f[i] == "010" else "CLBD"] = Decimal(f[i + 1]) / 100
                if f[i].isdigit() and f[i + 1].lstrip("-").isdigit():
                    ctl += int(f[i + 1])
        elif f[0] == "16":
            v = Decimal(f[2]) / 100
            ctl += int(f[2])
            lines.append(v if f[1] < "400" else -v)
        elif f[0] == "49":
            assert int(f[1]) == ctl, f"{path.name}: control total {f[1]} != {ctl}"
    return acct, bal, lines


def month(folder):
    acc = defaultdict(lambda: {"lines": 0, "days": []})
    for p in sorted((S / folder).iterdir()):
        code = p.name[:4]
        if p.suffix == ".xml":
            a, bal, lines, more = camt(p)
            acc[code]["days"].append((p.name, bal, lines))
            acc[code]["lines"] += len(lines)
        elif p.suffix == ".sta":
            for a, bal, lines in mt940(p):
                acc[code]["days"].append((p.name, bal, lines))
                acc[code]["lines"] += len(lines)
        elif p.suffix == ".bai":
            a, bal, lines = bai2(p)
            acc[code]["days"].append((p.name, bal, lines))
            acc[code]["lines"] += len(lines)
    return acc


def main():
    t = json.loads((ROOT / "truth/nettingrun.json").read_text())
    fails = []
    acc = month("statements/2025-03")
    mism = []
    for code, a in acc.items():
        want = t["s1_s2"]["accounts"][code]
        if a["lines"] != want["lines"]:
            fails.append(f"{code} lines {a['lines']} != {want['lines']}")
        # merge split pages, then check each statement
        days, pend = [], None
        for name, bal, lines in a["days"]:
            if "_p1" in name:
                pend = (name, bal, lines)
                continue
            if "_p2" in name:
                bal = {**pend[1], **bal}
                lines = pend[2] + lines
            days.append((name, bal, lines))
        for name, bal, lines in days:
            if bal["OPBD"] + sum(lines, Decimal(0)) != bal["CLBD"]:
                mism.append(name)
        last = days[-1][1]["CLBD"]
        if str(last) != want["closing"] and f"{last:.2f}" != want["closing"]:
            fails.append(f"{code} closing {last} != {want['closing']}")
        for (n1, b1, _), (n2, b2, _) in zip(days, days[1:]):
            if b1["CLBD"] != b2["OPBD"]:
                fails.append(f"{code} continuity {n1} -> {n2}")
    if mism != [m["file"] for m in t["s1_s2"]["balance_mismatch"]]:
        fails.append(f"mismatch {mism}")
    arch = defaultdict(int)
    for m in ("2025-01", "2025-02"):
        for code, a in month(f"statements/archive/bai2/{m}").items():
            arch[code] += a["lines"]
    if sum(arch.values()) != t["s9"]["archive_total_lines"]:
        fails.append(f"archive lines {sum(arch.values())}")
    jul = month("statements/2025-07")
    for code in ("CH01", "NL01"):
        if jul[code]["lines"] != t["s10"][code.lower() + "_lines"]:
            fails.append(f"july {code} {jul[code]['lines']}")
    if fails:
        print("\n".join(fails))
        sys.exit(1)
    print("reference readers agree with truth (March all formats, BAI2 archive, July camt .02/.08)")


if __name__ == "__main__":
    main()
