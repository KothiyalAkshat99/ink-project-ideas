#!/usr/bin/env python3
"""erratum assets: three editions of a fictional engineering handbook in AsciiDoc, the production editor's old errata
log, reader reports, printing records, the edition-3 Git history (as a bundle) and a 12-title series for the reprint
batch. Seeded, stdlib + system git, deterministic (commit ids are fixed by fixed dates and identities).

    python3 -I gen/make_erratum.py          # from assets/ranked-publication-errata-dependency-map/

The reference section at the bottom re-reads the WRITTEN files with its own AsciiDoc-subset reader and computes
truth/ (section numbers, anchors, uses of each correction, decoys, statuses, the batch result).
"""
import csv
import io
import json
import os
import random
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S, T, CI = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
SEED = 4406
BOOK = "hydraulic-assembly-handbook"


# ---------------------------------------------------------------------------------------------------------------
# edition content (house AsciiDoc subset). fix flags say which known errors are already corrected in an edition.
# ---------------------------------------------------------------------------------------------------------------
def ch_safety(ed):
    return f"""[[ch-safety]]
== Safety and units

Every hydraulic circuit stores energy long after the pump stops. Accumulators, trapped volumes behind check valves
and raised loads keep lines under pressure, and a fitting loosened under pressure can inject oil through skin.

[[sec-stored-pressure]]
=== Working with stored pressure

Before opening any connection, lower all loads, switch off the drive, and bleed each accumulator through its dump
valve. Confirm zero pressure on a gauge at the point of work, not only at the pump. Where a circuit has no test
point, fit one before the first service.

[[sec-units]]
=== Units used in this book

Pressures are given in bar (1 bar = 100 kPa = 14.5 psi). Tightening torques are given in newton metres with the
inch-pound value in brackets, rounded to the nearest whole number (1 N·m = 0.7376 lbf·ft). Lengths are in millimetres
unless a fitting is named by its dash size.
"""


def ch_fluids(ed):
    return f"""[[ch-fluids]]
== Hydraulic fluids

[[sec-fluid-viscosity]]
=== Viscosity grade

Most mobile and industrial circuits run on an ISO VG 46 mineral oil. In cold climates VG 32 is used for start-up,
and the pump maker's viscosity limits always take precedence. Above a tank temperature of 58 °C the oil ages
quickly; size the cooler so that this is not reached in normal duty.

[[sec-fluid-cleanliness]]
=== Cleanliness

Cleanliness is stated as an ISO 4406 code of three numbers for particles of 4, 6 and 14 µm. Sample from a live
line through a test point, never from the tank surface.
"""


def ch_bolted(ed, moved=False):
    torque_anchor = "sec-assembly-torque" if moved else "sec-bolt-torque"
    torque_block = f"""[[{torque_anchor}]]
=== Tightening torque

Torque values in this book assume lightly oiled threads and a friction coefficient of 0.14. An M12 bolt of property
class 8.8 is tightened to 58 N·m (43 lbf·ft); a class 10.9 bolt of the same size takes 120 N·m. Values for other
sizes are in <<tbl-torque>>. Use a click-type wrench checked within the last twelve months.

[[tbl-torque]]
.Tightening torque for metric bolts, lightly oiled (µ = 0.14)
[%header,format=csv]
|===
include::tables/torque-metric.csv[]
|===
"""
    head = """[[ch-bolted-joints]]
== Bolted joints

Most leaks on a new installation start at a bolted joint that was tightened by feel. This chapter gives the property
classes, the torques and the tightening sequence used throughout the book.

[[sec-bolt-grades]]
=== Property classes and markings

Metric bolts carry their property class on the head: 8.8 for general work, 10.9 where the flange or pump maker asks
for it. Never mix classes on one flange, and replace any bolt whose head marking cannot be read.

"""
    seq = """[[sec-tightening-sequence]]
=== Tightening sequence

Snug all bolts by hand, then tighten in a cross pattern in three passes: 30 %, 70 % and 100 % of the final torque.
On flanges with eight or more bolts finish with one circular pass at full torque.

[[fig-flange-sequence]]
.Cross-pattern tightening sequence for an eight-bolt flange (M12, final pass 58 N·m)
image::images/flange-sequence.svg[Eight-bolt cross pattern,400]
"""
    if moved:
        return head + seq
    return head + torque_block + "\n" + seq


def assembly_chapter():
    return """[[ch-assembly]]
== Assembly data

This chapter collects the numbers fitters look up most often, so that the procedures in the other chapters can
refer to one place.

""" + ch_bolted(3)[ch_bolted(3).index("[[sec-bolt-torque]]"):ch_bolted(3).index("[[sec-tightening-sequence]]")].replace(
        "[[sec-bolt-torque]]", "[[sec-assembly-torque]]")


def ch_hoses(ed):
    text_bend = "180 mm" if ed >= 2 else "90 mm"
    return f"""[[ch-hoses]]
== Hoses and fittings

[[sec-hose-selection]]
=== Hose selection

Choose the hose by working pressure, size and bend radius, in that order. A 1/2-inch two-wire braided hose (2SN, dash
size -08) is rated for 275 bar working pressure; its minimum bend radius is {text_bend}. Bend radii for other sizes
are in <<tbl-hose-bend>>. When flushing a new line, the pump relief may be set as low as 58 bar.

[[tbl-hose-bend]]
.Two-wire braided hose (2SN): working pressure and minimum bend radius
[%header,format=csv]
|===
include::tables/hose-2sn.csv[]
|===

[[sec-jic-fittings]]
=== 37° flare (JIC) fittings

JIC fittings seal on the flare, not on the thread. Tighten to the torque in <<tbl-jic-torque>> and then mark the nut
and the body with a paint line so that a loose fitting shows at a glance. Replacement nut and sleeve kits are stocked
as part no. 58-1204 for the -08 size.

[[tbl-jic-torque]]
.Tightening torque for 37° flare (JIC) fittings, steel
[%header,format=csv]
|===
include::tables/jic-torque.csv[]
|===
"""


def ch_flanges(ed):
    return f"""[[ch-flanges]]
== Flanges

[[sec-sae-flanges]]
=== SAE J518 four-bolt flanges

Code 61 flanges are used up to 345 bar on the smaller sizes, code 62 for higher pressures. The 1-inch code 61 flange
takes four M12 bolts. Tighten the four bolts to <<sec-bolt-torque,58 N·m>> in two passes, keeping the gap between
flange and port even all round.

[[sec-flange-faces]]
=== Port faces

Check the O-ring groove and the port face for scratches across the sealing land. A scratch deeper than 0.05 mm needs
the port re-faced; the flange will otherwise weep after the first thermal cycle.
"""


def ch_seals(ed):
    ptfe = "PTFE" if ed >= 3 else "Teflon"
    return f"""[[ch-seals]]
== Seals

[[sec-oring-sizes]]
=== O-ring sizes

O-rings are named by inside diameter and cross-section. Keep the stock in sealed bags away from ozone sources such as
welding sets and electric motors.

[[sec-backup-rings]]
=== Back-up rings

Above 200 bar on dynamic seals fit {ptfe} back-up rings on the low-pressure side of the O-ring, or on both sides where
pressure reverses. Order them with the O-ring as one kit, seal kit 58-1204 B for the common pump ports.
"""


def ch_commissioning(ed, caption_fixed, header_fixed, sentence_fixed):
    unit_cap = "bar" if caption_fixed else "psi"
    unit_sent = "bar" if sentence_fixed else "psi"
    return f"""[[ch-commissioning]]
== Commissioning

[[sec-flushing]]
=== Flushing

Flush the new circuit through a bypass with the actuators disconnected. Flush until the fluid reaches ISO 4406 code
18/16/13 or better, measured at the return line.

[[sec-pressure-test]]
=== Pressure test

Test each new line at 1.5 times its working pressure for five minutes with the actuators isolated. The test pressures
in <<tbl-test-pressure>> are given in {unit_sent}. After the first full working day, re-check the flange bolts at the
torque given in <<sec-bolt-torque>>.

[[tbl-test-pressure]]
.Test pressure by working pressure
[%header,format=csv]
|===
include::tables/test-pressure.csv[]
|===

[[fig-test-curve]]
.Pressure test curve, test pressure in {unit_cap}
image::images/test-curve.svg[Pressure test curve,400]
"""


def appendix(ed):
    return """[appendix]
[[app-quick-ref]]
== Quick reference

[%header,cols="2,1"]
|===
|Item |Value
|M12 class 8.8 bolt, lightly oiled |58 N·m
|M16 class 8.8 bolt, lightly oiled |210 N·m
|-10 JIC fitting, steel |58 N·m
|1/2-inch 2SN hose, minimum bend radius |180 mm
|Flushing cleanliness |18/16/13
|===
"""


def tables(ed):
    torque = [["Size", "Class 8.8 (N·m)", "Class 8.8 (lbf·ft)", "Class 10.9 (N·m)", "Class 10.9 (lbf·ft)"],
              ["M6", "10", "7", "14", "10"], ["M8", "25", "18", "35", "26"], ["M10", "49", "36", "72", "53"],
              ["M12", "58", "43", "120", "89"], ["M16", "210", "155", "295", "218"], ["M20", "410", "302", "580", "428"]]
    hose = [["Size", "Dash size", "Working pressure (bar)", "Min. bend radius (mm)"],
            ["1/4\"", "-04", "400", "100"], ["3/8\"", "-06", "330", "130"],
            ["1/2\"", "-08", "275", "180" if ed >= 3 else "90"], ["3/4\"", "-12", "215", "240"],
            ["1\"", "-16", "165", "300"]]
    jic = [["Dash size", "Thread", "Torque (N·m)", "Torque (lbf·ft)"],
           ["-04", "7/16-20 UNF", "18", "13"], ["-06", "9/16-18 UNF", "30", "22"], ["-08", "3/4-16 UNF", "50", "37"],
           ["-10", "7/8-14 UNF", "58", "43"], ["-12", "1 1/16-12 UN", "98", "72"]]
    tp_unit = "bar" if ed >= 4 else "psi"
    test = [["Working pressure (bar)", f"Test pressure ({tp_unit})"], ["100", "150"], ["160", "240"], ["210", "315"],
            ["250", "375"], ["315", "473"]]
    return {"torque-metric.csv": torque, "hose-2sn.csv": hose, "jic-torque.csv": jic, "test-pressure.csv": test}


def wcsv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows)
    path.write_text(buf.getvalue(), encoding="utf-8")


def svg(title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="240" viewBox="0 0 400 240">'
            f'<title>{title}</title><rect x="1" y="1" width="398" height="238" fill="none" stroke="#333"/>'
            f'<text x="200" y="125" text-anchor="middle" font-family="sans-serif" font-size="14">{title}</text></svg>\n')


def write_edition(base, ed, chapters, revdate, extra_attrs="", title="Hydraulic Assembly Handbook"):
    base.mkdir(parents=True, exist_ok=True)
    inc = []
    for name, text in chapters:
        (base / f"{name}.adoc").write_text(text, encoding="utf-8")
        inc.append(f"include::{name}.adoc[]")
    (base / "book.adoc").write_text(
        f"= {title}\n:doctype: book\n:sectnums:\n:edition: {ed}\n:revdate: {revdate}\n:toc:\n"
        f"{extra_attrs}\n" + "\n\n".join(inc) + "\n", encoding="utf-8")
    for n, rows in tables(ed).items():
        wcsv(base / "tables" / n, rows)
    (base / "images").mkdir(exist_ok=True)
    (base / "images" / "flange-sequence.svg").write_text(svg("Eight-bolt cross pattern"))
    (base / "images" / "test-curve.svg").write_text(svg("Pressure test curve"))


def edition_chapters(ed, moved=False):
    if ed == 1:
        return [("safety", ch_safety(1)), ("bolted-joints", ch_bolted(1)), ("hoses", ch_hoses(1)),
                ("flanges", ch_flanges(1)), ("seals", ch_seals(1)),
                ("commissioning", ch_commissioning(1, False, False, False))]
    if ed == 2:
        return [("safety", ch_safety(2)), ("fluids", ch_fluids(2)), ("bolted-joints", ch_bolted(2)),
                ("hoses", ch_hoses(2)), ("flanges", ch_flanges(2)), ("seals", ch_seals(2)),
                ("commissioning", ch_commissioning(2, True, False, False)), ("appendix-quick-reference", appendix(2))]
    # ed3: hoses before bolted joints, flanges and seals merged, the [#id] anchor shorthand used by the new author
    fs = ch_flanges(3).replace("== Flanges", "== Flanges and seals") + "\n" + ch_seals(3).split("== Seals\n", 1)[1]
    fs = fs.replace("[[ch-seals]]\n", "").replace("[[sec-backup-rings]]", "[#sec-backup-rings]")
    chs = [("safety", ch_safety(3)), ("fluids", ch_fluids(3)), ("hoses", ch_hoses(3))]
    if moved:
        chs.append(("assembly", assembly_chapter()))
    chs += [("bolted-joints", ch_bolted(3, moved=moved)), ("flanges-and-seals", fs),
            ("commissioning", ch_commissioning(3, True, False, True)), ("appendix-quick-reference", appendix(3))]
    return chs


# ---------------------------------------------------------------------------------------------------------------
def write_errata_inputs():
    e = S / "s2" / "errata"
    wcsv(e / "errata-log-2019-2024.csv", [
        ["id", "reported_edition", "section", "wrong", "right", "approved", "applied_in", "notes"],
        ["E-2021-01", "1", "3.1", "90 mm", "180 mm", "2021-06-10", "ed2 p1",
         "1/2-inch 2SN minimum bend radius; table row 1/2\" too"],
        ["E-2023-01", "2", "7.2", "psi", "bar", "2023-01-20", "ed2 p2", "test pressures are bar; caption fixed"],
        ["E-2023-02", "2", "6.2", "Teflon", "PTFE", "2023-01-20", "ed2 p2", "trade name; house style says PTFE"],
    ])
    wcsv(e / "reader-reports-2025.csv", [
        ["report", "received", "reporter", "channel", "edition", "printing", "page", "section", "quoted_text", "suggestion"],
        ["R-0101", "2025-10-02", "reader (maintenance fitter)", "web form", "3", "1", "61", "4.2",
         "An M12 bolt of property class 8.8 is tightened to 58 N·m", "our bolt supplier's chart says 85 N·m for M12 8.8"],
        ["R-0102", "2025-10-06", "trainer, technical college", "email", "2", "2", "48", "3.2",
         "tightened to 58 N·m (43 lbf·ft)", "should be 85 N·m (63 lbf·ft)?"],
        ["R-0103", "2025-10-09", "reader", "web form", "3", "1", "142", "A",
         "M12 class 8.8 bolt, lightly oiled | 58 N·m", "same torque error in the quick reference"],
        ["R-0104", "2025-10-14", "reader", "web form", "3", "2", "201", "9.4", "flush to 18/16/13",
         "pump makers ask for 17/15/12"],
        ["R-0105", "2025-10-15", "sales (customer call)", "email", "2", "2", "77", "6.2", "Teflon back-up rings",
         "brand name again?"],
        ["R-0106", "2025-10-21", "service engineer", "email", "3", "2", "120", "6.1",
         "Flush until the fluid reaches ISO 4406 code 18/16/13", "17/15/12 is what most piston pumps need"],
    ])
    (e / "MATCHING.txt").write_text("""How we decide that a place in a book is a use of a corrected value (Ingrid, house rules)

1. The passage: the anchored block (from its [[id]] or [#id] line to the next anchor) in any edition that still
   contains the wrong text. Unit spellings count as the same: N·m, Nm, N m, N.m; lbf·ft, lbf ft, lbf-ft.
2. A table cell: the cell holds the wrong value and the correction's row key appears in the row label (first cell)
   and its column key appears in the column header or in the row label. Tables may sit in an included CSV file.
3. A figure caption (the .Title line of a block) inside the passage, or naming the passage's anchor.
4. A cross-reference <<id,text>> or xref:id[text] to the passage whose link text holds the wrong value.
5. A converted value next to a use (the lbf·ft in brackets, the lbf·ft column of the same row) is part of the same
   correction: 1 N·m = 0.7376 lbf·ft, rounded to a whole number.
Anything else is NOT a use, even with the same number: another bolt size, another fitting, a pressure, a
temperature, a part number.
""")


def write_printings():
    wcsv(S / "s7" / "errata" / "printings.csv", [
        ["edition", "printing", "date", "status", "corrections_through"],
        ["1", "1", "2019-09-12", "out of print", ""], ["1", "2", "2020-11-03", "out of print", "2020-10-01"],
        ["2", "1", "2021-10-20", "out of print", "2021-09-30"], ["2", "2", "2023-02-14", "in print", "2023-01-31"],
        ["3", "1", "2024-03-08", "in print", "2024-02-15"], ["3", "2", "2025-06-30", "in print", "2025-06-01"]])


def git(cwd, *args, date=None):
    env = dict(os.environ, GIT_AUTHOR_NAME="Morten Aas", GIT_AUTHOR_EMAIL="morten.aas@example.org",
               GIT_COMMITTER_NAME="Ingrid Solberg", GIT_COMMITTER_EMAIL="ingrid.solberg@example.org",
               GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null", TZ="Europe/Oslo")
    if date:
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = date
    return subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True, text=True).stdout.strip()


def write_git_bundle():
    tmp = Path(tempfile.mkdtemp(prefix="erratum-git-"))
    try:
        repo = tmp / "ed3"
        repo.mkdir()
        git(repo, "init", "-q", "-b", "main")
        write_edition(repo, 3, edition_chapters(3), "2024-03")
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "Edition 3 as sent to the printer (printing 1)", date="2024-02-15T16:20:00+01:00")
        p = repo / "hoses.adoc"
        p.write_text(p.read_text().replace("in that order.", "in that order, and check the hose maker's catalogue for "
                                                            "the exact figures."))
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "Printing 2 corrections (hose selection note)", date="2025-06-01T10:05:00+02:00")
        hose_text = p.read_text()
        for f in repo.glob("*.adoc"):
            f.unlink()
        write_edition(repo, 3, edition_chapters(3, moved=True), "2025-11")
        (repo / "hoses.adoc").write_text(hose_text)
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "Move torque data into a new Assembly data chapter",
            date="2025-11-03T09:41:00+01:00")
        out = S / "s8" / "repos"
        out.mkdir(parents=True, exist_ok=True)
        git(repo, "bundle", "create", "-q", str(out / "hydraulic-handbook-ed3.bundle"), "HEAD", "main")
        log = git(repo, "log", "--format=%H %ad %s", "--date=short")
        return log
    finally:
        shutil.rmtree(tmp)


# ---------------------------------------------------------------------------------------------------------------
# the 12-title series for the reprint batch (s9)
# ---------------------------------------------------------------------------------------------------------------
TITLES = ["Hydraulic Assembly Handbook", "Mobile Hydraulics Field Guide", "Industrial Power Units", "Hydraulic Cylinders in Service",
          "Pump and Motor Overhaul", "Valve Blocks and Manifolds", "Hose Assembly Practice", "Press Hydraulics",
          "Marine Deck Machinery Hydraulics", "Forestry Machine Hydraulics", "Test Rigs and Measurement",
          "Hydraulic Fault Finding"]


STEPS = [("relief valve", "bar", [140, 160, 180, 210, 250, 280]), ("pump flow compensator", "L/min", [20, 30, 45, 60, 80]),
         ("clamp bolts", "N·m", [25, 49, 85, 210]), ("cylinder end stop", "mm", [12, 18, 25, 40, 55]),
         ("pilot pressure", "bar", [20, 25, 30, 35, 40]), ("accumulator pre-charge", "bar", [60, 90, 120, 140])]


def write_series(rng):
    root = S / "s9" / "series"
    books = []
    for i, t in enumerate(TITLES):
        slug = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
        books.append(slug)
        for ed in (1, 2, 3):
            chs = edition_chapters(ed)
            # every title shares the house chapters; each adds its own chapter of procedures with numbered values
            own = [f"[[ch-{slug}-procedures]]", f"== {t}: procedures", ""]
            for k in range(1, 9):
                what, unit, vals = rng.choice(STEPS)
                val = rng.choice(vals)
                own += [f"[[sec-{slug}-step-{k}]]", f"=== Step {k}", "",
                        f"Set the {what} to {val} {unit} and record the value on the "
                        f"{rng.choice(['commissioning', 'service', 'test'])} sheet before the next step.", ""]
            chs = chs[:1] + [(f"{slug}-procedures", "\n".join(own))] + chs[1:]
            write_edition(root / slug / f"ed{ed}", ed, chs, f"{2018 + ed * 2}-0{ed + 2}", title=t)
    return books


def make_batch(rng, books):
    """30 approved reprint fixes over the series: the M12 torque in every title (the shared chapter), plus per-title
    procedure values; two exact duplicates and one fix whose right text overlaps a later fix's wrong text."""
    fixes = []
    n = 1
    for b in books[:8]:
        fixes.append(dict(id=f"B-{n:02d}", book=b, editions=[1, 2, 3], anchor="sec-bolt-torque", wrong="58 N·m",
                          right="85 N·m", approved="2025-10-20", also=[["43 lbf·ft", "63 lbf·ft"]]))
        n += 1
    root = S / "s9" / "series"
    while len(fixes) < 27:
        b = rng.choice(books)
        k = rng.randrange(1, 9)
        txt = (root / b / "ed3" / f"{b}-procedures.adoc").read_text()
        m = re.search(rf"\[\[sec-{b}-step-{k}\]\]\n=== Step {k}\n\nSet the [a-z -]+ to (\d+) (bar|N·m|mm|L/min)", txt)
        wrong = f"{m.group(1)} {m.group(2)}"
        if any(f["book"] == b and f["anchor"] == f"sec-{b}-step-{k}" for f in fixes):
            continue
        right = f"{int(m.group(1)) + rng.choice([5, 10, 15, -5])} {m.group(2)}"
        fixes.append(dict(id=f"B-{n:02d}", book=b, editions=[3], anchor=f"sec-{b}-step-{k}", wrong=wrong, right=right,
                          approved=f"2025-{rng.randrange(7, 12):02d}-{rng.randrange(1, 28):02d}", also=[]))
        n += 1
    # duplicates (the same fix entered twice by two editors)
    d1 = dict(fixes[10]); d1["id"] = f"B-{n:02d}"; d1["approved"] = "2025-11-28"; fixes.append(d1); n += 1
    d2 = dict(fixes[3]); d2["id"] = f"B-{n:02d}"; d2["approved"] = "2025-11-28"; fixes.append(d2); n += 1
    # a fix whose wrong text is what an earlier fix writes (chained): applying in approval order resolves it
    f0 = fixes[12]
    fixes.append(dict(id=f"B-{n:02d}", book=f0["book"], editions=[3], anchor=f0["anchor"], wrong=f0["right"],
                      right=f"{int(f0['right'].split()[0]) + 1} {f0['right'].split()[1]}", approved="2025-12-01", also=[]))
    lines = ["# Reprint batch 2026: approved fixes (exported from the errata register)", "fixes:"]
    for f in fixes:
        lines += [f"  - id: {f['id']}", f"    book: {f['book']}", f"    editions: [{', '.join(map(str, f['editions']))}]",
                  f"    anchor: {f['anchor']}", f"    wrong: \"{f['wrong']}\"", f"    right: \"{f['right']}\"",
                  f"    approved: {f['approved']}"]
        if f["also"]:
            lines.append("    also:")
            for a, b2 in f["also"]:
                lines.append(f"      - {{wrong: \"{a}\", right: \"{b2}\"}}")
    (S / "s9" / "errata").mkdir(parents=True, exist_ok=True)
    (S / "s9" / "errata" / "reprint-batch-2026.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    for p in (S, T, CI):
        if p.exists():
            shutil.rmtree(p)
    rng = random.Random(SEED)
    for ed, rev in ((1, "2019-09"), (2, "2021-10"), (3, "2024-03")):
        write_edition(S / "s1" / "books" / BOOK / f"ed{ed}", ed, edition_chapters(ed), rev)
    (S / "s1" / "books" / "ASCIIDOC-SUBSET.txt").write_text("""The AsciiDoc we actually use in the handbooks (production notes)

- book.adoc per edition: title, attributes (:sectnums: on), include::<chapter>.adoc[] lines.
- Chapters start with `== Title` (numbered 1, 2, ...); sections `=== Title` (1.1, 1.2 ...); an [appendix] chapter is
  lettered (A) and its sections A.1 ...
- Anchors: [[id]] on the line before a heading, table or image; the newer author writes [#id] instead (same meaning).
- Tables: |=== ... |=== with an optional .Caption line and an attribute line; cells are either `|a |b` lines or an
  include:: of a CSV file (format=csv); the first row is the header when %header is set.
- Figures: .Caption line + image::file[alt,width].
- Cross references: <<id>>, <<id,link text>>, xref:id[link text].
- Comment lines start with //.
""")
    write_errata_inputs()
    write_printings()
    log = write_git_bundle()
    books = write_series(rng)
    make_batch(rng, books)
    # s6: two proposed wordings for the flushing sentence
    (S / "s6" / "errata").mkdir(parents=True, exist_ok=True)
    (S / "s6" / "errata" / "flushing-proposals.txt").write_text(
        "R-0104 / R-0106: flushing cleanliness (ed3 section 6.1, anchor sec-flushing)\n\n"
        "Proposal A (from the service engineer, R-0106):\n"
        "  Flush until the fluid reaches ISO 4406 code 17/15/12 or better, measured at the return line.\n"
        "  Rationale: 17/15/12 is what most axial piston pump makers require for warranty.\n\n"
        "Proposal B (from the author, Morten Aas, email 2025-10-28):\n"
        "  Flush until the fluid reaches the cleanliness code required by the pump maker, typically ISO 4406 17/15/12,\n"
        "  measured at the return line.\n"
        "  Rationale: gear-pump circuits accept 18/16/13; a single number will be wrong for someone.\n\n"
        "Both change the same sentence; the quick reference row 'Flushing cleanliness' follows whichever is chosen.\n")
    # check inputs: an edition with a duplicate anchor and a broken include; a report CSV with a bad edition
    bad = CI / "books_broken" / BOOK / "ed9"
    write_edition(bad, 3, edition_chapters(3), "2026-01")
    f = bad / "hoses.adoc"
    f.write_text(f.read_text().replace("[[sec-jic-fittings]]", "[[sec-hose-selection]]"))
    f = bad / "flanges-and-seals.adoc"
    f.write_text(f.read_text() + "\ninclude::tables/missing-table.csv[]\n")
    reference(log)


# ---------------------------------------------------------------------------------------------------------------
# reference: its own reader of the AsciiDoc subset over the written files
# ---------------------------------------------------------------------------------------------------------------
UNITS = [("N·m", r"N\s?[·.]?\s?m"), ("lbf·ft", r"lbf[\s·-]?ft")]


def read_lines(edir):
    """Expand book.adoc includes; returns [(file_rel, line_no, text)] in reading order."""
    out = []

    def rec(p, rel):
        for i, ln in enumerate(p.read_text(encoding="utf-8").split("\n"), 1):
            m = re.match(r"include::(.+?)\[\]$", ln)
            if m:
                q = p.parent / m.group(1)
                if q.suffix == ".adoc":
                    rec(q, q.relative_to(edir).as_posix())
                else:
                    for j, row in enumerate(q.read_text(encoding="utf-8").split("\n"), 1):
                        if row:
                            out.append((q.relative_to(edir).as_posix(), j, row, "csv"))
                continue
            out.append((rel, i, ln, "adoc"))
    rec(edir / "book.adoc", "book.adoc")
    return out


def index(edir):
    lines = read_lines(edir)
    anchors, sections = [], []
    chap, sec, app = 0, 0, 0
    pending, appendix_next = None, False
    cur_sec_anchor = None
    for k, (f, n, t, kind) in enumerate(lines):
        if kind != "adoc":
            continue
        m = re.match(r"^\[\[([A-Za-z0-9_-]+)\]\]$", t) or re.match(r"^\[#([A-Za-z0-9_-]+)\]$", t)
        if m:
            pending = (m.group(1), f, n)
            continue
        if t == "[appendix]":
            appendix_next = True
            continue
        h = re.match(r"^(={2,3}) (.+)$", t)
        if h:
            if len(h.group(1)) == 2:
                if appendix_next:
                    app += 1
                    num = chr(64 + app)
                    appendix_next = False
                else:
                    chap += 1
                    num = str(chap)
                sec = 0
                cnum = num
            else:
                sec += 1
                num = f"{cnum}.{sec}"
            aid = pending[0] if pending else None
            sections.append(dict(number=num, title=h.group(2), anchor=aid, file=f, line=n))
            if pending:
                anchors.append(dict(id=aid, kind="section", number=num, file=pending[1], line=pending[2]))
            pending = None
            continue
        if pending and t.strip():
            kind2 = "table" if t.startswith(".") or t.startswith("[%") or t == "|===" else "block"
            # look ahead for image::
            nxt = [x[2] for x in lines[k:k + 3]]
            if any(x.startswith("image::") for x in nxt):
                kind2 = "figure"
            anchors.append(dict(id=pending[0], kind=kind2, number=None, file=pending[1], line=pending[2]))
            pending = None
    return lines, anchors, sections


def norm_unit(s):
    for canon, pat in UNITS:
        s = re.sub(pat, canon, s)
    return s


def find_uses(edir, corr):
    """Uses of a correction in one edition, by the house rules (MATCHING.txt)."""
    lines, anchors, sections = index(edir)
    wrong = norm_unit(corr["wrong"])
    target = corr["anchor"]
    rows = corr.get("row_key"), corr.get("col_key")
    derived = corr.get("derived")
    uses = []
    cur = None
    header = None
    in_table = False
    tbl_rows = []
    for k, (f, n, t, kind) in enumerate(lines):
        if kind == "adoc":
            m = re.match(r"^\[\[([A-Za-z0-9_-]+)\]\]$", t) or re.match(r"^\[#([A-Za-z0-9_-]+)\]$", t)
            if m:
                cur = m.group(1)
            if t == "|===":
                in_table = not in_table
                header = None
                continue
        nt = norm_unit(t)
        # table rows (csv include or psv row)
        if in_table:
            if kind == "csv":
                cells = next(csv.reader([t]))
            else:
                cells = [c.strip() for c in t.split("|")[1:]] if t.startswith("|") else None
            if cells is None:
                continue
            if header is None:
                header = cells
                hdr_hit = [i for i, c in enumerate(cells) if wrong in norm_unit(c)]
                if hdr_hit and cur == corr.get("table_anchor"):
                    uses.append(dict(file=f, line=n, kind="table-header", anchor=cur))
                continue
            label = cells[0]
            for i, c in enumerate(cells[1:], 1):
                col = header[i] if i < len(header) else ""
                val = norm_unit(c)
                if rows[0] and rows[0] in label and (rows[1] in col or rows[1] in label):
                    num_wrong = wrong.split()[0]
                    if val == wrong or (val == num_wrong and corr["wrong"].split()[-1] in norm_unit(col)):
                        uses.append(dict(file=f, line=n, kind="table-cell", anchor=cur, column=col))
                    elif derived and val == derived.split()[0] and "lbf" in col:
                        uses.append(dict(file=f, line=n, kind="table-cell-derived", anchor=cur, column=col))
            continue
        if kind != "adoc":
            continue
        # cross references with the wrong text in the link text
        for m in re.finditer(r"<<([A-Za-z0-9_-]+),([^>]+)>>|xref:([A-Za-z0-9_-]+)\[([^\]]+)\]", t):
            ref, txt = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
            if ref == target and wrong in norm_unit(txt):
                uses.append(dict(file=f, line=n, kind="xref", anchor=cur))
        stripped = re.sub(r"<<[^>]+>>|xref:[^\]]+\]", "", nt)
        if t.startswith(".") and not t.startswith(".."):
            if wrong in stripped and (cur == target or cur in corr.get("captions", [])):
                uses.append(dict(file=f, line=n, kind="caption", anchor=cur))
            continue
        if cur == target and wrong in stripped:
            uses.append(dict(file=f, line=n, kind="text", anchor=cur))
            if derived and derived in stripped:
                uses.append(dict(file=f, line=n, kind="text-derived", anchor=cur))
    return uses


def plain_hits(edir, needle):
    out = []
    for f, n, t, kind in read_lines(edir):
        if needle in norm_unit(t):
            out.append(f"{f}:{n}")
    return sorted(set(out))


CORR = {
    "E-2025-01": dict(anchor="sec-bolt-torque", wrong="58 N·m", right="85 N·m", row_key="M12", col_key="8.8",
                      derived="43 lbf·ft", captions=["fig-flange-sequence"], table_anchor="tbl-torque"),
    "E-2021-01": dict(anchor="sec-hose-selection", wrong="90 mm", right="180 mm", row_key="1/2", col_key="bend radius",
                      table_anchor="tbl-hose-bend"),
    "E-2023-01": dict(anchor="sec-pressure-test", wrong="psi", right="bar", captions=["fig-test-curve"],
                      table_anchor="tbl-test-pressure"),
    "E-2023-02": dict(anchor="sec-backup-rings", wrong="Teflon", right="PTFE"),
}


def reference(gitlog):
    T.mkdir(parents=True, exist_ok=True)
    root = S / "s1" / "books" / BOOK
    s1 = {}
    for ed in (1, 2, 3):
        lines, anchors, sections = index(root / f"ed{ed}")
        s1[f"ed{ed}"] = dict(anchors=len(anchors), sections=[[s["number"], s["anchor"], s["title"]] for s in sections],
                            anchor_list=sorted(a["id"] for a in anchors),
                            files=sorted({f for f, _, _, _ in lines}))
    ids = {ed: set(s1[f"ed{ed}"]["anchor_list"]) for ed in (1, 2, 3)}
    s1["only_in"] = {"ed2_ed3_not_ed1": sorted((ids[2] | ids[3]) - ids[1]), "ed1_not_ed3": sorted(ids[1] - ids[3])}
    s1["in_all_three"] = len(ids[1] & ids[2] & ids[3])
    s1["section_of"] = {a: {f"ed{ed}": next((s[0] for s in s1[f"ed{ed}"]["sections"] if s[1] == a), None) for ed in (1, 2, 3)}
                        for a in ("sec-bolt-torque", "sec-hose-selection", "sec-pressure-test", "sec-backup-rings",
                                  "sec-flushing", "app-quick-ref")}
    # broken book (check input)
    s1["broken_duplicate_anchor"] = "sec-hose-selection"
    s1["broken_missing_include"] = "tables/missing-table.csv"
    # s2: reports -> anchors
    rep = list(csv.DictReader(io.StringIO((S / "s2" / "errata" / "reader-reports-2025.csv").read_text())))
    mapping = {}
    for r in rep:
        secs = s1[f"ed{r['edition']}"]["sections"]
        hit = next((s for s in secs if s[0] == r["section"]), None)
        mapping[r["report"]] = hit[1] if hit else None
    s2 = dict(report_anchor=mapping, unresolved=[k for k, v in mapping.items() if v is None],
              torque_reports=[k for k, v in mapping.items() if v in ("sec-bolt-torque", "app-quick-ref")],
              old_log=3)
    # s3/s4: uses
    s3, s4 = {}, {}
    for cid, c in CORR.items():
        per = {}
        for ed in (1, 2, 3):
            per[f"ed{ed}"] = find_uses(root / f"ed{ed}", c)
        s3[cid] = per
    # quick reference row (appendix, psv) and its decoy
    plain = {f"ed{ed}": plain_hits(root / f"ed{ed}", "58 N·m") for ed in (1, 2, 3)}
    used = {ed: {f"{u['file']}:{u['line']}" for u in s3["E-2025-01"][ed]} for ed in plain}
    s4 = dict(decoys={ed: sorted(set(plain[ed]) - used[ed]) for ed in plain},
              plain_58_hits=plain, derived={ed: [f"{u['file']}:{u['line']}" for u in s3["E-2025-01"][ed]
                                                 if u["kind"].endswith("derived")] for ed in plain},
              bar58=plain_hits(root / "ed1", "58 bar"), partno=plain_hits(root / "ed1", "58-1204"),
              token58={ed: sorted({f"{f}:{n}" for f, n, t, k in read_lines(root / ed) if re.search(r"(?<![\d.])58(?![\d.])", t)}
                               - used[ed]) for ed in plain})
    # s5: E-2023-01 change set
    s5 = dict(change_set={ed: [f"{u['file']}:{u['line']}:{u['kind']}" for u in s3["E-2023-01"][ed]] for ed in ("ed1", "ed2", "ed3")})
    # s7: status per correction per printing
    pr = list(csv.DictReader(io.StringIO((S / "s7" / "errata" / "printings.csv").read_text())))
    approved = {"E-2021-01": "2021-06-10", "E-2023-01": "2023-01-20", "E-2023-02": "2023-01-20", "E-2025-01": "2025-10-20"}
    status = {}
    for cid in CORR:
        for p in pr:
            key = f"ed{p['edition']}p{p['printing']}"
            occ = len(s3[cid][f"ed{p['edition']}"])
            if p["status"] == "out of print":
                st = "out of print"
            elif occ == 0:
                st = "fixed"
            elif p["corrections_through"] and approved[cid] <= p["corrections_through"]:
                st = "listed fixed, still wrong"
            else:
                st = "open"
            status.setdefault(cid, {})[key] = st
    s7 = dict(status=status, approved=approved)
    # s8: git history facts
    commits = [ln.split(" ", 2) for ln in gitlog.splitlines()]
    s8 = dict(commits=[dict(id=c[0], date=c[1], subject=c[2]) for c in commits], head=commits[0][0],
              move_commit=commits[0][0], old_anchor="sec-bolt-torque", new_anchor="sec-assembly-torque",
              new_file="assembly.adoc", broken_xrefs=["flanges-and-seals.adoc", "commissioning.adoc"])
    # locate the moved passage lines in the HEAD tree (rebuild the moved edition in a temp dir to read it)
    tmp = Path(tempfile.mkdtemp(prefix="erratum-ref-"))
    try:
        write_edition(tmp, 3, edition_chapters(3, moved=True), "2025-11")
        lines, anchors, sections = index(tmp)
        a = next(x for x in anchors if x["id"] == "sec-assembly-torque")
        s8["new_anchor_line"] = a["line"]
        s8["new_section_number"] = a["number"]
        c = dict(CORR["E-2025-01"]); c["anchor"] = "sec-assembly-torque"
        s8["uses_after_move"] = [f"{u['file']}:{u['line']}:{u['kind']}" for u in find_uses(tmp, c)]
        s8["xrefs_to_old_anchor"] = [f"{f}:{n}" for f, n, t, k in lines if "<<sec-bolt-torque" in t]
    finally:
        shutil.rmtree(tmp)
    # s9: apply the batch in approval order (ties: by id), duplicates once, chained fixes resolved in order
    batch_text = (S / "s9" / "errata" / "reprint-batch-2026.yaml").read_text()
    fixes = []
    for blk in batch_text.split("  - id: ")[1:]:
        d = {"id": blk.split("\n", 1)[0].strip()}
        for key in ("book", "anchor", "approved"):
            d[key] = re.search(rf"\n    {key}: (.+)", blk).group(1).strip()
        d["wrong"] = re.search(r'\n    wrong: "(.+)"', blk).group(1)
        d["right"] = re.search(r'\n    right: "(.+)"', blk).group(1)
        d["editions"] = [int(x) for x in re.search(r"\n    editions: \[(.+)\]", blk).group(1).split(",")]
        d["also"] = re.findall(r'\{wrong: "(.+?)", right: "(.+?)"\}', blk)
        fixes.append(d)
    fixes.sort(key=lambda d: (d["approved"], d["id"]))
    series = S / "s9" / "series"
    files = {p: p.read_text(encoding="utf-8") for p in sorted(series.rglob("*.adoc")) + sorted(series.rglob("*.csv"))}
    seen, applied, skipped, changed_lines = set(), [], [], 0
    changed_files = set()
    for d in fixes:
        key = (d["book"], d["anchor"], d["wrong"], d["right"], tuple(d["editions"]))
        if key in seen:
            skipped.append(dict(id=d["id"], why="duplicate"))
            continue
        seen.add(key)
        hits = 0
        for ed in d["editions"]:
            edir = series / d["book"] / f"ed{ed}"
            for p in [q for q in files if edir in q.parents]:
                old = files[p]
                new_lines = []
                cur = None
                in_tbl = False
                for ln in old.split("\n"):
                    m = re.match(r"^\[\[([A-Za-z0-9_-]+)\]\]$", ln)
                    if m:
                        cur = m.group(1)
                    nl = ln
                    if p.suffix == ".adoc" and cur == d["anchor"] and d["wrong"] in ln and not ln.startswith("include::"):
                        nl = nl.replace(d["wrong"], d["right"])
                        for a, b in d["also"]:
                            nl = nl.replace(a, b)
                    if p.suffix == ".adoc" and "<<" + d["anchor"] + "," in ln and d["wrong"] in ln:
                        nl = nl.replace(d["wrong"], d["right"])
                    if p.suffix == ".adoc" and ln.startswith(".") and d["wrong"] in ln and cur in ("fig-flange-sequence",) and d["anchor"] == "sec-bolt-torque":
                        nl = nl.replace(d["wrong"], d["right"])
                    if p.suffix == ".adoc" and ln.startswith("|M12 class 8.8") and d["anchor"] == "sec-bolt-torque" and d["wrong"] in ln:
                        nl = nl.replace(d["wrong"], d["right"])
                    if p.name == "torque-metric.csv" and d["anchor"] == "sec-bolt-torque" and ln.startswith("M12,"):
                        cells = ln.split(",")
                        w, r = d["wrong"].split()[0], d["right"].split()[0]
                        if cells[1] == w:
                            cells[1] = r
                            for a, b in d["also"]:
                                if cells[2] == a.split()[0]:
                                    cells[2] = b.split()[0]
                        nl = ",".join(cells)
                    if nl != ln:
                        hits += 1
                    new_lines.append(nl)
                new = "\n".join(new_lines)
                if new != old:
                    changed_lines += sum(1 for a, b in zip(old.split("\n"), new_lines) if a != b)
                    changed_files.add(p.relative_to(series).as_posix())
                    files[p] = new
        if hits:
            applied.append(d["id"])
        else:
            skipped.append(dict(id=d["id"], why="no match"))
    chained = fixes[-1]["id"] if fixes else None
    s9 = dict(fixes=len(fixes), applied=len(applied), applied_ids=applied, skipped=skipped, changed_files=len(changed_files),
              changed_lines=changed_lines, files_total=len(files))
    # a few after-states for spot checks
    spot = {}
    for d in fixes[:40]:
        if d["anchor"].startswith("sec-") and "step" in d["anchor"]:
            p = series / d["book"] / "ed3" / f"{d['book']}-procedures.adoc"
            txt = files[p]
            m = re.search(rf"\[\[{d['anchor']}\]\]\n=== Step \d+\n\n(Set the [a-z -]+ to \d+ [^ ]+)", txt)
            spot[f"{d['book']}#{d['anchor']}"] = m.group(1)
    s9["spot"] = spot
    s9["m12_after"] = files[series / "hydraulic-assembly-handbook" / "ed3" / "tables" / "torque-metric.csv"].split("\n")[4]
    s9["m12_untouched_title"] = files[series / TITLES_SLUG(11) / "ed3" / "tables" / "torque-metric.csv"].split("\n")[4]
    # s10: errata page entries for E-2025-01 per edition = s3 uses
    s10 = dict(entries={cid: {ed: len(v) for ed, v in per.items()} for cid, per in s3.items()},
               printer_list_ed3={cid: [f"{u['file']}:{u['line']}" for u in s3[cid]["ed3"]] for cid in CORR})
    for n, d in ((1, s1), (2, s2), (3, s3), (4, s4), (5, s5), (7, s7), (8, s8), (9, s9), (10, s10)):
        (T / f"s{n}.json").write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def TITLES_SLUG(i):
    return re.sub(r"[^a-z0-9]+", "-", TITLES[i].lower()).strip("-")


if __name__ == "__main__":
    main()
