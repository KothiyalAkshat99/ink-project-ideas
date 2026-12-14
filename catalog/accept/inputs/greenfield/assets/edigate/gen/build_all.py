#!/usr/bin/env python3
"""Build every edigate fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

    python3 -I gen/build_all.py

Real: UN/EDIFACT directory definitions D96A, D01B, D16B and service segments (syntax 3 and 4), as XML from
php-edifact/edifact-mapping (gen/src/, LGPL-3.0; content from the UNECE directories). Everything else is synthetic:
the forwarder, its partners, their guides (in the persona's own YAML layout) and every interchange.
"""
import sys
sys.dont_write_bytecode = True
import json, random, shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import edi  # noqa: E402

ROOT = HERE.parent
SRC, S, T, C = HERE / "src", ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
TRUTH = {}
US = "NORVALFWD"          # the forwarder's interchange id (fictional)


def w(rel, text, base=S, enc="ascii"):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text.encode(enc))


def esc(v, rel="?", specials="?:+'"):
    return "".join(rel + ch if ch in specials else ch for ch in v)


def seg(tag, *elements):
    """elements: str or list of str (components)."""
    return [tag] + [[e] if isinstance(e, str) else list(e) for e in elements]


def ser(segments, una=False, nl=False, seps=(":", "+", ".", "?", "'")):
    comp, elem, dec, rel, term = seps
    out = []
    for s in segments:
        els = [elem.join([s[0]] + [comp.join(esc(c, rel, rel + comp + elem + term) for c in e) for e in s[1:]])]
        txt = els[0]
        while txt.endswith(elem) or txt.endswith(comp):
            txt = txt[:-1]
        out.append(txt + term)
    head = f"UNA{comp}{elem}{dec}{rel} {term}" if una else ""
    return head + ("\n" if nl and head else "") + ("\n" if nl else "").join(out) + ("\n" if nl else "")


# ------------------------------------------------------------------------------------------------ message builders
PORTS = ["NLRTM", "DEHAM", "BEANR", "GBFXT", "PLGDN", "SEGOT", "ESVLC", "ITGOA", "FRLEH", "DKAAR"]
GOODS = ["MACHINE PARTS", "FURNITURE FLAT PACKED", "CERAMIC TILES", "AUTO SPARES", "PAPER REELS", "BICYCLE FRAMES", "TEXTILES",
         "CANNED TOMATOES", "PUMP HOUSINGS", "LAMINATE FLOORING"]


class Gen:
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.n = 0

    def ref(self, p):
        self.n += 1
        return f"{p}{self.n:06d}"

    def date(self, day):
        return f"2025{day[4:6]}{day[6:8]}{self.r.randrange(6, 20):02d}{self.r.choice(['00', '15', '30', '45'])}"

    def cont(self):
        owner = self.r.choice(["MSKU", "TGHU", "CMAU", "HLXU", "OOLU"])
        return owner + f"{self.r.randrange(1000000, 9999999)}"

    def iftsta(self, ref, ver, day, n_events=2, free_text=None, codes=("21", "24", "25", "26")):
        r = self.r
        s = [seg("UNH", ref, ["IFTSTA", "D", ver, "UN"]), seg("BGM", "23", self.ref("ST"), "9"),
             seg("DTM", ["137", self.date(day), "203"]),
             seg("NAD", "CA", ["CARRIER", "", "87"] if False else ["CARRIER"]), ]
        if free_text and ver == "16B":
            s.append(seg("FTX", "AAI", "", "", [free_text]))
        s.append(seg("CNI", "1", [self.ref("BL")]))
        for _ in range(n_events):
            s.append(seg("STS", "1", r.choice(list(codes))))
            s.append(seg("RFF", ["BM", self.ref("MBL")]))
            s.append(seg("DTM", ["334", self.date(day), "203"]))
            if free_text and ver != "16B":
                s.append(seg("FTX", "AAI", "", "", [free_text]))
            if ver == "01B":
                s.append(seg("NAD", "CZ", [self.ref("C")]))
            s.append(seg("LOC", "11", [r.choice(PORTS), "139", "6"]))
            if ver == "96A":
                pass
        s.append(seg("UNT", str(len(s) + 1), ref))
        return s

    def iftmin(self, ref, ver, day, n_goods=2, free_text=None):
        r = self.r
        s = [seg("UNH", ref, ["IFTMIN", "D", ver, "UN"]), seg("BGM", "610", self.ref("BK"), "9"),
             seg("DTM", ["137", self.date(day), "203"]), seg("TSR", ["30"], ["2"])]
        if free_text:
            s.append(seg("FTX", "AAI", "", "", [free_text]))
        s.append(seg("CNT", ["7", f"{r.randrange(500, 24000)}.{r.randrange(0, 10)}", "KGM"]))
        s.append(seg("RFF", ["CU", self.ref("CU")]))
        s.append(seg("TDT", "20", f"{r.randrange(100, 999)}E", "1", "", ["NORDLINE", "172", "20"]))
        s.append(seg("LOC", "9", [r.choice(PORTS), "139", "6"]))
        s.append(seg("LOC", "11", [r.choice(PORTS), "139", "6"]))
        s.append(seg("NAD", "CZ", [self.ref("SH"), "", "87"]))
        s.append(seg("NAD", "CN", [self.ref("CN"), "", "87"]))
        s.append(seg("NAD", "FW", [US, "", "87"]))
        for k in range(n_goods):
            s.append(seg("GID", str(k + 1), [str(r.randrange(1, 60)), "CT"]))
            s.append(seg("FTX", "AAA", "", "", [r.choice(GOODS)]))
            s.append(seg("MEA", "WT", "G", ["KGM", f"{r.randrange(100, 9000)}"]))
        s.append(seg("EQD", "CN", [self.cont()], ["22G1", "102", "5"]))
        s.append(seg("UNT", str(len(s) + 1), ref))
        return s

    def desadv(self, ref, ver, day, n_lines=3):
        r = self.r
        s = [seg("UNH", ref, ["DESADV", "D", ver, "UN"]), seg("BGM", "351", self.ref("DA"), "9"),
             seg("DTM", ["137", self.date(day), "203"]), seg("DTM", ["11", self.date(day), "203"]),
             seg("RFF", ["ON", self.ref("PO")]), seg("NAD", "SU", [self.ref("SU"), "", "9"]), seg("NAD", "BY", [self.ref("BY"), "", "9"]),
             seg("NAD", "DP", [self.ref("DP"), "", "9"]), seg("CPS", "1")]
        for k in range(n_lines):
            s.append(seg("LIN", str(k + 1), "", [f"{r.randrange(10 ** 12, 10 ** 13)}", "SRV"]))
            s.append(seg("QTY", ["12", str(r.randrange(1, 400)), "PCE"]))
        s.append(seg("CNT", ["2", str(n_lines)]))
        s.append(seg("UNT", str(len(s) + 1), ref))
        return s


def interchange(sender, recipient, ref, msgs, syntax="UNOA:3", day="20250303", una=False, nl=False, seps=(":", "+", ".", "?", "'")):
    sy, sv = syntax.split(":")
    s = [seg("UNB", [sy, sv], [sender, "ZZZ"], [recipient, "ZZZ"], [day[2:], "0915"], ref)]
    for m in msgs:
        s += m
    s.append(seg("UNZ", str(len(msgs)), ref))
    return ser(s, una=una, nl=nl, seps=seps)


# ------------------------------------------------------------------------------------------------ guides
def guide_yaml(g):
    lines = [f"# Partner guide, transcribed by me from the partner's PDF ({g['source']})",
             f"partner: {g['partner']}", f"name: {g['name']}", f"message: {g['message']}", f"directory: {g['directory']}",
             f"syntax: {g['syntax']}", f"guide_version: {g['version']}", "rules:"]
    for r in g["rules"]:
        lines.append(f"  - id: {r['id']}")
        lines.append(f"    segment: {r['segment']}")
        for k in ("qualifier", "element", "min", "max", "mandatory", "not_used", "max_length"):
            if k in r:
                v = r[k]
                lines.append(f"    {k}: {str(v).lower() if isinstance(v, bool) else v}")
        if "codes" in r:
            lines.append(f"    codes: [{', '.join(r['codes'])}]")
        if "note" in r:
            lines.append(f"    note: \"{r['note']}\"")
    return "\n".join(lines) + "\n"


def resolve(d, g):
    """Guide element names (C506.1154 / 3035) to positions for the reference validator."""
    out = dict(g, rules=[])
    for r in g["rules"]:
        r2 = dict(r)
        for key in ("element", "qualifier"):
            if key in r:
                name, _, val = r[key].partition("=")
                sd = list(d.segs[r["segment"]])
                comp, _, sub = name.partition(".")
                k = next(i for i, e in enumerate(sd) if e.get("id") == comp)
                pos = str(k + 1)
                if sub:
                    j = next(i for i, e in enumerate(list(sd[k])) if e.get("id") == sub)
                    pos += f":{j + 1}"
                r2[key] = pos + (f"={val}" if val else "")
        out["rules"].append(r2)
    return out


# ------------------------------------------------------------------------------------------------ main
def main():
    for p in (S, T, C):
        shutil.rmtree(p, ignore_errors=True)
    for v in ("D96A", "D01B", "D16B", "Service_V3", "Service_V4"):
        for f in sorted((SRC / v).glob("*.xml")):
            shutil.copy(f, (S / "directories" / v.replace("Service_", "service_")).mkdir(parents=True, exist_ok=True) or
                        S / "directories" / v.replace("Service_", "service_") / f.name)
    shutil.copy(SRC / "LICENSE_edifact-mapping.txt", S / "directories" / "LICENSE_edifact-mapping.txt")
    dirs = {v[1:]: edi.Directory(SRC / v, v, SRC / ("Service_V4" if v == "D16B" else "Service_V3")) for v in ("D96A", "D01B", "D16B")}

    def check(text, guides=None, std=True):
        return edi.validate_interchange(text, dirs, guides, std)

    g = Gen(1)
    # ---------------- s1: one day of inbound interchanges, envelope problems planted
    day = "20250303"
    files, s1 = {}, {"envelope_bad": {}, "message_bad": {}, "good": []}
    partners_in = ["NORDLINE", "BALTICRO", "HANSEHAUL", "IBERCARGO", "ALPENTRANS", "DUNECARRY"]
    k = 0
    for pi, p in enumerate(partners_in):
        for n in range(5):
            k += 1
            ref = f"{p[:4]}{k:05d}"
            mk = [g.iftsta, g.iftmin, g.desadv][(pi + n) % 3]
            msgs = [mk(f"M{k:03d}{j}", "96A", day) for j in range(1 + n % 3)]
            text = interchange(p, US, ref, msgs, day=day, nl=(p == "HANSEHAUL"), una=(p == "BALTICRO"))
            files[f"{p}_{ref}.edi"] = text
    names = sorted(files)
    # plants: UNT count, UNZ count, UNT ref, missing UNZ, broken release char at end
    def plant(name, fn):
        files[name] = fn(files[name])
    plant(names[2], lambda t: t.replace("UNT+", "UNT+9", 1))                         # UNT count wrong (adds digit)
    plant(names[7], lambda t: t[:t.rindex("UNZ+")] + "UNZ+7" + t[t.rindex("UNZ+") + 5:])  # UNZ count wrong
    unt = files[names[11]].index("UNT+")
    end = files[names[11]].index("'", unt)
    files[names[11]] = files[names[11]][:unt] + files[names[11]][unt:end].rsplit("+", 1)[0] + "+X999" + files[names[11]][end:]
    plant(names[19], lambda t: t[:t.rindex("UNZ+")])                                 # missing UNZ
    for n, t in files.items():
        w(f"interchanges/inbound/{day}/{n}", t)
    for n in names:
        res = check(files[n], std=False)
        env = [e for e in res["envelope"]]
        bad = {r: [e for e in es if e[3] in ("segment-count", "reference-mismatch", "no-UNT")] for r, es in res["messages"].items()}
        bad = {r: es for r, es in bad.items() if es}
        if env:
            s1["envelope_bad"][n] = env
        if bad:
            s1["message_bad"][n] = {r: [list(e) for e in es] for r, es in bad.items()}
        if not env and not bad:
            s1["good"].append(n)
    s1["interchanges"] = len(names)
    s1["messages"] = sum(t.count("UNH+") for t in files.values())
    s1["segments"] = sum(len(edi.tokenize(t)[1]) for t in files.values())
    TRUTH["s1"] = s1
    w("broken_release.edi", files[names[0]][:-1] + "?", base=C)          # file ending in a release character

    # ---------------- s2: standard D96A validation of IFTMIN
    g2 = Gen(2)
    day2 = "20250304"
    iftmins = {}
    for k in range(12):
        ref = f"NORD{k + 100:05d}"
        iftmins[f"NORDLINE_{ref}.edi"] = [g2.iftmin(f"BK{k:03d}{j}", "96A", day2, n_goods=1 + j) for j in range(2)]
    nm = sorted(iftmins)
    # plants (one per interchange, first message)
    m = iftmins[nm[1]][0]
    del m[1]                                                                  # BGM missing
    m = iftmins[nm[3]][0]
    m[2:2] = [seg("DTM", [q, "202503041200", "203"]) for q in ("133", "132", "2", "17", "178", "11", "200", "234", "235")]  # DTM 10 > 9
    m = iftmins[nm[5]][0]
    m.insert(4, seg("XYZ", "1"))                                              # unknown segment
    m = iftmins[nm[6]][0]
    gi = next(i for i, s in enumerate(m) if s[0] == "FTX" and s[1] == ["AAA"])
    m[gi] = seg("FTX", "AAA", "", "", ["PREFABRICATED GREENHOUSE PANELS WITH ALUMINIUM FRAMES AND FIXINGS"])  # 4440 > 70? no: 66
    m[gi][4][0] = m[gi][4][0] + " AND GLAZING"                                # now 78 > 70
    m = iftmins[nm[8]][0]
    mi = next(i for i, s in enumerate(m) if s[0] == "MEA")
    m[mi][3][1] = "12O0"                                                      # letter O in a numeric
    m = iftmins[nm[10]][0]
    ni = next(i for i, s in enumerate(m) if s[0] == "NAD" and s[1] == ["CN"])
    m[ni][1] = ["XX"]                                                         # unknown party qualifier
    for msgs in iftmins.values():                                             # fix UNT counts after edits
        for mm in msgs:
            mm[-1][1] = [str(len(mm))]
    s2 = {"bad": {}, "good": []}
    for n in nm:
        text = interchange("NORDLINE", US, n.split("_")[1][:-4], iftmins[n], day=day2)
        w(f"interchanges/inbound/{day2}/{n}", text)
        res = check(text)
        errs = {r: [list(e) for e in es] for r, es in res["messages"].items() if es}
        if errs or res["envelope"]:
            s2["bad"][n] = errs
        else:
            s2["good"].append(n)
    TRUTH["s2"] = s2
    w("notes/coded_elements.txt", """Coded elements I check against the directory code lists (everything else coded is left to the partner guides):
1001  document name (BGM)
1225  message function (BGM)
2005  date/time qualifier (DTM)
2379  date/time format (DTM)
4451  text subject (FTX)
3035  party function (NAD)
3227  location function (LOC)
1153  reference qualifier (RFF)
6311  measurement purpose (MEA)
8051  transport stage (TDT)
8053  equipment qualifier (EQD)
6063  quantity qualifier (QTY)
""")

    # ---------------- s3: partner guides overlay
    guides_src = [
        {"partner": "NORDLINE", "name": "Nordline Shipping", "message": "IFTSTA", "directory": "D96A", "syntax": "UNOA:3", "version": "3.2",
         "source": "Nordline_IFTSTA_D96A_guide_v3.2.pdf", "rules": [
             {"id": "NRD-01", "segment": "STS", "element": "C555.9011", "codes": ["21", "24", "25", "26"], "note": "event codes we send"},
             {"id": "NRD-02", "segment": "RFF", "qualifier": "C506.1153=BM", "min": 1, "note": "master B/L always"},
             {"id": "NRD-03", "segment": "FTX", "not_used": True},
             {"id": "NRD-04", "segment": "LOC", "element": "C517.3225", "mandatory": True, "max_length": 5}]},
        {"partner": "NORDLINE", "name": "Nordline Shipping", "message": "IFTMIN", "directory": "D96A", "syntax": "UNOA:3", "version": "2.0",
         "source": "Nordline_IFTMIN_D96A_guide_v2.0.pdf", "rules": [
             {"id": "NRI-01", "segment": "NAD", "element": "3035", "codes": ["CZ", "CN", "FW", "N1"]},
             {"id": "NRI-02", "segment": "EQD", "max": 1},
             {"id": "NRI-03", "segment": "TSR", "element": "C536.4065", "codes": ["30"]},
             {"id": "NRI-04", "segment": "CNT", "element": "C270.6411", "mandatory": True}]},
        {"partner": "BALTICRO", "name": "Baltic Ro-Ro Lines", "message": "IFTSTA", "directory": "D96A", "syntax": "UNOA:3", "version": "1.4",
         "source": "BRL_status_messages_1.4.pdf", "rules": [
             {"id": "BRL-1", "segment": "DTM", "element": "C507.2379", "codes": ["203"]},
             {"id": "BRL-2", "segment": "CNI", "max": 1},
             {"id": "BRL-3", "segment": "LOC", "element": "3227", "codes": ["11"]}]},
        {"partner": "HANSEHAUL", "name": "Hanse Haulage", "message": "DESADV", "directory": "D96A", "syntax": "UNOA:3", "version": "1.0",
         "source": "HanseHaul_DESADV.pdf", "rules": [
             {"id": "HH-1", "segment": "NAD", "element": "C082.3055", "codes": ["9"]},
             {"id": "HH-2", "segment": "LIN", "max": 50},
             {"id": "HH-3", "segment": "QTY", "element": "C186.6411", "codes": ["PCE"]}]},
    ]
    gd = {(x["partner"], x["message"]): resolve(dirs["96A"], x) for x in guides_src}
    for x in guides_src:
        w(f"guides/{x['partner']}_{x['message']}_{x['directory']}_v{x['version']}.yaml", guide_yaml(x))
    g3 = Gen(3)
    day3 = "20250305"
    f3 = {}
    for k in range(10):
        f3[f"NORDLINE_NORD{k + 300:05d}.edi"] = ("NORDLINE", [g3.iftsta(f"ST{k:03d}{j}", "96A", day3) for j in range(2)])
    for k in range(6):
        f3[f"NORDLINE_NORD{k + 400:05d}.edi"] = ("NORDLINE", [g3.iftmin(f"BI{k:03d}", "96A", day3)])
    for k in range(6):
        f3[f"BALTICRO_BALT{k + 300:05d}.edi"] = ("BALTICRO", [g3.iftsta(f"BS{k:03d}", "96A", day3)])
    for k in range(6):
        f3[f"HANSEHAUL_HANS{k + 300:05d}.edi"] = ("HANSEHAUL", [g3.desadv(f"HD{k:03d}", "96A", day3)])
    n3 = sorted(f3)
    # guide plants
    def first(name, tag, pred=lambda s: True, j=0):
        msgs = f3[name][1]
        return msgs[j], next(i for i, s in enumerate(msgs[j]) if s[0] == tag and pred(s))
    m, i = first("NORDLINE_NORD00300.edi", "STS"); m[i][2] = ["73"]               # NRD-01 (code 73 not in guide v3.2)
    m, i = first("NORDLINE_NORD00301.edi", "RFF"); m[i][1][0] = "BN"              # NRD-02 (no BM reference)
    m, i = first("NORDLINE_NORD00302.edi", "STS", j=1)
    m.insert(i + 3, seg("FTX", "AAI", "", "", ["DELAYED AT GATE"]))               # NRD-03 (FTX not used)
    m, i = first("NORDLINE_NORD00303.edi", "LOC"); m[i][2][0] = "DEHAMX"          # NRD-04 length 6 (standard allows 25)
    m, i = first("NORDLINE_NORD00305.edi", "DTM", lambda s: s[1][0] == "334")
    m[i][1] = ["334", "20250305", "102"]                                          # fine under v3.2, NRD-05 in v4.0
    m = f3["NORDLINE_NORD00306.edi"][1][0]
    k6 = next(i for i, s in enumerate(m) if s[0] == "LOC")
    m[k6 + 1:k6 + 1] = [x for _ in range(3) for x in (seg("STS", "1", "24"), seg("RFF", ["BM", "MBL990001"]), seg("DTM", ["334", "202503051200", "203"]),
                                                      seg("LOC", "11", ["DEHAM", "139", "6"]))]   # 5 status blocks: NRD-06 in v4.0
    m, i = first("NORDLINE_NORD00400.edi", "NAD", lambda s: s[1] == ["CN"]); m[i][1] = ["CA"]   # NRI-01 (CA valid in standard)
    m, i = first("NORDLINE_NORD00401.edi", "EQD"); m.insert(i + 1, seg("EQD", "CN", [g3.cont()], ["22G1", "102", "5"]))  # NRI-02
    m, i = first("NORDLINE_NORD00402.edi", "CNT"); m[i][1] = ["7", m[i][1][1]]   # NRI-04 unit missing
    m, i = first("BALTICRO_BALT00300.edi", "DTM"); m[i][1][2] = "204"             # BRL-1
    m, i = first("HANSEHAUL_HANS00300.edi", "QTY"); m[i][1][2] = "KGM"            # HH-3
    for _, msgs in f3.values():
        for mm in msgs:
            mm[-1][1] = [str(len(mm))]
    s3 = {"bad": {}, "good": []}
    for n in n3:
        p, msgs = f3[n]
        text = interchange(p, US, n.split("_")[1][:-4], msgs, day=day3)
        w(f"interchanges/inbound/{day3}/{n}", text)
        res = check(text, gd)
        errs = {r: [list(e) for e in es] for r, es in res["messages"].items() if es}
        if errs:
            s3["bad"][n] = errs
        else:
            s3["good"].append(n)
    s3["rule_hits"] = sorted({e[4] for es in s3["bad"].values() for ms in es.values() for e in ms if e[3].startswith("guide:")})
    TRUTH["s3"] = s3

    # ---------------- s5: release characters in free text (new partner)
    g5 = Gen(5)
    day5 = "20250310"
    texts = ["DRIVER O'NEILL TO CALL AT GATE 3", "SEAL 4471+4472 REPLACED", "REF: CLAIM 2025/0419?", "50% PART LOAD", "ETA 12:30 'AM'",
             "PALLETS 2+2 ON TOP", "CHECK??", "ROAD CLOSED: DIVERSION VIA N7"]
    f5 = {}
    for k, tx in enumerate(texts):
        ref = f"LOUG{k + 500:05d}"
        f5[f"LOUGHFREIGHT_{ref}.edi"] = interchange("LOUGHFREIGHT", US, ref, [g5.iftsta(f"LF{k:03d}", "96A", day5, n_events=1, free_text=tx)],
                                                   day=day5)
    s5 = {"files": {}, "segments": {}}
    for n, t in sorted(f5.items()):
        w(f"interchanges/inbound/{day5}/{n}", t)
        res = check(t)
        assert all(not es for es in res["messages"].values()) and not res["envelope"], (n, res)
        ftx = [s for s in edi.tokenize(t)[1] if s[0] == "FTX"][0]
        s5["files"][n] = ftx[1][3][0]
        s5["segments"][n] = len(edi.tokenize(t)[1])
    TRUTH["s5"] = s5
    w("notes/loughfreight_onboarding.txt", """New partner from 10 March: Lough Freight (road haulage, Ireland/UK), IFTSTA D96A, UNOA level 3.
Their status messages carry free text in FTX (driver notes) - apostrophes, plus signs and colons are escaped with the
release character as the standard says. Their first day of test messages is in interchanges/inbound/20250310/.
They say every file is valid; Kofi in ops says our side flags all of them.
""")

    # ---------------- s6: D01B migration (BALTICRO)
    g6 = Gen(6)
    day6 = "20250317"
    f6 = {}
    for k in range(8):
        ref = f"BALT{k + 600:05d}"
        f6[f"BALTICRO_{ref}.edi"] = [g6.iftsta(f"BB{k:03d}", "01B", day6, n_events=2)]
    n6 = sorted(f6)
    m = f6[n6[3]][0]
    i = next(i for i, s in enumerate(m) if s[0] == "NAD")
    m[i][1] = ["ZZZZ"]                                                         # bad party qualifier: too long + unknown
    for msgs in f6.values():
        for mm in msgs:
            mm[-1][1] = [str(len(mm))]
    g01 = dict(guides_src[2], directory="D01B", version="2.0", source="BRL_status_messages_2.0_D01B.pdf",
               rules=guides_src[2]["rules"] + [{"id": "BRL-4", "segment": "NAD", "element": "3035", "codes": ["CA", "CZ", "CN"]}])
    w(f"guides/BALTICRO_IFTSTA_D01B_v2.0.yaml", guide_yaml(g01))
    gd6 = dict(gd)
    gd6[("BALTICRO", "IFTSTA")] = resolve(dirs["01B"], g01)
    s6 = {"bad": {}, "good": []}
    for n in n6:
        t = interchange("BALTICRO", US, n.split("_")[1][:-4], f6[n], day=day6)
        w(f"interchanges/inbound/{day6}/{n}", t)
        res = check(t, gd6)
        errs = {r: [list(e) for e in es] for r, es in res["messages"].items() if es}
        (s6["bad"].__setitem__(n, errs) if errs else s6["good"].append(n))
    # a D01B message validated against D96A would fail (NAD inside the status group is SG6 in D01B, a segment in 96A)
    TRUTH["s6"] = s6
    w("notes/balticro_migration.txt", """Baltic Ro-Ro moves IFTSTA from D96A to D01B on 17 March (their guide 2.0, guides/BALTICRO_IFTSTA_D01B_v2.0.yaml).
Old D96A messages stay valid for anything dated before. New messages carry 01B in UNH (S009) and have a party (NAD)
inside each status block.
""")

    # ---------------- s7: guide diff (NORDLINE IFTSTA v3.2 -> v4.0) and impact on stored messages
    g40 = dict(guides_src[0], version="4.0", source="Nordline_IFTSTA_D96A_guide_v4.0.pdf", rules=[
        {"id": "NRD-01", "segment": "STS", "element": "C555.9011", "codes": ["21", "24", "25", "26", "73"], "note": "73 added"},
        {"id": "NRD-02", "segment": "RFF", "qualifier": "C506.1153=BM", "min": 1, "note": "master B/L always"},
        {"id": "NRD-04", "segment": "LOC", "element": "C517.3225", "mandatory": True, "max_length": 5},
        {"id": "NRD-05", "segment": "DTM", "element": "C507.2379", "codes": ["203"], "note": "new: only CCYYMMDDHHMM"},
        {"id": "NRD-06", "segment": "STS", "max": 4, "note": "new"}])
    w("guides/NORDLINE_IFTSTA_D96A_v4.0.yaml", guide_yaml(g40))
    gd7 = dict(gd)
    gd7[("NORDLINE", "IFTSTA")] = resolve(dirs["96A"], g40)
    imp_old, imp_new = {}, {}
    for n in sorted(f3):
        if not n.startswith("NORDLINE_NORD003"):
            continue
        t = (S / f"interchanges/inbound/{day3}/{n}").read_text()
        a = check(t, gd)
        b = check(t, gd7)
        imp_old[n] = sorted(r for r, es in a["messages"].items() if es)
        imp_new[n] = sorted(r for r, es in b["messages"].items() if es)
    TRUTH["s7"] = {"diff": {"added": ["NRD-05", "NRD-06"], "removed": ["NRD-03"], "changed": ["NRD-01"]},
                   "fail_under_v3.2": {k: v for k, v in imp_old.items() if v}, "fail_under_v4.0": {k: v for k, v in imp_new.items() if v}}
    TRUTH["s7"]["newly_failing"] = sorted(k for k in imp_new if imp_new[k] and not imp_old[k])
    TRUTH["s7"]["newly_passing"] = sorted(k for k in imp_old if imp_old[k] and not imp_new[k])

    # ---------------- s8: sixty partners (growth) - guides generated in the persona's layout
    rng8 = random.Random(8)
    many = []
    names8 = [f"P{n:03d}" for n in range(1, 61)]
    for pn in names8:
        msg = rng8.choice(["IFTSTA", "IFTMIN", "DESADV"])
        rules = []
        if msg == "IFTSTA":
            rules.append({"id": f"{pn}-1", "segment": "STS", "element": "C555.9011", "codes": sorted(rng8.sample(["21", "24", "25", "26", "73"], 3))})
            rules.append({"id": f"{pn}-2", "segment": "RFF", "qualifier": "C506.1153=BM", "min": 1})
        elif msg == "IFTMIN":
            rules.append({"id": f"{pn}-1", "segment": "NAD", "element": "3035", "codes": ["CZ", "CN", "FW"]})
            rules.append({"id": f"{pn}-2", "segment": "GID", "max": rng8.choice([1, 2, 3])})
        else:
            rules.append({"id": f"{pn}-1", "segment": "LIN", "max": rng8.choice([2, 3, 5])})
            rules.append({"id": f"{pn}-2", "segment": "QTY", "element": "C186.6411", "codes": ["PCE"]})
        many.append({"partner": pn, "name": f"Partner {pn}", "message": msg, "directory": "D96A", "syntax": "UNOA:3", "version": "1.0",
                     "source": f"{pn}_guide.pdf", "rules": rules})
    for x in many:
        w(f"guides_all/{x['partner']}_{x['message']}_D96A_v1.0.yaml", guide_yaml(x))
    gd8 = {(x["partner"], x["message"]): resolve(dirs["96A"], x) for x in many}
    g8 = Gen(8)
    day8 = "20250324"
    bad8, good8 = {}, []
    for k, x in enumerate(many):
        mk = {"IFTSTA": g8.iftsta, "IFTMIN": g8.iftmin, "DESADV": g8.desadv}[x["message"]]
        ref = f"{x['partner']}{k:05d}"
        if x["message"] == "IFTMIN":
            msgs = [mk(f"Q{k:03d}{j}", "96A", day8, n_goods=1 + (k + j) % 3) for j in range(2)]
        elif x["message"] == "DESADV":
            msgs = [mk(f"Q{k:03d}{j}", "96A", day8, n_lines=1 + (k + j) % 5) for j in range(2)]
        else:
            msgs = [mk(f"Q{k:03d}{j}", "96A", day8, n_events=1 + (k + j) % 2, codes=x["rules"][0]["codes"]) for j in range(2)]
        t = interchange(x["partner"], US, ref, msgs, day=day8)
        n = f"{x['partner']}_{ref}.edi"
        w(f"interchanges/inbound/{day8}/{n}", t)
        res = check(t, gd8)
        errs = {r: sorted({e[4] for e in es}) for r, es in res["messages"].items() if es}
        if errs:
            bad8[n] = errs
        else:
            good8.append(n)
    TRUTH["s8"] = {"partners": 60, "bad": bad8, "good_count": len(good8), "bad_count": len(bad8)}

    # ---------------- s9: D16B and UNOC (syntax 4)
    g9 = Gen(9)
    day9 = "20250331"
    f9 = {}
    for k in range(6):
        ref = f"ALPE{k + 900:05d}"
        msgs = [g9.iftsta(f"AT{k:03d}", "16B", day9, n_events=1, free_text=["ZUSTELLUNG MÜNCHEN-RIEM", "LIVRAISON GENÈVE", "SVÄNGEN VID GÖTEBORG",
                                                                               "Abholung Straße 7", "ÜBERGABE AN FAHRER", "DÉCHARGEMENT LYON"][k])]
        f9[f"ALPENTRANS_{ref}.edi"] = interchange("ALPENTRANS", US, ref, msgs, syntax="UNOC:4", day=day9)
    # a UNOA partner sending lowercase and accents (not allowed at level A)
    ref = "IBER09001"
    f9[f"IBERCARGO_{ref}.edi"] = interchange("IBERCARGO", US, ref, [g9.iftsta("IB0001", "96A", day9, n_events=1, free_text="Entrega en Almería")],
                                            syntax="UNOA:3", day=day9)
    s9 = {"bad": {}, "good": []}
    for n, t in sorted(f9.items()):
        w(f"interchanges/inbound/{day9}/{n}", t, enc="latin-1")
        res = check(t)
        errs = {r: [list(e) for e in es] for r, es in res["messages"].items() if es}
        (s9["bad"].__setitem__(n, errs) if errs else s9["good"].append(n))
    TRUTH["s9"] = s9
    w("notes/alpentrans_onboarding.txt", """Alpentrans (road, DE/AT/CH/FR) connects on 31 March with IFTSTA in directory D16B, syntax UNOC
version 4 (Latin-1 characters in names and free text; the files are ISO-8859-1). Settings per partner, please:
directory and syntax level come from the partner, not from one global setting.
""", enc="ascii")

    # ---------------- s10: a day of 200k messages (regenerated, not committed)
    g10 = Gen(10)
    rng10 = random.Random(1010)
    day10 = "20250407"
    total, bad_refs = 0, []
    big = S / "interchanges/volume" / day10
    big.mkdir(parents=True, exist_ok=True)
    for fi in range(2000):
        p = many[fi % 60]
        mk = {"IFTSTA": g10.iftsta, "IFTMIN": g10.iftmin, "DESADV": g10.desadv}[p["message"]]
        msgs = []
        for j in range(100):
            ref = f"V{fi:04d}{j:03d}"
            if p["message"] == "IFTMIN":
                mm = mk(ref, "96A", day10, n_goods=1)
            elif p["message"] == "DESADV":
                mm = mk(ref, "96A", day10, n_lines=1)
            else:
                mm = mk(ref, "96A", day10, n_events=1, codes=p["rules"][0]["codes"])
            if rng10.random() < 0.004:
                mm[-1][1] = [str(len(mm) + 1)]                                # wrong UNT count
                bad_refs.append(ref)
            msgs.append(mm)
        (big / f"{p['partner']}_VOL{fi:05d}.edi").write_text(interchange(p["partner"], US, f"VOL{fi:05d}", msgs, day=day10))
        total += len(msgs)
    TRUTH["s10"] = {"messages": total, "files": 2000, "bad_unt_refs": sorted(bad_refs), "bad_count": len(bad_refs)}

    T.mkdir(parents=True, exist_ok=True)
    (T / "edigate.json").write_text(json.dumps(TRUTH, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
