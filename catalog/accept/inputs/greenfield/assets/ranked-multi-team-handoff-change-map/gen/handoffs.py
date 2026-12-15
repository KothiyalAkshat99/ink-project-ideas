#!/usr/bin/env python3
"""Build Daniel's handoff-docs git history (four dated bundles + a 2023-2026 archive bundle), the Jira export, the
acks e-mail, the merge-rules note, the hidden check-time bundles, and truth/checks.json.

Stdlib only + the `git` binary. Run: python3 -I gen/handoffs.py --out samples --truth truth --check-inputs check_inputs
Deterministic: fixed identities and dates (GIT_*_DATE inside a fast-import stream), single-threaded packing, seed 2611.
Commit ids depend only on content; bundle bytes also depend on the git version's pack writer (built with git 2.53.0).
"""
import argparse
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import tempfile
import textwrap

SEED = 2611
TZ = "+0000"

PEOPLE = {
    "daniel": ("Daniel Osei", "daniel.osei@charger.example"),
    "ruth": ("Ruth Adeyemi", "ruth.adeyemi@charger.example"),
    "tomas": ("Tomás Herrera", "tomas.herrera@charger.example"),
    "kwame": ("Kwame Mensah", "kwame.mensah@charger.example"),
    "aled": ("Aled Price", "aled.price@charger.example"),
    "ingrid": ("Ingrid Solberg", "ingrid.solberg@charger.example"),
}

FIELD_ORDER = ["owner", "team", "due", "status", "depends_on", "audience", "evidence", "fw_version", "hw_min_rev",
               "notes"]


# --------------------------------------------------------------------------------------------------- the doc model
def blk(bid, title, scope, **f):
    d = {"id": bid, "title": title, "scope": " ".join(scope.split()), "wrap": f.pop("wrap", 96)}
    # "wrap" (prose line width) and "ystyle" (flow or block YAML lists) are layout only, never fields
    d.update(f)
    return d


def board_rev_c():
    A = [
        blk("A-001", "MCU stays STM32G474RET6 (LQFP64)", "Rev C keeps the STM32G474RET6 in LQFP64. No package or "
            "family change, so the rev B pin map v6 is the starting point for v7 and the bootloader keeps its flash "
            "layout.", owner="Ruth Adeyemi", team="hw", status="holds"),
        blk("A-002", "Connector J4 pinout frozen", "The Type 2 inlet harness on J4 keeps the rev B order: pin 1 CP, "
            "pin 2 PP, pin 3 PE, pin 4 N/C. Firmware and the lab may wire test leads from this table.",
            owner="Ruth Adeyemi", team="hw", status="holds"),
        blk("A-003", "RCD-DD module keeps the open-collector trip output", "The 6 mA DC residual current module "
            "(IEC 62955 RDC-DD) keeps its open-collector TRIP and TEST pins, 3.3 V pull-ups on our side.",
            owner="Tomás Herrera", team="hw", status="holds"),
    ]
    C = [
        blk("C-001", "Rev C BOM frozen", "BOM CTRL-MB-C-07 is frozen for the EVT build. Any change after the freeze "
            "goes through an ECO and is listed in this handoff.", owner="Ruth Adeyemi", team="hw",
            due="2026-03-06", status="open", depends_on=[]),
        blk("C-002", "STM32G474 pin map v7", "Pin map v7 for rev C, generated from the KiCad netlist, checked "
            "against the CubeMX project the firmware team keeps. Changes from v6 are marked in the sheet.",
            owner="Tomás Herrera", team="hw", due="2026-03-10", status="open", depends_on=["A-001"]),
        blk("C-003", "Control pilot PWM on TIM1 CH1", "The CP generator runs from TIM1 CH1 through the +/-12 V "
            "driver. 1 kHz +/-0.5 % and duty set by firmware as IEC 61851-1 Annex A requires; the CP sense divider "
            "returns to ADC1 IN3.", owner="Tomás Herrera", team="hw", due="2026-03-13", status="open",
            depends_on=["A-001"]),
        blk("C-004", "Proximity pilot divider values", "PP sense divider 2k7 over 10k to ADC2 IN1 so the 100 ohm to "
            "1k5 cable coding resistors land inside the ADC range at 3.3 V.", owner="Tomás Herrera", team="hw",
            due="2026-03-13", status="open", depends_on=["A-002"]),
        blk("C-005", "RCD-DD interface", "TRIP and TEST of the RCD-DD module are routed to the MCU with RC filtering; "
            "firmware owns the self-test pulse timing.", owner="Tomás Herrera", team="hw", due="2026-03-20",
            status="open", depends_on=["A-003"]),
        blk("C-006", "Relay weld-check feedback", "Auxiliary contacts of K1 and K2 are read through an optocoupler on "
            "PC7 so firmware can refuse to close on a welded contact.", owner="Tomás Herrera", team="hw",
            due="2026-03-20", status="open", depends_on=[]),
        blk("C-007", "MID meter Modbus link", "The MID energy meter is on USART2 through the RS-485 transceiver, "
            "9600 baud 8N1, address 1, 120 ohm termination fitted on the board side.", owner="Ruth Adeyemi",
            team="hw", due="2026-03-20", status="open", depends_on=[]),
        blk("C-008", "Socket temperature sensing", "Two 10k NTCs on the socket outlet, read on ADC1 IN6 and IN7 "
            "with 0.1 % reference resistors; calibration table in the pin map sheet.", owner="Ruth Adeyemi",
            team="hw", due="2026-03-24", status="open", depends_on=[]),
        blk("C-009", "Ten rev C boards for firmware bring-up", "Ten assembled and flashed-bootloader rev C boards "
            "handed to firmware on the bring-up bench, with the build traveller and the ICT results.",
            owner="Ruth Adeyemi", team="hw", due="2026-03-27", status="open", depends_on=["C-001"]),
        blk("C-010", "Five boards to the test lab for pre-compliance EMC", "Five rev C boards in enclosures with the "
            "LTE module fitted, for pre-compliance radiated and conducted emissions to EN 301 489-1 and -52.",
            owner="Ruth Adeyemi", team="hw", due="2026-04-10", status="open", depends_on=["C-009"]),
        blk("C-011", "Debug header J9", "SWD plus UART3 on the 10-pin 1.27 mm header J9, fitted on all EVT boards "
            "and left unpopulated from DVT on.", owner="Tomás Herrera", team="hw", due="2026-03-13",
            status="open", depends_on=[]),
        blk("C-012", "J4 Type 2 inlet pinout", "J4 carries CP, PP and PE from the inlet harness to the board, "
            "pinout as in A-002.", owner="Ruth Adeyemi", team="hw", due="2026-03-27", status="open",
            depends_on=["A-002"]),
    ]
    front = {"handoff": "board-rev-c", "title": "Main controller board rev C", "from": "hw", "to": ["fw", "lab"],
             "product": "WB-22 22 kW AC wallbox, main controller CTRL-MB"}
    intro = ("Rev C of the main controller board for the WB-22 wallbox. This handoff lists what hardware commits to "
             "firmware and to the test lab for the EVT build, and the assumptions those commitments rest on. "
             "Questions go to Ruth; schedule questions go to Daniel.")
    return {"path": "handoffs/board-rev-c.md", "front": front, "intro": intro, "assumptions": A, "commitments": C,
            "appendix": True, "crlf": False}


def fw_rc3():
    C = [
        blk("F-101", "Release 3.0.0-rc3 image", "Signed image wb22-app-3.0.0-rc3.bin with its SHA-256 and the "
            "MCUboot header, for rev C hardware only.", owner="Kwame Mensah", team="fw", due="2026-03-16",
            status="open", depends_on=["C-002"], fw_version="3.10", hw_min_rev="C"),
        blk("F-102", "OCPP 1.6J BootNotification", "BootNotification sends the serial number from OTP and the "
            "firmware version string; the lab's OCPP test server must accept it.", owner="Aled Price",
            team="fw", due="2026-03-16", status="open", depends_on=[]),
        blk("F-103", "Control pilot state machine", "States A, B, C, E and F per IEC 61851-1 Annex A with the "
            "debounce times in the release notes.", owner="Kwame Mensah", team="fw", due="2026-03-20",
            status="open", depends_on=["C-003"]),
        blk("F-104", "Cable current limit from PP", "The cable current limit is read from the PP resistor on J4 "
            "(13/20/32/63 A codes) and caps the CP duty.", owner="Kwame Mensah", team="fw", due="2026-03-20",
            status="open", depends_on=["C-012"]),
        blk("F-105", "RCD self-test at every session start", "A TEST pulse is sent before each charging session; a "
            "missing TRIP within 40 ms locks the charger out.", owner="Aled Price", team="fw", due="2026-03-24",
            status="open", depends_on=["C-005", "A-003"]),
        blk("F-106", "Weld check before contactor close", "The contactor is never closed when the aux feedback "
            "reports a welded contact; error code E-WELD is raised.", owner="Aled Price", team="fw",
            due="2026-03-24", status="open", depends_on=["C-006"]),
        blk("F-107", "MID meter readout", "Energy and power are read from the MID meter every 10 s over Modbus "
            "and reported in MeterValues.", owner="Aled Price", team="fw", due="2026-03-27", status="open",
            depends_on=["C-007"]),
        blk("F-110", "Known issues list", "The known-issues list ships with every release candidate and names the "
            "test cases each issue blocks.", owner="Kwame Mensah", team="fw", due="2026-03-16", status="open",
            depends_on=[]),
    ]
    front = {"handoff": "fw-rc3", "title": "Firmware release candidate 3.0.0-rc3", "from": "fw", "to": ["lab"],
             "product": "WB-22 22 kW AC wallbox, application firmware"}
    intro = ("Release candidate 3 of the WB-22 application firmware for the compliance test lab. Every item below "
             "is something the lab can rely on in its test plan for this RC.")
    return {"path": "handoffs/fw-rc3.md", "front": front, "intro": intro, "assumptions": [], "commitments": C,
            "appendix": False, "crlf": True}


def yq(s):
    if re.fullmatch(r"[A-Za-z0-9 ._/()+-]+", s) and not re.fullmatch(r"[0-9.]+", s) and s.strip() == s:
        return s
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def render_block(b):
    lines = [f"### {b['id']} — {b['title']}", "```yaml"]
    for k in FIELD_ORDER:
        if k not in b:
            continue
        v = b[k]
        if k == "depends_on" and b.get("ystyle") == "block" and v:
            lines.append("depends_on:")
            lines += [f"  - {x}" for x in v]
        elif k == "depends_on":
            lines.append(f"depends_on: [{', '.join(v)}]")
        elif k == "notes":
            lines.append("notes:")
            for n in v:
                lines.append(f"  - text: {yq(n['text'])}")
                lines.append(f"    audience: {n['audience']}")
        elif k == "fw_version":
            lines.append(f"fw_version: {v}")   # written unquoted by the firmware team: YAML 1.2 reads 3.10 as 3.1
        else:
            lines.append(f"{k}: {v}")
    lines.append("```")
    lines += textwrap.wrap(b["scope"], b["wrap"])
    return lines


def render_doc(d):
    f = d["front"]
    out = ["---", f"handoff: {f['handoff']}", f"title: {f['title']}", f"from: {f['from']}",
           f"to: [{', '.join(f['to'])}]", f"product: {f['product']}", "---", "", f"# {f['title']}", ""]
    out += textwrap.wrap(d["intro"], 96) + [""]
    if d["assumptions"]:
        out += ["## Assumptions", ""]
        for b in d["assumptions"]:
            out += render_block(b) + [""]
    out += ["## Commitments", ""]
    for b in d["commitments"]:
        out += render_block(b) + [""]
    if d["appendix"]:
        out += ["## Appendix — adding a commitment", "",
                "Copy this block, take the next free id and keep the id when the title changes:", "",
                "````markdown", "### C-000 — Example commitment", "```yaml", "owner: Your Name", "team: hw",
                "due: 2026-01-01", "status: open", "depends_on: []", "```",
                "One paragraph of scope. Re-wrapping the text is fine; the tools ignore line breaks.", "````", ""]
    text = "\n".join(out)
    return text.replace("\n", "\r\n") if d["crlf"] else text


def snapshot_blocks(doc):
    """id -> comparable fields (scope whitespace-normalised, notes as list of dicts)."""
    res = {}
    for kind, lst in (("assumption", doc["assumptions"]), ("commitment", doc["commitments"])):
        for b in lst:
            r = {k: v for k, v in b.items() if k not in ("wrap", "ystyle")}
            r["kind"] = kind
            r["doc"] = doc["front"]["handoff"]
            res[b["id"]] = r
    return res


# ------------------------------------------------------------------------------------------- reference parser (QA)
HEAD = re.compile(r"^### ([A-Z]-\d{3}) — (.+?)\s*$")


def parse_md(text):
    """Reference parser for the block format (used to cross-check the renderer and to find line numbers)."""
    text = text.replace("\r\n", "\n")
    lines = text.split("\n")
    blocks, fence, i = {}, None, 0
    while i < len(lines):
        ln = lines[i]
        m = re.match(r"^(`{3,})(\w*)", ln)
        if fence is None and m and m.group(2) != "yaml":
            fence = m.group(1)
            i += 1
            continue
        if fence is not None:
            if ln.startswith(fence) and ln.strip() == fence:
                fence = None
            i += 1
            continue
        h = HEAD.match(ln)
        if h:
            bid, title, line_no = h.group(1), h.group(2), i + 1
            assert lines[i + 1] == "```yaml", (bid, lines[i + 1])
            j = i + 2
            fields, notes, deps = {}, None, None
            while lines[j] != "```":
                fl = lines[j]
                if deps is not None and fl.startswith("  - ") and not fl.startswith("  - text: "):
                    deps.append(fl[4:])
                    j += 1
                    continue
                deps = None
                if fl == "depends_on:":
                    deps = fields["depends_on"] = []
                elif fl.startswith("  - text: "):
                    notes.append({"text": _unq(fl[10:])})
                elif fl.startswith("    audience: "):
                    notes[-1]["audience"] = fl[14:]
                elif fl == "notes:":
                    notes = []
                else:
                    k, v = fl.split(": ", 1)
                    if k == "depends_on":
                        v = [x.strip() for x in v.strip("[]").split(",") if x.strip()]
                    fields[k] = v
                j += 1
            j += 1
            prose = []
            while j < len(lines) and lines[j].strip() and not lines[j].startswith("#"):
                prose.append(lines[j])
                j += 1
            fields.update({"id": bid, "title": title, "scope": " ".join(" ".join(prose).split()), "line": line_no})
            if notes is not None:
                fields["notes"] = notes
            blocks[bid] = fields
            i = j
            continue
        i += 1
    return blocks


def _unq(s):
    if s.startswith('"'):
        return s[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    return s


# --------------------------------------------------------------------------------------------------------- PDFs
def make_pdf(title, lines):
    """Small valid one-page PDF (Helvetica text, a title block frame), no timestamps."""
    content = ["0.6 w 36 36 770 523 re S 36 110 m 806 110 l S", "BT /F1 16 Tf 52 520 Td (" + _pdfs(title) + ") Tj ET"]
    y = 490
    for ln in lines:
        content.append(f"BT /F1 10 Tf 52 {y} Td (" + _pdfs(ln) + ") Tj ET")
        y -= 16
    content.append("BT /F1 8 Tf 52 80 Td (" + _pdfs("CTRL-MB rev C  |  drawn T. Herrera  |  checked R. Adeyemi") +
                   ") Tj ET")
    stream = "\n".join(content).encode("latin-1")
    objs = [b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 842 595] /Resources << /Font << /F1 4 0 R >> >> "
            b"/Contents 5 0 R >>",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
            b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream"]
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offs = []
    for n, o in enumerate(objs, 1):
        offs.append(len(out))
        out += f"{n} 0 obj\n".encode() + o + b"\nendobj\n"
    x = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    for o in offs:
        out += f"{o:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n".encode()
    return bytes(out)


def _pdfs(s):
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


J4_V1 = make_pdf("CTRL-MB rev C - sheet 4 of 9 - J4 Type 2 inlet", [
    "J4  Molex Micro-Fit 3.0, 4 way, from the Type 2 inlet harness", "pin 1  CP   control pilot   -> R41 / D12 -> CP_SENSE",
    "pin 2  PP   proximity pilot -> R44 2k7 / R45 10k -> PP_SENSE", "pin 3  PE   protective earth -> chassis star point",
    "pin 4  n/c", "sheet revision 1  2026-03-12"])
J4_V2 = make_pdf("CTRL-MB rev C - sheet 4 of 9 - J4 Type 2 inlet", [
    "J4  Molex Micro-Fit 3.0, 4 way, from the Type 2 inlet harness", "pin 1  CP   control pilot   -> R41 / D12 -> CP_SENSE",
    "pin 2  PE   protective earth -> chassis star point", "pin 3  PP   proximity pilot -> R44 2k7 / R45 10k -> PP_SENSE",
    "pin 4  n/c", "sheet revision 2  2026-04-17  (inlet datasheet rev 4: PE and PP swapped)"])
METER_MAP = make_pdf("MID meter - Modbus RTU register map used by WB-22", [
    "0x0000  L1 voltage        float32  V", "0x0006  L1 current        float32  A",
    "0x000C  total active power float32 W", "0x0156  total import energy float32 kWh",
    "line settings: 9600 baud, 8 data bits, even parity, 1 stop bit, address 1"])
REVIEW_MIN = make_pdf("CTRL-MB rev C design review - minutes (internal)", [
    "attendees: R. Adeyemi, T. Herrera, D. Osei", "1. Rework boards 3 and 7 keep the rev B J4 footprint",
    "2. Conformal coating on the RCD area only", "3. Cost-down of the RS-485 transceiver deferred to DVT"])


# ----------------------------------------------------------------------------------------------------- the history
TEAMS_YAML_1 = """teams:
  hw:
    name: Hardware
    lead: Ruth Adeyemi
  fw:
    name: Firmware
    lead: Kwame Mensah
  lab:
    name: Compliance test lab
    lead: Ingrid Solberg
"""
TEAMS_YAML_2 = TEAMS_YAML_1 + """audiences:
  all: [hw, fw, lab]
  hw-internal: [hw]
"""
README_MD = """# WB-22 handoff documents

One Markdown file per handoff in `handoffs/`. The front matter says who hands over (`from`) and who receives (`to`).
Every commitment and assumption is a level-3 heading `### <ID> — <title>` followed by a YAML block and one paragraph
of scope. Ids never change, even when the title does. Assumptions are `A-`, hardware commitments `C-`, firmware `F-`,
test lab `L-`. `depends_on` lists the ids a commitment rests on, in any handoff file.

Teams acknowledge a handoff by telling Daniel which commit they read.
"""


def by_id(doc, bid):
    for lst in (doc["assumptions"], doc["commitments"]):
        for b in lst:
            if b["id"] == bid:
                return b
    raise KeyError(bid)


def build_history():
    """Returns (commits, refs_per_bundle). Each commit: dict(key, parent, who, date, msg, files{path: bytes|None})."""
    import copy
    docs = {"board": None, "fw": None, "lab": None}
    files = {}
    commits = []

    def commit(key, who, date, msg, parent="main", changed=None):
        nonlocal files
        newfiles = {}
        for k, d in docs.items():
            if d is not None:
                newfiles[d["path"]] = render_doc(d).encode("utf-8")
        for p, b in (changed or {}).items():
            newfiles[p] = b
        for p, b in files.items():
            if p not in newfiles and not p.startswith("handoffs/"):
                newfiles[p] = b
        # removed handoff files never happen here; evidence removals are explicit via None
        newfiles = {p: b for p, b in newfiles.items() if b is not None}
        delta = {p: b for p, b in newfiles.items() if files.get(p) != b}
        dels = [p for p in files if p not in newfiles]
        commits.append({"key": key, "parent": parent, "who": who, "date": date, "msg": msg, "set": delta,
                        "del": dels, "tree": dict(newfiles), "docs": copy.deepcopy(docs)})
        files = newfiles

    # ---- B1 (bundle 2026-03-30)
    commit("c01", "daniel", "2026-03-02 09:14", "Add README and teams.yaml for the WB-22 handoffs",
           changed={"README.md": README_MD.encode(), "teams.yaml": TEAMS_YAML_1.encode()})
    docs["board"] = board_rev_c()
    commit("c02", "ruth", "2026-03-03 16:40", "board-rev-c: first handoff draft for the EVT build")
    b = docs["board"]
    b["commitments"].append(blk("C-013", "PP current coding resistors match the firmware table", "The PP coding "
                                "resistors on the test harnesses (100, 220, 680 and 1k5 ohm) match the current table "
                                "firmware uses, so lab cables and production cables code the same.",
                                owner="Tomás Herrera", team="hw", due="2026-03-24", status="open",
                                depends_on=["A-002", "C-012"]))
    by_id(b, "C-001")["status"] = "done"
    commit("c03", "ruth", "2026-03-06 11:02", "board-rev-c: BOM frozen, add C-013 PP coding")
    docs["fw"] = fw_rc3()
    commit("c04", "kwame", "2026-03-10 18:21", "fw-rc3: release candidate 3 handoff to the test lab")
    by_id(b, "C-005")["scope"] = ("TRIP of the RCD-DD module goes to PB4 (EXTI4) and TEST to PB5 through RC "
                                  "filters of 1 kOhm / 10 nF; firmware owns the self-test pulse timing.")
    by_id(b, "C-012")["evidence"] = "evidence/CTRL-MB_revC_sheet4_J4.pdf"
    by_id(b, "C-007")["evidence"] = "evidence/meter-modbus-map.pdf"
    commit("c05", "ruth", "2026-03-13 10:30", "board-rev-c: RCD interface on PB4/PB5, schematic and meter map links",
           changed={"evidence/CTRL-MB_revC_sheet4_J4.pdf": J4_V1, "evidence/meter-modbus-map.pdf": METER_MAP})
    b["assumptions"].append(blk("A-004", "LTE antenna stays external", "The LTE antenna stays on the external "
                                "SMA bulkhead; no on-board antenna, so the EMC set-up is the rev B one.",
                                owner="Ruth Adeyemi", team="hw", status="holds"))
    b["commitments"].append(blk("C-014", "Design review minutes", "Minutes of the rev C design review with the "
                                "rework list and the deferred cost-downs.", owner="Ruth Adeyemi", team="hw",
                                due="2026-03-18", status="done", depends_on=[], audience="hw-internal",
                                evidence="evidence/revC_design_review_minutes.pdf"))
    commit("c06", "ruth", "2026-03-17 15:55", "board-rev-c: A-004 antenna, C-014 review minutes (hw only)",
           changed={"evidence/revC_design_review_minutes.pdf": REVIEW_MIN})
    f = docs["fw"]
    f["commitments"].insert(7, blk("F-108", "Thermal derating at the socket", "Current is derated from 32 A to "
                                   "16 A above 70 degC at either socket NTC and stopped above 85 degC.",
                                   owner="Aled Price", team="fw", due="2026-03-27", status="open",
                                   depends_on=["C-008"]))
    f["commitments"].insert(8, blk("F-109", "Lab mode on UART3", "A `labmode on` command on the J9 UART3 console "
                                   "fixes the CP duty and disables the session timeout for EMC runs.",
                                   owner="Kwame Mensah", team="fw", due="2026-03-27", status="open",
                                   depends_on=["C-011"]))
    commit("c07", "kwame", "2026-03-24 17:12", "fw-rc3: F-108 derating thresholds, F-109 lab mode")
    by_id(b, "C-008")["due"] = "2026-03-26"
    commit("c08", "daniel", "2026-03-27 12:00", "board-rev-c: NTC calibration table two days later")

    # ---- B2 (bundle 2026-04-07)
    by_id(b, "C-009")["due"] = "2026-04-03"
    commit("c09", "ruth", "2026-03-31 08:47", "board-rev-c: bring-up boards slip a week (paste in the reflow oven)")
    for bid in ("C-011", "C-003", "A-001"):
        by_id(b, bid)["wrap"] = 72
    lst = b["commitments"]
    c6 = lst.pop([x["id"] for x in lst].index("C-006"))
    lst.insert([x["id"] for x in lst].index("C-008") + 1, c6)
    commit("c10", "tomas", "2026-04-01 13:05", "board-rev-c: rewrap, move weld check next to the temperature items")
    by_id(b, "C-007")["scope"] = ("The MID energy meter is on USART2 through the RS-485 transceiver, 19200 baud "
                                  "8E1 as the meter's register map requires, address 1, 120 ohm termination fitted "
                                  "on the board side.")
    lst.remove(by_id(b, "C-004"))
    by_id(b, "C-012")["scope"] = ("J4 carries CP, PP and PE from the inlet harness to the board, pinout as in "
                                  "A-002. The PP sense divider (2k7 over 10k to ADC2 IN1) is now part of this item.")
    commit("c11", "ruth", "2026-04-02 10:19", "board-rev-c: meter link 19200 8E1; fold C-004 into C-012")
    a2 = by_id(b, "A-002")
    a2["status"] = "changed"
    a2["scope"] = ("Inlet datasheet rev 4 swaps PE and PP on the harness: pin 1 CP, pin 2 PE, pin 3 PP, pin 4 N/C. "
                   "Anything wired from the rev B table must be checked again.")
    commit("c12", "ruth", "2026-04-03 09:02", "A-002: J4 pinout no longer frozen (inlet datasheet rev 4)")
    lst.append(blk("C-015", "Conformal coating on the RCD area", "Acrylic conformal coating over the RCD-DD module "
                   "area only, masked at J4 and J9.", owner="Tomás Herrera", team="hw", due="2026-04-17",
                   status="open", depends_on=["C-009"]))
    by_id(b, "C-010")["notes"] = [{"text": "Boards 3 and 7 are reworks with the old J4 footprint; keep them away "
                                           "from the lab", "audience": "hw-internal"}]
    by_id(b, "C-005")["notes"] = [{"text": "Supplier confirmed: open-collector TRIP, 3.3 V pull-up on our side",
                                   "audience": "all"}]
    commit("c13", "ruth", "2026-04-06 14:30", "board-rev-c: C-015 coating, notes on C-005 and C-010",
           changed={"teams.yaml": TEAMS_YAML_2.encode()})
    by_id(f, "F-107")["scope"] = ("Energy and power are read from the MID meter every 5 s over Modbus and "
                                  "reported in MeterValues.")
    commit("c14", "aled", "2026-04-06 17:48", "fw-rc3: meter readout every 5 s")

    # ---- B3 (bundle 2026-04-14): main c15 + four branches from c15
    by_id(b, "C-009")["title"] = "Ten rev C bring-up boards to firmware (EVT lot 1)"
    for x in b["commitments"]:
        x["wrap"] = 88
    commit("c15", "ruth", "2026-04-08 09:30", "board-rev-c: retitle C-009, rewrap at 88")
    base_docs = copy.deepcopy(docs)
    base_files = dict(files)

    def branch(name, key, who, date, msg, edit, wraps=None):
        nonlocal docs, files
        docs, files = copy.deepcopy(base_docs), dict(base_files)
        edit(docs["board"])
        if wraps:
            for x in docs["board"]["commitments"] + docs["board"]["assumptions"]:
                x["wrap"] = wraps
                x["ystyle"] = "block"   # his editor's YAML formatter writes block lists
        commit(key, who, date, msg, parent="c15")
        commits[-1]["branch"] = name

    def e_dates(bd):
        by_id(bd, "C-010")["due"] = "2026-04-17"
        by_id(bd, "C-009")["status"] = "done"
        by_id(bd, "C-015")["due"] = "2026-04-24"

    def e_meter(bd):
        by_id(bd, "C-007")["scope"] = ("The MID energy meter is on USART2 through the RS-485 transceiver at 19200 "
                                       "baud 8E1, address 1. Termination: 120 ohm fitted on the board side, none in "
                                       "the meter.")
        by_id(bd, "C-008")["owner"] = "Tomás Herrera"

    def e_j4_ruth(bd):
        by_id(bd, "C-012")["due"] = "2026-04-17"
        by_id(bd, "C-013")["owner"] = "Ruth Adeyemi"
        by_id(bd, "C-006")["status"] = "done"

    def e_j4_kwame(bd):
        by_id(bd, "C-012")["due"] = "2026-04-24"
        by_id(bd, "C-013")["owner"] = "Ruth Adeyemi"
        bd["commitments"].remove(by_id(bd, "C-006"))

    branch("hw/rev-c-dates", "b1", "ruth", "2026-04-09 11:20", "board-rev-c: EMC boards a week later, bring-up done",
           e_dates)
    branch("dosei/meter-wording", "b2", "daniel", "2026-04-09 16:02",
           "board-rev-c: meter termination wording, C-008 to Tomás (editor reformatted the file)", e_meter, wraps=100)
    branch("hw/j4-due", "b3", "ruth", "2026-04-10 10:11", "board-rev-c: J4 rework due 17 Apr; weld check done",
           e_j4_ruth)
    branch("fw/j4-due", "b4", "kwame", "2026-04-11 09:40", "board-rev-c: J4 due 24 Apr per bring-up; drop C-006 "
           "(covered by F-106)", e_j4_kwame)

    # ---- B4 (bundle 2026-04-28): main continues from c15
    docs, files = copy.deepcopy(base_docs), dict(base_files)
    b, f = docs["board"], docs["fw"]
    e_dates(b)
    e_meter(b)
    commit("c16", "daniel", "2026-04-15 10:00", "board-rev-c: take rev-c-dates and meter wording (field merge)",
           parent="c15")
    by_id(b, "C-012")["due"] = "2026-04-24"
    by_id(b, "C-006")["status"] = "done"
    commit("c17", "ruth", "2026-04-20 15:41", "J4 sheet 4 v2: PE on pin 2, PP on pin 3; J4 due 24 Apr",
           changed={"evidence/CTRL-MB_revC_sheet4_J4.pdf": J4_V2})
    by_id(b, "C-007")["evidence"] = "evidence/MID-meter_modbus_register-map.pdf"
    commit("c18", "daniel", "2026-04-22 08:55", "evidence: rename the meter register map",
           changed={"evidence/meter-modbus-map.pdf": None, "evidence/MID-meter_modbus_register-map.pdf": METER_MAP})
    docs["lab"] = {"path": "handoffs/lab-precompliance.md", "front": {
        "handoff": "lab-precompliance", "title": "Pre-compliance test plan for rev C + 3.0.0-rc3", "from": "lab",
        "to": ["hw", "fw"], "product": "WB-22 22 kW AC wallbox"},
        "intro": "What the test lab commits to for the rev C EVT boards running 3.0.0-rc3.", "assumptions": [],
        "commitments": [
            blk("L-201", "Radiated emissions pre-scan", "30 MHz to 6 GHz pre-scan in the 3 m chamber with the LTE "
                "link idle and transmitting, using lab mode for a fixed CP duty.", owner="Ingrid Solberg",
                team="lab", due="2026-04-30", status="open", depends_on=["C-010", "F-109"]),
            blk("L-202", "Conducted emissions on the mains port", "150 kHz to 30 MHz on L1, L2, L3 and N at 32 A "
                "charging into the resistive load bank.", owner="Ingrid Solberg", team="lab", due="2026-04-30",
                status="open", depends_on=["C-010"]),
            blk("L-203", "RDC-DD trip test", "6 mA DC trip time and the self-test lockout per IEC 62955 on all five "
                "boards.", owner="Ingrid Solberg", team="lab", due="2026-05-06", status="open",
                depends_on=["F-105", "C-005"]),
            blk("L-204", "CP and PP conformance", "IEC 61851-1 Annex A states and the PP cable codes with the J4 "
                "harness from sheet 4 v2.", owner="Ingrid Solberg", team="lab", due="2026-05-06", status="open",
                depends_on=["F-103", "F-104", "C-012"]),
        ], "appendix": False, "crlf": False}
    commit("c19", "ingrid", "2026-04-24 12:30", "lab-precompliance: first plan for rev C + rc3", parent="c18")
    return commits


# ------------------------------------------------------------------------------------------------ the archive repo
def build_archive(rng):
    """2023-06 .. 2026-02: 24 handoffs, ~1,900 commits of small edits. Returns commits like build_history()."""
    import copy
    authors = list(PEOPLE)
    teams = ["hw", "fw", "lab"]
    words = ("bring-up boards enclosure harness firmware image signed release candidate meter Modbus "
             "contactor relay cable socket inlet pilot RCD self-test thermal derating LTE OCPP BootNotification "
             "lab chamber emissions immunity surge ESD transient production line ICT fixture traveller").split()
    docs = {}
    nid = {"hw": 1, "fw": 1, "lab": 1}
    pfx = {"hw": "H", "fw": "W", "lab": "T"}
    for k in range(24):
        frm = teams[k % 3]
        to = [t for t in teams if t != frm]
        cm = []
        for _ in range(rng.randint(8, 16)):
            i = nid[frm]
            nid[frm] += 1
            cm.append(blk(f"{pfx[frm]}-{i:03d}", " ".join(rng.sample(words, 4)).capitalize(),
                          " ".join(rng.choice(words) for _ in range(rng.randint(25, 60))) + ".",
                          owner=PEOPLE[rng.choice(authors)][0], team=frm,
                          due=f"20{rng.randint(23, 25)}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}",
                          status="open", depends_on=[]))
        docs[k] = {"path": f"handoffs/{2023 + k // 9}-{k:02d}-{frm}-handoff.md",
                   "front": {"handoff": f"h{k:02d}", "title": f"Handoff {k:02d}", "from": frm, "to": to,
                             "product": "WB-22 / DC-60"}, "intro": "Archive handoff.", "assumptions": [],
                   "commitments": cm, "appendix": False, "crlf": False}
    commits, files, snap200 = [], {}, None
    t = 1685577600  # 2023-06-01
    for n in range(1900):
        if n == 200:
            snap200 = copy.deepcopy(docs)
        live = sorted(docs)
        k = rng.choice(live[: max(3, min(len(live), 3 + n // 70))])
        d = docs[k]
        r = rng.random()
        b = rng.choice(d["commitments"])
        if r < 0.35:
            y, m, dd = map(int, b["due"].split("-"))
            dd = min(28, dd + rng.randint(1, 9))
            b["due"] = f"{y}-{m:02d}-{dd:02d}"
        elif r < 0.55:
            b["scope"] = b["scope"][:-1] + " " + rng.choice(words) + "."
        elif r < 0.65:
            b["status"] = rng.choice(["open", "done"])
        elif r < 0.75:
            b["wrap"] = rng.choice([72, 80, 88, 96, 100])
        elif r < 0.85:
            b["owner"] = PEOPLE[rng.choice(authors)][0]
        else:
            frm = d["front"]["from"]
            i = nid[frm]
            nid[frm] += 1
            d["commitments"].append(blk(f"{pfx[frm]}-{i:03d}", " ".join(rng.sample(words, 3)).capitalize(),
                                        " ".join(rng.choice(words) for _ in range(30)) + ".",
                                        owner=PEOPLE[rng.choice(authors)][0], team=frm, due="2026-01-15",
                                        status="open", depends_on=[b["id"]]))
        if n == 0:
            delta = {dd["path"]: render_doc(dd).encode() for dd in docs.values()}
        else:
            delta = {d["path"]: render_doc(d).encode()}
        t += rng.randint(3600, 3 * 86400 // 2)
        commits.append({"key": f"a{n:04d}", "parent": f"a{n - 1:04d}" if n else None, "who": rng.choice(authors),
                        "epoch": t, "msg": f"{d['front']['handoff']}: update {b['id']}", "set": delta, "del": []})
    return commits, docs, snap200


# ---------------------------------------------------------------------------------------------------- git plumbing
def epoch(s):
    import calendar
    import time
    return calendar.timegm(time.strptime(s, "%Y-%m-%d %H:%M"))


def fast_import(repo, commits, branch_of):
    out = bytearray()
    for i, c in enumerate(commits, 1):
        c["mark"] = i
    marks = {c["key"]: c["mark"] for c in commits}
    for c in commits:
        name, mail = PEOPLE[c["who"]]
        ts = c.get("epoch") or epoch(c["date"])
        ref = branch_of(c)
        out += f"commit refs/heads/{ref}\nmark :{c['mark']}\n".encode()
        out += f"author {name} <{mail}> {ts} {TZ}\ncommitter {name} <{mail}> {ts} {TZ}\n".encode()
        msg = (c["msg"] + "\n").encode()
        out += f"data {len(msg)}\n".encode() + msg
        par = c["parent"]
        if par == "main":
            par = None
            prev = [x for x in commits[: c["mark"] - 1] if branch_of(x) == ref]
            par = prev[-1]["key"] if prev else None
        if par:
            out += f"from :{marks[par]}\n".encode()
        for p in sorted(c["del"]):
            out += f"D {p}\n".encode()
        for p in sorted(c["set"]):
            data = c["set"][p]
            out += f"M 100644 inline {p}\ndata {len(data)}\n".encode() + data + b"\n"
        out += b"\n"
    subprocess.run(["git", "-C", repo, "fast-import", "--quiet"], input=bytes(out), check=True)
    return out


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], check=True, capture_output=True, text=True).stdout.strip()


def init_repo(path):
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", path], check=True)
    git(path, "config", "pack.threads", "1")


def commit_shas(repo, commits):
    """Map each commit key to its id by walking each ref's first-parent chain against the message order."""
    res = {}
    for ref in git(repo, "for-each-ref", "--format=%(refname)", "refs/heads").split():
        log = git(repo, "log", "--format=%H %s", ref).splitlines()
        for ln in log:
            sha, subj = ln.split(" ", 1)
            for c in commits:
                if c["msg"] == subj:
                    res[c["key"]] = sha
    return res


def bundle(repo, out, refs):
    """refs: {refname: sha}. Builds a throwaway bare repo view with exactly these refs and bundles it."""
    tmp = tempfile.mkdtemp()
    try:
        r = os.path.join(tmp, "r.git")
        subprocess.run(["git", "clone", "-q", "--bare", "--no-local", repo, r], check=True)
        git(r, "config", "pack.threads", "1")
        for ref in git(r, "for-each-ref", "--format=%(refname)").split():
            git(r, "update-ref", "-d", ref)
        for ref, sha in refs.items():
            git(r, "update-ref", ref, sha)
        git(r, "symbolic-ref", "HEAD", "refs/heads/main")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        subprocess.run(["git", "-C", r, "bundle", "create", "-q", os.path.abspath(out), "--all"], check=True,
                       capture_output=True)
    finally:
        shutil.rmtree(tmp)


# -------------------------------------------------------------------------------------------------- truth helpers
AUD = {"all": {"hw", "fw", "lab"}, "hw-internal": {"hw"}}


def view(docs, team):
    """Blocks a team receives (docs whose `to` names it), audience-filtered; notes filtered too."""
    res = {}
    for d in docs.values():
        if d is None or team not in d["front"]["to"]:
            continue
        for bid, b in snapshot_blocks(d).items():
            if team not in AUD[b.get("audience", "all")]:
                continue
            b = dict(b)
            if "notes" in b:
                b["notes"] = [n for n in b["notes"] if team in AUD[n["audience"]]]
                if not b["notes"]:
                    del b["notes"]
            res[bid] = b
    return res


def all_blocks(docs):
    res = {}
    for d in docs.values():
        if d is not None:
            res.update(snapshot_blocks(d))
    return res


def diff(old, new):
    out = {"added": sorted(set(new) - set(old)), "removed": sorted(set(old) - set(new)), "changed": {}}
    for bid in sorted(set(old) & set(new)):
        ch = {}
        for k in sorted(set(old[bid]) | set(new[bid])):
            if k in ("doc", "kind"):
                continue
            if old[bid].get(k) != new[bid].get(k):
                ch[k] = [old[bid].get(k), new[bid].get(k)]
        if ch:
            out["changed"][bid] = ch
    return out


def dependents(blocks, roots):
    rev = {}
    for bid, b in blocks.items():
        for dep in b.get("depends_on", []) or []:
            rev.setdefault(dep, set()).add(bid)
    seen, stack = set(), list(roots)
    while stack:
        x = stack.pop()
        for y in rev.get(x, ()):
            if y not in seen:
                seen.add(y)
                stack.append(y)
    return seen


def impact(old_docs, new_docs, team):
    o, n = all_blocks(old_docs), all_blocks(new_docs)
    d = diff(o, n)
    roots_a = [x for x in d["added"] + d["removed"] + list(d["changed"]) if x.startswith("A-")]
    roots_due = [x for x, ch in d["changed"].items() if "due" in ch and not x.startswith("A-")]
    vis = view(new_docs, team)
    by_a = sorted(x for x in dependents(n, roots_a) if x in vis and not x.startswith("A-"))
    by_due = sorted(x for x in dependents(n, roots_due) if x in vis and not x.startswith("A-"))
    return {"assumptions_changed": sorted(roots_a), "impacted_by_assumption": by_a, "due_moved": sorted(roots_due),
            "impacted_by_due": by_due}


def merge3(base, ours, theirs):
    """Field-level three-way merge of all blocks (scope compared whitespace-normalised)."""
    res, conflicts = {}, []
    for bid in sorted(set(base) | set(ours) | set(theirs)):
        b, o, t = base.get(bid), ours.get(bid), theirs.get(bid)
        if o == t:
            if o is not None:
                res[bid] = o
            continue
        if b == o:
            if t is not None:
                res[bid] = t
            continue
        if b == t:
            if o is not None:
                res[bid] = o
            continue
        if o is None or t is None:
            conflicts.append({"id": bid, "field": "(deleted vs modified)",
                              "ours": None if o is None else "modified", "theirs": None if t is None else "modified"})
            res[bid] = b
            continue
        m = dict(b)
        for k in sorted(set(b) | set(o) | set(t)):
            bv, ov, tv = b.get(k), o.get(k), t.get(k)
            if ov == tv:
                m[k] = ov
            elif bv == ov:
                m[k] = tv
            elif bv == tv:
                m[k] = ov
            else:
                conflicts.append({"id": bid, "field": k, "ours": ov, "theirs": tv})
                m[k] = bv
        res[bid] = {k: v for k, v in m.items() if v is not None}
    return res, conflicts


# --------------------------------------------------------------------------------------------------- other files
def jira_csv():
    rows = [
        ("Bring-up boards: which ten serials?", "HWFW-212", "10412", "Task", "Done", "Medium", "Ruth Adeyemi",
         "Kwame Mensah", "18/Mar/26 9:41 AM", "19/Mar/26 2:10 PM", "handoff:C-009", "rev-c",
         "Need the serials so we can map the ICT results to the bring-up log."),
        ("C-009 slip: does the bring-up start move too?", "HWFW-219", "10431", "Task", "To Do", "High",
         "Ruth Adeyemi", "Kwame Mensah", "31/Mar/26 10:02 AM", "", "handoff:C-009", "schedule",
         "The handoff now says 3 Apr. Is that the date boards are on our bench, or the date they leave the line?"),
        ("Meter baud rate 9600 or 19200?", "HWFW-221", "10437", "Task", "In Progress", "High", "Ruth Adeyemi",
         "Aled Price", "02/Apr/26 11:30 AM", "", "handoff:C-007", "meter",
         "F-107 was tested at 9600 8N1. The handoff changed to 19200 8E1 - which one is on the EVT boards?"),
        ("PP divider: still 2k7/10k after the merge into C-012?", "HWFW-222", "10438", "Task", "Done", "Medium",
         "Tomás Herrera", "Kwame Mensah", "02/Apr/26 3:15 PM", "03/Apr/26 9:00 AM", "handoff:C-004", "rev-c",
         "C-004 disappeared from the handoff; we read the divider values from it."),
        ("Which J4 table does the lab harness use?", "HWFW-224", "10441", "Task", "To Do", "Highest",
         "Ruth Adeyemi", "Ingrid Solberg", "03/Apr/26 9:30 AM", "", "handoff:A-002", "handoff:C-012",
         "Our CP/PP test harness was wired from the rev B table. A-002 says the pinout changed. "
         "Do we rewire before the pre-scan?"),
        ("RCD self-test pulse width", "HWFW-226", "10446", "Task", "Won't Do", "Low", "Aled Price",
         "Tomás Herrera", "04/Apr/26 4:48 PM", "06/Apr/26 10:00 AM", "handoff:F-105", "rcd",
         "Is 10 ms enough for the module's TEST input?"),
        ("Lab mode command name", "HWFW-227", "10448", "Task", "To Do", "Medium", "Kwame Mensah",
         "Ingrid Solberg", "06/Apr/26 8:15 AM", "", "handoff:F-109", "lab",
         "Is it `labmode on` or `lab-mode on`? The RC notes say both."),
        ("Coating mask drawing", "HWFW-229", "10450", "Task", "To Do", "Low", "Tomás Herrera", "Ruth Adeyemi",
         "06/Apr/26 2:02 PM", "", "rev-c", "",
         "Need the mask drawing for the coating before the EVT build (no handoff label yet)."),
    ]
    head = ["Summary", "Issue key", "Issue id", "Issue Type", "Status", "Priority", "Assignee", "Reporter",
            "Created", "Resolved", "Labels", "Labels", "Description"]

    def q(s):
        return '"' + s.replace('"', '""') + '"' if any(ch in s for ch in ',"\n') else s
    lines = [",".join(head)]
    for r in rows:
        lab1 = r[10]
        lab2 = r[11]
        lines.append(",".join(q(x) for x in r[:10] + (lab1, lab2, r[12])))
    return ("\r\n".join(lines) + "\r\n").encode("utf-8"), rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--truth", required=True)
    ap.add_argument("--check-inputs", required=True)
    a = ap.parse_args()
    rng = random.Random(SEED)
    folder = os.path.join(a.out, "charger-handoffs")
    os.makedirs(folder, exist_ok=True)
    os.makedirs(a.truth, exist_ok=True)
    os.makedirs(a.check_inputs, exist_ok=True)
    work = tempfile.mkdtemp()
    try:
        commits = build_history()
        # cross-check renderer vs reference parser on every snapshot
        for c in commits:
            for d in c["docs"].values():
                if d is None:
                    continue
                parsed = parse_md(render_doc(d))
                for bid, b in snapshot_blocks(d).items():
                    p = parsed[bid]
                    for k, v in b.items():
                        if k in ("doc", "kind"):
                            continue
                        assert p.get(k) == v, (c["key"], bid, k, p.get(k), v)
                assert "C-000" not in parsed
        repo = os.path.join(work, "main.git")
        init_repo(repo)

        def branch_of(c):
            return c.get("branch", "main")
        fast_import(repo, commits, branch_of)
        sha = commit_shas(repo, commits)
        assert len(sha) == len(commits), (len(sha), len(commits))
        K = {c["key"]: c for c in commits}
        tag = {"refs/tags/rev-c-handoff-v1": sha["c08"]}
        bundles = {
            "handoff-docs-2026-03-30.bundle": {"refs/heads/main": sha["c08"], **tag},
            "handoff-docs-2026-04-07.bundle": {"refs/heads/main": sha["c14"], **tag},
            "handoff-docs-2026-04-14.bundle": {"refs/heads/main": sha["c15"], **tag,
                                               "refs/heads/hw/rev-c-dates": sha["b1"],
                                               "refs/heads/dosei/meter-wording": sha["b2"],
                                               "refs/heads/hw/j4-due": sha["b3"], "refs/heads/fw/j4-due": sha["b4"]},
            "handoff-docs-2026-04-28.bundle": {"refs/heads/main": sha["c19"], **tag,
                                               "refs/heads/hw/rev-c-dates": sha["b1"],
                                               "refs/heads/dosei/meter-wording": sha["b2"],
                                               "refs/heads/hw/j4-due": sha["b3"], "refs/heads/fw/j4-due": sha["b4"]},
        }
        for name, refs in bundles.items():
            bundle(repo, os.path.join(folder, name), refs)

        # archive
        arepo = os.path.join(work, "archive.git")
        init_repo(arepo)
        acommits, adocs, asnap = build_archive(rng)
        fast_import(arepo, acommits, lambda c: "main")
        alog = git(arepo, "log", "--reverse", "--format=%H", "main").split()
        assert len(alog) == len(acommits)
        bundle(arepo, os.path.join(folder, "archive", "charger-handoffs-2023-2026.bundle"),
               {"refs/heads/main": alog[-1]})

        # hidden check-time bundles: broken blocks and a dependency cycle
        hrepo = os.path.join(work, "hidden.git")
        init_repo(hrepo)
        broken = ("---\nhandoff: dc60-power-stage\ntitle: DC-60 power stage rev A\nfrom: hw\nto: [fw, lab]\n"
                  "product: DC-60 60 kW DC charger, power stage\n---\n\n# DC-60 power stage rev A\n\n"
                  "## Commitments\n\n### C-101 — PFC stage bring-up boards\n```yaml\nowner: Ruth Adeyemi\nteam: hw\n"
                  "due: 2026-05-04\nstatus: open\ndepends_on: []\n```\nThree PFC boards for the firmware team.\n\n"
                  "### C-102 — LLC stage gate driver timing\n```yaml\nowner: Tomás Herrera\nteam: hw\n"
                  "due: [2026-05-11\nstatus: open\n```\nDead-time 120 ns at 100 kHz.\n\n"
                  "### C-101 — Isolation monitor interface\n```yaml\nowner: Tomás Herrera\nteam: hw\n"
                  "due: 2026-05-18\nstatus: open\ndepends_on: []\n```\nIMD status on an isolated GPIO.\n\n"
                  "### C-104 — Fan tacho inputs\n```yaml\nowner: Ruth Adeyemi\nteam: hw\ndue: 2026-05-18\n"
                  "status: open\ndepends_on: []\n```\nFour tacho inputs with 10k pull-ups.\n")
        cycle = ("---\nhandoff: dc60-fw\ntitle: DC-60 firmware alpha\nfrom: fw\nto: [lab]\nproduct: DC-60\n---\n\n"
                 "# DC-60 firmware alpha\n\n## Assumptions\n\n### A-101 — CAN bitrate 500 kbit/s\n```yaml\n"
                 "owner: Kwame Mensah\nteam: fw\nstatus: holds\n```\nThe power modules talk 500 kbit/s CAN.\n\n"
                 "## Commitments\n\n### F-201 — Module discovery\n```yaml\nowner: Kwame Mensah\nteam: fw\n"
                 "due: 2026-05-04\nstatus: open\ndepends_on: [A-101, F-203]\n```\nFind all power modules on CAN.\n\n"
                 "### F-202 — Current sharing\n```yaml\nowner: Aled Price\nteam: fw\ndue: 2026-05-11\nstatus: open\n"
                 "depends_on: [F-201]\n```\nShare current across modules within 5 %.\n\n"
                 "### F-203 — Module firmware check\n```yaml\nowner: Aled Price\nteam: fw\ndue: 2026-05-11\n"
                 "status: open\ndepends_on: [F-202, X-999]\n```\nRefuse modules with old firmware.\n")
        cycle2 = cycle.replace("The power modules talk 500 kbit/s CAN.", "The power modules talk 250 kbit/s CAN.")
        cycle2 = cycle2.replace("status: holds\n```\nThe power", "status: changed\n```\nThe power")
        hc = [{"key": "h1", "parent": None, "who": "ruth", "date": "2026-05-02 10:00",
               "msg": "dc60: power stage rev A draft", "set": {"handoffs/dc60-power-stage.md": broken.encode()},
               "del": []},
              {"key": "h2", "parent": "h1", "who": "kwame", "date": "2026-05-03 10:00", "msg": "dc60-fw: alpha",
               "set": {"handoffs/dc60-fw.md": cycle.encode()}, "del": []},
              {"key": "h3", "parent": "h2", "who": "kwame", "date": "2026-05-05 10:00",
               "msg": "dc60-fw: CAN at 250 kbit/s", "set": {"handoffs/dc60-fw.md": cycle2.encode()}, "del": []}]
        fast_import(hrepo, hc, lambda c: "main")
        hsha = git(hrepo, "log", "--reverse", "--format=%H", "main").split()
        bundle(hrepo, os.path.join(a.check_inputs, "dc60-handoffs.bundle"), {"refs/heads/main": hsha[-1]})

        # persona notes
        s = {k: sha[k] for k in sha}
        acks = f"""From: Daniel Osei
To: handoff-docs notes
Date: Mon, 30 Mar 2026 08:20

Where everyone says they read up to (from their replies last week):

Kwame (firmware), Wed 18 Mar: "read board-rev-c, we're at {s['c06'][:7]}"
Ingrid (test lab), Mon 9 Mar: "lab copy is {s['c03'][:9]}, nothing newer reviewed yet"
Ruth (hardware) writes the board handoff; count hardware as read at the tag rev-c-handoff-v1.

Aled says firmware might re-ack after the bring-up week; the lab will not until the EMC boards arrive.
"""
        with open(os.path.join(folder, "acks-from-leads-2026-03-30.txt"), "w") as fh:
            fh.write(acks)
        jbytes, jrows = jira_csv()
        os.makedirs(os.path.join(folder, "jira"), exist_ok=True)
        with open(os.path.join(folder, "jira", "HWFW-handoff-questions-2026-04-07.csv"), "wb") as fh:
            fh.write(jbytes)
        rules = """# How I want branch edits combined (Daniel, 13 Apr)

Two people edit the same handoff on branches all the time. git merges lines, and since someone's editor rewraps
paragraphs, git conflicts on things nobody actually changed. What I want instead:

- Compare each commitment field by field against the common ancestor of the two branches.
- A field only one side changed: take that side. Both sides made the same change: take it once.
- Both sides changed the same field differently: that is a conflict. Do NOT pick one, not even the newer one.
  Keep the ancestor value in the file and keep the conflict listed until someone resolves it.
- One side deleted a commitment that the other side edited: conflict as well.
- Scope text that only differs in line breaks/spaces is the same text.
- A commitment only one side added: add it.
"""
        with open(os.path.join(folder, "merge-rules-daniel.md"), "w") as fh:
            fh.write(rules)

        # ------------------------------------------------------------------------------------------- truth
        T = {}
        D = {k: K[k]["docs"] for k in K}
        b1 = D["c08"]
        allb = all_blocks(b1)
        parsed_board = parse_md(render_doc(b1["board"]))
        parsed_fw = parse_md(render_doc(b1["fw"]))
        T["shas"] = s
        T["s1"] = {"commitments_b1": sorted(x for x in allb if not x.startswith("A-")),
                   "assumptions_b1": sorted(x for x in allb if x.startswith("A-")),
                   "n_commitments_b1": sum(1 for x in allb if not x.startswith("A-")),
                   "n_assumptions_b1": sum(1 for x in allb if x.startswith("A-")),
                   "line_C012_b1": parsed_board["C-012"]["line"], "line_F104_b1": parsed_fw["F-104"]["line"],
                   "fw_version_F101": "3.10",
                   "n_commitments_at_c03": sum(1 for x in all_blocks(D["c03"]) if not x.startswith("A-")),
                   "c03_ids": sorted(all_blocks(D["c03"])), "C011_due_b1": "2026-03-27"}
        T["s2"] = {"fw_ack_full": s["c06"], "lab_ack_full": s["c03"], "hw_tag_full": s["c08"],
                   "fw_ack_short": s["c06"][:7], "lab_ack_short": s["c03"][:9]}
        for team, ack in (("fw", "c06"), ("lab", "c03"), ("hw", "c08")):
            T.setdefault("s3", {})[f"diff_{team}_b2"] = diff(view(D[ack], team), view(D["c14"], team))
        # unfiltered (what a product without audiences would show) for the s6 trap
        T["s6"] = {"unfiltered_fw_b2": diff(all_blocks({"b": D["c06"]["board"]}),
                                            all_blocks({"b": D["c14"]["board"]})),
                   "internal_note_text": "Boards 3 and 7 are reworks with the old J4 footprint",
                   "public_note_text": "Supplier confirmed: open-collector TRIP",
                   "hw_view_b2_has_C014": "C-014" in view(D["c14"], "hw")}
        T["s4"] = {f"impact_{t}_b2": impact(D[a_], D["c14"], t) for t, a_ in (("fw", "c06"), ("lab", "c03"))}
        # s5: questions from the Jira export
        q = {}
        orph = []
        live_b2 = all_blocks(D["c14"])
        for r in jrows:
            ids = re.findall(r"handoff:([A-Z]-\d{3})", r[10] + " " + r[11])
            st = "resolved" if r[4] in ("Done", "Won't Do") else "open"
            for i in ids:
                q.setdefault(i, {"open": 0, "resolved": 0, "keys": []})
                q[i][st] += 1
                q[i]["keys"].append(r[1])
                if i not in live_b2:
                    orph.append(r[1])
        T["s5"] = {"questions": q, "orphaned_keys": orph, "unlabelled_keys": ["HWFW-229"],
                   "open_total": sum(v["open"] for v in q.values()),
                   "C009_title_b3": by_id(D["c15"]["board"], "C-009")["title"]}
        base = all_blocks(D["c15"])
        m1, c1 = merge3(base, all_blocks(D["b1"]), all_blocks(D["b2"]))
        m2, c2 = merge3(base, all_blocks(D["b3"]), all_blocks(D["b4"]))
        T["s7"] = {"merged": {k: m1[k] for k in ("C-007", "C-008", "C-009", "C-010", "C-015")},
                   "conflicts": c1, "git_textual_conflict": None}
        T["s8"] = {"conflicts": c2, "C013_owner": m2["C-013"]["owner"], "C012_base_due": base["C-012"]["due"]}
        # does plain git conflict on the s7 pair?  (the reason Daniel wants field merges)
        tmpw = os.path.join(work, "wt")
        subprocess.run(["git", "clone", "-q", os.path.join(folder, "handoff-docs-2026-04-14.bundle"), tmpw],
                       check=True)
        subprocess.run(["git", "-C", tmpw, "checkout", "-q", "-b", "x", "origin/hw/rev-c-dates"], check=True)
        rc = subprocess.run(["git", "-C", tmpw, "-c", "user.name=QA", "-c", "user.email=qa@charger.example",
                             "merge", "-q", "--no-edit", "origin/dosei/meter-wording"], capture_output=True).returncode
        T["s7"]["git_textual_conflict"] = rc != 0
        # s9 evidence
        blob = {}
        for k in ("c06", "c03", "c19"):
            blob[k] = {p: hashlib.sha1(b"blob %d\0" % len(v) + v).hexdigest()
                       for p, v in K[k]["tree"].items() if p.startswith("evidence/")}
        T["s9"] = {"j4_v1_sha256": hashlib.sha256(J4_V1).hexdigest(), "j4_v2_sha256": hashlib.sha256(J4_V2).hexdigest(),
                   "meter_sha256": hashlib.sha256(METER_MAP).hexdigest(), "evidence_blobs": blob,
                   "j4_v1_blob": blob["c06"]["evidence/CTRL-MB_revC_sheet4_J4.pdf"],
                   "j4_v2_blob": blob["c19"]["evidence/CTRL-MB_revC_sheet4_J4.pdf"],
                   "meter_renamed": ["evidence/meter-modbus-map.pdf", "evidence/MID-meter_modbus_register-map.pdf"],
                   "c17": s["c17"]}
        T["s10"] = {f"diff_{t}_b4": diff(view(D[a_], t), view(D["c19"], t))
                    for t, a_ in (("fw", "c06"), ("lab", "c03"))}
        T["s10"].update({f"impact_{t}_b4": impact(D[a_], D["c19"], t) for t, a_ in (("fw", "c06"), ("lab", "c03"))})
        T["s10"]["hw_diff_b4_since_tag"] = diff(view(D["c08"], "hw"), view(D["c19"], "hw"))
        T["s10"]["archive"] = {"commits": len(acommits), "docs": len(adocs), "first": alog[0], "c200": alog[200],
                               "head": alog[-1],
                               "lab_diff_since_c200": {k: len(v) for k, v in diff(view(asnap, "lab"),
                                                                                     view(adocs, "lab")).items()}}
        bl = broken.split("\n")
        T["hidden"] = {"dc60_dup_lines": [i + 1 for i, x in enumerate(bl) if x.startswith("### C-101")],
                       "dc60_bad_yaml_line": [i + 1 for i, x in enumerate(bl) if x.startswith("due: [")][0], "dc60_cycle": ["F-201", "F-202", "F-203"],
                       "dc60_unknown_dep": "X-999", "dc60_heads": hsha}
        # short lists the check specs name directly (truth/checks.json -> spec.<name>)
        T["spec"] = {
            "s1_commitments": T["s1"]["commitments_b1"],
            "s2_acks_full": [s["c06"], s["c03"], s["c08"]],
            "s3_fw_due": ["C-009", "2026-03-27", "2026-04-03"],
            "s3_fw_added_removed": T["s3"]["diff_fw_b2"]["added"] + T["s3"]["diff_fw_b2"]["removed"],
            "s3_fw_unchanged": ["C-003", "C-006", "C-011", "A-001"],
            "s3_lab_added_sample": ["F-101", "F-110", "A-004"],
            "s4_fw_impacted": T["s4"]["impact_fw_b2"]["impacted_by_assumption"],
            "s4_lab_impacted": T["s4"]["impact_lab_b2"]["impacted_by_assumption"],
            "s4_fw_due_impacted": T["s4"]["impact_fw_b2"]["impacted_by_due"],
            "s5_open_keys": sorted({k for v in q.values() for k in v["keys"]} - set(orph) -
                                   {"HWFW-212", "HWFW-226"}),
            "s7_merged_values": ["2026-04-17", "2026-04-24", "none in the meter"],
            "s8_conflict_values": ["C-012", "2026-04-17", "2026-04-24", "C-006"],
            "s9_j4_v1_sha256": T["s9"]["j4_v1_sha256"], "s9_j4_v2_sha256": T["s9"]["j4_v2_sha256"],
            "s10_fw_ids": ["A-002", "C-009", "C-012", "C-015", "L-204"],
            "s10_lab_ids": ["A-002", "C-012", "F-104", "F-109"],
        }
        with open(os.path.join(a.truth, "checks.json"), "w") as fh:
            json.dump(T, fh, indent=1, sort_keys=True, ensure_ascii=False)
            fh.write("\n")
    finally:
        shutil.rmtree(work)


if __name__ == "__main__":
    main()
