"""The previous splicing contractor's per-closure tablet exports (two app versions) for route 02, and the QA reader.

Layout A (older app): metadata lines, then Tray,Splice,Cable A,Buffer A,Fiber A,Cable B,Buffer B,Fiber B,Loss (dB),Date
  one row per fibre splice, full colour words, splitter legs as OUT<n>, US dates.
Layout B (newer app): a SITE line, then Tray,Pos,From,To,Loss,Notes with "CABLE TUBE FIBRE" tokens, ranges such as
  "GR 1-12" (one row = several splices in consecutive positions), page-break headers and a total line.
"""
import re

from osp import FULL, colour_no

WORD = {v: k.title() for k, v in FULL.items()}
LAYOUT = {"CL-0201": "A", "CL-0202": "A", "CL-0203": "B", "CL-0204": "A", "CL-0205": "B", "CL-0206": "A"}


def _usdate(d):
    y, m, dd = d.split("-")
    return "%d/%d/%s" % (int(m), int(dd), y)


def _word(tok):
    if not tok:
        return ""
    if tok.isdigit():
        return tok
    return WORD[tok.split("/")[0]]


def render(route):
    """-> {filename: text}, list of planted (filename, line, category)"""
    by = {}
    for s in route.splices:
        by.setdefault(s["closure"], []).append(s)
    cl = {c["closure"]: c for c in route.closures}
    files, planted = {}, []
    for cid, rows in sorted(by.items()):
        if LAYOUT[cid] == "A":
            lines = ["Closure ID,%s" % cid, "GPS,%s,%s" % (cl[cid]["lat"], cl[cid]["lon"]), "Technician,crew 2", "",
                     "Tray,Splice,Cable A,Buffer A,Fiber A,Cable B,Buffer B,Fiber B,Loss (dB),Date"]

            def side(c, t, f):
                if c.startswith("SP-"):
                    return [c, "", "IN" if f == "IN" else "OUT%s" % f]
                return [c, _word(t), _word(f)]
            for s in rows:
                loss = s["loss_db"]
                lines.append(",".join([str(s["tray"]), str(s["slot"])] + side(s["a_cable"], s["a_tube"], s["a_fibre"])
                                      + side(s["b_cable"], s["b_tube"], s["b_fibre"]) + [loss, _usdate(s["date"])]))
                if cid == "CL-0202" and s["slot"] == 7 and s["tray"] == 1:
                    lines[-1] = lines[-1].replace(",%s," % loss, ",%s*," % loss, 1) if loss else lines[-1]
            if cid == "CL-0201":
                lines.append("2,9,DST-0201-1,Orange,Blue,,,PARKED,,6/8/2022")
            if cid == "CL-0202":
                lines.append("1,9,DST-0202-2,Brown,Blue,SP-0202-2,,OUT5,0.04,6/13/2022")
                planted.append((cid + ".csv", len(lines), "no such tube"))
            if cid == "CL-0204":
                lines.append("1,3,DST-0203-1,Blue,Blue,SP-0204-1,,IN,0.03,6/28/2022")
                planted.append((cid + ".csv", len(lines), "fibre end twice"))
                for i, ln in enumerate(lines):
                    if ln.startswith("2,2,"):
                        parts = ln.split(",")
                        parts[8] = "n/a"
                        lines[i] = ",".join(parts)
            if cid == "CL-0206":
                lines.append("5,1,DST-0205-1,Blue,Orange,SP-0206-1,,OUT7,0.05,7/12/2022")
                planted.append((cid + ".csv", len(lines), "no such tray"))
                for i, ln in enumerate(lines):
                    if ln.startswith("1,2,"):
                        parts = ln.split(",")
                        parts[8] = "-0.05"
                        lines[i] = ",".join(parts)
            lines += ["", ""]
        else:
            lines = ["SITE %s  (%s, %s)" % (cid, cl[cid]["lat"], cl[cid]["lon"]), "Tray,Pos,From,To,Loss,Notes"]

            def tok(c, t, f):
                if c.startswith("SP-"):
                    return "%s IN" % c if f == "IN" else "%s OUT %s" % (c, f)
                return " ".join(x for x in (c, t, f) if x)
            i, n_data = 0, 0
            while i < len(rows):
                s = rows[i]
                run = [s]
                while i + len(run) < len(rows):
                    nx = rows[i + len(run)]
                    if (nx["tray"] == s["tray"] and nx["a_cable"] == s["a_cable"] and nx["a_tube"] == s["a_tube"]
                            and nx["b_cable"] == s["b_cable"] and nx["b_tube"] == s["b_tube"] and s["a_tube"]
                            and not s["loss_db"] and not nx["loss_db"]):
                        run.append(nx)
                    else:
                        break
                if len(run) >= 6:
                    a0 = colour_no(run[0]["a_fibre"]); a1 = colour_no(run[-1]["a_fibre"])
                    b0 = colour_no(run[0]["b_fibre"]); b1 = colour_no(run[-1]["b_fibre"])
                    lines.append("%d,%d-%d,%s %s %d-%d,%s %s %d-%d,,express" % (
                        s["tray"], run[0]["slot"], run[-1]["slot"], s["a_cable"], s["a_tube"], a0, a1,
                        s["b_cable"], s["b_tube"], b0, b1))
                    i += len(run)
                else:
                    lines.append("%d,%d,%s,%s,%s," % (s["tray"], s["slot"], tok(s["a_cable"], s["a_tube"], s["a_fibre"]),
                                                     tok(s["b_cable"], s["b_tube"], s["b_fibre"]), s["loss_db"]))
                    i += 1
                n_data += 1
                if n_data == 14:
                    lines += ["-- page 2 --", "Tray,Pos,From,To,Loss,Notes"]
            if cid == "CL-0203":
                lines.append("3,9,DST-0205-1 BL BL,SP-0203-2 OUT 4,0.05,")
                planted.append((cid + ".csv", len(lines), "cable not at closure"))
            if cid == "CL-0205":
                lines.append("2,1-12,DST-0202-2 OR 1-12,DST-0205-1 BL 1-11,,express")
                planted.append((cid + ".csv", len(lines), "range lengths differ"))
            lines.append("Total splices: %d" % len(rows))
        files[cid + ".csv"] = "\n".join(lines) + "\n"
    return files, planted


def read_sheet(net, name, text):
    """QA reader: -> (rows in splices.csv form, rejects [(file, line, reason)], parked count)"""
    lines = text.splitlines()
    rows, rej, parked = [], [], 0
    cid = None
    m = re.match(r"(?:Closure ID,|SITE )\s*(CL-\d{4})", lines[0])
    cid = m.group(1)
    layout = "A" if lines[0].startswith("Closure ID") else "B"
    for i, ln in enumerate(lines, 1):
        if not ln.strip() or ln.startswith(("Closure ID", "GPS", "Technician", "SITE", "Tray,", "-- page",
                                            "Total splices")):
            continue
        p = [x.strip() for x in ln.split(",")]
        if layout == "A":
            tray, slot = int(p[0]), int(p[1])
            if not p[5]:
                parked += 1
                continue
            def fb(x):
                x = x.upper()
                return x[3:] if x.startswith("OUT") else x
            a = (p[2], p[3], fb(p[4]))
            b = (p[5], p[6], fb(p[7]))
            slots = [slot]
            loss = p[8].rstrip("*")
        else:
            tray = int(p[0])
            def sp(t):
                parts = t.split()
                if parts[0].startswith("SP-"):
                    return (parts[0], "", "IN" if parts[1] == "IN" else parts[2])
                if parts[0].startswith("DRP-"):
                    return (parts[0], "", parts[1])
                return (parts[0], parts[1], parts[2])
            a, b = sp(p[2]), sp(p[3])
            if "-" in p[1]:
                s0, s1 = [int(x) for x in p[1].split("-")]
                slots = list(range(s0, s1 + 1))
            else:
                slots = [int(p[1])]
            loss = p[4]
        if loss.lower() == "n/a":
            loss = ""
        ea, erra = net.parse_side(*a)
        eb, errb = net.parse_side(*b)
        err = erra or errb
        if not err and len(ea) != len(eb):
            err = "range lengths differ"
        if not err:
            for e in ea + eb:
                if e[0] == "C" and cid not in (net.cables[e[1]]["a"], net.cables[e[1]]["b"]):
                    err = "cable %s not at %s" % (e[1], cid)
        if not err and tray > net.closures[cid]["trays"]:
            err = "no tray %d" % tray
        if not err:
            used = {e for r in rows for e in r["_ends"]}
            if any(e in used for e in ea + eb):
                err = "fibre end already spliced on this sheet"
        if err:
            rej.append((name, i, err))
            continue
        for k, s in enumerate(slots):
            rows.append({"closure": cid, "tray": tray, "slot": s, "_ends": [ea[k], eb[k]], "a": ea[k], "b": eb[k],
                         "loss": loss})
    return rows, rej, parked
