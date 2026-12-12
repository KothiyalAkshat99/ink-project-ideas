"""Reference EDIFACT reader and validator for the edigate generator (stdlib only).

Directory definitions come from the shipped XML (php-edifact/edifact-mapping, derived from the UN/EDIFACT
directories). The validator is deliberately plain: greedy group matching, the checks listed in RULES below.
"""
import xml.etree.ElementTree as ET
from pathlib import Path

CHECKED_CODES = {"1001", "2005", "2379", "3035", "4451", "1153", "6311", "8051", "3227", "1225", "6063", "8053"}
UNOA = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,-()/='+:?!\"%&*;<>")
UNOB = UNOA | set("abcdefghijklmnopqrstuvwxyz")


class Directory:
    def __init__(self, root: Path, version: str, service: Path):
        self.version = version
        self.segs = {}
        for f in (root / "segments.xml", service / "segments.xml"):
            for s in ET.parse(f).getroot():
                if s.get("id") not in self.segs:
                    self.segs[s.get("id")] = s
        self.codes = {d.get("id"): {x.get("id") for x in d} for d in ET.parse(root / "codes.xml").getroot()}
        self.msgs = {}
        for m in ("iftmin", "iftsta", "desadv"):
            self.msgs[m.upper()] = ET.parse(root / f"{m}.xml").getroot()


# ------------------------------------------------------------------------------------------------ tokenizer
def tokenize(data: str):
    """Returns (separators, segments) where each segment is (tag, elements[list of list of str], position, raw)."""
    comp, elem, dec, rel, seg = ":", "+", ".", "?", "'"
    i = 0
    if data.startswith("UNA"):
        comp, elem, dec, rel, seg = data[3], data[4], data[5], data[6], data[8]
        i = 9
    segs, cur, field, comps = [], "", [], []
    elements = []
    n = len(data)
    while i < n:
        ch = data[i]
        if ch == rel and i + 1 < n:
            cur += data[i + 1]
            i += 2
            continue
        if ch == comp:
            comps.append(cur)
            cur = ""
        elif ch == elem:
            comps.append(cur)
            elements.append(comps)
            comps, cur = [], ""
        elif ch == seg:
            comps.append(cur)
            elements.append(comps)
            tag = elements[0][0]
            segs.append((tag, elements[1:]))
            elements, comps, cur = [], [], ""
            i += 1
            while i < n and data[i] in "\r\n":
                i += 1
            continue
        else:
            cur += ch
        i += 1
    leftover = (cur + "".join(c for c in comps)).strip() or elements
    return (comp, elem, dec, rel, seg), segs, bool(leftover)


# ------------------------------------------------------------------------------------------------ structure
def match_structure(node, segs, i, errs, path, top=False):
    """Greedy match of segs[i:] against the children of node. Returns the next index."""
    kids = [c for c in node if c.tag in ("segment", "group")]
    for n, c in enumerate(kids):
        maxr = int(c.get("maxrepeat") or 1)
        if n == 0 and node.tag == "group":
            # the trigger segment occurs once per repetition of its group; the caller counts repetitions
            i += 1
            continue
        req = c.get("required") == "true"
        count = 0
        if c.tag == "segment":
            while i < len(segs) and segs[i][0] == c.get("id"):
                count += 1
                if count > maxr:
                    errs.append((i, segs[i][0], "", "too-many-repeats", f"{c.get('id')} at most {maxr}"))
                i += 1
            if req and count == 0:
                errs.append((i, segs[i][0] if i < len(segs) else "", "", "missing-mandatory-segment", f"{path}{c.get('id')}"))
        else:
            trig = next(x for x in c if x.tag == "segment").get("id")
            while i < len(segs) and segs[i][0] == trig:
                count += 1
                if count > maxr:
                    errs.append((i, segs[i][0], "", "too-many-repeats", f"{c.get('id')} at most {maxr}"))
                i = match_structure(c, segs, i, errs, path + c.get("id") + "/")
            if req and count == 0:
                errs.append((i, segs[i][0] if i < len(segs) else "", "", "missing-mandatory-group", f"{path}{c.get('id')}"))
    return i


def check_elements(d: Directory, idx, tag, elements, errs, charset):
    sd = d.segs.get(tag)
    if sd is None:
        errs.append((idx, tag, "", "unknown-segment", tag))
        return
    defs = list(sd)
    if len(elements) > len(defs):
        errs.append((idx, tag, str(len(elements)), "too-many-elements", f"{len(elements)} > {len(defs)}"))
    for k, de in enumerate(defs):
        val = elements[k] if k < len(elements) else []
        present = any(v != "" for v in val)
        if de.get("required") == "true" and not present:
            errs.append((idx, tag, str(k + 1), "missing-mandatory-element", de.get("id")))
            continue
        if not present:
            continue
        if de.tag == "data_element":
            parts = [(de, val[0])]
            if len(val) > 1:
                errs.append((idx, tag, str(k + 1), "too-many-components", de.get("id")))
        else:
            comps = list(de)
            if len(val) > len(comps):
                errs.append((idx, tag, str(k + 1), "too-many-components", de.get("id")))
            parts = []
            for j, cd in enumerate(comps):
                v = val[j] if j < len(val) else ""
                if cd.get("required") == "true" and v == "":
                    errs.append((idx, tag, f"{k + 1}:{j + 1}", "missing-mandatory-element", f"{de.get('id')}.{cd.get('id')}"))
                if v != "":
                    parts.append((cd, v, f"{k + 1}:{j + 1}"))
            parts = [(p[0], p[1], p[2]) for p in parts]
        for item in parts:
            ed, v = item[0], item[1]
            pos = item[2] if len(item) > 2 else str(k + 1)
            eid = ed.get("id")
            ml = ed.get("maxlength")
            typ = ed.get("type")
            body = v.replace("-", "").replace(".", "") if typ == "n" else v
            if ml and len(body) > int(ml):
                errs.append((idx, tag, pos, "too-long", f"{eid} max {ml}"))
            if typ == "n" and not _is_num(v):
                errs.append((idx, tag, pos, "not-numeric", eid))
            if eid in CHECKED_CODES and eid in d.codes and v not in d.codes[eid]:
                errs.append((idx, tag, pos, "unknown-code", f"{eid}={v}"))
            if charset is not None and any(ch not in charset for ch in v):
                errs.append((idx, tag, pos, "bad-character", eid))


def _is_num(v):
    s = v[1:] if v.startswith("-") else v
    return s.replace(".", "", 1).isdigit()


def element(segment, pos):
    """Value at 'k' or 'k:j' (1-based) in a tokenized segment's elements."""
    k, _, j = pos.partition(":")
    el = segment[1][int(k) - 1] if int(k) - 1 < len(segment[1]) else []
    jj = int(j) - 1 if j else 0
    return el[jj] if jj < len(el) else ""


def validate_interchange(text, dirs, guides=None, check_standard=True):
    """Returns a dict: envelope errors, per message (ref) the list of errors."""
    seps, segs, leftover = tokenize(text)
    out = {"envelope": [], "messages": {}, "unb_ref": None}
    if not segs or segs[0][0] != "UNB":
        out["envelope"].append("no UNB")
        return out
    unb = segs[0]
    out["unb_ref"] = unb[1][4][0] if len(unb[1]) > 4 else None
    syntax = unb[1][0][0] if unb[1] else ""
    charset = UNOA if syntax == "UNOA" else UNOB if syntax == "UNOB" else None
    if segs[-1][0] != "UNZ":
        out["envelope"].append("no UNZ")
    else:
        unz = segs[-1]
        nmsg = sum(1 for s in segs if s[0] == "UNH")
        if unz[1][0][0] != str(nmsg):
            out["envelope"].append(f"UNZ count {unz[1][0][0]} != {nmsg}")
        if unz[1][1][0] != out["unb_ref"]:
            out["envelope"].append("UNZ ref != UNB ref")
    i = 1
    while i < len(segs):
        if segs[i][0] != "UNH":
            i += 1
            continue
        j = i
        while j < len(segs) and segs[j][0] not in ("UNT",) and not (j > i and segs[j][0] == "UNH"):
            j += 1
        msg = segs[i:j + 1] if j < len(segs) and segs[j][0] == "UNT" else segs[i:j]
        ref = msg[0][1][0][0]
        errs = []
        if msg[-1][0] != "UNT":
            errs.append((len(msg) - 1, msg[-1][0], "", "no-UNT", ""))
        else:
            if msg[-1][1][0][0] != str(len(msg)):
                errs.append((len(msg) - 1, "UNT", "1", "segment-count", f"{msg[-1][1][0][0]} != {len(msg)}"))
            if msg[-1][1][1][0] != ref:
                errs.append((len(msg) - 1, "UNT", "2", "reference-mismatch", ""))
        mtype = msg[0][1][1][0]
        ver = msg[0][1][1][2] if len(msg[0][1][1]) > 2 else ""
        d = dirs.get(ver)
        if check_standard and d is not None and mtype in d.msgs:
            match_structure(d.msgs[mtype], msg, 0, errs, "")
            for k, s in enumerate(msg):
                check_elements(d, k, s[0], s[1], errs, charset)
        if guides is not None:
            g = guides.get((out["unb_sender"] if "unb_sender" in out else unb[1][1][0], mtype))
            if g:
                errs += guide_errors(g, msg)
        out["messages"][ref] = sorted(set((e[0] + 1, e[1], e[2], e[3], e[4]) for e in errs))
        i = j + 1
    return out


def guide_errors(g, msg):
    errs = []
    tags = [s[0] for s in msg]
    for r in g["rules"]:
        seg = r["segment"]
        idxs = [k for k, t in enumerate(tags) if t == seg]
        if "qualifier" in r:
            q_el, q_val = r["qualifier"].split("=")
            idxs = [k for k in idxs if element(msg[k], q_el) == q_val]
        if r.get("not_used") and idxs:
            for k in idxs:
                errs.append((k, seg, "", "guide:not-used", r["id"]))
        if r.get("min") and len(idxs) < r["min"]:
            errs.append((len(msg) - 1, seg, "", "guide:missing", r["id"]))
        if r.get("max") is not None and len(idxs) > r["max"]:
            errs.append((idxs[r["max"]], seg, "", "guide:too-many", r["id"]))
        if "element" in r:
            for k in idxs:
                v = element(msg[k], r["element"])
                if r.get("mandatory") and v == "":
                    errs.append((k, seg, r["element"], "guide:mandatory", r["id"]))
                if "codes" in r and v != "" and v not in r["codes"]:
                    errs.append((k, seg, r["element"], "guide:code", r["id"]))
                if "max_length" in r and len(v) > r["max_length"]:
                    errs.append((k, seg, r["element"], "guide:length", r["id"]))
    return errs
