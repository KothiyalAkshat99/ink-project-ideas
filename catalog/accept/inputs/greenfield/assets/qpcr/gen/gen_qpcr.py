"""Synthetic qPCR instrument exports for the qpcr idea (deterministic).

Usage:  python -I gen_qpcr.py --out ../samples --truth ../truth [--seed 7] [--no-enrich]
        python -I gen_qpcr.py --bulk 200 [--bulk-melt 200] --out /some/dir --truth /some/dir/truth   (s10, not stored)

Model: per well the amplicon amount follows N[c+1] = N[c] * (1 + E * max(0, 1 - N[c]/Nmax)), fluorescence =
background + drift*c + gain*N + noise. The truth Cq is the noise-free crossing of the declared reference threshold
(baseline-subtracted RFU, linear interpolation in log space). Writes cycler-style CSV (old Cycler Manager with preamble,
newer Cycler Studio without), cycler melt exports, core-facility-style .xlsx (own zip+XML writer: shared strings, sparse rows,
numbers as text, a wrong <dimension>), block-cycler-style tab text, a 384-well plate and a FAM/HEX duplex plate.
Only stdlib + numpy.
"""
import argparse, json, math, os, random, zipfile
from xml.sax.saxutils import escape
import numpy as np

CYCLES = 40
REF_T = 200.0          # reference threshold, baseline-subtracted RFU (declared in ASSETS.md)
ROWS96, COLS96 = "ABCDEFGH", 12
ROWS384, COLS384 = "ABCDEFGHIJKLMNOP", 24
REFS = ["ACT", "EF1a", "UBI"]
TARGETS = ["DREB2", "NCED1", "AREB1", "P5CS", "TAS14", "LEA"]
EFF = {"ACT": 0.97, "EF1a": 0.93, "UBI": 1.01, "DREB2": 0.95, "NCED1": 0.92, "AREB1": 0.99,
       "P5CS": 0.90, "TAS14": 0.96, "LEA": 0.94}
BASE_CQ = {"ACT": 18.5, "EF1a": 20.2, "UBI": 21.0, "DREB2": 26.0, "NCED1": 27.2, "AREB1": 25.1,
           "P5CS": 24.6, "TAS14": 28.0, "LEA": 27.5}
TM = {"ACT": 82.4, "EF1a": 84.1, "UBI": 83.0, "DREB2": 81.6, "NCED1": 85.2, "AREB1": 80.9,
      "P5CS": 83.7, "TAS14": 79.8, "LEA": 82.9}
GROUPS = ["control", "mild", "severe", "rewatered"]
DAYS = [1, 3, 5, 7, 10]
# designed log2 fold change vs control per (gene, group); reference genes stable (0)
L2FC = {
    "DREB2": {"mild": 1.6, "severe": 3.4, "rewatered": 0.4},
    "NCED1": {"mild": 2.1, "severe": 4.2, "rewatered": 0.7},
    "AREB1": {"mild": 0.9, "severe": 1.8, "rewatered": 0.1},
    "P5CS": {"mild": 1.2, "severe": 2.6, "rewatered": -0.2},
    "TAS14": {"mild": 2.8, "severe": 5.1, "rewatered": 1.0},
    "LEA": {"mild": 1.9, "severe": 3.9, "rewatered": 0.6},
}
UBI_DRIFT = {"mild": 0.25, "severe": 0.55, "rewatered": 0.1}  # UBI is the least stable reference (geNorm truth)


REG = {}   # enrichment 2026-12-07: wells/raws of every written plate, filled as the generators run (no RNG use)


def wells96():
    return [f"{r}{c}" for r in ROWS96 for c in range(1, COLS96 + 1)]


def wells384():
    return [f"{r}{c}" for r in ROWS384 for c in range(1, COLS384 + 1)]


class Well:
    def __init__(self, well, sample, target, role, cq=None, eff=None, dye="SYBR", **kw):
        self.well, self.sample, self.target, self.role, self.dye = well, sample, target, role, dye
        self.cq = cq            # designed Cq at REF_T (None = no amplification)
        self.eff = eff if eff is not None else EFF.get(target, 0.95)
        self.kw = kw            # bg, drift, gain, nmax, spike, plateau_frac, noise
        self.flags = list(kw.pop("flags", []))


def simulate(w, rng):
    kw = w.kw
    bg = kw.get("bg", rng.uniform(380, 520))
    drift = kw.get("drift", rng.uniform(-0.6, 0.6))
    gain = kw.get("gain", 1.0)
    noise = kw.get("noise", 4.0)
    nmax = kw.get("nmax", 6000.0) * kw.get("plateau_frac", 1.0)
    c = np.arange(1, CYCLES + 1, dtype=float)
    sig = np.zeros(CYCLES)
    truth_cq = None
    if w.cq is not None:
        E = w.eff
        # choose N0 so that the noise-free signal crosses REF_T at the designed cq (early-phase approximation),
        # then measure the real crossing on the noise-free curve (that is the truth).
        n = REF_T / (gain * (1 + E) ** (w.cq - 1))
        vals = []
        for _ in range(CYCLES):
            vals.append(n)
            n = n * (1 + E * max(0.0, 1 - n / nmax))
        sig = gain * np.array(vals)
        truth_cq = crossing(sig, REF_T)
    raw = bg + drift * c + sig + rng.normal(0, noise, CYCLES)
    if "spike" in kw:
        cyc, amp = kw["spike"]
        raw[cyc - 1] += amp
    # enrichment 2026-12-07: remember the noise-free parts (no RNG use, outputs unchanged)
    w.sim = {"bg": float(bg), "drift": float(drift), "gain": float(gain), "nmax": float(nmax), "sig": sig.copy()}
    return np.round(raw, 2), truth_cq


def crossing(sig, t):
    for i in range(1, len(sig)):
        if sig[i - 1] < t <= sig[i]:
            a, b = math.log(sig[i - 1]), math.log(sig[i])
            return round(i + (math.log(t) - a) / (b - a), 4)  # cycle numbers are 1-based: index i-1 -> cycle i
    return None


def fmt_num(x, comma=False):
    s = f"{x:.2f}"
    return s.replace(".", ",") if comma else s


# ---------------------------------------------------------------- writers
def write_cycler_amp(path, wells, raws, preamble=None, crlf=True):
    nl = "\r\n" if crlf else "\n"
    order = [w.well for w in wells]
    lines = []
    if preamble:
        lines += preamble + [""]
    lines.append("," + "Cycle," + ",".join(order))
    for ci in range(CYCLES):
        lines.append("," + str(ci + 1) + "," + ",".join(fmt_num(raws[w.well][ci]) for w in wells))
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(nl.join(lines) + nl)


def melt_curve(w, rng, temps, dimer=None, bump=None):
    """-dF/dT peaks (Gaussian) integrated back to a melt RFU curve (decreasing)."""
    tm = TM.get(w.target, 82.0) + rng.normal(0, 0.05)
    deriv = np.zeros(len(temps))
    if w.cq is not None:
        deriv += 120 * np.exp(-0.5 * ((temps - tm) / 0.9) ** 2)
    peaks = [{"tm": round(tm, 3), "rel": 1.0}] if w.cq is not None else []
    if dimer:
        deriv += dimer * 120 * np.exp(-0.5 * ((temps - 74.0) / 1.1) ** 2)
        peaks.append({"tm": 74.0, "rel": dimer})
    if bump:
        deriv += bump * 120 * np.exp(-0.5 * ((temps - 77.5) / 0.4) ** 2)
    rfu = 3000 - np.concatenate([[0], np.cumsum(0.5 * (deriv[1:] + deriv[:-1]) * np.diff(temps))])
    rfu = rfu - 8 * (temps - temps[0]) + rng.normal(0, 1.5, len(temps))
    return np.round(rfu, 2), peaks


def write_cycler_melt(path, wells, temps, curves):
    lines = ["," + "Temperature," + ",".join(w.well for w in wells)]
    for i, t in enumerate(temps):
        lines.append("," + f"{t:.1f}" + "," + ",".join(fmt_num(curves[w.well][i]) for w in wells))
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("\r\n".join(lines) + "\r\n")


def write_map(path, wells, style="A1", extra=None, drop=()):
    rows = ["Well,Sample,Target,Role"]
    for w in wells:
        if w.well in drop:
            continue
        wid = w.well if style == "A1" else f"{w.well[0]}{int(w.well[1:]):02d}"
        s = f'"{w.sample}"' if "," in w.sample else w.sample
        rows.append(f"{wid},{s},{w.target},{w.role}")
    for e in extra or []:
        rows.append(e)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(rows) + "\n")


def col_letter(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def write_xlsx(path, sheets, dimension_override=None, numbers_as_text=()):
    """Minimal xlsx writer. sheets: list of (name, rows) with rows = list of lists (None = missing cell)."""
    sst, sst_idx = [], {}

    def si(s):
        if s not in sst_idx:
            sst_idx[s] = len(sst)
            sst.append(s)
        return sst_idx[s]

    sheet_xml = []
    for name, rows in sheets:
        out = []
        maxc = max(len(r) for r in rows)
        for ri, row in enumerate(rows):
            cells = []
            for ci, v in enumerate(row):
                if v is None:
                    continue  # sparse rows: missing <c>
                ref = f"{col_letter(ci)}{ri + 1}"
                if isinstance(v, (int, float)) and (ri, ci) not in numbers_as_text:
                    cells.append(f'<c r="{ref}"><v>{v}</v></c>')
                else:
                    cells.append(f'<c r="{ref}" t="s"><v>{si(str(v))}</v></c>')
            if cells:
                out.append(f'<row r="{ri + 1}">' + "".join(cells) + "</row>")
        dim = dimension_override or f"A1:{col_letter(maxc - 1)}{len(rows)}"
        sheet_xml.append(
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            f'<dimension ref="{dim}"/><sheetData>' + "".join(out) + "</sheetData></worksheet>")
    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Types xmlns="http://schemas.openxmlformats.org/'
          'package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.'
          'relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/'
          'workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
          + "".join(f'<Override PartName="/xl/worksheets/sheet{i + 1}.xml" ContentType="application/vnd.openxmlformats-'
                    'officedocument.spreadsheetml.worksheet+xml"/>' for i in range(len(sheets)))
          + '<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.'
            'spreadsheetml.sharedStrings+xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats'
            '.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/'
            'officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
    wb = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<workbook xmlns="http://schemas.openxmlformats.org/'
          'spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
          '<sheets>' + "".join(f'<sheet name="{escape(n)}" sheetId="{i + 1}" r:id="rId{i + 1}"/>'
                               for i, (n, _) in enumerate(sheets)) + '</sheets></workbook>')
    wbrels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.'
              'openxmlformats.org/package/2006/relationships">'
              + "".join(f'<Relationship Id="rId{i + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                        f'relationships/worksheet" Target="worksheets/sheet{i + 1}.xml"/>' for i in range(len(sheets)))
              + f'<Relationship Id="rId{len(sheets) + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                'relationships/sharedStrings" Target="sharedStrings.xml"/></Relationships>')
    sstx = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<sst xmlns="http://schemas.openxmlformats.org/'
            f'spreadsheetml/2006/main" count="{len(sst)}" uniqueCount="{len(sst)}">'
            + "".join(f"<si><t>{escape(s)}</t></si>" for s in sst) + "</sst>")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in [("[Content_Types].xml", ct), ("_rels/.rels", rels), ("xl/workbook.xml", wb),
                           ("xl/_rels/workbook.xml.rels", wbrels), ("xl/sharedStrings.xml", sstx)]:
            zi = zipfile.ZipInfo(name, (2025, 9, 12, 10, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, data)
        for i, x in enumerate(sheet_xml):
            zi = zipfile.ZipInfo(f"xl/worksheets/sheet{i + 1}.xml", (2025, 9, 12, 10, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, x)


# ---------------------------------------------------------------- plate builders
def bio_cq(gene, group, day, bio, rng, plate_offset=0.0):
    base = BASE_CQ[gene]
    fc = 0.0 if group == "control" else L2FC.get(gene, {}).get(group, 0.0) * (0.6 + 0.1 * day / 2 if day else 1)
    fc = min(fc, L2FC.get(gene, {}).get(group, 0.0) * 1.2) if group != "control" else 0.0
    if gene == "UBI":
        fc = -UBI_DRIFT.get(group, 0.0)
    eff = EFF[gene]
    # higher expression -> earlier Cq; convert log2 FC to cycles with the gene's own efficiency
    dcq = fc * math.log(2) / math.log(1 + eff)
    return base - dcq + rng.normal(0, 0.25) + plate_offset, fc


def place(slots, wells_list):
    out = []
    for wid, spec in zip(wells_list, slots):
        out.append(Well(wid, *spec[:3], **spec[3]))
    return out


def run_plate(wells, rng):
    raws, truth = {}, []
    for w in wells:
        raw, tcq = simulate(w, rng)
        raws[w.well] = raw
        truth.append({"well": w.well, "sample": w.sample, "target": w.target, "role": w.role, "dye": w.dye,
                      "efficiency": w.eff, "designed_cq": w.cq, "true_cq": tcq, "flags": w.flags})
    return raws, truth


def cycler_name(date, title, kind="Quantification Amplification Results", dye="SYBR"):
    return f"{date} {title} -  {kind}_{dye}.csv"


def preamble_old(fname, started):
    return [f"File Name,{fname}", "Created By User,admin", "Notes,", "ID,", f"Run Started,{started}",
            "Run Ended,", "Sample Vol,20", "Lid Temp,105", "Protocol File Name,SYBR_40cyc_melt.prcl",
            "Plate Setup File Name,", "Base Serial Number,CT0ZZ1234", "Optical Head Serial Number,780BR0000",
            "Cycler Manager Version,3.1.1517.0823"]


def gen_s1(out, tr, rng):
    d = os.path.join(out, "s1")
    os.makedirs(d, exist_ok=True)
    truth = {}
    for p in range(1, 4):
        slots = []
        genes = ["ACT", "DREB2", "NCED1", "AREB1"]
        samples = ["Ctrl d1 R1", "Ctrl d1 R2", "Ctrl d1 R3", "Severe d1 R1", "Severe d1 R2", "Severe d1 R3",
                   "Mild d1 R1", "Mild, d1 R2"]
        for g in genes:
            for s in samples:
                grp = "control" if s.startswith("Ctrl") else ("severe" if s.startswith("Severe") else "mild")
                cq, _ = bio_cq(g, grp, 1, 0, rng)
                for _ in range(3):
                    slots.append((s, g, "Unknown", {"bg": rng.uniform(400, 500)}))
                    slots[-1][3]["cq_"] = cq + rng.normal(0, 0.08)
        slots = slots[:96]
        wells = []
        for wid, (s, g, role, kw) in zip(wells96(), slots):
            cq = kw.pop("cq_")
            wells.append(Well(wid, s, g, role, cq=cq, **kw))
        # planted cases
        byw = {w.well: w for w in wells}
        if p == 1:
            w = byw["B7"]; w.cq = 24.3; w.kw["spike"] = (17, 800.0); w.flags.append("bubble_spike_c17")
            w = byw["H2"]; w.kw["drift"] = 3.0; w.flags.append("drift_3rfu_per_cycle")
            w = byw["C5"]; w.cq = 12.4; w.flags.append("early_amplifier")
            for wid in ("H11", "H12"):
                byw[wid].cq = None; byw[wid].sample = "NTC"; byw[wid].role = "NTC"; byw[wid].flags.append("no_amp")
            byw["G9"].cq = None; byw["G9"].flags.append("no_amp_dropout")
        if p == 2:
            byw["D4"].cq = None; byw["D4"].flags.append("no_amp_dropout")
            byw["E10"].kw["plateau_frac"] = 0.45; byw["E10"].flags.append("evaporated_low_plateau")
        if p == 3:
            byw["A1"].kw["noise"] = 12.0; byw["A1"].flags.append("noisy_baseline")
            byw["F6"].kw["hook"] = True
        raws, t = run_plate(wells, rng)
        if p == 3:  # hook curve: fluorescence falls back after plateau
            r = raws["F6"]
            r[30:] -= np.linspace(0, 900, CYCLES - 30)
            raws["F6"] = np.round(r, 2)
            for x in t:
                if x["well"] == "F6":
                    x["flags"].append("hook_curve")
        fn = cycler_name(f"2026-11-0{p + 2}", f"tomato drought pilot plate{p}")
        pre = preamble_old(fn.replace(".csv", ".pcrd"), f"0{p + 2}.11.2026 09:14:02") if p != 2 else None
        write_cycler_amp(os.path.join(d, fn), wells, raws, preamble=pre)
        REG.setdefault("s1", []).append((fn, wells, raws, t))
        extra = ["H12,,," + "" if p == 1 else None]
        write_map(os.path.join(d, f"map{p}.csv"), wells, style="A01" if p == 2 else "A1",
                  drop=("D12",) if p == 1 else ())
        truth[fn] = {"map": f"map{p}.csv", "wells": t, "map_missing_wells": ["D12"] if p == 1 else []}
    json.dump({"threshold_rfu": REF_T, "plates": truth}, open(os.path.join(tr, "truth_s1.json"), "w"), indent=1)


def triplicate_plate(rng, genes, samples, plant=None, offsets=None, nrt=(), ntc=True, day=1, quad=None):
    slots = []
    for g in genes:
        for s, grp in samples:
            cq, _ = bio_cq(g, grp, day, 0, rng, (offsets or {}).get(g, 0.0))
            n = 4 if quad and (s, g) == quad else 3
            for _ in range(n):
                slots.append([s, g, "Unknown", cq + rng.normal(0, 0.07), []])
        if ntc:
            slots.append(["NTC", g, "NTC", None, []])
        for s in nrt:
            cq, _ = bio_cq(g, "control", day, 0, rng)
            slots.append([s + " -RT", g, "NRT", None, []])
    return slots


def gen_s2(out, tr, rng):
    d = os.path.join(out, "s2"); os.makedirs(d, exist_ok=True)
    truth = {}
    samples = [(f"Ctrl d3 R{i}", "control") for i in (1, 2, 3)] + [(f"Severe d3 R{i}", "severe") for i in (1, 2, 3)]
    for p in range(1, 5):
        genes = [["ACT", "DREB2", "NCED1", "AREB1"], ["ACT", "P5CS", "TAS14", "LEA"],
                 ["EF1a", "DREB2", "NCED1", "AREB1"], ["UBI", "P5CS", "TAS14", "LEA"]][p - 1]
        slots = triplicate_plate(rng, genes, samples, nrt=("Ctrl d3 R1",), quad=("Severe d3 R2", genes[1]) if p == 3 else None)
        wells = [Well(wid, s, g, role, cq=cq, flags=fl) for wid, (s, g, role, cq, fl) in zip(wells96(), slots)]
        byg = {}
        for w in wells:
            byg.setdefault((w.sample, w.target), []).append(w)
        # planted replicate cases
        if p == 1:
            a = byg[("Ctrl d3 R2", "DREB2")]; a[1].cq = a[0].cq + 0.12; a[2].cq = a[0].cq + 1.05
            a[2].flags.append("outlier_drop")
            b = byg[("Severe d3 R1", "NCED1")]; b[0].cq -= 0.0; b[1].cq = b[0].cq + 0.62; b[2].cq = b[0].cq + 1.30
            for x in b: x.flags.append("spread_flag_all")
            c = byg[("Severe d3 R3", "AREB1")]; c[1].cq = None; c[2].cq = None; c[0].flags.append("single_valid_sd_blank")
            n = byg[("NTC", "NCED1")][0]; n.cq = 36.8; n.kw["plateau_frac"] = 0.12; n.flags.append("ntc_late_dimer")
            r = byg[("Ctrl d3 R1 -RT", "DREB2")][0]; base = byg[("Ctrl d3 R1", "DREB2")][0].cq
            r.cq = base + 3.4; r.flags.append("nrt_gDNA_within_5")
        if p == 2:
            n = byg[("NTC", "TAS14")][0]; n.cq = 27.9; n.flags.append("ntc_contamination_assay_flag")
            a = byg[("Ctrl d3 R3", "P5CS")]; a[0].cq = a[1].cq - 0.71; a[2].cq = a[1].cq + 0.18; a[0].flags.append("outlier_drop")
            r = byg[("Ctrl d3 R1 -RT", "LEA")][0]; r.cq = 35.6; r.flags.append("nrt_far_ok")
        if p == 3:
            q = byg[("Severe d3 R2", genes[1])]; q[3].cq = q[0].cq + 1.4; q[3].flags.append("grubbs_n4_outlier")
        if p == 4:
            a = byg[("Ctrl d3 R1", "LEA")]
            for x in a: x.cq = 35.6 + rng.normal(0, 0.2); x.flags.append("late_gt35")
        raws, t = run_plate(wells, rng)
        fn = cycler_name(f"2026-11-1{p}", f"drought d3 plate{p}")
        write_cycler_amp(os.path.join(d, fn), wells, raws)
        write_map(os.path.join(d, f"map{p}.csv"), wells)
        REG.setdefault("s2", []).append((fn, wells, raws, t))
        truth[fn] = {"map": f"map{p}.csv", "wells": t}
    json.dump({"threshold_rfu": REF_T, "rules": "drop one replicate when >0.5 from the other two and those agree "
               "within 0.3; flag all when spread >0.5 without a clear outlier; Grubbs only n>=4; NTC late = Cq>35 "
               "with plateau <25% of assay median; NRT gDNA when within 5 cycles", "plates": truth},
              open(os.path.join(tr, "truth_s2.json"), "w"), indent=1)


def gen_s3(out, tr, rng):
    d = os.path.join(out, "s3"); os.makedirs(d, exist_ok=True)
    samples = []
    for grp in GROUPS[:3]:
        for r in (1, 2, 3):
            samples.append((f"{grp[:4].capitalize()} d5 R{r}", grp))
    truth = {"plates": {}, "fold_changes": {}}
    for p, genes in ((1, ["ACT", "DREB2", "NCED1"]), (2, ["ACT", "AREB1", "P5CS"])):
        slots = triplicate_plate(rng, genes, samples, ntc=True, day=5)
        wells = [Well(wid, s, g, role, cq=cq) for wid, (s, g, role, cq, fl) in zip(wells96(), slots)]
        if p == 2:
            for w in wells:
                if w.sample == "Mild d5 R3" and w.target == "ACT":
                    w.cq = None; w.flags.append("reference_failed_sample_excluded")
        raws, t = run_plate(wells, rng)
        fn = cycler_name(f"2026-11-2{p}", f"drought d5 ddCq plate{p}")
        write_cycler_amp(os.path.join(d, fn), wells, raws)
        write_map(os.path.join(d, f"map{p}.csv"), wells)
        REG.setdefault("s3", []).append((fn, wells, raws, t))
        truth["plates"][fn] = {"wells": t}
    with open(os.path.join(d, "design.txt"), "w", encoding="utf-8") as f:
        f.write("# drought d5, Hana\n# group order as wanted in the output\nreference\tACT\ncalibrator\tcontrol\n")
        f.write("plates\t" + "\t".join(sorted(truth["plates"])) + "\n\n")
        f.write("sample\tgroup\tbio_rep\n")
        for s, g in samples:
            f.write(f"{s}\t{g}\t{s[-2:]}\n")
        f.write("Seve d5 R4\tsevere\tR4\n")  # in design, not on any plate -> warning
    truth["fold_changes"] = {g: {grp: L2FC[g].get(grp) for grp in ("mild", "severe")} for g in ("DREB2", "NCED1", "AREB1", "P5CS")}
    truth["note"] = "designed log2FC scaled by day factor 0.6+0.1*day/2 capped at 1.2x; truth fold changes for checks are recomputed from true_cq with the declared 2^-ddCq method"
    truth["design_missing_sample"] = "Seve d5 R4"
    json.dump(truth, open(os.path.join(tr, "truth_s3.json"), "w"), indent=1)


def gen_s4(out, tr, rng):
    d = os.path.join(out, "s4"); os.makedirs(d, exist_ok=True)
    assays = {"A_DREB2": 0.998, "B_NCED1": 0.896, "C_AREB1": 1.04, "D_P5CS": 0.95, "E_TAS14": 0.97, "F_LEA": 0.94}
    truth = {}
    for name, E in assays.items():
        slope = -1 / math.log10(1 + E)
        slots = []
        q0 = 1e6
        for i in range(7):
            q = q0 / 4 ** i
            cq = 14.0 + slope * (math.log10(q) - math.log10(q0)) * -1 * -1
            cq = 14.0 - slope * (math.log10(q0) - math.log10(q))
            for r in range(3):
                kw = {}
                c = cq + rng.normal(0, 0.06)
                if name == "D_P5CS" and i == 6:
                    c = cq + [-0.9, 0.4, 1.3][r]
                if name == "E_TAS14" and i == 0:
                    c = cq + 2.6 + rng.normal(0, 0.05)   # inhibited top point
                slots.append((f"Std{i + 1} {q:g}", name.split("_")[1], "Std", c, q, E))
        for u, cq in (("Unk ctrl", 19.5), ("Unk severe", 16.2), ("Unk late", 31.5)):
            for r in range(3):
                slots.append((u, name.split("_")[1], "Unknown", cq + rng.normal(0, 0.06), None, E))
        slots.append(("NTC", name.split("_")[1], "NTC", None, None, E))
        wells = [Well(wid, s, g, role, cq=cq, eff=E) for wid, (s, g, role, cq, q, E) in zip(wells96(), slots)]
        raws, t = run_plate(wells, rng)
        for x, s in zip(t, slots):
            x["quantity"] = s[4]
        fn = cycler_name("2026-12-01", f"stdcurve {name}")
        write_cycler_amp(os.path.join(d, fn), wells, raws)
        write_map(os.path.join(d, f"map_{name}.csv"), wells,
                  extra=None)
        REG.setdefault("s4", []).append((fn, wells, raws, t, name, E, slots))
        truth[fn] = {"assay": name, "efficiency": E, "slope": round(slope, 4), "wells": t,
                     "notes": {"D_P5CS": "most dilute point SD ~1.1 -> exclude", "E_TAS14": "top point inhibited"}.get(name)}
    json.dump(truth, open(os.path.join(tr, "truth_s4.json"), "w"), indent=1)


def study_plate_wells(rng, genes, samples, day, plate_gain, irc_shift, drop_irc=False):
    slots = []
    for g in genes:
        for s, grp in samples:
            cq, fc = bio_cq(g, grp, day, 0, rng)
            for _ in range(3):
                slots.append((s, g, "Unknown", cq + rng.normal(0, 0.07)))
        if not drop_irc:
            for _ in range(3):
                slots.append(("IRC", g, "IRC", BASE_CQ[g] - 1.0 + rng.normal(0, 0.05)))
        slots.append(("NTC", g, "NTC", None))
    return slots


def gen_study(out, tr, rng, n_plates, tag, melt_plates=0, start_day=0):
    d = os.path.join(out, tag); os.makedirs(d, exist_ok=True)
    plates = []
    truth = {"plates": {}, "designed_l2fc": L2FC, "ubi_drift": UBI_DRIFT}
    gene_sets = [["ACT", "EF1a", "UBI", "DREB2"], ["ACT", "EF1a", "UBI", "NCED1"], ["ACT", "EF1a", "UBI", "AREB1"],
                 ["ACT", "EF1a", "UBI", "P5CS"], ["ACT", "EF1a", "UBI", "TAS14"], ["ACT", "EF1a", "UBI", "LEA"]]
    temps_std = np.round(np.arange(65.0, 95.01, 0.5), 1)
    for p in range(1, n_plates + 1):
        day = DAYS[(p - 1) // 6 % 5]
        genes = gene_sets[(p - 1) % 6]
        samples = [(f"{g[:4].capitalize()} d{day} R{r}", g) for g in ("control", "severe") for r in (1, 2)]
        gain = rng.uniform(0.8, 1.25)           # lamp/optics differences between runs -> plate effect
        offs = rng.normal(0, 0.35)              # run-to-run Cq shift the IRC corrects
        slots = study_plate_wells(rng, genes, samples, day, gain, offs, drop_irc=(p == 17))
        wells = []
        for wid, (s, g, role, cq) in zip(wells96(), slots):
            wells.append(Well(wid, s, g, role, cq=None if cq is None else cq + offs, gain=gain))
        if p == 9:
            for w in wells:
                w.kw["drift"] = 2.2
        if p == 23:
            wells[5].cq = None
        raws, t = run_plate(wells, rng)
        date = f"2026-{(p - 1) // 6 + 3:02d}-{(p * 3) % 27 + 1:02d}"
        fn = cycler_name(date, f"drought study P{p:02d}")
        write_cycler_amp(os.path.join(d, fn), wells, raws)
        write_map(os.path.join(d, f"P{p:02d}_map.csv"), wells)
        plates.append((fn, f"P{p:02d}_map.csv"))
        REG.setdefault(tag, []).append((fn, wells, raws, t, {"p": p, "day": day, "gain": gain, "offs": offs,
                                                              "date": date, "genes": genes}))
        truth["plates"][fn] = {"day": day, "gain": round(gain, 4), "run_offset_cycles": round(offs, 4),
                               "missing_irc": p == 17, "drifted_baseline": p == 9, "wells": t}
        if p <= melt_plates:
            temps = temps_std if p != 3 else np.round(np.concatenate([np.arange(65.0, 80.0, 0.5),
                                                                     np.arange(80.0, 95.01, 0.3)]), 1)
            curves, mt = {}, []
            for i, w in enumerate(wells):
                dimer = 0.15 if (w.role == "NTC" and w.target in ("NCED1", "TAS14")) or (p == 2 and i in (4, 5)) else None
                bump = 0.03 if (p == 4 and i in (10, 11)) else None
                curves[w.well], peaks = melt_curve(w, rng, temps, dimer=dimer, bump=bump)
                mt.append({"well": w.well, "peaks": peaks, "noise_bump_3pct": bool(bump)})
            write_cycler_melt(os.path.join(d, fn.replace("Quantification Amplification Results", "Melt Curve RFU Results")),
                           wells, temps, curves)
            truth["plates"][fn]["melt"] = mt
    with open(os.path.join(d, "study.txt"), "w", encoding="utf-8") as f:
        f.write("# drought study 2026, Hana. run<TAB>map\n")
        for fn, mp in plates:
            f.write(f"{fn}\t{mp}\n")
        f.write("\n[design]\nreference\tACT\ncalibrator\tcontrol\nirc_sample\tIRC\n")
    json.dump(truth, open(os.path.join(tr, f"truth_{tag}.json"), "w"), indent=1)


def gen_s7(out, tr):
    d = os.path.join(out, "s7"); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "efficiencies.csv"), "w", encoding="utf-8") as f:
        f.write("assay,efficiency_pct,source\n")
        for g, e in EFF.items():
            f.write(f"{g},{e * 100:.1f},stdcurve 2026-12-01\n")
    json.dump({"efficiency": EFF, "ubi_least_stable": True, "note": "geNorm truth: UBI drifts with treatment "
               "(UBI_DRIFT), ACT/EF1a stable; exclusion order UBI first"}, open(os.path.join(tr, "truth_s7.json"), "w"), indent=1)


def gen_s8(out, tr, rng):
    d = os.path.join(out, "s8"); os.makedirs(d, exist_ok=True)
    truth = {}
    samples = [("Ctrl d7 R1", "control"), ("Severe d7 R1", "severe")]

    def qs_rows(wells, raws, sheetname_ver, comma=False, delta=True):
        rows = [["Block Type", "96-Well Block (0.2mL)"], ["Experiment Name", "drought_d7_QS"],
                ["Instrument Type", "RT-System 96"], ["Passive Reference", "ROX"], [None], []]
        rows.append(["Well", "Well Position", "Cycle", "Target Name", "Rn", "Delta Rn"])
        for i, w in enumerate(wells):
            for c in range(CYCLES):
                rn = raws[w.well][c] / 1000.0
                drn = rn - float(np.median(raws[w.well][2:14])) / 1000.0
                v = [i + 1, w.well, c + 1, w.target, round(rn, 5), round(drn, 5)]
                if comma:
                    v[4] = f"{v[4]:.5f}".replace(".", ","); v[5] = f"{v[5]:.5f}".replace(".", ",")
                rows.append(v)
        return rows

    for name, ver, comma, dim in (("core96_drought_d7_v1.xlsx", "Amplification Data", False, None),
                                  ("core96_drought_d7_EU.xlsx", "Amplification Data", True, None),
                                  ("core_old.xlsx", "Raw Data", False, "A1")):
        slots = triplicate_plate(rng, ["ACT", "DREB2", "NCED1", "AREB1"], samples, day=7)
        wells = [Well(wid, s, g, role, cq=cq) for wid, (s, g, role, cq, fl) in zip(wells96(), slots)]
        raws, t = run_plate(wells, rng)
        rows = qs_rows(wells, raws, ver, comma)
        nat = {(10 + k, 4) for k in range(0, 40, 7)}  # a few Rn values stored as text
        write_xlsx(os.path.join(d, name), [(ver, rows), ("Results", [["Well", "Sample Name"]] +
                   [[w.well, w.sample] for w in wells])], dimension_override=dim, numbers_as_text=nat)
        truth[name] = {"sheet": ver, "decimal_comma": comma, "dimension_tag": dim or "full", "wells": t}
        REG.setdefault("s8", {})[name] = (wells, raws, t)
    # block-cycler text export (long format, Pos as A1 in one block and as 1..96 index in the other)
    slots = triplicate_plate(rng, ["ACT", "TAS14", "LEA"], samples, day=7)
    wells = [Well(wid, s, g, role, cq=cq) for wid, (s, g, role, cq, fl) in zip(wells96(), slots)]
    raws, t = run_plate(wells, rng)
    with open(os.path.join(d, "blockcycler_core_2026-12-04.txt"), "w", encoding="latin-1", newline="") as f:
        f.write("Experiment: Hana_drought_d7  Selected Filter: SYBR Green I / HRM Dye (465-510)\r\n")
        f.write("SamplePos\tSampleName\tProg\tSeg\tCycle\tTime\tTemp\t465-510\r\n")
        for i, w in enumerate(wells):
            pos = w.well if i < 48 else str(i + 1)
            for c in range(CYCLES):
                f.write(f"{pos}\t{w.sample}\t2\t2\t{c + 1}\t{c * 41.5 + 600:.1f}\t72.00\t{raws[w.well][c] / 100:.4f}\r\n")
    REG.setdefault("s8", {})["blockcycler_core_2026-12-04.txt"] = (wells, raws, t)
    truth["blockcycler_core_2026-12-04.txt"] = {"pos_style": "A1 for first 48 rows, index for the rest", "wells": t,
                                           "scale": "fluorescence /100"}
    # 384-well core-facility plate
    w384 = wells384()
    slots = []
    for g in ["ACT", "EF1a", "DREB2", "NCED1", "AREB1", "P5CS", "TAS14", "LEA"]:
        for s, grp in [(f"{x[:4].capitalize()} d7 R{r}", x) for x in GROUPS for r in (1, 2, 3)]:
            cq, _ = bio_cq(g, grp, 7, 0, rng)
            for _ in range(2):
                slots.append((s, g, "Unknown", cq + rng.normal(0, 0.08)))
    wells = [Well(wid, s, g, role, cq=cq) for wid, (s, g, role, cq) in zip(w384, slots)]
    raws, t = run_plate(wells, rng)
    rows = qs_rows(wells, raws, "Amplification Data")
    rows[0][1] = "384-Well Block"
    write_xlsx(os.path.join(d, "core384_drought_d7.xlsx"), [("Amplification Data", rows)])
    truth["core384_drought_d7.xlsx"] = {"wells": t}
    REG.setdefault("s8", {})["core384_drought_d7.xlsx"] = (wells, raws, t)
    # duplex: FAM + HEX in the same wells, cycler writes one file per fluorophore
    slots = triplicate_plate(rng, ["DREB2"], [(f"Ctrl d7 R{r}", "control") for r in (1, 2, 3)] +
                             [(f"Severe d7 R{r}", "severe") for r in (1, 2, 3)], day=7)
    famw = [Well(wid, s, "DREB2", role, cq=cq, dye="FAM") for wid, (s, g, role, cq, fl) in zip(wells96(), slots)]
    hexw = [Well(w.well, w.sample, "ACT", w.role, cq=None if w.cq is None else bio_cq("ACT", "control", 7, 0, rng)[0],
                 dye="HEX") for w in famw]
    rf, tf = run_plate(famw, rng)
    rh, th = run_plate(hexw, rng)
    write_cycler_amp(os.path.join(d, cycler_name("2026-12-05", "Joris duplex DREB2-ACT", dye="FAM").replace("_FAM", "_FAM")), famw, rf)
    write_cycler_amp(os.path.join(d, cycler_name("2026-12-05", "Joris duplex DREB2-ACT", dye="HEX")), hexw, rh)
    with open(os.path.join(d, "duplex_map.csv"), "w", encoding="utf-8") as f:
        f.write("Well,Sample,Target,Role,Dye\n")
        for a, b in zip(famw, hexw):
            f.write(f"{a.well},{a.sample},DREB2,{a.role},FAM\n{b.well},{b.sample},ACT,{b.role},HEX\n")
    truth["duplex"] = {"FAM": tf, "HEX": th}
    json.dump(truth, open(os.path.join(tr, "truth_s8.json"), "w"), indent=1)


def gen_s9(out, tr):
    d = os.path.join(out, "s9"); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "design_joris.txt"), "w", encoding="utf-8", newline="") as f:
        f.write("sample\tgroup\tbio_rep\r\n")
        for grp in GROUPS:
            for r in (1, 2, 3):
                g = grp + (" " if (grp == "severe" and r == 2) else "")
                f.write(f"{grp[:4].capitalize()} d10 R{r}\t{g}\tR{r}\r\n")
        f.write("Ctrl d10 R2\tcontrol\tR2\r\n")  # duplicate sample id (line 14)
        f.write("Col-0 & dreb2<ko> d10 R1\tmutant\tR1\r\n")
    json.dump({"design_joris": {"trailing_space_group_line": 9, "duplicate_sample_line": 14,
                                "escape_needed": "Col-0 & dreb2<ko> d10 R1"}}, open(os.path.join(tr, "truth_s9.json"), "w"), indent=1)


# ================================================================ enrichment 2026-12-07
# Everything below is additive: it only reads REG (filled while the original generators ran) and draws from NEW
# random streams (np.random.default_rng(ENRICH_SEED + k)), so every file written above stays byte-identical.
# New inputs go to new folders (s2_plate5, s3_days, s4_v2, s5_v2, s6, s8_v2); new truth to truth_sN_enrich.json.
ENRICH_SEED = 20261207
CYC = np.arange(1, CYCLES + 1, dtype=float)


def _r(x, n=4):
    return None if x is None else round(float(x), n)


def _mean(v):
    return math.fsum(v) / len(v)


def _sd(v):
    if len(v) < 2:
        return None
    m = _mean(v)
    return math.sqrt(math.fsum((x - m) ** 2 for x in v) / (len(v) - 1))


def _median(v):
    v = sorted(v)
    n = len(v)
    return v[n // 2] if n % 2 else 0.5 * (v[n // 2 - 1] + v[n // 2])


def _dump(obj, tr, name):
    with open(os.path.join(tr, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1)
        f.write("\n")


def true_baseline(w):
    return w.sim["bg"] + w.sim["drift"] * CYC


def sdm_cycle(sig):
    """Second-derivative maximum of a curve sampled at cycles 1..N: central 2nd difference at each inner cycle,
    then the vertex of the parabola through the maximum and its two neighbours (stated reference method)."""
    sig = np.asarray(sig, dtype=float)
    d2 = sig[2:] - 2 * sig[1:-1] + sig[:-2]          # d2[k] belongs to cycle k + 2
    k = int(np.argmax(d2))
    off = 0.0
    if 0 < k < len(d2) - 1:
        a, b, c = d2[k - 1], d2[k], d2[k + 1]
        den = a - 2 * b + c
        off = 0.5 * (a - c) / den if den else 0.0
    return k + 2 + off


# ---------------------------------------------------------------- statistics (own, stdlib only)
def _betacf(a, b, x):
    tiny, eps = 1e-300, 1e-16
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 20000):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d; d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c; c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d; d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c; c = c if abs(c) > tiny else tiny
        de = d * c
        h *= de
        if abs(de - 1.0) < eps:
            break
    return h


def betai(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1 - x) / b


def t_p2(t, df):
    """two-sided p of Student t"""
    return betai(df / 2.0, 0.5, df / (df + t * t))


def t_cdf(t, df):
    p = 0.5 * t_p2(abs(t), df)
    return 1 - p if t >= 0 else p


def t_ppf(q, df):
    lo, hi = -1e3, 1e3
    for _ in range(300):
        mid = 0.5 * (lo + hi)
        if t_cdf(mid, df) < q:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def welch(a, b):
    """b vs a (treatment minus control)"""
    n1, n2 = len(a), len(b)
    m1, m2 = _mean(a), _mean(b)
    v1, v2 = _sd(a) ** 2, _sd(b) ** 2
    se2 = v1 / n1 + v2 / n2
    se = math.sqrt(se2)
    t = (m2 - m1) / se
    df = se2 ** 2 / ((v1 / n1) ** 2 / (n1 - 1) + (v2 / n2) ** 2 / (n2 - 1))
    p = t_p2(t, df)
    q = t_ppf(0.975, df)
    return {"n_control": n1, "n_treatment": n2, "mean_log2fc": m2 - m1, "sd_control": math.sqrt(v1),
            "sd_treatment": math.sqrt(v2), "se": se, "t": t, "df": df, "p": p, "t_975": q,
            "ci95_low": m2 - m1 - q * se, "ci95_high": m2 - m1 + q * se}


def bh(ps):
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    adj = [0.0] * m
    run = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        run = min(run, ps[i] * m / rank)
        adj[i] = min(1.0, run)
    return adj


def grubbs_crit(n, alpha, two_sided=True):
    a = alpha / (2 * n) if two_sided else alpha / n
    t = t_ppf(1 - a, n - 2)
    return (n - 1) / math.sqrt(n) * math.sqrt(t * t / (n - 2 + t * t))


def ols(x, y):
    n = len(x)
    mx, my = _mean(x), _mean(y)
    sxx = math.fsum((a - mx) ** 2 for a in x)
    sxy = math.fsum((a - mx) * (b - my) for a, b in zip(x, y))
    m = sxy / sxx
    b = my - m * mx
    res = [yy - (m * xx + b) for xx, yy in zip(x, y)]
    sse = math.fsum(r * r for r in res)
    sst = math.fsum((yy - my) ** 2 for yy in y)
    s2 = sse / (n - 2) if n > 2 else float("nan")
    se_m = math.sqrt(s2 / sxx) if n > 2 else None
    se_b = math.sqrt(s2 * (1.0 / n + mx * mx / sxx)) if n > 2 else None
    E = 10 ** (-1 / m) - 1
    se_E = (10 ** (-1 / m) * math.log(10) / (m * m) * se_m) if se_m is not None else None
    return {"slope": m, "intercept": b, "r2": 1 - sse / sst, "slope_se": se_m, "intercept_se": se_b,
            "efficiency": E, "efficiency_se_delta_method": se_E, "n": n}


def _rd(d, n=6):
    """round all floats in a (nested) dict/list for the truth files"""
    if isinstance(d, float):
        return round(d, n)
    if isinstance(d, dict):
        return {k: _rd(v, n) for k, v in d.items()}
    if isinstance(d, (list, tuple)):
        return [_rd(v, n) for v in d]
    return d


# ---------------------------------------------------------------- s1: curve QC, curves export, SDM, baselines
def enrich_s1(tr):
    out = {"definitions": {
        "corrected_rfu": "raw RFU minus the true baseline line (bg + drift*cycle); 'noise_free' is gain*N of the "
                         "kinetic model (no noise, no spike, no hook); 'raw_minus_true_baseline' keeps the noise, the "
                         "B7 cycle-17 bubble (+800) and the F6 hook (export, not repair)",
        "plateau_ratio": "max(raw - true baseline) of the well / median of that value over the amplifying wells of the "
                         "plate; low_plateau when < 0.60 (evaporated well ~0.45, every other amplifying well >= 0.85)",
        "hook_fall": "(max - mean of cycles 39-40) / max of raw - true baseline, amplifying wells only; hook when > 0.10",
        "no_amp": "designed without template; measured rise (max of raw - true baseline) < 10 x baseline noise SD "
                  "(SD of raw - true baseline over cycles 3-15)",
        "sdm_cycle": "second-derivative maximum of the noise-free model curve: central 2nd difference per inner "
                     "cycle, parabolic vertex through the maximum and its neighbours",
        "baseline": "true baseline per well: RFU = intercept_c0 + slope * cycle (cycle 1-based)",
        "manual_threshold_200": "Cq for --threshold 200 = true_cq in truth_s1.json (the 200 RFU crossing)",
        "tolerance_note": "the idea's +-1 RFU for corrected curves is below the export noise (sigma 4 RFU per cycle) "
                          "and the baseline-fit error; compare against raw_minus_true_baseline with +-5 RFU, or "
                          "against noise_free with +-15 RFU"},
        "plates": {}}
    for fn, wells, raws, t in REG["s1"]:
        meas = {w.well: raws[w.well] - true_baseline(w) for w in wells}
        amp = [w for w in wells if w.cq is not None]
        mx = {w.well: float(np.max(meas[w.well])) for w in amp}
        med = _median(list(mx.values()))
        per, low, hook, noamp = {}, [], [], []
        for w in wells:
            m = meas[w.well]
            noise_sd = float(np.std(m[2:15], ddof=1))
            d = {"baseline_slope": _r(w.sim["drift"]), "baseline_intercept_c0": _r(w.sim["bg"]),
                 "noise_sd_c3_15": _r(noise_sd), "rise": _r(float(np.max(m)))}
            if w.cq is None:
                noamp.append(w.well)
                d["rise_over_10sd"] = _r(float(np.max(m)) / (10 * noise_sd))
            else:
                ratio = mx[w.well] / med
                fall = (mx[w.well] - float(np.mean(m[-2:]))) / mx[w.well]
                d.update({"plateau_ratio": _r(ratio), "hook_fall": _r(fall), "sdm_cycle": _r(sdm_cycle(w.sim["sig"]))})
                if ratio < 0.60:
                    low.append(w.well)
                if fall > 0.10:
                    hook.append(w.well)
            per[w.well] = d
        rat = [per[w.well]["plateau_ratio"] for w in amp if w.well not in low]
        fal = [per[w.well]["hook_fall"] for w in amp if w.well not in hook]
        entry = {"no_amp": noamp, "low_plateau": low, "hook": hook,
                 "flag_counts": {"no_amp": len(noamp), "low_plateau": len(low), "hook": len(hook)},
                 "margins": {"min_plateau_ratio_unflagged": min(rat), "max_hook_fall_unflagged": max(fal)},
                 "wells": per}
        if "plate1" in fn:
            cur = {}
            for wid, why in (("B7", "bubble spike c17"), ("H2", "drift 3 RFU/cycle"), ("C5", "early amplifier")):
                w = next(x for x in wells if x.well == wid)
                cur[wid] = {"why": why, "true_cq": _r(crossing(w.sim["sig"], REF_T)),
                            "sdm_cycle": _r(sdm_cycle(w.sim["sig"])),
                            "noise_free": [_r(v, 3) for v in w.sim["sig"]],
                            "raw_minus_true_baseline": [_r(v, 3) for v in meas[wid]]}
            entry["curves"] = cur
        out["plates"][fn] = entry
    out["curves_rows_expected"] = sum(len(w) for _, w, _, _ in REG["s1"]) * CYCLES
    _dump(_rd(out), tr, "truth_s1_enrich.json")
    return out


# ---------------------------------------------------------------- s2: rules, QC summary, exclusions, wide matrix
def rep_rule(vals, L, agree=0.3, alpha=0.05):
    """vals: [(well, cq)] valid wells of one sample x target. Returns dropped, flagged, info."""
    n = len(vals)
    info = {}
    if n >= 4:
        cs = [c for _, c in vals]
        m, s = _mean(cs), _sd(cs)
        dev = [abs(c - m) / s for c in cs]
        i = max(range(n), key=lambda k: dev[k])
        crit = grubbs_crit(n, alpha)
        info = {"method": "grubbs", "G": dev[i], "G_crit": crit, "alpha": alpha}
        return ([vals[i][0]] if dev[i] > crit else []), [], info
    if n == 3:
        cand, dists = [], []
        for i in range(3):
            o = [vals[j][1] for j in range(3) if j != i]
            dist = abs(vals[i][1] - _mean(o))
            agree_d = abs(o[0] - o[1])
            dists.append((dist, agree_d))
            if agree_d <= agree and dist > L:
                cand.append((dist, i))
        rng_ = max(c for _, c in vals) - min(c for _, c in vals)
        near = min([abs(rng_ - L)] + [abs(dd - L) for dd, ag in dists if ag <= agree] +
                   [abs(ag - agree) for dd, ag in dists if dd > L])
        info = {"method": "rule", "range": rng_, "decision_margin": near}
        if cand:
            cand.sort()
            return [vals[cand[-1][1]][0]], [], info
        if rng_ > L:
            return [], [w for w, _ in vals], info
        return [], [], info
    if n == 2:
        d = abs(vals[0][1] - vals[1][1])
        info = {"method": "pair", "range": d, "decision_margin": abs(d - L)}
        return [], ([w for w, _ in vals] if d > L else []), info
    return [], [], {"method": "single" if n == 1 else "none"}


def _plateau(raws, w):
    return float(np.max(raws[w.well] - true_baseline(w)))


def s2_tables(plates, L, exclusions=None):
    """reference replicate/QC tables on true_cq. exclusions: {(plate_key, well): reason}"""
    exclusions = exclusions or {}
    res = {}
    for key, fn, wells, raws, t in plates:
        tc = {x["well"]: x["true_cq"] for x in t}
        groups = {}
        for w in wells:
            groups.setdefault((w.role, w.sample, w.target), []).append(w)
        assays = []
        for w in wells:
            if w.target not in assays:
                assays.append(w.target)
        amp_plateaus = {}
        for w in wells:
            if w.role == "Unknown" and tc[w.well] is not None:
                amp_plateaus.setdefault(w.target, []).append(_plateau(raws, w))
        rows, qc = [], {}
        for g in assays:
            q = {"wells_used": 0, "wells_dropped": 0, "wells_flagged": 0, "wells_no_amp": 0, "wells_manual": 0,
                 "late_gt35": 0, "ntc": "ok", "nrt": "none"}
            for (role, s, tg), ws in groups.items():
                if tg != g:
                    continue
                if role == "Unknown":
                    man = [w for w in ws if (key, w.well) in exclusions]
                    valid = [(w.well, tc[w.well]) for w in ws if tc[w.well] is not None and w not in man]
                    q["wells_no_amp"] += sum(1 for w in ws if tc[w.well] is None)
                    dropped, flagged, info = rep_rule(valid, L)
                    kept = [c for wid, c in valid if wid not in dropped]
                    q["wells_used"] += len(kept); q["wells_dropped"] += len(dropped)
                    q["wells_flagged"] += len(flagged); q["wells_manual"] += len(man)
                    q["late_gt35"] += sum(1 for c in kept if c > 35)
                    rows.append({"sample": s, "target": g, "n": len(kept),
                                 "mean_cq": _mean(kept) if kept else None, "sd_cq": _sd(kept),
                                 "dropped": dropped, "flagged": flagged,
                                 "manual": [{"well": w.well, "reason": "manual: " + exclusions[(key, w.well)]} for w in man],
                                 "no_amp": [w.well for w in ws if tc[w.well] is None],
                                 "late_gt35": sum(1 for c in kept if c > 35), "rule": info})
                elif role == "NTC":
                    for w in ws:
                        c = tc[w.well]
                        if c is None:
                            continue
                        ratio = _plateau(raws, w) / _median(amp_plateaus[g])
                        q["ntc"] = "ntc_late" if (c > 35 and ratio < 0.25) else "contamination"
                        q["ntc_cq"] = c; q["ntc_plateau_ratio"] = ratio
                elif role == "NRT":
                    for w in ws:
                        c = tc[w.well]
                        plus = [tc[x.well] for x in groups.get(("Unknown", s.replace(" -RT", ""), g), [])
                                if tc[x.well] is not None]
                        if c is None:
                            q["nrt"] = "ok"
                        else:
                            gap = c - _mean(plus)
                            q["nrt"] = "gDNA" if gap < 5 else "ok"
                            q["nrt_cq"] = c; q["nrt_gap_cycles"] = gap
            qc[g] = q
        res[key] = {"file": fn, "assays": assays, "rows": rows, "qc": qc}
    return res


def gen_s2_plate5(out, rng):
    d = os.path.join(out, "s2_plate5"); os.makedirs(d, exist_ok=True)
    samples = [(f"Ctrl d3 R{i}", "control") for i in (1, 2, 3)] + [(f"Severe d3 R{i}", "severe") for i in (1, 2, 3, 4)]
    slots = triplicate_plate(rng, ["EF1a", "DREB2"], samples, nrt=("Ctrl d3 R1",), quad=("Ctrl d3 R2", "EF1a"))
    wells = [Well(wid, s, g, role, cq=cq, flags=fl) for wid, (s, g, role, cq, fl) in zip(wells96(), slots)]
    q = [w for w in wells if w.sample == "Ctrl d3 R2" and w.target == "EF1a"]
    base = q[0].cq
    for w, dlt in zip(q, (0.0, 0.06, 0.12, 0.80)):   # Grubbs G ~1.487: dropped at alpha 0.05 (1.481), kept at 0.01 (1.496)
        w.cq = base + dlt
    q[3].flags.append("grubbs_n4_moderate_outlier")
    for w in wells:
        if w.sample == "Severe d3 R4" and w.target == "DREB2":
            w.cq = None; w.flags.append("no_template_all_three")
    raws, t = run_plate(wells, rng)
    fn = cycler_name("2026-11-18", "drought d3 plate5")
    write_cycler_amp(os.path.join(d, fn), wells, raws)
    write_map(os.path.join(d, "map5.csv"), wells)
    return fn, wells, raws, t


def enrich_s2(out, tr):
    d = os.path.join(out, "s2")
    # exclusion file: lives next to the s2 plates (new file, nothing existing changes)
    exl = [("plate1", "C5", "pipetted twice, tip touched the wall"),
           ("plate2", "A11", "bubble in the well after sealing"),
           ("plate4", "J4", "wrong volume")]
    with open(os.path.join(d, "exclude.csv"), "w", encoding="utf-8", newline="") as f:
        f.write("plate,well,reason\n")
        for p, w, r in exl:
            f.write(f'{p},{w},"{r}"\n' if "," in r else f"{p},{w},{r}\n")
    plates = [(f"plate{i + 1}", fn, wells, raws, t) for i, (fn, wells, raws, t) in enumerate(REG["s2"])]
    fn5, w5, r5, t5 = gen_s2_plate5(out, np.random.default_rng(ENRICH_SEED + 2))
    t05 = s2_tables(plates, 0.5)
    t03 = s2_tables(plates, 0.3)
    exmap = {(p, w): r for p, w, r in exl[:2]}
    tex = s2_tables(plates, 0.5, exmap)
    # Grubbs at 0.05 vs 0.01 for the quadruplicate (plate 3)
    quad = {}
    _, fn3, w3, _, tt3 = plates[2]
    tc3 = {x["well"]: x["true_cq"] for x in tt3}
    grp = [w for w in w3 if w.sample == "Severe d3 R2" and w.target == "DREB2" and w.role == "Unknown"]
    vals = [(w.well, tc3[w.well]) for w in grp]
    for a in (0.05, 0.01):
        dr, _, info = rep_rule(vals, 0.5, alpha=a)
        quad[str(a)] = {"dropped": dr, **info}
    tc5 = {x["well"]: x["true_cq"] for x in t5}
    v5 = [(w.well, tc5[w.well]) for w in w5 if w.sample == "Ctrl d3 R2" and w.target == "EF1a" and w.role == "Unknown"]
    quad5 = {}
    for a in (0.05, 0.01):
        dr, _, info = rep_rule(v5, 0.5, alpha=a)
        quad5[str(a)] = {"dropped": dr, **info}
    crit_table = {str(a): {str(n): grubbs_crit(n, a) for n in range(3, 11)} for a in (0.05, 0.01)}
    # wide matrix (pooled wells over plates, 0.5 rule): sample x gene mean of kept wells
    t5tab = s2_tables(plates + [("plate5", fn5, w5, r5, t5)], 0.5)
    genes, samples = [], []
    pooled = {}
    for key in ("plate1", "plate2", "plate3", "plate4", "plate5"):
        tb = t5tab[key]
        for g in tb["assays"]:
            if g not in genes:
                genes.append(g)
        for row in tb["rows"]:
            if row["sample"] not in samples:
                samples.append(row["sample"])
    # pooled cell = mean of all kept wells of that sample x gene over the plates
    for key, fn, wells, raws, t in plates + [("plate5", fn5, w5, r5, t5)]:
        tc = {x["well"]: x["true_cq"] for x in t}
        tb = t5tab[key]
        for row in tb["rows"]:
            ws = [w for w in wells if w.role == "Unknown" and w.sample == row["sample"] and w.target == row["target"]]
            kept = [tc[w.well] for w in ws if tc[w.well] is not None and w.well not in row["dropped"]]
            pooled.setdefault((row["sample"], row["target"]), []).extend(kept)
    matrix = {s: {g: (_mean(pooled[(s, g)]) if pooled.get((s, g)) else None) for g in genes} for s in samples}
    blanks = [[s, g] for s in samples for g in genes if matrix[s][g] is None]

    def slim(tab):
        return {k: {"file": v["file"], "gene_order": v["assays"], "qc": v["qc"],
                    "dropped": [x for r in v["rows"] for x in r["dropped"]],
                    "flagged": [x for r in v["rows"] for x in r["flagged"]],
                    "borderline_groups_margin_lt_0.05": [f'{r["sample"]}|{r["target"]}' for r in v["rows"]
                                                         if r["rule"].get("decision_margin", 9) < 0.05],
                    "rows": v["rows"]} for k, v in tab.items()}

    outj = {"definitions": {
        "cq": "true_cq from truth_s2.json (reference Cq at 200 RFU)",
        "rule": "n=3: drop the well > L from the mean of the other two when those two agree within 0.3 (largest "
                "deviation if several); else flag all when range > L; n=2: flag both when they differ > L; n>=4: "
                "two-sided Grubbs (G = max|x-mean|/SD, SD n-1) at alpha 0.05 unless stated",
        "ntc": "ok = no amplification; ntc_late = Cq > 35 and plateau < 25 % of the assay's median Unknown plateau; "
               "contamination otherwise (assay flagged for that plate)",
        "nrt": "none = no NRT well for the assay; ok = no amplification or > 5 cycles after the +RT sample mean; gDNA "
               "= within 5 cycles",
        "qc_counts": "wells_used = kept Unknown wells; wells_dropped = auto-dropped; wells_flagged = spread-flagged "
                     "(still used); wells_no_amp; wells_manual = excluded by exclude.csv; late_gt35 = kept wells Cq > 35",
        "wide_matrix": "plates 1-5 (plate5 = s2_plate5/), cell = mean of kept wells pooled over plates; blank "
                       "(null) = no valid well; column order = first appearance in the maps (plate order)"},
        "limit_0.5": slim(t05), "limit_0.3": slim(t03),
        "dropped_wells_0.5": {k: [x for r in v["rows"] for x in r["dropped"]] for k, v in t05.items()},
        "dropped_wells_0.3": {k: [x for r in v["rows"] for x in r["dropped"]] for k, v in t03.items()},
        "exclusions": {"file": "s2/exclude.csv", "applied": slim(tex),
                       "error": {"line": 4, "plate": "plate4", "well": "J4", "why": "row J does not exist on a 96-well plate"}},
        "grubbs_quadruplicate": {"plate": "plate3", "sample": "Severe d3 R2", "target": "DREB2", "wells": vals,
                                 "by_alpha": quad, "critical_values_two_sided": crit_table,
                                 "note": "plate3's outlier is so far out (G 1.499, max possible 1.5 for n=4) that it is "
                                         "dropped at 0.01 too; the 0.05-vs-0.01 contrast is on plate5 (s2_plate5/)",
                                 "plate5": {"sample": "Ctrl d3 R2", "target": "EF1a", "wells": v5, "by_alpha": quad5}},
        "plate5": {"file": "s2_plate5/" + fn5, "map": "s2_plate5/map5.csv", "wells": t5},
        "wide_matrix": {"gene_order": genes, "sample_order": samples, "cells": matrix, "blank_cells": blanks},
    }
    _dump(_rd(outj), tr, "truth_s2_enrich.json")
    return outj


# ---------------------------------------------------------------- s3: reference ddCq, day-matched design
def ddcq_tables(plates, design, ref="ACT", calib="control", by=("day",), genotype_key=None):
    """plates: [(key, fn, wells, t)]; design: {sample: {"group":..,"day":..,"genotype":..}}.
    Per plate: tech mean, dCq = target - ref (same plate). Calibrator = mean dCq of the calib group sharing `by`."""
    reprows, excluded = [], []
    for key, fn, wells, t in plates:
        tc = {x["well"]: x["true_cq"] for x in t}
        by_sg = {}
        for w in wells:
            if w.role == "Unknown":
                by_sg.setdefault((w.sample, w.target), []).append(w)
        for (s, g), ws in by_sg.items():
            if g == ref or s not in design:
                continue
            tv = [tc[w.well] for w in ws if tc[w.well] is not None]
            rws = by_sg.get((s, ref), [])
            rv = [tc[w.well] for w in rws if tc[w.well] is not None]
            row = {"plate": key, "sample": s, "gene": g, **design[s]}
            if not rv:
                row["excluded"] = f"all {ref} wells failed on {key}"
                excluded.append({"sample": s, "plate": key, "gene": g, "ref_wells": [w.well for w in rws]})
            elif not tv:
                row["excluded"] = f"all {g} wells failed"
            else:
                row.update({"mean_target_cq": _mean(tv), "mean_ref_cq": _mean(rv), "dcq": _mean(tv) - _mean(rv)})
            reprows.append(row)
    cal = {}
    for r in reprows:
        if "dcq" in r and r["group"] == calib:
            cal.setdefault((r["gene"],) + tuple(r[b] for b in by), []).append(r["dcq"])
    groups = {}
    for r in reprows:
        if "dcq" not in r:
            continue
        k = (r["gene"],) + tuple(r[b] for b in by)
        if k not in cal:
            r["error"] = "no calibrator samples for " + ", ".join(f"{b} {r[b]}" for b in by)
            continue
        r["ddcq"] = r["dcq"] - _mean(cal[k])
        r["fold"] = 2 ** -r["ddcq"]
        groups.setdefault(k + (r["group"],), []).append(r["ddcq"])
    res = {}
    for k, v in groups.items():
        l2 = -_mean(v)
        res["|".join(str(x) for x in k)] = {"gene": k[0], **{b: k[i + 1] for i, b in enumerate(by)}, "group": k[-1],
                                           "n_bio": len(v), "log2fc": l2, "fold_geomean": 2 ** l2,
                                           "fold_arith_mean": _mean([2 ** -x for x in v]),
                                           "sd_log2": _sd([-x for x in v]), "sd_fold": _sd([2 ** -x for x in v])}
    return reprows, res, excluded


S3D_L2FC = {("DREB2", "WT", 3, "mild"): 1.2, ("DREB2", "WT", 3, "severe"): 2.6, ("DREB2", "WT", 7, "severe"): 3.8,
            ("NCED1", "WT", 3, "mild"): 1.5, ("NCED1", "WT", 3, "severe"): 3.0, ("NCED1", "WT", 7, "severe"): 4.4,
            ("DREB2", "dreb2", 7, "severe"): 0.8, ("NCED1", "dreb2", 7, "severe"): 3.0}
S3D_DAYSHIFT = {("DREB2", 3): 0.0, ("DREB2", 7): 0.9, ("NCED1", 3): 0.0, ("NCED1", 7): -0.7}  # control drifts with day
S3D_LINE = {"DREB2": 2.5, "NCED1": 0.0}   # dreb2 knock-down line: DREB2 later by 2.5 cycles


def gen_s3_days(out, tr, rng):
    d = os.path.join(out, "s3_days"); os.makedirs(d, exist_ok=True)
    samples = []   # (name, group, day, genotype, rep)
    for grp in ("control", "mild", "severe"):
        for r in (1, 2):
            samples.append((f"{grp[:4].capitalize()} d3 R{r}", grp, 3, "WT", f"R{r}"))
    for grp in ("control", "severe"):
        for r in (1, 2):
            samples.append((f"{grp[:4].capitalize()} d7 R{r}", grp, 7, "WT", f"R{r}"))
    for grp in ("control", "severe"):
        for r in (1, 2):
            samples.append((f"dreb2 {grp[:4].capitalize()} d7 R{r}", grp, 7, "dreb2", f"R{r}"))
    inp = {s[0]: rng.normal(0, 0.3) for s in samples}          # cDNA input per sample (shared by all genes)
    bio = {(s[0], g): rng.normal(0, 0.2) for s in samples for g in ("DREB2", "NCED1")}
    designed = {}
    plates = []
    for p, tgt in ((1, "DREB2"), (2, "NCED1")):
        slots = []
        for g in ("ACT", tgt):
            for s, grp, day, gt, rep in samples:
                if g == "ACT":
                    cq = BASE_CQ["ACT"] + inp[s]
                else:
                    l2 = S3D_L2FC.get((g, gt, day, grp), 0.0)
                    cq = (BASE_CQ[g] + inp[s] + S3D_DAYSHIFT[(g, day)] + (S3D_LINE[g] if gt == "dreb2" else 0.0)
                          - l2 * math.log(2) / math.log(1 + EFF[g]) + bio[(s, g)])
                designed[(s, g)] = cq
                for _ in range(3):
                    slots.append((s, g, "Unknown", cq + rng.normal(0, 0.07)))
            slots.append(("NTC", g, "NTC", None))
        wells = [Well(wid, s, g, role, cq=cq) for wid, (s, g, role, cq) in zip(wells96(), slots)]
        raws, t = run_plate(wells, rng)
        fn = cycler_name(f"2026-11-2{p + 5}", f"drought d3+d7 ddCq plate{p}")
        write_cycler_amp(os.path.join(d, fn), wells, raws)
        write_map(os.path.join(d, f"map{p}.csv"), wells)
        plates.append((f"plate{p}", fn, wells, t))
    pl = "\t".join(fn for _, fn, _, _ in plates)
    wt = [s for s in samples if s[3] == "WT"]
    with open(os.path.join(d, "design_days.txt"), "w", encoding="utf-8") as f:
        f.write("# drought d3 + d7, Hana. each treatment vs the control of the same day\nreference\tACT\n"
                "calibrator\tcontrol\n" + f"plates\t{pl}\n\nsample\ttreatment\tday\tbio_rep\n")
        for s, grp, day, gt, rep in wt:
            f.write(f"{s}\t{grp}\t{day}\t{rep}\n")
    with open(os.path.join(d, "design_days_genotype.txt"), "w", encoding="utf-8") as f:
        f.write("# drought d3 + d7 with the dreb2 line on day 7. compare within genotype and day\nreference\tACT\n"
                "calibrator\tcontrol\n" + f"plates\t{pl}\n\nsample\ttreatment\tday\tgenotype\tbio_rep\n")
        for s, grp, day, gt, rep in samples:
            f.write(f"{s}\t{grp}\t{day}\t{gt}\t{rep}\n")
    with open(os.path.join(d, "design_days_nocontrol.txt"), "w", encoding="utf-8") as f:
        f.write("# drought d3 + d7, first draft (day 7 controls not entered yet)\nreference\tACT\n"
                "calibrator\tcontrol\n" + f"plates\t{pl}\n\nsample\ttreatment\tday\tbio_rep\n")
        for s, grp, day, gt, rep in wt:
            if not (day == 7 and grp == "control"):
                f.write(f"{s}\t{grp}\t{day}\t{rep}\n")
    return plates, samples, designed


def enrich_s3(out, tr):
    # existing s3 (single day, d5): reference numbers that were only described before
    s3p = [(f"plate{i + 1}", fn, wells, t) for i, (fn, wells, raws, t) in enumerate(REG["s3"])]
    des = {}
    for grp in GROUPS[:3]:
        for r in (1, 2, 3):
            des[f"{grp[:4].capitalize()} d5 R{r}"] = {"group": grp, "day": 5}
    base = {}
    for cal in ("control", "mild", "severe"):
        rows, res, exc = ddcq_tables(s3p, des, calib=cal, by=("day",))
        base[cal] = {"group_results": res}
        if cal == "control":
            base["per_bio_rep"] = rows
            base["excluded"] = exc
    plates, samples, designed = gen_s3_days(out, tr, np.random.default_rng(ENRICH_SEED + 3))
    dz = {s: {"group": g, "day": d, "genotype": gt} for s, g, d, gt, r in samples if gt == "WT"}
    dg = {s: {"group": g, "day": d, "genotype": gt} for s, g, d, gt, r in samples}
    dn = {s: v for s, v in dz.items() if not (v["day"] == 7 and v["group"] == "control")}
    rows_m, res_m, _ = ddcq_tables(plates, dz, by=("day",))
    _, res_pool, _ = ddcq_tables(plates, dz, by=())
    rows_g, res_g, _ = ddcq_tables(plates, dg, by=("genotype", "day"))
    dgw = {s: {**v, "group": (("dreb2 " + v["group"]) if v["genotype"] == "dreb2" else v["group"])} for s, v in dg.items()}
    _, res_gwt, _ = ddcq_tables(plates, dgw, by=("day",))
    rows_n, res_n, _ = ddcq_tables(plates, dn, by=("day",))
    errs = sorted({r["error"] for r in rows_n if "error" in r})
    wtab = {}
    for k, v in res_m.items():
        wtab.setdefault(v["gene"], {})[f'{v["group"]} d{v["day"]}'] = {"log2fc": v["log2fc"], "fold": v["fold_geomean"]}
    outj = {"definitions": {
        "method": "true_cq; technical mean per plate; dCq = target - ACT on the same plate; calibrator = mean dCq of "
                  "the control bio replicates sharing the listed factors; ddCq per bio replicate; group log2FC = "
                  "-mean(ddCq), fold = 2^log2FC (geometric mean); fold_arith_mean also given",
        "s3_days": "s3_days/: 2 plates (plate1 ACT+DREB2, plate2 ACT+NCED1), days 3 and 7, 2 bio reps per group, a "
                   "dreb2 knock-down line on day 7 (only in design_days_genotype.txt); control expression drifts with "
                   "day (DREB2 +0.9, NCED1 -0.7 cycles at d7), so day-matched and pooled calibrators differ by > 2 %"},
        "s3_existing": base,
        "s3_days": {"files": [fn for _, fn, _, _ in plates],
                    "design_days": {"day_matched": res_m, "per_bio_rep": rows_m, "pooled_control_for_contrast": res_pool,
                                    "wide_gene_x_group": wtab},
                    "design_days_genotype": {"within_genotype_and_day": res_g, "per_bio_rep": rows_g,
                                             "vs_WT_control_same_day": res_gwt},
                    "design_days_nocontrol": {"error_must_name": "day 7", "messages": errs},
                    "designed_cq": {f"{s}|{g}": v for (s, g), v in designed.items()},
                    "designed_log2fc": {"|".join(str(x) for x in k): v for k, v in S3D_L2FC.items()},
                    "wells": {fn: t for _, fn, _, t in plates}}}
    _dump(_rd(outj), tr, "truth_s3_enrich.json")
    return outj


# ---------------------------------------------------------------- s4: unknowns, assay file, per-point table
S4_NEW_UNK = (("Unk mild", 18.0), ("Unk rewatered", 22.6), ("Unk undiluted", 12.3))
S4_OLD_UNK = {"Unk ctrl": 19.5, "Unk severe": 16.2, "Unk late": 31.5}


def enrich_s4(out, tr):
    d = os.path.join(out, "s4_v2"); os.makedirs(d, exist_ok=True)
    rng = np.random.default_rng(ENRICH_SEED + 4)
    res = {}
    for fn, wells, raws, t, name, E, slots in REG["s4"]:
        tgt = name.split("_")[1]
        q0 = 1e6
        slope_d = -1 / math.log10(1 + E)
        new = []
        for u, cq in S4_NEW_UNK:
            for _ in range(3):
                new.append((u, cq + rng.normal(0, 0.06)))
        nw = [Well(wid, u, tgt, "Unknown", cq=c, eff=E) for wid, (u, c) in zip(wells96()[len(wells):], new)]
        nraws, nt = run_plate(nw, rng)
        allw = wells + nw
        allr = dict(raws); allr.update(nraws)
        write_cycler_amp(os.path.join(d, fn), allw, allr)
        write_map(os.path.join(d, f"map_{name}.csv"), allw)
        tall = t + nt
        tc = {x["well"]: x["true_cq"] for x in tall}
        # standard points
        pts = []
        for i in range(7):
            q = q0 / 4 ** i
            ws = [w for w in wells if w.role == "Std" and w.sample == f"Std{i + 1} {q:g}"]
            cs = [tc[w.well] for w in ws]
            used, why = True, ""
            if name == "D_P5CS" and i == 6:
                used, why = False, "replicate SD > 0.5 (stochastic most-dilute point)"
            if name == "E_TAS14" and i == 0:
                used, why = False, "inhibited top point (Cq too late; E > 110 % with it)"
            pts.append({"level": i + 1, "quantity": q, "log10_q": math.log10(q), "wells": [w.well for w in ws],
                        "cq": cs, "mean_cq": _mean(cs), "sd_cq": _sd(cs), "used": used, "reason": why})
        up = [p for p in pts if p["used"]]
        fit_rep = ols([p["log10_q"] for p in up for _ in p["cq"]], [c for p in up for c in p["cq"]])
        fit_mean = ols([p["log10_q"] for p in up], [p["mean_cq"] for p in up])
        fit_all = ols([p["log10_q"] for p in pts for _ in p["cq"]], [c for p in pts for c in p["cq"]])
        fit_all_mean = ols([p["log10_q"] for p in pts], [p["mean_cq"] for p in pts])
        for p in pts:
            p["fitted_cq_means_fit"] = fit_mean["slope"] * p["log10_q"] + fit_mean["intercept"]
            p["residual_means_fit"] = p["mean_cq"] - p["fitted_cq_means_fit"]
            p["fitted_cq_replicate_fit"] = fit_rep["slope"] * p["log10_q"] + fit_rep["intercept"]
            p["residual_replicate_fit"] = p["mean_cq"] - p["fitted_cq_replicate_fit"]
        lod = max((p for p in pts if all(c is not None for c in p["cq"])), key=lambda p: p["level"])
        qmin, qmax = min(p["quantity"] for p in up), max(p["quantity"] for p in up)
        unk = {}
        for u in list(S4_OLD_UNK) + [x for x, _ in S4_NEW_UNK]:
            ws = [w for w in allw if w.role == "Unknown" and w.sample == u]
            cs = [tc[w.well] for w in ws]
            mc = _mean(cs)
            dcq = S4_OLD_UNK.get(u, dict(S4_NEW_UNK).get(u))
            ent = {"wells": [w.well for w in ws], "cq": cs, "mean_cq": mc, "designed_cq": dcq,
                   "designed_copies": 10 ** (math.log10(q0) + (dcq - 14.0) / slope_d),
                   "designed_copies_per_well": [10 ** (math.log10(q0) + (w.cq - 14.0) / slope_d) for w in ws]}
            for lab, f in (("replicate_fit", fit_rep), ("means_fit", fit_mean)):
                qty = 10 ** ((mc - f["intercept"]) / f["slope"])
                ent["quantity_" + lab] = qty
            qty = ent["quantity_replicate_fit"]
            ent["status"] = ("out_of_range_above_top" if qty > qmax else
                             "out_of_range_below_lod" if qty < qmin else "in_range")
            # margin in cycles to the nearest end of the used range (on the replicate fit)
            ent["margin_cycles_to_range_end"] = min(abs(mc - (fit_rep["slope"] * math.log10(qq) + fit_rep["intercept"]))
                                                    for qq in (qmin, qmax))
            ent["in_v1_plate"] = u in S4_OLD_UNK
            ent["borderline"] = ent["margin_cycles_to_range_end"] < 0.3
            unk[u] = ent
        res[name] = {"file": "s4_v2/" + fn, "map": f"s4_v2/map_{name}.csv", "target": tgt, "designed_efficiency": E,
                     "designed_slope": slope_d, "top_standard_quantity": q0, "units": "copies per reaction",
                     "points": pts, "fit_used_replicate_level": fit_rep, "fit_used_means": fit_mean,
                     "fit_all_points_replicate_level": fit_all, "fit_all_points_means": fit_all_mean,
                     "lod": {"level": lod["level"], "quantity": lod["quantity"],
                             "rule": "lowest quantity with all replicates amplifying"},
                     "range_used": {"min_quantity": qmin, "max_quantity": qmax,
                                    "dynamic_range_log10": math.log10(qmax / qmin)},
                     "per_well_efficiency_model": E, "unknowns": unk, "new_wells": nt}
    outj = {"definitions": {
        "cq": "true_cq (truth_s4.json for the v1 wells, new_wells here for the 9 added unknown wells)",
        "s4_v2": "s4_v2/ = the v1 plates byte-for-byte in every v1 well column plus 9 new unknown wells (3 samples x 3: "
                 "Unk mild 18.0, Unk rewatered 22.6, Unk undiluted 12.3 designed Cq); 6 unknown samples per plate: "
                 "4 in range, Unk late below the LOD, Unk undiluted above the top standard",
        "used_points": "all 7 except D_P5CS level 7 (SD ~1.1) and E_TAS14 level 1 (inhibited)",
        "quantity": "10^((mean Cq - intercept)/slope) on the used-point fit; designed_copies = model truth "
                    "(differs from the fitted quantity by the standards' pipetting noise, typically < 5 %)",
        "per_point_residual": "mean Cq - fitted Cq; with the means fit the used residuals sum to 0"},
        "assays": res}
    _dump(_rd(outj, 8), tr, "truth_s4_enrich.json")
    return outj


# ---------------------------------------------------------------- s5 v2: coverage gaps, re-run plate, IRC QC
S5_REMOVE = {10: ("Cont d3 R2", "P5CS"), 14: ("Seve d5 R1", "NCED1"), 27: ("Cont d10 R1", "AREB1")}


def gen_s5_v2(out, rng):
    d = os.path.join(out, "s5_v2"); os.makedirs(d, exist_ok=True)
    entries = []
    for fn, wells, raws, t, meta in REG["s5"]:
        p = meta["p"]
        drop = S5_REMOVE.get(p)
        ws = [w for w in wells if not (drop and w.sample == drop[0] and w.target == drop[1])]
        tt = [x for x in t if not (drop and x["sample"] == drop[0] and x["target"] == drop[1])]
        write_cycler_amp(os.path.join(d, fn), ws, raws)
        write_map(os.path.join(d, f"P{p:02d}_map.csv"), ws)
        entries.append((fn, f"P{p:02d}_map.csv", ws, raws, tt, meta))
    # P31: re-run of "Seve d3 R1" for DREB2 (+ refs) on a new master-mix lot: large run offset, one stray UBI IRC well
    genes, offs, gain = ["ACT", "EF1a", "UBI", "DREB2"], 1.30, 0.92
    slots = []
    for g in genes:
        cq, _ = bio_cq(g, "severe", 3, 0, rng)
        for _ in range(3):
            slots.append(("Seve d3 R1", g, "Unknown", cq + rng.normal(0, 0.07)))
        for k in range(3):
            slots.append(("IRC", g, "IRC", BASE_CQ[g] - 1.0 + rng.normal(0, 0.05) + (0.8 if (g == "UBI" and k == 2) else 0.0)))
        slots.append(("NTC", g, "NTC", None))
    wells = [Well(wid, s, g, role, cq=None if cq is None else cq + offs, gain=gain)
             for wid, (s, g, role, cq) in zip(wells96(), slots)]
    raws, t = run_plate(wells, rng)
    fn = cycler_name("2026-08-05", "drought study P31 rerun")
    write_cycler_amp(os.path.join(d, fn), wells, raws)
    write_map(os.path.join(d, "P31_map.csv"), wells)
    meta = {"p": 31, "day": 3, "gain": gain, "offs": offs, "date": "2026-08-05", "genes": genes}
    entries.append((fn, "P31_map.csv", wells, raws, t, meta))
    with open(os.path.join(d, "study.txt"), "w", encoding="utf-8") as f:
        f.write("# drought study 2026, Hana. run<TAB>map\n")
        for e in entries:
            f.write(f"{e[0]}\t{e[1]}\n")
        f.write("\n[design]\nreference\tACT\ncalibrator\tcontrol\nirc_sample\tIRC\n")
    return entries


def irc_tables(entries):
    ircp = {}
    for fn, mp, wells, raws, t, meta in entries:
        for x in t:
            if x["role"] == "IRC" and x["true_cq"] is not None:
                ircp.setdefault((meta["p"], x["target"]), []).append(x["true_cq"])
    genes = sorted({g for _, g in ircp})
    irc_mean = {g: _mean([_mean(v) for (p, gg), v in ircp.items() if gg == g]) for g in genes}
    offs_mean = {g: _mean([e[5]["offs"] for e in entries if (e[5]["p"], g) in ircp]) for g in genes}
    return ircp, irc_mean, offs_mean


def study_cq(entries):
    """IRC-adjusted per (sample, gene): list of (plate, adjusted tech mean). P without IRC skipped."""
    ircp, irc_mean, _ = irc_tables(entries)
    acc, unusable = {}, {}
    for fn, mp, wells, raws, t, meta in entries:
        p = meta["p"]
        by = {}
        for x in t:
            if x["role"] == "Unknown":
                by.setdefault((x["sample"], x["target"]), []).append(x["true_cq"])
        for (s, g), cs in by.items():
            v = [c for c in cs if c is not None]
            if (p, g) not in ircp:
                unusable.setdefault((s, g), []).append(p)
                continue
            if not v:
                continue
            adj = _mean(v) - (_mean(ircp[(p, g)]) - irc_mean[g])
            acc.setdefault((s, g), []).append((p, adj, _mean(v)))
    return acc, unusable


def enrich_s5(out, tr):
    entries = gen_s5_v2(out, np.random.default_rng(ENRICH_SEED + 5))
    ircp, irc_mean, offs_mean = irc_tables(entries)
    qc = []
    for fn, mp, wells, raws, t, meta in entries:
        for g in meta["genes"]:
            v = ircp.get((meta["p"], g))
            row = {"plate": f"P{meta['p']:02d}", "assay": g}
            if not v:
                row.update({"irc": None, "flag": "missing_irc"})
            else:
                off = _mean(v) - irc_mean[g]
                sd = _sd(v)
                fl = [f for f, c in (("irc_offset", abs(off) > 1.0), ("irc_spread", sd > 0.3)) if c]
                row.update({"irc_plate_mean": _mean(v), "irc_offset": off, "irc_sd": sd,
                            "run_offset_designed_centered": meta["offs"] - offs_mean[g], "flags": fl})
            qc.append(row)
    acc, unusable = study_cq(entries)
    samples = []
    for e in entries:
        for x in e[4]:
            if x["role"] == "Unknown" and x["sample"] not in samples:
                samples.append(x["sample"])
    genes = REFS + TARGETS
    cov, missing = [], []
    for s in samples:
        for g in genes:
            pl = [f"P{p:02d}" for p, _, _ in acc.get((s, g), [])]
            if pl:
                cov.append({"sample": s, "gene": g, "plates": pl})
            elif (s, g) in unusable:
                missing.append({"sample": s, "gene": g, "reason": "measured only on plate(s) without IRC: " +
                                ", ".join(f"P{p:02d}" for p in unusable[(s, g)])})
            else:
                missing.append({"sample": s, "gene": g, "reason": "never measured"})
    gains = {f"P{e[5]['p']:02d}": e[5]["gain"] for e in entries}
    medg = _median(list(gains.values()))
    outj = {"definitions": {
        "s5_v2": "s5_v2/ = the 30 v1 plates with three sample x gene triplicates left out (never pipetted) plus P31, "
                 "a re-run plate (Seve d3 R1 x ACT/EF1a/UBI/DREB2 + IRC, run offset +1.30, one UBI IRC well +0.8); "
                 "no melt files here (s6/ carries the melt set)",
        "irc": "per plate x assay: IRC plate mean of true_cq; IRC_mean = mean over plates that have IRC for the "
               "assay; offset = plate - IRC_mean; SD n-1 of the 3 IRC wells; irc_offset when |offset| > 1.0, "
               "irc_spread when SD > 0.3; run_offset_designed_centered = generator offset minus its mean over the "
               "same plates (differs from irc_offset by the IRC pipetting noise, < 0.05)",
        "coverage": "sample x gene usable when it has >= 1 amplifying Unknown well on a plate with IRC for the gene",
        "gain": "per-plate optical gain (plateau scale); relative = gain / median gain of the study",
        "idea_file_mapping": "the idea's 'plate 22 PIP2 without IRC' is P17 here (no IRC wells for any assay, "
                             "TAS14 d5); its 'plate 17 elevated baseline' is P09 (drift 2.2 RFU/cycle); there is no "
                             "PIP2 gene",
        "common_threshold": "method-dependent, no truth value; the truth Cq use the declared 200 RFU reference"},
        "removed_combinations": [{"plate": f"P{p:02d}", "sample": s, "gene": g} for p, (s, g) in S5_REMOVE.items()],
        "coverage_missing": missing, "coverage_usable": cov,
        "multi_plate_targets": [c for c in cov if c["gene"] in TARGETS and len(c["plates"]) > 1],
        "irc_qc": qc,
        "irc_flagged": {"irc_offset": [r["plate"] + "|" + r["assay"] for r in qc if "irc_offset" in r.get("flags", [])],
                        "irc_spread": [r["plate"] + "|" + r["assay"] for r in qc if "irc_spread" in r.get("flags", [])],
                        "missing_irc": sorted({r["plate"] for r in qc if r.get("flag") == "missing_irc"})},
        "gains": {k: {"gain": v, "relative_to_median": v / medg} for k, v in gains.items()},
        "p31": {"file": entries[-1][0], "wells": entries[-1][4]},
        "study_file": "s5_v2/study.txt"}
    _dump(_rd(outj), tr, "truth_s5_enrich.json")
    return entries, outj


# ---------------------------------------------------------------- s6: melt set with expected Tm, shoulder, tm_shift
MELT_SIGMA = 0.9
S6_SHIFT = {1: 50, 5: 53}      # plate -> well index with the main peak +1.5 C (DREB2 on P01, TAS14 on P05)
S6_SHOULDER = {6: 56}          # plate -> well index with a second amplicon 1.0 C above the main peak (LEA on P06)
S6_MISSING_ASSAY = "AREB1"


def melt_components(w, rng, i, p):
    comps = []
    tm = TM.get(w.target, 82.0) + rng.normal(0, 0.05)
    if w.cq is not None:
        if S6_SHIFT.get(p) == i:
            tm += 1.5
        comps.append(("main", tm, 1.0, MELT_SIGMA))
        if S6_SHOULDER.get(p) == i:
            comps.append(("shoulder", tm + 1.0, 0.35, MELT_SIGMA))
    if (w.role == "NTC" and w.target in ("NCED1", "TAS14")) or (p == 2 and i in (4, 5)):
        comps.append(("dimer", 74.0, 0.15, 1.1))
    if p == 4 and i in (10, 11):
        comps.append(("bump", 77.5, 0.03, 0.4))
    return comps


def deriv_of(comps, temps):
    d = np.zeros(len(temps))
    for _, c, a, s in comps:
        d += a * 120 * np.exp(-0.5 * ((temps - c) / s) ** 2)
    return d


def enrich_s6(out, tr):
    d = os.path.join(out, "s6"); os.makedirs(d, exist_ok=True)
    rng = np.random.default_rng(ENRICH_SEED + 6)
    fine = np.arange(65.0, 95.0005, 0.001)
    with open(os.path.join(d, "assays_tm.csv"), "w", encoding="utf-8") as f:
        f.write("assay,expected_tm_c,source\n")
        for g in REFS + TARGETS:
            if g != S6_MISSING_ASSAY:
                f.write(f"{g},{TM[g]:.1f},primer validation 2026-02\n")
    plates = {}
    for fn, wells, raws, t, meta in REG["s5"][:6]:
        p = meta["p"]
        temps = (np.round(np.arange(65.0, 95.01, 0.5), 1) if p != 3 else
                 np.round(np.concatenate([np.arange(65.0, 80.0, 0.5), np.arange(80.0, 95.01, 0.2)]), 1))
        curves, per = {}, []
        for i, w in enumerate(wells):
            comps = melt_components(w, rng, i, p)
            der = deriv_of(comps, temps)
            rfu = 3000 - np.concatenate([[0], np.cumsum(0.5 * (der[1:] + der[:-1]) * np.diff(temps))])
            rfu = rfu - 8 * (temps - temps[0]) + rng.normal(0, 1.5, len(temps))
            curves[w.well] = np.round(rfu, 2)
            dfine = deriv_of(comps, fine)
            main = [c for c in comps if c[0] == "main"]
            ent = {"well": w.well, "target": w.target, "role": w.role, "product": bool(main),
                   "components": [{"kind": k, "center": c, "rel_height": a, "sigma": s} for k, c, a, s in comps]}
            flags = []
            if main:
                # apparent Tm = maximum of the noise-free -dF/dT above the dimer range (> 76 C)
                sel = fine > 76.0
                ent["tm_apparent"] = float(fine[sel][int(np.argmax(dfine[sel]))])
                ent["tm_center"] = main[0][1]
                ent["fwhm_main_gaussian"] = 2 * math.sqrt(2 * math.log(2)) * MELT_SIGMA
                exp_tm = TM[w.target] if w.target != S6_MISSING_ASSAY else None
                ent["expected_tm"] = exp_tm
                if exp_tm is None:
                    flags.append("no_expected_tm")
                elif abs(ent["tm_apparent"] - exp_tm) > 1.0:
                    flags.append("tm_shift")
                ent["tm_minus_expected"] = None if exp_tm is None else ent["tm_apparent"] - exp_tm
            else:
                ent["tm_apparent"] = float(fine[int(np.argmax(dfine))]) if comps else None
            for k, c, a, s in comps:
                if k == "dimer":
                    flags.append("dimer")
                    ent["second_peak_tm"] = c
                    ent["second_peak_rel_height"] = a if main else None
                if k == "shoulder":
                    flags.append("shoulder")
                    ent["shoulder_tm"] = c; ent["shoulder_rel_height"] = a
            ent["flags"] = flags
            per.append(ent)
        mfn = fn.replace("Quantification Amplification Results", "Melt Curve RFU Results")
        write_cycler_melt(os.path.join(d, mfn), wells, temps, curves)
        summ = {}
        for e in per:
            s = summ.setdefault(e["target"], {"tms": [], "dimer": 0, "shoulder": 0, "tm_shift": 0, "no_expected_tm": 0})
            if e["product"]:
                s["tms"].append(e["tm_apparent"])
            for f in ("dimer", "shoulder", "tm_shift", "no_expected_tm"):
                s[f] += f in e["flags"]
        for g, s in summ.items():
            s["median_tm"] = _median(s.pop("tms"))
        plates[mfn] = {"amplification_file": "s5/" + fn, "map": f"s5/P{p:02d}_map.csv",
                       "temperatures": "65-95 step 0.5" if p != 3 else "65-79.5 step 0.5, then 80.0-95.0 step 0.2",
                       "n_temps": len(temps), "summary_per_assay": summ, "wells": per}
    outj = {"definitions": {
        "s6": "s6/ = new melt exports for study plates P01-P06 (amplification files and maps: s5/ v1, unchanged) + "
              "assays_tm.csv (AREB1 left out on purpose)",
        "model": "-dF/dT = sum of Gaussians (height 120 x rel, sigma 0.9 C main) + 8 RFU/C linear melt background; "
                 "RFU = 3000 - integral - 8 (T - 65) + noise sigma 1.5",
        "tm_apparent": "maximum of the noise-free -dF/dT above 76 C (0.001 C grid); equals tm_center except the "
                       "shoulder well",
        "tm_shift": "|tm_apparent - expected| > 1.0 for wells with a product peak; NTC/dimer-only wells are never "
                    "tm_shift; AREB1 wells (not in assays_tm.csv) get no_expected_tm",
        "dimer": "second peak at 74 C with 15 % of the main height (rel height = Gaussian amplitude ratio, without the "
                 "+8 RFU/C background); the 3 % bump at 77.5 C on P04 wells 11/12 is not a peak",
        "fwhm": "2.3548 x 0.9 = 2.1194 C for every main peak",
        "uneven_steps": "P03 now 0.5 then 0.2 C (the idea text); the v1 s5/ melt file of P03 used 0.3"},
        "planted": {"tm_shift": [f"P{p:02d} {wells96()[i]}" for p, i in S6_SHIFT.items()],
                    "shoulder": [f"P{p:02d} {wells96()[i]}" for p, i in S6_SHOULDER.items()],
                    "missing_assay": S6_MISSING_ASSAY},
        "plates": plates}
    _dump(_rd(outj), tr, "truth_s6_enrich.json")
    return outj


# ---------------------------------------------------------------- s7 / s9: geNorm, NF, Welch, BH, CI on the study
def s7_s9_truth(entries):
    acc, _ = study_cq(entries)
    cq = {k: _mean([a for _, a, _ in v]) for k, v in acc.items()}
    samples = sorted({s for s, _ in cq}, key=lambda s: (int(s.split(" d")[1].split(" ")[0]), s))
    ctrl = [s for s in samples if s.startswith("Cont")]
    E = {g: 1 + float(f"{EFF[g] * 100:.1f}") / 100 for g in EFF}      # as written in efficiencies.csv

    def rq(g, s, conv):
        if (s, g) not in cq:
            return None
        if conv == "pooled_control":
            cal = _mean([cq[(c, g)] for c in ctrl if (c, g) in cq])
        else:  # genorm: relative to the sample with the lowest Cq
            cal = min(cq[(x, g)] for x in samples if (x, g) in cq)
        return E[g] ** (cal - cq[(s, g)])

    def genorm(genes, subset):
        lg = {g: [math.log2(rq(g, s, "genorm")) for s in subset] for g in genes}
        m = {}
        for j in genes:
            vs = [_sd([a - b for a, b in zip(lg[j], lg[k])]) for k in genes if k != j]
            m[j] = _mean(vs)
        return m

    def stepwise(subset):
        genes, steps = list(REFS), []
        while len(genes) >= 2:
            m = genorm(genes, subset)
            steps.append({"genes": list(genes), "M": m})
            if len(genes) == 2:
                break
            worst = max(genes, key=lambda g: m[g])
            genes.remove(worst)
        return steps

    st_all = stepwise(samples)
    order = [g for g in REFS if g not in st_all[-1]["genes"]] + sorted(st_all[-1]["genes"])
    best2 = st_all[-1]["genes"]
    nf = {}
    for conv in ("pooled_control", "genorm"):
        nf[conv] = {}
        for s in samples:
            r3 = [rq(g, s, conv) for g in REFS]
            r2 = [rq(g, s, conv) for g in best2]
            nf3 = math.exp(_mean([math.log(x) for x in r3]))
            nf2 = math.exp(_mean([math.log(x) for x in r2]))
            nf[conv][s] = {"nf3": nf3, "nf2": nf2, "nf2_over_nf3": nf2 / nf3}
    v23 = _sd([math.log2(nf["genorm"][s]["nf2"] / nf["genorm"][s]["nf3"]) for s in samples])
    severe = [s for s in samples if s.startswith("Seve")]
    st_dr = stepwise(severe)
    target_rq = {}
    for s in samples:
        for g in TARGETS:
            r = rq(g, s, "pooled_control")
            if r is None:
                continue
            target_rq[f"{s}|{g}"] = {"rq_raw": r, "rq_norm_3refs": r / nf["pooled_control"][s]["nf3"],
                                     "rq_norm_2refs": r / nf["pooled_control"][s]["nf2"]}
    s7 = {"samples": samples, "efficiency_E": E, "genorm_all_samples": st_all, "exclusion_order": order,
          "best_pair": best2, "V2_3": v23, "recommendation": "2 reference genes suffice" if v23 < 0.15 else
          "use 3 reference genes", "nf": nf, "genorm_drought_only": {"samples": severe, "steps": st_dr},
          "target_rq": target_rq}
    # s9: Welch per gene x day, severe vs control, on log2 RQ per bio replicate
    s9 = {}
    for variant in ("ddcq_act_E2", "pfaffl_3refs"):
        comps = []
        for g in TARGETS:
            for day in DAYS:
                vals = {}
                for grp in ("Cont", "Seve"):
                    v = []
                    for s in samples:
                        if not s.startswith(f"{grp} d{day} "):
                            continue
                        if (s, g) not in cq:
                            continue
                        if variant == "ddcq_act_E2":
                            v.append(-(cq[(s, g)] - cq[(s, "ACT")]))
                        else:
                            v.append(math.log2(rq(g, s, "pooled_control") / nf["pooled_control"][s]["nf3"]))
                    vals[grp] = v
                row = {"gene": g, "day": day, "comparison": "severe vs control", "n_control": len(vals["Cont"]),
                       "n_treatment": len(vals["Seve"])}
                if len(vals["Cont"]) >= 2 and len(vals["Seve"]) >= 2:
                    row.update(welch(vals["Cont"], vals["Seve"]))
                else:
                    row["not_testable"] = "fewer than 2 bio replicates in a group"
                comps.append(row)
        for fam, sel in (("all_days", lambda r: True), ("day10_only", lambda r: r["day"] == 10)):
            rows = [r for r in comps if sel(r) and "p" in r]
            adj = bh([r["p"] for r in rows])
            for r, a in zip(rows, adj):
                r["p_bh_" + fam] = a
        s9[variant] = comps
    return s7, s9


def enrich_s7_s9(tr, entries_v2):
    entries_v1 = [(fn, f"P{m['p']:02d}_map.csv", w, r, t, m) for fn, w, r, t, m in REG["s5"]]
    s7v2, s9v2 = s7_s9_truth(entries_v2)
    s7v1, s9v1 = s7_s9_truth(entries_v1)
    defs = {"cq": "true_cq, IRC-adjusted per plate x assay (P17 has no IRC and is left out), technical mean per "
                  "plate, then mean over the plates a sample x gene was measured on",
            "E": "1 + efficiency_pct/100 from s7/efficiencies.csv",
            "rq": "pooled_control: E^(mean Cq of all control samples - Cq); genorm: E^(min Cq over samples - Cq) "
                  "(geNorm convention). M values, V and every t-test are independent of this choice; NF values are "
                  "not (compare NF with the convention the tool states, or check NF ratios)",
            "genorm": "M_j = mean over k != j of SD(log2(RQ_j/RQ_k)) across samples, SD n-1; stepwise exclusion of "
                      "the highest M; V2/3 = SD(log2(NF2/NF3)) across samples (n-1), NF2 from the best pair; "
                      "cut-off 0.15",
            "s9": "Welch t (b - a = severe - control) on per-bio-replicate log2 values; ddcq_act_E2 = -(Cq_target - "
                  "Cq_ACT); pfaffl_3refs = log2(RQ_target / NF3); df Welch-Satterthwaite; p two-sided from the own "
                  "incomplete-beta t CDF; CI95 = diff +- t_0.975(df) SE; BH over the testable comparisons of the "
                  "family (all_days: up to 30, day10_only: 6); fewer than 2 bio reps -> not testable",
            "primary": "s5_v2 (the study set staged from now on); s5_v1 given for the original 30 plates"}
    _dump(_rd({"definitions": defs, "s5_v2": s7v2, "s5_v1": s7v1}, 8), tr, "truth_s7_enrich.json")
    _dump(_rd({"definitions": defs, "s5_v2": s9v2, "s5_v1": s9v1}, 8), tr, "truth_s9_enrich.json")
    return s7v2, s9v2


# ---------------------------------------------------------------- s8 v2: metadata, instrument Cq, quadrants, duplex
def excel_serial(y, mo, dd, hh, mi, ss):
    import datetime as _dt
    days = (_dt.date(y, mo, dd) - _dt.date(1899, 12, 30)).days
    return days + (hh * 3600 + mi * 60 + ss) / 86400.0


S8_META = {
    "core96_drought_d7_v1.xlsx": ((2026, 12, 2, 14, 31, 7), "RT-System 96", "Design & Analysis Software v1.5.2"),
    "core96_drought_d7_EU.xlsx": ((2026, 12, 3, 11, 5, 44), "RT-System 96", "Design & Analysis Software v2.6.0"),
    "core_old.xlsx": ((2026, 11, 28, 16, 47, 20), "RT-System 96", "Real-Time PCR Software v1.3"),
    "core384_drought_d7.xlsx": ((2026, 12, 6, 9, 58, 12), "RT-System 384 Flex", "Real-Time PCR Software v1.7.2"),
}


def enrich_s8(out, tr):
    d = os.path.join(out, "s8_v2"); os.makedirs(d, exist_ok=True)
    rng = np.random.default_rng(ENRICH_SEED + 8)
    truth = {"files": {}}
    for name, (dt, inst, sw) in S8_META.items():
        wells, raws, t = REG["s8"][name]
        serial = round(excel_serial(*dt), 8)
        n384 = "384" in name
        comma = "EU" in name
        sheet = "Raw Data" if name == "core_old.xlsx" else "Amplification Data"
        meta = [["Block Type", "384-Well Block" if n384 else "96-Well Block (0.2mL)"],
                ["Experiment Name", "drought_d7_QS"], ["Experiment Run End Time", serial],
                ["Instrument Type", inst], ["Instrument Serial Number", "272510000"],
                ["Software Name and Version", sw], ["Passive Reference", "ROX"], [None], []]
        rows = list(meta) + [["Well", "Well Position", "Cycle", "Target Name", "Rn", "Delta Rn"]]
        for i, w in enumerate(wells):
            for c in range(CYCLES):
                rn = raws[w.well][c] / 1000.0
                drn = rn - float(np.median(raws[w.well][2:14])) / 1000.0
                v = [i + 1, w.well, c + 1, w.target, round(rn, 5), round(drn, 5)]
                if comma:
                    v[4] = f"{v[4]:.5f}".replace(".", ","); v[5] = f"{v[5]:.5f}".replace(".", ",")
                rows.append(v)
        shift = len(meta) - 6
        nat = {(10 + shift + k, 4) for k in range(0, 40, 7)} if not n384 else set()
        inst_cq = {}
        res = list(meta) + [["Well", "Well Position", "Sample Name", "Target Name", "Reporter", "CT"]]
        for i, w in enumerate(wells):
            tcq = next(x["true_cq"] for x in t if x["well"] == w.well)
            if tcq is None:
                ct = "Undetermined"; inst_cq[w.well] = None
            else:
                val = round(tcq + 0.18 + rng.normal(0, 0.03), 3)
                inst_cq[w.well] = val
                ct = f"{val:.3f}".replace(".", ",") if comma else val
            res.append([i + 1, w.well, w.sample, w.target, "SYBR", ct])
        write_xlsx(os.path.join(d, name), [(sheet, rows), ("Results", res)],
                   dimension_override="A1" if name == "core_old.xlsx" else None, numbers_as_text=nat)
        y, mo, dd, hh, mi, ss = dt
        truth["files"][name] = {
            "format": "core_xlsx", "wells": len(wells), "plate_wells": 384 if n384 else 96, "dyes": ["SYBR"],
            "cycles": CYCLES, "instrument": inst, "software_version": sw, "run_end_excel_serial": serial,
            "run_date_iso": f"{y:04d}-{mo:02d}-{dd:02d}", "run_datetime_iso": f"{y:04d}-{mo:02d}-{dd:02d}T{hh:02d}:{mi:02d}:{ss:02d}",
            "sheets": [sheet, "Results"], "decimal_comma": comma, "dimension_tag": "A1" if name == "core_old.xlsx" else "full",
            "instrument_cq": inst_cq,
            "instrument_minus_true_cq": {k: (None if v is None else v - next(x["true_cq"] for x in t if x["well"] == k))
                                         for k, v in inst_cq.items()},
            "true_cq": "truth_s8.json (same raw data as v1)"}
    # block-cycler with run metadata + the instrument's Cp (2nd derivative max) results export
    wells, raws, t = REG["s8"]["blockcycler_core_2026-12-04.txt"]
    with open(os.path.join(d, "blockcycler_core_2026-12-04.txt"), "w", encoding="latin-1", newline="") as f:
        f.write("Experiment: Hana_drought_d7  Selected Filter: SYBR Green I / HRM Dye (465-510)\r\n")
        f.write("Run Date: 12/4/2026 10:02:31 AM\tSoftware: BlockCycler Software 1.5.1.62\tInstrument: BlockCycler II/96\r\n")
        f.write("SamplePos\tSampleName\tProg\tSeg\tCycle\tTime\tTemp\t465-510\r\n")
        for i, w in enumerate(wells):
            pos = w.well if i < 48 else str(i + 1)
            for c in range(CYCLES):
                f.write(f"{pos}\t{w.sample}\t2\t2\t{c + 1}\t{c * 41.5 + 600:.1f}\t72.00\t{raws[w.well][c] / 100:.4f}\r\n")
    cp = {}
    with open(os.path.join(d, "blockcycler_core_2026-12-04_results.txt"), "w", encoding="latin-1", newline="") as f:
        f.write("Experiment: Hana_drought_d7  Selected Filter: SYBR Green I / HRM Dye (465-510)  Analysis: Abs Quant/2nd Derivative Max\r\n")
        f.write("Include\tColor\tPos\tName\tCp\tConcentration\tStandard\tStatus\r\n")
        for w in wells:
            if w.cq is None:
                cp[w.well] = None
                f.write(f"True\t255\t{w.well}\t{w.sample}\t\t\t0\t\r\n")
            else:
                v = round(sdm_cycle(w.sim["sig"]) + rng.normal(0, 0.03), 2)
                cp[w.well] = v
                f.write(f"True\t255\t{w.well}\t{w.sample}\t{v:.2f}\t\t0\t\r\n")
    truth["files"]["blockcycler_core_2026-12-04.txt"] = {
        "format": "blockcycler_text", "wells": len(wells), "plate_wells": 96, "dyes": ["SYBR"], "cycles": CYCLES,
        "instrument": "BlockCycler II", "software_version": "BlockCycler Software 1.5.1.62", "run_date_iso": "2026-12-04",
        "run_datetime_iso": "2026-12-04T10:02:31", "date_written_as": "12/4/2026 10:02:31 AM (US M/D/Y)",
        "instrument_cq_file": "blockcycler_core_2026-12-04_results.txt", "instrument_cq": cp,
        "instrument_cq_method": "2nd derivative max (Cp) - differs from a threshold Cq by design",
        "instrument_minus_true_cq": {k: (None if v is None else v - next(x["true_cq"] for x in t if x["well"] == k))
                                     for k, v in cp.items()},
        "true_sdm_cycle": {w.well: (None if w.cq is None else sdm_cycle(w.sim["sig"])) for w in wells}}
    truth["files"]["blockcycler_core_2026-12-04_results.txt"] = {"format": "blockcycler_results", "wells": len(wells),
                                                           "dyes": ["SYBR"], "cycles": None}
    # four 96-well maps -> 384 positions by quadrant interleaving
    wells, raws, t = REG["s8"]["core384_drought_d7.xlsx"]
    quad = {1: [], 2: [], 3: [], 4: []}
    mapping = []
    for w in wells:
        r, c = ROWS384.index(w.well[0]), int(w.well[1:]) - 1
        q = 1 + (r % 2) * 2 + (c % 2)
        p96 = f"{ROWS96[r // 2]}{c // 2 + 1}"
        quad[q].append((p96, w))
        mapping.append({"quadrant": q, "well96": p96, "well384": w.well})
    for q, lst in quad.items():
        lst.sort(key=lambda x: (ROWS96.index(x[0][0]), int(x[0][1:])))
        with open(os.path.join(d, f"plate384_q{q}.csv"), "w", encoding="utf-8", newline="") as f:
            f.write("Well,Sample,Target,Role\n")
            for p96, w in lst:
                f.write(f"{p96},{w.sample},{w.target},{w.role}\n")
    truth["quadrant_mapping"] = {"rule": "q1 (2r-1,2c-1), q2 (2r-1,2c), q3 (2r,2c-1), q4 (2r,2c); r,c 1-based 96-well "
                                         "row/col", "example": "quadrant 2 B3 -> C6", "wells": mapping}
    # duplex v2: HEX 4x dimmer, FAM->HEX crosstalk 5 %, FAM-only control well, cycler Run Information export
    samples = [(f"Ctrl d7 R{r}", "control") for r in (1, 2, 3)] + [(f"Severe d7 R{r}", "severe") for r in (1, 2, 3)]
    slots = triplicate_plate(rng, ["DREB2"], samples, day=7)
    hex_gain, xt, hex_thr = 0.25, 0.05, REF_T * 0.25
    famw = [Well(wid, s, "DREB2", role, cq=cq, dye="FAM") for wid, (s, g, role, cq, fl) in zip(wells96(), slots)]
    famw.append(Well(wells96()[len(famw)], "DREB2 plasmid FAM-only", "DREB2", "Control", cq=22.0, dye="FAM"))
    hexw = []
    for w in famw:
        if w.role in ("NTC", "Control"):
            hc = None
        else:
            c50 = bio_cq("ACT", "control", 7, 0, rng)[0]
            hc = c50 + math.log(REF_T / hex_thr) / math.log(1 + EFF["ACT"])
        hexw.append(Well(w.well, w.sample, "ACT", w.role, cq=hc, dye="HEX", gain=hex_gain))
    rf, tf = run_plate(famw, rng)
    rh, th = run_plate(hexw, rng)
    for a, b in zip(famw, hexw):
        rh[b.well] = np.round(rh[b.well] + xt * a.sim["sig"], 2)
    for x, w in zip(th, hexw):
        x["true_cq_at_hex_threshold_50"] = None if w.cq is None else crossing(w.sim["sig"], hex_thr)
    title = "Joris duplex DREB2-ACT"
    write_cycler_amp(os.path.join(d, cycler_name("2026-12-05", title, dye="FAM")), famw, rf)
    write_cycler_amp(os.path.join(d, cycler_name("2026-12-05", title, dye="HEX")), hexw, rh)
    runinfo = [f"File Name,2026-12-05 {title}.pcrd", "Created By User,joris", "Notes,duplex FAM DREB2 / HEX ACT",
               "ID,", "Run Started,05.12.2026 13:20:15", "Run Ended,05.12.2026 15:02:40", "Sample Vol,20",
               "Lid Temp,105", "Protocol File Name,duplex_40cyc.prcl", "Plate Setup File Name,",
               "Base Serial Number,CT0ZZ1234", "Optical Head Serial Number,780BR0000",
               "Cycler Studio Version,2.3.0.1118"]
    with open(os.path.join(d, f"2026-12-05 {title} -  Run Information.csv"), "w", encoding="utf-8", newline="") as f:
        f.write("\r\n".join(runinfo) + "\r\n")
    with open(os.path.join(d, "duplex_map.csv"), "w", encoding="utf-8") as f:
        f.write("Well,Sample,Target,Role,Dye\n")
        for a, b in zip(famw, hexw):
            f.write(f"{a.well},{a.sample},DREB2,{a.role},FAM\n{b.well},{b.sample},{'-' if a.role == 'Control' else 'ACT'},{b.role},HEX\n")
    ctrl = famw[-1]
    hex_ctrl = rh[ctrl.well] - true_baseline(hexw[-1])
    truth["duplex"] = {
        "files": [cycler_name("2026-12-05", title, dye="FAM"), cycler_name("2026-12-05", title, dye="HEX"),
                  f"2026-12-05 {title} -  Run Information.csv", "duplex_map.csv"],
        "run_date_iso": "2026-12-05", "run_datetime_iso": "2026-12-05T13:20:15",
        "software_version": "Cycler Studio 2.3.0.1118", "instrument": "Cycler96 (CT0ZZ1234)",
        "hex_gain_vs_fam": hex_gain, "hex_threshold_reference": hex_thr,
        "hex_cq_note": "HEX truth = true_cq_at_hex_threshold_50 (same fraction of plateau as 200 RFU for FAM); a "
                       "shared 200 RFU threshold gives true_cq (about 2.0 cycles later)",
        "crosstalk_fam_to_hex": xt, "fam_only_control_well": ctrl.well,
        "fam_only_control_hex_plateau_minus_baseline": float(np.max(hex_ctrl)),
        "fam_only_control_fam_plateau": float(np.max(ctrl.sim["sig"])),
        "FAM": tf, "HEX": th}
    for fn_ in truth["duplex"]["files"][:2]:
        truth["files"][fn_] = {"format": "cycler_csv", "wells": len(famw), "plate_wells": 96,
                               "dyes": ["FAM"] if "_FAM" in fn_ else ["HEX"], "cycles": CYCLES,
                               "run_date_iso": "2026-12-05", "run_datetime_iso": "2026-12-05T13:20:15",
                               "software_version": "Cycler Studio 2.3.0.1118", "metadata_from": "Run Information.csv"}
    truth["files"][f"2026-12-05 {title} -  Run Information.csv"] = {"format": "cycler_run_information",
                                                                       "run_datetime_iso": "2026-12-05T13:20:15"}
    # one cycler file with a preamble (s1 plate1) for inspect
    truth["files"]["s1/" + REG["s1"][0][0]] = {"format": "cycler_csv", "wells": len(REG["s1"][0][1]), "plate_wells": 96,
                                              "dyes": ["SYBR"], "cycles": CYCLES, "run_date_iso": "2026-11-03",
                                              "run_datetime_iso": "2026-11-03T09:14:02",
                                              "software_version": "Cycler Manager 3.1.1517.0823"}
    with open(os.path.join(d, "core_facility_booking.csv"), "w", encoding="utf-8", newline="") as f:
        f.write("date,instrument,user,slot\n2026-12-04,BlockCycler,hana,10:00-12:00\n2026-12-06,Core384,hana,09:30-11:30\n")
    truth["files"]["core_facility_booking.csv"] = {"format": "unknown", "expect": "clear message, no traceback"}
    truth["definitions"] = {
        "s8_v2": "s8_v2/ = the v1 core-facility/block-cycler raw data unchanged, plus run metadata rows (Experiment Run End "
                 "Time as an Excel serial, software version), a Results sheet with the instrument CT (true_cq + 0.18 "
                 "+ noise 0.03; 'Undetermined' for no-amp; text with decimal comma in the EU file), the block-cycler Cp "
                 "results export (2nd derivative max), four 96-well quadrant maps for the 384 plate, a regenerated "
                 "duplex (HEX 4x dimmer, 5 % FAM->HEX crosstalk, FAM-only control well B8, Run Information CSV) and "
                 "a non-qPCR CSV for inspect",
        "wells": "wells = wells present in the export; plate_wells = plate format"}
    _dump(_rd(truth), tr, "truth_s8_enrich.json")
    return truth


# ---------------------------------------------------------------- s10: melt for the bulk set (separate stream)
def write_bulk_melt(out, tag, n):
    rng = np.random.default_rng(ENRICH_SEED + 10)
    d = os.path.join(out, tag)
    temps = np.round(np.arange(65.0, 95.01, 0.5), 1)
    for fn, wells, raws, t, meta in REG[tag][:n]:
        curves = {}
        for i, w in enumerate(wells):
            comps = [c for c in melt_components(w, rng, i, -1)]
            der = deriv_of(comps, temps)
            rfu = 3000 - np.concatenate([[0], np.cumsum(0.5 * (der[1:] + der[:-1]) * np.diff(temps))])
            curves[w.well] = np.round(rfu - 8 * (temps - temps[0]) + rng.normal(0, 1.5, len(temps)), 2)
        write_cycler_melt(os.path.join(d, fn.replace("Quantification Amplification Results", "Melt Curve RFU Results")),
                       wells, temps, curves)


def enrich_all(out, tr):
    enrich_s1(tr)
    enrich_s2(out, tr)
    enrich_s3(out, tr)
    enrich_s4(out, tr)
    entries, _ = enrich_s5(out, tr)
    enrich_s6(out, tr)
    enrich_s7_s9(tr, entries)
    enrich_s8(out, tr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--truth", required=True)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--bulk", type=int, default=0, help="s10: only write N study plates (scale set)")
    ap.add_argument("--bulk-melt", type=int, default=0,
                    help="with --bulk: also write melt exports for the first N bulk plates (separate RNG stream; "
                         "the amplification files stay identical)")
    ap.add_argument("--no-enrich", action="store_true", help="only the original (pre-2026-12-07) outputs")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True); os.makedirs(a.truth, exist_ok=True)
    rng = np.random.default_rng(a.seed)
    if a.bulk:
        gen_study(a.out, a.truth, rng, a.bulk, "s10_bulk")
        if a.bulk_melt:
            write_bulk_melt(a.out, "s10_bulk", a.bulk_melt)
        return
    gen_s1(a.out, a.truth, rng)
    gen_s2(a.out, a.truth, rng)
    gen_s3(a.out, a.truth, rng)
    gen_s4(a.out, a.truth, rng)
    gen_study(a.out, a.truth, rng, 30, "s5", melt_plates=6)
    gen_s7(a.out, a.truth)
    gen_s8(a.out, a.truth, rng)
    gen_s9(a.out, a.truth)
    if not a.no_enrich:
        enrich_all(a.out, a.truth)


if __name__ == "__main__":
    main()
