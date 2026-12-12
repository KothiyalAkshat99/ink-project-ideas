"""QA reference for sunspec-commission (stdlib only, run with python3 -I).

- loads the SunSpec model definitions (JSON, sunspec/models tag v2026-04-20, Apache-2.0) from the persona's folder;
- builds register images for the simulated / captured devices (encode: engineering value -> raw with scale factors);
- decodes register images independently (walk 'SunS' + model chain by L, repeating groups by count / by length,
  scale factors, not-implemented sentinels for every type, enum symbols);
- decodes non-SunSpec devices described by a register map (the Pellam map file, s10);
- compares decoded points with a commissioning sheet (the persona's YAML subset, parsed by a tiny reader below).

Truth files are produced by make_assets.py through this module: every number a check compares against comes from
decoding the image that the QA device emulator serves, never from a hand-typed literal.
"""
import json
import math
import struct
from pathlib import Path

SUNS = (0x5375, 0x6E53)
END = 0xFFFF

# size in registers and the "not implemented" pattern for each SunSpec type
TYPES = {
    "int16": (1, 0x8000), "uint16": (1, 0xFFFF), "count": (1, None), "acc16": (1, 0),
    "enum16": (1, 0xFFFF), "bitfield16": (1, 0xFFFF), "pad": (1, None), "sunssf": (1, 0x8000),
    "int32": (2, 0x80000000), "uint32": (2, 0xFFFFFFFF), "acc32": (2, 0), "enum32": (2, 0xFFFFFFFF),
    "bitfield32": (2, 0xFFFFFFFF), "float32": (2, 0x7FC00000), "ipaddr": (2, 0),
    "int64": (4, 0x8000000000000000), "uint64": (4, 0xFFFFFFFFFFFFFFFF), "acc64": (4, 0),
    "float64": (4, 0x7FF8000000000000), "ipv6addr": (8, 0), "eui48": (4, 0xFFFFFFFFFFFF),
}
SIGNED = {"int16": 16, "sunssf": 16, "int32": 32, "int64": 64}
NI = object()   # marker: write the type's not-implemented pattern


class ModelDefs:
    def __init__(self, folder):
        self.folder = Path(folder)
        self.cache = {}

    def get(self, mid):
        if mid not in self.cache:
            p = self.folder / ("model_%d.json" % mid)
            self.cache[mid] = json.loads(p.read_text()) if p.exists() else None
        return self.cache[mid]


def psize(p):
    if p["type"] == "string":
        return p["size"]
    return TYPES[p["type"]][0]


def fixed_len(group):
    return sum(psize(p) for p in group.get("points", []))


# ---------------------------------------------------------------- raw <-> words
def words_to_int(ws):
    v = 0
    for w in ws:
        v = (v << 16) | (w & 0xFFFF)
    return v


def int_to_words(v, n):
    v &= (1 << (16 * n)) - 1
    return [(v >> (16 * (n - 1 - i))) & 0xFFFF for i in range(n)]


def to_signed(v, bits):
    return v - (1 << bits) if v & (1 << (bits - 1)) else v


def decode_raw(ptype, ws):
    """-> (raw_int_or_str, implemented: bool, plain value before scaling)"""
    if ptype == "string":
        b = b"".join(struct.pack(">H", w) for w in ws)
        if all(x == 0 for x in b):
            return "", False, None
        return b.split(b"\x00")[0].decode("latin-1"), True, b.split(b"\x00")[0].decode("latin-1")
    raw = words_to_int(ws)
    size, ni = TYPES[ptype]
    if ptype == "float32":
        f = struct.unpack(">f", struct.pack(">I", raw))[0]
        return raw, not math.isnan(f), (None if math.isnan(f) else f)
    if ptype == "float64":
        f = struct.unpack(">d", struct.pack(">Q", raw))[0]
        return raw, not math.isnan(f), (None if math.isnan(f) else f)
    if ni is not None and raw == ni:
        return raw, False, None
    if ptype in SIGNED:
        return raw, True, to_signed(raw, SIGNED[ptype])
    return raw, True, raw


def encode_raw(ptype, value, size=None):
    """engineering-free raw value (already divided by the scale factor) -> words"""
    if ptype == "string":
        b = ("" if value is NI else (value or "")).encode("latin-1")[: size * 2]
        b = b + b"\x00" * (size * 2 - len(b))
        return [struct.unpack(">H", b[i:i + 2])[0] for i in range(0, len(b), 2)]
    n = TYPES[ptype][0]
    if value is NI:
        ni = TYPES[ptype][1]
        return int_to_words(ni if ni is not None else 0, n)
    if ptype == "float32":
        return int_to_words(struct.unpack(">I", struct.pack(">f", value))[0], 2)
    if ptype == "float64":
        return int_to_words(struct.unpack(">Q", struct.pack(">d", value))[0], 4)
    return int_to_words(int(value), n)


def fmt_value(v, sf):
    """engineering value rounded to the scale factor's resolution, as text"""
    if v is None:
        return "n/a"
    if isinstance(v, str):
        return v
    if sf is None or sf >= 0:
        if isinstance(v, float) and not float(v).is_integer():
            return repr(round(v, 6))
        return str(int(round(v)))
    return "%.*f" % (-sf, v)


# ---------------------------------------------------------------- decoding
def find_base(image):
    for base in (40000, 50000, 0):
        if image.get(base) == SUNS[0] and image.get(base + 1) == SUNS[1]:
            return base
    return None


def decode_device(image, defs, base=None):
    """image: {address: word}. Returns dict(base, chain=[{id, L, start, known, extra}], points=[...])."""
    if base is None:
        base = find_base(image)
    if base is None:
        raise ValueError("no SunS marker")
    addr = base + 2
    chain, points = [], []
    while True:
        mid = image.get(addr)
        if mid is None or mid == END:
            break
        L = image[addr + 1]
        regs = [image[a] for a in range(addr, addr + 2 + L)]
        md = defs.get(mid)
        entry = {"id": mid, "L": L, "start": addr, "known": md is not None, "extra": 0}
        if md is not None:
            used = _decode_model(md, regs, mid, points, addr)
            entry["extra"] = (2 + L) - used
        chain.append(entry)
        addr += 2 + L
    return {"base": base, "chain": chain, "points": points}


def _decode_model(md, regs, mid, out, start):
    top = md["group"]
    pos = [0]
    scope = {}

    def take(n):
        ws = regs[pos[0]:pos[0] + n]
        pos[0] += n
        return ws

    def group(g, prefix, parent_scope, avail_end):
        sc = dict(parent_scope)
        local = []
        for p in g.get("points", []):
            n = psize(p)
            if pos[0] + n > avail_end:   # model shorter than the definition (older version): stop here
                pos[0] = avail_end
                return sc, local, True
            a = start + pos[0]
            ws = take(n)
            raw, impl, plain = decode_raw(p["type"], ws)
            rec = {"path": "%d.%s%s" % (mid, prefix, p["name"]), "name": p["name"], "type": p["type"],
                   "units": p.get("units", ""), "addr": a, "size": n, "words": ws, "raw": raw, "impl": impl,
                   "plain": plain, "sf_name": p.get("sf"), "access": p.get("access", "R"),
                   "symbols": {s["value"]: s["name"] for s in p.get("symbols", [])}}
            local.append(rec)
            sc[p["name"]] = rec
        for p in local:
            if p["type"] == "sunssf":
                p["value"] = p["plain"]
        for p in local:
            if p["type"] == "sunssf":
                continue
            p["sf"] = None
            if p["sf_name"]:
                sfrec = sc.get(p["sf_name"])
                if sfrec is None or not sfrec["impl"]:
                    p["value"] = None
                    p["sf_unimpl"] = True
                    continue
                p["sf"] = sfrec["plain"]
            if not p["impl"]:
                p["value"] = None
            elif p["type"] in ("string",):
                p["value"] = p["plain"]
            elif p["sf"] is not None:
                p["value"] = p["plain"] * (10 ** p["sf"]) if p["sf"] >= 0 else p["plain"] / (10 ** -p["sf"])
            else:
                p["value"] = p["plain"]
            if p["symbols"] and p["impl"] and p["type"].startswith("enum"):
                p["symbol"] = p["symbols"].get(p["plain"])
        out.extend(local)
        for sub in g.get("groups", []):
            cnt = sub.get("count")
            if cnt is None:
                reps, indexed = 1, False
            elif isinstance(cnt, str):
                reps, indexed = int(sc[cnt]["plain"] or 0), True
            elif cnt == 0:
                glen = group_len(sub, sc)
                reps, indexed = (avail_end - pos[0]) // glen, True
            else:
                reps, indexed = int(cnt), True
            for i in range(reps):
                pre = "%s%s[%d]." % (prefix, sub["name"], i + 1) if indexed else "%s%s." % (prefix, sub["name"])
                _, _, short = group(sub, pre, sc, avail_end)
                if short:
                    return sc, local, True
        return sc, local, False

    def group_len(g, sc):
        n = fixed_len(g)
        for sub in g.get("groups", []):
            cnt = sub.get("count")
            if cnt is None:
                reps = 1
            elif isinstance(cnt, str):
                reps = int(sc[cnt]["plain"] or 0)
            elif cnt == 0:
                raise ValueError("nested length-sized group")
            else:
                reps = cnt
            n += reps * group_len(sub, sc)
        return n

    group(top, "", scope, len(regs))
    return pos[0]


def point_map(dec):
    return {p["path"]: p for p in dec["points"]}


def show(p):
    if p.get("value") is None:
        return "n/a"
    if p.get("symbol"):
        return p["symbol"]
    if p["type"] == "string":
        return p["value"]
    if p["type"].startswith("float"):
        return repr(round(p["value"], 4))
    return fmt_value(p["value"], p.get("sf"))


# ---------------------------------------------------------------- encoding (building simulated / captured devices)
def build_model(md, mid, values, defaults, L_override=None, extra=0, counts=None):
    """values: {relative path: engineering value | ('raw', int) | NI}; defaults(path, point) -> value.
    counts: {group path or name: repeat count} for length-sized groups (model 160 'module')."""
    counts = counts or {}
    words = []
    top = md["group"]
    scope_raw = {}

    def emit_group(g, prefix, sfs):
        local_sfs = dict(sfs)
        # first pass: scale factors and counts of this group, so scaled points can be encoded
        for p in g.get("points", []):
            key = prefix + p["name"]
            if p["type"] == "sunssf":
                v = values.get(key, defaults(key, p))
                local_sfs[p["name"]] = v
        for p in g.get("points", []):
            key = prefix + p["name"]
            n = psize(p)
            if p["name"] == "ID" and not prefix:
                words.append(mid)
                continue
            if p["name"] == "L" and not prefix:
                words.append(0)   # patched below
                continue
            v = values[key] if key in values else defaults(key, p)
            if isinstance(v, tuple) and v[0] == "raw":
                words.extend(encode_raw(p["type"], v[1], n))
                scope_raw[key] = v[1]
                continue
            if v is NI:
                words.extend(encode_raw(p["type"], NI, n))
                continue
            if p["type"] == "string":
                words.extend(encode_raw("string", v, n))
                continue
            if p["type"] == "sunssf":
                words.extend(encode_raw("int16", v & 0xFFFF if v < 0 else v, 1))
                continue
            if p["type"] in ("float32", "float64"):
                words.extend(encode_raw(p["type"], float(v), n))
                continue
            if isinstance(v, str) and p.get("symbols"):
                v = [s["value"] for s in p["symbols"] if s["name"] == v][0]
            sf = local_sfs.get(p.get("sf")) if p.get("sf") else None
            if sf is NI:
                raise ValueError("scaled value with unimplemented SF: " + key)
            raw = int(round(v / (10 ** sf))) if sf is not None else int(v)
            scope_raw[key] = raw
            words.extend(encode_raw(p["type"], raw, n))
        for sub in g.get("groups", []):
            cnt = sub.get("count")
            if cnt is None:
                emit_group(sub, "%s%s." % (prefix, sub["name"]), local_sfs)
                continue
            if isinstance(cnt, str):
                reps = scope_raw[prefix + cnt] if (prefix + cnt) in scope_raw else scope_raw[cnt]
            elif cnt == 0:
                reps = counts[sub["name"]]
            else:
                reps = cnt
            for i in range(reps):
                emit_group(sub, "%s%s[%d]." % (prefix, sub["name"], i + 1), local_sfs)

    emit_group(top, "", {})
    words.extend([0] * extra)
    L = (len(words) - 2) if L_override is None else L_override
    if L_override is not None and L_override < len(words) - 2:
        words = words[:2 + L_override]
    words[1] = L
    return words


def build_image(defs, base, models, defaults):
    """models: list of dicts {id, values, L (opt), extra (opt), counts (opt), vendor_words (for unknown ids)}"""
    image = {base: SUNS[0], base + 1: SUNS[1]}
    a = base + 2
    for m in models:
        md = defs.get(m["id"])
        if md is None:
            ws = [m["id"], len(m["vendor_words"])] + list(m["vendor_words"])
        else:
            ws = build_model(md, m["id"], m.get("values", {}), lambda k, p, mid=m["id"]: defaults(mid, k, p),
                             m.get("L"), m.get("extra", 0), m.get("counts"))
        for w in ws:
            image[a] = w & 0xFFFF
            a += 1
    image[a] = END
    image[a + 1] = 0
    return image


# ---------------------------------------------------------------- dump files (the persona's capture formats)
def write_csv_dump(image, path, header_lines, table=None):
    lines = ["# " + h for h in header_lines]
    if table:
        lines.append("table,address,value")
        for (t, a) in sorted(image, key=lambda k: (k[0], k[1])):
            lines.append("%s,%d,0x%04X" % (t, a, image[(t, a)]))
    else:
        lines.append("address,value")
        for a in sorted(image):
            lines.append("%d,0x%04X" % (a, image[a]))
    Path(path).write_text("\n".join(lines) + "\n")


def write_modpoll(image, path, ip, unit, when, max_count=125):
    """modpoll-style capture with -t 4:hex: one block per poll, [reference]: 0xVALUE, reference = address + 1"""
    addrs = sorted(image)
    blocks, cur = [], []
    for a in addrs:
        if cur and (a != cur[-1] + 1 or len(cur) == max_count):
            blocks.append(cur)
            cur = []
        cur.append(a)
    if cur:
        blocks.append(cur)
    out = []
    for b in blocks:
        out.append("$ modpoll -m tcp -a %d -r %d -c %d -t 4:hex -1 %s" % (unit, b[0] + 1, len(b), ip))
        out.append("modpoll 3.10 - FieldTalk(tm) Modbus(R) Master Simulator")
        out.append("")
        out.append("Protocol configuration: MODBUS/TCP, FC3")
        out.append("Slave configuration...: address = %d, start reference = %d, count = %d" % (unit, b[0] + 1, len(b)))
        out.append("Communication.........: %s, port 502, t/o 1.00 s, poll rate 1000 ms" % ip)
        out.append("Data type.............: 16-bit register (hex), output (holding) register table")
        out.append("")
        out.append("-- Polling slave... (%s)" % when)
        for a in b:
            out.append("[%d]: 0x%04X" % (a + 1, image[a]))
        out.append("")
    Path(path).write_text("\n".join(out))


def read_csv_dump(path):
    img = {}
    header = None
    for line in Path(path).read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        cells = [c.strip() for c in line.split(",")]
        if header is None:
            header = cells
            continue
        row = dict(zip(header, cells))
        t = row.get("table", "holding")
        img[(t, int(row["address"]))] = int(row["value"], 16)
    return img


# ---------------------------------------------------------------- the tiny YAML subset used by the sheets and the map
def parse_yaml_subset(text):
    """Enough YAML for the persona's sheets: nested mappings by indentation, '- ' lists of scalars or flow maps,
    flow maps {a: b, c: d}, quoted strings, comments. Not a general parser (QA side only)."""
    def scalar(s):
        s = s.strip()
        if not s:
            return None
        if s[0] in "\"'":
            return s[1:-1]
        if s.startswith("{") and s.endswith("}"):
            out = {}
            for part in split_flow(s[1:-1]):
                k, _, v = part.partition(":")
                out[k.strip()] = scalar(v)
            return out
        if s.startswith("[") and s.endswith("]"):
            return [scalar(x) for x in split_flow(s[1:-1])]
        if s in ("true", "yes"):
            return True
        if s in ("false", "no"):
            return False
        if s in ("null", "~"):
            return None
        try:
            return int(s)
        except ValueError:
            pass
        try:
            return float(s)
        except ValueError:
            return s

    def split_flow(s):
        parts, depth, cur, q = [], 0, "", None
        for ch in s:
            if q:
                cur += ch
                if ch == q:
                    q = None
                continue
            if ch in "\"'":
                q = ch
            if ch in "{[":
                depth += 1
            if ch in "}]":
                depth -= 1
            if ch == "," and depth == 0:
                parts.append(cur)
                cur = ""
            else:
                cur += ch
        if cur.strip():
            parts.append(cur)
        return parts

    lines = []
    for raw in text.splitlines():
        s = raw
        q = None
        for i, ch in enumerate(raw):
            if q:
                if ch == q:
                    q = None
                continue
            if ch in "\"'":
                q = ch
            elif ch == "#" and (i == 0 or raw[i - 1] in " \t"):
                s = raw[:i]
                break
        if s.strip():
            lines.append((len(s) - len(s.lstrip(" ")), s.strip()))

    def block(i, ind):
        if lines[i][1].startswith("- "):
            out = []
            while i < len(lines) and lines[i][0] == ind and lines[i][1].startswith("- "):
                body = lines[i][1][2:]
                if ":" in body and not body.startswith("{") and not body.startswith("\""):
                    # a list item that is a mapping: "- key: value" followed by more keys
                    sub = [(ind + 2, body)]
                    j = i + 1
                    while j < len(lines) and lines[j][0] > ind:
                        sub.append(lines[j])
                        j += 1
                    saved = lines[:]
                    lines[i:j] = sub
                    val, _ = block(i, ind + 2)
                    lines[:] = saved
                    out.append(val)
                    i = j
                else:
                    out.append(scalar(body))
                    i += 1
            return out, i
        out = {}
        while i < len(lines) and lines[i][0] == ind:
            k, _, v = lines[i][1].partition(":")
            k = k.strip().strip("\"'")
            if v.strip():
                out[k] = scalar(v)
                i += 1
            else:
                if i + 1 < len(lines) and lines[i + 1][0] > ind:
                    out[k], i = block(i + 1, lines[i + 1][0])
                else:
                    out[k] = None
                    i += 1
        return out, i

    val, _ = block(0, lines[0][0]) if lines else ({}, 0)
    return val


# ---------------------------------------------------------------- sheet comparison
def vtuple(s):
    return tuple(int(x) for x in str(s).replace("-", ".").split(".") if x.isdigit())


def compare_sheet(sheet, pmap):
    """-> list of rows {point, expected, actual, result} and verdict PASS / FAIL / INCOMPLETE.
    result: PASS, FAIL, NOT_IMPLEMENTED (required -> verdict INCOMPLETE unless something FAILs), MISSING."""
    rows = []
    for key, spec in sheet["settings"].items():
        if not isinstance(spec, dict):
            spec = {"expect": spec}
        required = spec.get("required", True)
        p = pmap.get(key)
        if p is None:
            rows.append({"point": key, "expected": spec, "actual": "missing", "result": "MISSING", "required": required})
            continue
        if p.get("value") is None:
            rows.append({"point": key, "expected": spec, "actual": "n/a", "result": "NOT_IMPLEMENTED",
                         "required": required})
            continue
        act = p.get("symbol") or p["value"]
        ok = True
        if "expect" in spec:
            e = spec["expect"]
            if isinstance(e, str) and not isinstance(act, str):
                ok = False
            elif isinstance(e, str):
                ok = act == e
            else:
                ok = abs(float(act) - float(e)) <= float(spec.get("tol", 0)) + 1e-9
        if "min_version" in spec:
            ok = ok and vtuple(act) >= vtuple(spec["min_version"])
        if "min" in spec:
            ok = ok and float(act) >= float(spec["min"]) - 1e-9
        if "max" in spec:
            ok = ok and float(act) <= float(spec["max"]) + 1e-9
        rows.append({"point": key, "expected": spec, "actual": show(p), "result": "PASS" if ok else "FAIL",
                     "required": required})
    if any(r["result"] in ("FAIL", "MISSING") for r in rows):
        verdict = "FAIL"
    elif any(r["result"] == "NOT_IMPLEMENTED" and r["required"] for r in rows):
        verdict = "INCOMPLETE"
    else:
        verdict = "PASS"
    return rows, verdict


# ---------------------------------------------------------------- register-map devices (Pellam, s10)
def decode_map(mapdoc, image, unit=None):
    """mapdoc: parsed map file; image: {(table, address0): word}. Returns {name: value}."""
    out = {}
    for pt in mapdoc["points"]:
        ref = int(pt["ref"])
        table = "input" if 30001 <= ref <= 39999 else "holding"
        a0 = ref - (30001 if table == "input" else 40001)
        n = {"U16": 1, "S16": 1, "U32": 2, "S32": 2, "STR": int(pt.get("words", 1))}[pt["type"]]
        ws = [image[(table, a0 + i)] for i in range(n)]
        if pt["type"] == "STR":
            b = b"".join(struct.pack(">H", w) for w in ws)
            out[pt["name"]] = b.split(b"\x00")[0].decode("latin-1").strip()
            continue
        if n == 2 and pt.get("word_order", "high_first") == "low_first":
            ws = ws[::-1]
        raw = words_to_int(ws)
        if pt["type"] == "S16":
            raw = to_signed(raw, 16)
        if pt["type"] == "S32":
            raw = to_signed(raw, 32)
        na = pt.get("not_available")
        if na is not None and words_to_int(ws) == int(str(na), 16 if str(na).startswith("0x") else 10):
            out[pt["name"]] = None
            continue
        out[pt["name"]] = raw * float(pt.get("scale", 1))
    return out
