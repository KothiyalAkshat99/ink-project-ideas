"""analyzerlink assets: ASTM E1381/E1394-style analyser traffic (captures of what each analyser sends), dialect
notes, LIS order files, rule sets and the truth from a reference rule engine. Python stdlib, seeded. Animal samples
only; animal names and ids are invented; no owner data.

python3 -I gen/anagen.py --out samples --truth truth --check-inputs check_inputs
"""
import sys
sys.dont_write_bytecode = True
import argparse
import csv
import json
import random
from pathlib import Path

STX, ETX, ETB, EOT, ENQ, CR, LF = b"\x02", b"\x03", b"\x17", b"\x04", b"\x05", b"\r", b"\n"
SPECIES = ["Canine", "Feline", "Equine", "Bovine"]
NAMES = ["Bella", "Milo", "Luna", "Biscuit", "Pepper", "Juniper", "Clover", "Rufus", "Mabel", "Otis", "Hazel", "Bramble",
         "Toffee", "Willow", "Nutmeg", "Ziggy", "Daisy", "Bruno", "Maple", "Poppy"]

TESTS = {
    "chem": [("GLU", "mmol/L", 5.0, 1.2), ("ALT", "U/L", 60, 30), ("ALP", "U/L", 90, 40), ("UREA", "mmol/L", 6.5, 2),
             ("CREA", "umol/L", 110, 30), ("TP", "g/L", 65, 6), ("ALB", "g/L", 31, 4), ("CHOL", "mmol/L", 5.2, 1.3)],
    "hem": [("WBC", "10^9/L", 10.5, 3.5), ("RBC", "10^12/L", 7.0, 1.0), ("HGB", "g/L", 155, 18), ("HCT", "%", 45, 6),
            ("PLT", "10^9/L", 300, 90), ("MCV", "fL", 68, 5)],
    "imm": [("T4", "nmol/L", 30, 12), ("CORT", "nmol/L", 120, 70), ("PROG", "nmol/L", 15, 12)],
}
# reference ranges per test and species: low, high, critical low, critical high
BASE_RANGE = {
    "GLU": (3.3, 6.5, 2.0, 25.0), "ALT": (10, 100, 0, 1000), "ALP": (20, 150, 0, 2000), "UREA": (2.5, 9.6, 0, 40),
    "CREA": (44, 159, 0, 600), "TP": (52, 82, 35, 110), "ALB": (23, 40, 15, 55), "CHOL": (2.8, 8.3, 1.0, 20),
    "WBC": (5.5, 16.9, 1.5, 50), "RBC": (5.5, 8.5, 3.0, 12), "HGB": (120, 180, 60, 230), "HCT": (37, 55, 15, 70),
    "PLT": (175, 500, 30, 1200), "MCV": (60, 77, 45, 95), "T4": (13, 51, 0, 150), "CORT": (25, 210, 0, 1200),
    "PROG": (0, 100, 0, 200),
}
ANALYSERS = [
    # id, model, kind, dialect, transport
    ("CHEM-01", "Vantis CX-400", "chem", "vantis", "tcp"), ("CHEM-02", "Vantis CX-400", "chem", "vantis", "tcp"),
    ("HEM-03", "Hemora H5", "hem", "hemora", "tcp"), ("IMM-04", "Immunix IA-20", "imm", "immunix", "tcp"),
    ("CHEM-07", "Vantis CX-200", "chem", "vantis_old", "serial"), ("CHEM-08", "Vantis CX-200", "chem", "vantis_old", "serial"),
]
DIALECT = {"vantis": dict(fd="|", rd="\\", cd="^", ed="&", code_comp=4, ts=True, comments=False, maxf=240),
           "vantis_old": dict(fd="|", rd="\\", cd="^", ed="&", code_comp=4, ts=False, comments=False, maxf=240),
           "hemora": dict(fd="|", rd="\\", cd="^", ed="&", code_comp=4, ts=True, comments=True, maxf=240),
           "immunix": dict(fd="|", rd="!", cd="~", ed="\\", code_comp=4, ts=True, comments=False, maxf=200)}


def checksum(b):
    return f"{sum(b) % 256:02X}".encode()


def frames(record_texts, maxf, fn0=1):
    """records -> list of (fn, body_bytes, terminator)"""
    out = []
    fn = fn0
    for rec in record_texts:
        data = rec.encode("latin-1") + CR
        parts = [data[i:i + maxf] for i in range(0, len(data), maxf)]
        for k, p in enumerate(parts):
            term = ETX if k == len(parts) - 1 else ETB
            out.append((fn, p, term))
            fn = (fn + 1) % 8
    return out


def frame_bytes(fn, body, term, bad=False):
    core = str(fn).encode() + body + term
    cs = checksum(core)
    if bad:
        cs = f"{(int(cs, 16) + 7) % 256:02X}".encode()
    return STX + core + cs + CR + LF


def message(records, d, retransmit_at=None, same_fn=False):
    """one ENQ..EOT transfer; retransmit_at = frame index whose first copy arrives corrupted and is resent with the
    NEXT frame number (the Hemora H5 firmware 2.3 behaviour)"""
    fr = frames(records, d["maxf"])
    out = ENQ
    shift = 0
    for k, (fn, body, term) in enumerate(fr):
        fn = (fn + shift) % 8
        if retransmit_at is not None and k == retransmit_at:
            out += frame_bytes(fn, body, term, bad=True)
            if not same_fn:
                shift += 1
                fn = (fn + 1) % 8
        out += frame_bytes(fn, body, term)
    return out + EOT


def ts14(t):
    return t.replace("-", "").replace(":", "").replace("T", "")[:14]


class Lab:
    def __init__(self, seed):
        self.rnd = random.Random(seed)
        self.n = 0

    def sample(self, kind, species=None, day="2027-01-11", t="09:00:00", extreme=None):
        r = self.rnd
        self.n += 1
        sid = f"S27-{self.n:04d}"
        sp = species or r.choice(SPECIES)
        aid = f"A27-{r.randint(1000, 9999)}"
        name = r.choice(NAMES)
        res = []
        for code, unit, mu, sd in TESTS[kind]:
            v = r.gauss(mu, sd)
            res.append([code, unit, v, ""])
        if extreme:
            for code, how in extreme:
                for x in res:
                    if x[0] == code:
                        lo, hi, cl, ch = BASE_RANGE[code]
                        x[2] = {"high": hi * 1.3, "low": lo * 0.7 if lo else -1, "crit": ch * 1.2, "over": ch * 2, "hem": x[2]}[how]
                        if how == "over":
                            x[3] = "over"
                        if how == "hem":
                            x[3] = "HEM"
        return dict(sid=sid, species=sp, aid=aid, name=name, kind=kind, day=day, time=t, res=res)


def fmt_val(code, v, flag):
    if flag == "over":
        return f">{BASE_RANGE[code][3]:g}"
    dec = 0 if code in ("ALT", "ALP", "CREA", "TP", "ALB", "HGB", "PLT", "CORT") else (1 if code in ("HCT", "MCV", "T4", "PROG", "WBC") else 2)
    return f"{max(v, 0):.{dec}f}"


def records_for(an, smp, d, seq_ts):
    aid, model, kind, dial, _ = an
    fd, rd, cd, ed = d["fd"], d["rd"], d["cd"], d["ed"]
    t = ts14(f"{smp['day']}T{smp['time']}")
    recs = [f"H{fd}{rd}{cd}{ed}{fd}{fd}{fd}{model.replace(' ', cd)}{cd}{aid}{fd}{fd}{fd}{fd}{fd}{fd}P{fd}E1394-97{fd}{t}",
            f"P{fd}1{fd}{fd}{smp['aid']}{fd}{fd}{smp['name']}{cd}{smp['species']}",
            *([f"C{fd}1{fd}L{fd}{smp['note']}{fd}G"] if smp.get("note") else []),
            f"O{fd}1{fd}{smp['sid']}{fd}{fd}" + rd.join(f"{cd*3}{x[0]}" for x in smp["res"]) + f"{fd}R{fd}{fd}{t}"]
    for k, (code, unit, v, flag) in enumerate(smp["res"], 1):
        lo, hi, cl, ch = BASE_RANGE[code]
        aflag = "H" if v > hi and flag != "over" else "L" if v < lo else ""
        if flag == "HEM":
            aflag = "HEM"
        val = fmt_val(code, v, flag)
        rt = ("" if not d["ts"] else ts14(f"{smp['day']}T{smp['time']}"))
        code_field = f"{cd*3}{code}" + (f"{cd}1" if dial == "hemora" else "")
        recs.append(f"R{fd}{k}{fd}{code_field}{fd}{val}{fd}{unit}{fd}{lo:g}{cd}{hi:g}{fd}{aflag}{fd}{fd}F{fd}{fd}{fd}{fd}{rt}")
        if d["comments"] and aflag:
            recs.append(f"C{fd}1{fd}I{fd}flag reviewed by instrument{fd}G")
    recs.append(f"L{fd}1{fd}N")
    return recs


def result_rows(an, smp):
    rows = []
    for code, unit, v, flag in smp["res"]:
        rows.append(dict(analyser=an[0], sample_id=smp["sid"], species=smp["species"], test=code,
                         value=fmt_val(code, v, flag), units=unit, time=f"{smp['day']}T{smp['time']}"))
    return rows


# ------------------------------------------------------------------ rules (s4)
def ranges_v(version):
    rows = []
    for code, (lo, hi, cl, ch) in BASE_RANGE.items():
        for sp in SPECIES:
            l, h = lo, hi
            if version == 2 and code == "ALT" and sp == "Feline":
                h = 130
            if version == 2 and code == "GLU" and sp == "Canine":
                l = 3.6
            rows.append(dict(test=code, species=sp, low=f"{l:g}", high=f"{h:g}", critical_low=f"{cl:g}", critical_high=f"{ch:g}"))
    return rows


def decide(row, flags, rs):
    """row: result row; flags: analyser flag; rs: {(test, species): (lo, hi, cl, ch)}"""
    v = row["value"]
    if v.startswith(">"):
        return "dilution"
    lo, hi, cl, ch = rs[(row["test"], row["species"])]
    x = float(v)
    if flags == "HEM":
        return "hold"
    if x < cl or x > ch:
        return "rerun"
    if x < lo or x > hi:
        return "hold"
    return "release"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    a = ap.parse_args()
    out, tr, ck = Path(a.out), Path(a.truth), Path(a.check_inputs)
    for x in ("captures", "analysers", "rules", "field", "lis", "orders", "notes"):
        (out / x).mkdir(parents=True, exist_ok=True)
    tr.mkdir(parents=True, exist_ok=True)
    ck.mkdir(parents=True, exist_ok=True)
    checks = {}
    A = {x[0]: x for x in ANALYSERS}
    (out / "analysers/analysers.csv").write_text("analyser,model,kind,transport,host_port_or_device\n" + "".join(
        f"{i},{m},{k},{t},{'tcp:' + str(5100 + n) if t == 'tcp' else '/dev/ttyS' + str(n)}\n" for n, (i, m, k, d, t) in enumerate(ANALYSERS)))
    lab = Lab(3501)

    def capture(path, an, samples, retransmit=None):
        d = DIALECT[an[3]]
        blob = b""
        rows = []
        for k, s in enumerate(samples):
            blob += message(records_for(an, s, d, k), d, retransmit_at=(retransmit.get(k) if retransmit else None))
            rows += result_rows(an, s)
        Path(path).write_bytes(blob)
        return rows

    def write_rows(path, rows, cols=("analyser", "sample_id", "species", "test", "value", "units", "time")):
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(cols), lineterminator="\n", extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)

    # ---------------- s1: CHEM-01 over TCP, long records split with ETB
    s1 = [lab.sample("chem", day="2027-01-11", t=f"{8 + k // 4:02d}:{(k % 4) * 15:02d}:00") for k in range(14)]
    notes = ["Referral from the clinic; history: intermittent vomiting for three weeks, weight loss of 1.2 kg since the last "
             "visit, on a renal diet since February, previous ALT raised in December; please add a bile acid stimulation test if "
             "ALT is still above range and phone the duty vet before 17:00 with any critical value",
             "Clinic note: sample taken four hours after feeding, slight lipaemia expected; patient on phenobarbital 2.5 mg/kg "
             "twice daily for epilepsy, check liver enzymes against the trend from the last three panels; owner consent for "
             "additional tests on file; repeat in four weeks if the results are stable and the patient is well",
             "Herd screening: bulk sample from a dairy herd with suspected ketosis after calving; animal identified by ear tag in "
             "the order; field vet requests the full biochemistry panel and asks that urea and creatinine be reported with the "
             "herd reference intervals rather than the individual ones where the lab holds both sets of ranges for cattle"]
    for s, n in zip(s1[:3], notes):
        s["note"] = n
    r1 = capture(out / "captures/CHEM-01_2027-01-11.astm", A["CHEM-01"], s1)
    write_rows(tr / "s1_results.csv", r1)
    # check input: the same day with line noise, the analyser re-sending the NAKed frame the standard way (same FN)
    an = A["CHEM-01"]
    blob = b"".join(message(records_for(an, sm, DIALECT["vantis"], k), DIALECT["vantis"], retransmit_at=(4 if k in (2, 9) else None),
                            same_fn=True) for k, sm in enumerate(s1))
    (ck / "CHEM-01_2027-01-11_line_noise.astm").write_bytes(blob)
    checks["s1"] = dict(samples=len(s1), results=len(r1), messages=len(s1))
    (out / "notes/astm_notes.txt").write_text(ASTM_NOTES)
    # ---------------- s2: four dialects, learn
    s2 = {}
    for an_id in ("CHEM-02", "HEM-03", "IMM-04"):
        an = A[an_id]
        smp = [lab.sample(an[2], day="2027-02-02", t=f"{9 + k // 6:02d}:{(k % 6) * 10:02d}:00") for k in range(10)]
        s2[an_id] = capture(out / f"captures/{an_id}_2027-02-02.astm", an, smp)
    (out / "analysers/HEM-03_vendor_interface_excerpt.txt").write_text(HEM_EXCERPT)
    checks["s2"] = dict(tests={k: sorted({r["test"] for r in v}) for k, v in s2.items()},
                        delimiters={"CHEM-02": "|\\^&", "HEM-03": "|\\^&", "IMM-04": "|!~\\"},
                        comments={"CHEM-02": False, "HEM-03": True, "IMM-04": False})
    rows2 = [r for v in s2.values() for r in v]
    write_rows(tr / "s2_results.csv", rows2)
    # ---------------- s3: serial analysers
    s3 = [lab.sample("chem", day="2027-02-20", t=f"10:{k * 5:02d}:00") for k in range(8)]
    r3 = capture(out / "captures/CHEM-07_2027-02-20_serial.astm", A["CHEM-07"], s3)
    write_rows(tr / "s3_results.csv", r3)
    checks["s3"] = dict(results=len(r3), samples=len(s3))
    # ---------------- s4: rule sets v1 (from 1 March) and v2 (from 15 March), auto-release
    for v in (1, 2):
        write_rows(out / f"rules/ranges_RS-2027.{v}.csv", ranges_v(v), ("test", "species", "low", "high", "critical_low", "critical_high"))
    (out / "rules/rulesets.csv").write_text("version,effective_from,approved_by\nRS-2027.1,2027-03-01,lab quality manager\n"
                                            "RS-2027.2,2027-03-15,lab quality manager\n")
    (out / "rules/rule_policy.txt").write_text(RULE_POLICY)
    s4 = []
    plan = [("2027-03-10", "Feline", [("ALT", "high")]), ("2027-03-10", "Canine", [("GLU", "crit")]),
            ("2027-03-11", "Canine", [("ALP", "over")]), ("2027-03-11", "Equine", [("CREA", "hem")]),
            ("2027-03-12", "Bovine", None), ("2027-03-12", "Canine", None), ("2027-03-14", "Feline", None),
            ("2027-03-16", "Feline", [("ALT", "high")]), ("2027-03-16", "Canine", [("GLU", "low")]),
            ("2027-03-17", "Equine", [("UREA", "high")]), ("2027-03-18", "Canine", None), ("2027-03-18", "Feline", None)]
    for k, (day, sp, ex) in enumerate(plan):
        s4.append(lab.sample("chem", species=sp, day=day, t=f"{9 + k % 8:02d}:20:00", extreme=ex))
    # the v2 boundary cases: feline ALT 115 (hold under v1, release under v2); canine GLU 3.45 (release v1, hold v2)
    s4[6]["res"][1][2] = 115.0
    s4[10]["res"][1][2] = 115.0
    s4[5]["res"][0][2] = 3.45
    s4[11]["res"][0][2] = 3.45
    s4[10]["species"] = "Feline"
    s4[11]["species"] = "Canine"
    r4 = capture(out / "captures/CHEM-02_2027-03-10_to_18.astm", A["CHEM-02"], s4)
    flags = {}
    for s in s4:
        for code, unit, v, fl in s["res"]:
            flags[(s["sid"], code)] = "HEM" if fl == "HEM" else ""
    rsets = {v: {(r["test"], r["species"]): tuple(float(r[k]) for k in ("low", "high", "critical_low", "critical_high")) for r in ranges_v(v)} for v in (1, 2)}
    for r in r4:
        ver = 2 if r["time"] >= "2027-03-15" else 1
        r["rule_set"] = f"RS-2027.{ver}"
        r["decision"] = decide(r, flags[(r["sample_id"], r["test"])], rsets[ver])
    write_rows(tr / "s4_decisions.csv", r4, ("analyser", "sample_id", "species", "test", "value", "units", "time", "rule_set", "decision"))
    checks["s4"] = dict(decisions={k: sum(1 for r in r4 if r["decision"] == k) for k in ("release", "hold", "rerun", "dilution")},
                        results=len(r4))
    # ---------------- s5: HEM-03 field capture with the retransmit behaviour
    s5 = [lab.sample("hem", day="2027-04-06", t=f"14:{k * 7:02d}:00") for k in range(6)]
    r5 = capture(out / "field/HEM-03_2027-04-06_capture.astm", A["HEM-03"], s5, retransmit={1: 3, 4: 1})
    (out / "field/HEM-03_field_report_2027-04-07.txt").write_text(FIELD5)
    write_rows(tr / "s5_results.csv", r5)
    checks["s5"] = dict(results=len(r5), retransmits=2, samples=len(s5))
    # ---------------- s6: LIS autoverification takes over; retrospective list from the LIS export
    (out / "notes/lis_autoverification_go_live.txt").write_text(LIS_AV)
    rel = [r for r in r4 if r["decision"] == "release"]
    with open(out / "lis/lis_results_export_2027-03.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["accession", "test", "result", "units", "released_at", "released_by"])
        for r in r4:
            by = "MW-AUTO" if r["decision"] == "release" else "jbrennan" if r["decision"] == "hold" else ""
            if not by:
                continue
            w.writerow([r["sample_id"], r["test"], r["value"], r["units"], r["time"].replace("T", " "), by])
    write_rows(tr / "s6_retrospective.csv", rel, ("sample_id", "test", "value"))
    checks["s6"] = dict(retrospective=len(rel))
    # ---------------- s7: host query
    (out / "orders").mkdir(exist_ok=True)
    orders = [("S27-0401", "Canine", ["GLU", "ALT", "CREA"]), ("S27-0402", "Feline", ["T4"]), ("S27-0403", "Equine", ["UREA", "CREA", "TP", "ALB"])]
    (out / "orders/lis_orders_2027-05-03.csv").write_text("accession,species,animal_id,tests,priority\n" + "".join(
        f"{a},{sp},A27-{5000 + k},{' '.join(t)},{'STAT' if k == 1 else 'R'}\n" for k, (a, sp, t) in enumerate(orders)))
    d = DIALECT["vantis"]
    q = b""
    for acc in ("S27-0401", "S27-0403", "S27-0999"):
        recs = [f"H|\\^&|||Vantis^CX-400^CHEM-01||||||P|E1394-97|20270503080000", f"Q|1|^{acc}||ALL||||||||O", "L|1|N"]
        q += message(recs, d)
    (out / "captures/CHEM-01_2027-05-03_host_query.astm").write_bytes(q)
    checks["s7"] = dict(orders={a: t for a, sp, t in orders}, unknown="S27-0999")
    # ---------------- s8: history of a sample (uses s4's capture) + traffic stats
    checks["s8"] = dict(sample="S27-0034" if False else s4[0]["sid"], decisions=[r["decision"] for r in r4 if r["sample_id"] == s4[0]["sid"]],
                        messages={"CHEM-02": len(s4)})
    # ---------------- s9: crash and replay
    (out / "notes/lis_outage_2027-06-02.txt").write_text(LIS_OUTAGE)
    s9 = [lab.sample("chem", day="2027-06-02", t=f"{9 + k // 4:02d}:{(k % 4) * 15:02d}:00") for k in range(16)]
    r9 = capture(out / "captures/CHEM-01_2027-06-02.astm", A["CHEM-01"], s9)
    write_rows(tr / "s9_results.csv", r9)
    after = [r for r in r9 if r["time"] >= "2027-06-02T11:00:00"]
    checks["s9"] = dict(results=len(r9), replay_from="2027-06-02T11:00:00", replayed_results=len(after),
                        replayed_samples=len({r["sample_id"] for r in after}))
    # ---------------- s10: firmware drift on HEM-03 (v2.4): a new test, a flag value, units moved to SI notation
    fw = A["HEM-03"]
    s10 = [lab.sample("hem", day="2027-09-14", t=f"11:{k * 6:02d}:00") for k in range(6)]
    blob = b""
    d = DIALECT["hemora"]
    for s in s10:
        recs = records_for(fw, s, d, 0)
        recs = [x.replace("10^9/L", "x10E9/L").replace("10^12/L", "x10E12/L") for x in recs]
        n = sum(1 for x in recs if x.startswith("R|"))
        recs.insert(-1, f"R|{n + 1}|^^^RETIC-HE^1|{lab.rnd.uniform(22, 28):.1f}|pg|||||F||||{ts14(s['day'] + 'T' + s['time'])}")
        recs = [x.replace("|HEM|", "|HEM|") for x in recs]
        recs = [x.replace("H|\\^&|||Hemora^H5^HEM-03", "H|\\^&|||Hemora^H5^HEM-03^2.4") for x in recs]
        blob += message(recs, d)
    (out / "captures/HEM-03_2027-09-14_fw2.4.astm").write_bytes(blob)
    (out / "notes/hem03_firmware_2.4_release_note.txt").write_text(FW24)
    checks["s10"] = dict(new_tests=["RETIC-HE"], changed_units={"WBC": ["10^9/L", "x10E9/L"], "PLT": ["10^9/L", "x10E9/L"],
                                                               "RBC": ["10^12/L", "x10E12/L"]}, version="2.4")
    (out / "notes/README_share.txt").write_text(README)
    (tr / "checks.json").write_text(json.dumps(checks, indent=1, sort_keys=True) + "\n")


ASTM_NOTES = """Notes on the analyser interface (Ngozi's summary of the public descriptions of ASTM E1381 / E1394, now CLSI LIS1/LIS2)
Low level: the sender sends ENQ, the receiver answers ACK (or NAK if busy). Then frames:
  STX FN text ETB|ETX C1 C2 CR LF
FN is the frame number 1-7 then 0, 1, ...; text is at most 240 characters; a record longer than that continues in the
next frame (ETB ends a non-final frame, ETX the last frame of a record); C1 C2 are the checksum: the sum of the bytes
from FN up to and including ETB/ETX, modulo 256, as two upper-case hex digits. The receiver answers each frame with
ACK, or NAK if the checksum is wrong; the sender then re-sends that frame (up to six times). EOT ends the transfer.
High level: records separated by CR; H header (its first characters after H give the field, repeat, component and
escape delimiters), P patient (here: the animal), O order, R result, C comment, Q request, L terminator.
"""

HEM_EXCERPT = """Hemora H5 LIS interface (vendor document HM5-LIS-03, excerpt)
- Test identifier in R field 3 as ^^^<code>^<dilution factor>.
- A comment record (C) follows a result record whenever the instrument flags the result.
- Flags in R field 7: H, L, HH, LL, HEM.
"""

RULE_POLICY = """Result rules (approved by the lab quality manager; versions in rulesets.csv, ranges per version)
Each result is judged with the rule set in force at the result's time, and stamped with that version.
- A result reported as above the measuring range (">value") gets a dilution rerun.
- A chemistry result the analyser flags HEM (haemolysed sample) is held for review.
- A result outside the species' critical limits gets a rerun flag (and is held).
- A result outside the species' reference range is held for review.
- Everything else is in range and released straight to the LIS file (auto-release).
"""

FIELD5 = """Field report, HEM-03 (Hemora H5, firmware 2.3), 7 April
Results from yesterday afternoon are missing in the LIS for two samples. The LIS team's line trace shows a frame
with a bad checksum (noise on the cable), the middleware answered NAK, and the analyser re-sent the frame with the
NEXT frame number instead of the same one. The vendor confirms firmware 2.3 does this and will not change it.
Attached: the raw capture of the afternoon (HEM-03_2027-04-06_capture.astm).
"""

LIS_AV = """LIS autoverification go-live (lab quality manager, 2 May)
From 6 May the LIS's autoverification module (validated, version-controlled, audited by the accreditation body)
decides which results are released without review. Every result goes through it: the middleware no longer releases
anything itself; it hands results over with its own hold/rerun flags as information.
For the March-April period the quality team wants the results the middleware released on its own listed for a
retrospective review; the LIS's export shows them with released_by = MW-AUTO (lis/lis_results_export_2027-03.csv).
"""

LIS_OUTAGE = """LIS outage, 2 June
The LIS interface engine was down from 10:40 to 13:15 and lost everything it received after 11:00 (its disk filled).
The LIS team asks the middleware to send again every result received from 11:00 onwards.
"""

FW24 = """Hemora H5 firmware 2.4 release note (vendor)
- New parameter RETIC-HE (reticulocyte haemoglobin), reported after the standard panel.
- Unit strings follow SI notation: x10E9/L, x10E12/L.
- Instrument header carries the firmware version as a fourth component of the sender name.
"""

README = """Lab informatics share
captures/   raw analyser traffic captured on the line (what each analyser sends), one file per analyser and day
analysers/  the analyser list and vendor interface excerpts
rules/      result rule sets and ranges
field/      field captures and reports
lis/        LIS exports
orders/     LIS order files for host queries
notes/      protocol notes, memos
"""

if __name__ == "__main__":
    main()
