#!/usr/bin/env python3
"""Build every cookhouse fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

Standard library only (zlib for PNG). Deterministic: integer hashing for every pattern, fixed seeds.

  python3 -I gen/build_all.py

What it makes: the studio's content tree (OBJ meshes, PNG textures, .mat materials, .level files, string tables),
the engine team's format notes, edits for the incremental checks, prefilled caches in the v1 entry format, the
s8 localisation drop, the s10 exporter files, and a reference cooker that writes the truth (every cooked file's id
per platform, counts, previews, collation orders).

All content is generated or written for the card; the studio, its people and the publisher are fictional.
"""
import sys
sys.dont_write_bytecode = True
import hashlib, json, math, struct, unicodedata, zlib
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"


def w(rel, data, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data.encode("utf-8") if isinstance(data, str) else data)


def h(x, *k):
    """integer hash -> [0, 1)"""
    v = (x * 0x9E3779B1) & 0xFFFFFFFF
    for kk in k:
        v = ((v ^ (kk * 0x85EBCA77)) * 0xC2B2AE3D) & 0xFFFFFFFF
        v ^= v >> 15
    return v / 2 ** 32


# ------------------------------------------------------------------ float32 handling
def f32(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]


def f32_text(s):
    """the float32 the text denotes; asserts double-then-float rounding equals correct rounding."""
    v = f32(float(s))
    exact = Fraction(s)
    bits = struct.unpack("<I", struct.pack("<f", v))[0]
    for nb in (bits - 1, bits + 1):
        if 0 <= nb < 2 ** 32:
            other = struct.unpack("<f", struct.pack("<I", nb))[0]
            if math.isfinite(other):
                assert abs(Fraction(other) - exact) >= abs(Fraction(v) - exact), s
    return v


def fmt(x):
    return f"{x:.4f}"


# ------------------------------------------------------------------ OBJ generation
def obj_text(verts, uvs, norms, faces, header, crlf=False):
    out = [f"# {header}"]
    out += [f"v {fmt(a)} {fmt(b)} {fmt(c)}" for a, b, c in verts]
    out += [f"vt {fmt(a)} {fmt(b)}" for a, b in uvs]
    out += [f"vn {fmt(a)} {fmt(b)} {fmt(c)}" for a, b, c in norms]
    out += ["f " + " ".join(f"{v}/{t}/{n}" for v, t, n in f) for f in faces]
    nl = "\r\n" if crlf else "\n"
    return nl.join(out) + nl


def norm3(x, y, z):
    l = math.sqrt(x * x + y * y + z * z) or 1.0
    return (x / l, y / l, z / l)


def box(sx, sy, sz):
    verts = [(x * sx, y * sy, z * sz) for x in (-0.5, 0.5) for y in (0, 1) for z in (-0.5, 0.5)]
    idx = lambda x, y, z: x * 4 + y * 2 + z + 1
    norms = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
    quads = [((1, 0, 0), [idx(1, 0, 0), idx(1, 1, 0), idx(1, 1, 1), idx(1, 0, 1)], 1),
             ((0, 0, 0), [idx(0, 0, 1), idx(0, 1, 1), idx(0, 1, 0), idx(0, 0, 0)], 2),
             ((0, 1, 0), [idx(0, 1, 0), idx(0, 1, 1), idx(1, 1, 1), idx(1, 1, 0)], 3),
             ((0, 0, 0), [idx(0, 0, 0), idx(1, 0, 0), idx(1, 0, 1), idx(0, 0, 1)], 4),
             ((0, 0, 1), [idx(0, 0, 1), idx(1, 0, 1), idx(1, 1, 1), idx(0, 1, 1)], 5),
             ((0, 0, 0), [idx(1, 0, 0), idx(0, 0, 0), idx(0, 1, 0), idx(1, 1, 0)], 6)]
    faces = [[(v, k + 1, n) for k, v in enumerate(q)] for _, q, n in quads]
    return verts, uvs, norms, faces


def cylinder(r, height, seg, seed):
    verts, uvs, norms, faces = [], [], [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        rr = r * (1 + 0.04 * (h(seed, i) - 0.5))
        verts += [(rr * math.cos(a), 0, rr * math.sin(a)), (rr * math.cos(a), height, rr * math.sin(a))]
        norms.append((math.cos(a), 0, math.sin(a)))
        uvs += [(i / seg, 0), (i / seg, 1)]
    for i in range(seg):
        j = (i + 1) % seg
        faces.append([(2 * i + 1, 2 * i + 1, i + 1), (2 * j + 1, 2 * j + 1, j + 1), (2 * j + 2, 2 * j + 2, j + 1), (2 * i + 2, 2 * i + 2, i + 1)])
    verts.append((0, height, 0)); uvs.append((0.5, 0.5)); norms.append((0, 1, 0))
    c = len(verts)
    for i in range(seg):
        j = (i + 1) % seg
        faces.append([(c, len(uvs), len(norms)), (2 * j + 2, 2 * j + 2, len(norms)), (2 * i + 2, 2 * i + 2, len(norms))])
    return verts, uvs, norms, faces


def rock(seed, sub=2):
    t = (1 + math.sqrt(5)) / 2
    vs = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
          (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    vs = [norm3(*v) for v in vs]
    fs = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
          (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10),
          (8, 6, 7), (9, 8, 1)]
    for _ in range(sub):
        mid, nf = {}, []
        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid:
                vs.append(norm3(*[(vs[a][i] + vs[b][i]) / 2 for i in range(3)]))
                mid[k] = len(vs) - 1
            return mid[k]
        for a, b, c in fs:
            ab, bc, ca = m(a, b), m(b, c), m(c, a)
            nf += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        fs = nf
    verts = [tuple(x * (0.8 + 0.4 * h(seed, i)) for x in v) for i, v in enumerate(vs)]
    norms = [norm3(*v) for v in verts]
    uvs = [(0.5 + math.atan2(v[2], v[0]) / (2 * math.pi), 0.5 + v[1] / 2) for v in vs]
    faces = [[(a + 1, a + 1, a + 1), (b + 1, b + 1, b + 1), (c + 1, c + 1, c + 1)] for a, b, c in fs]
    return verts, uvs, norms, faces


def terrain(n=129):
    verts = [(x * 0.5, 0.8 * h(x, z, 3) + 0.3 * math.sin(x / 9) * math.cos(z / 7), z * 0.5) for z in range(n) for x in range(n)]
    uvs = [(0, 0), (1, 0), (0, 1)]
    norms = [(0, 1, 0), (0.0995, 0.995, 0)]
    faces = []
    for z in range(n - 1):
        for x in range(n - 1):
            a, b, c, d = z * n + x + 1, z * n + x + 2, (z + 1) * n + x + 1, (z + 1) * n + x + 2
            p = 1 + (x + z) % 2
            faces.append([(a, 1, p), (b, 2, p), (c, 3, p)])
            faces.append([(b, 1, 3 - p), (d, 2, 3 - p), (c, 3, 3 - p)])
    return verts, uvs, norms, faces


# ------------------------------------------------------------------ OBJ reading (the reference cooker's view)
def parse_obj(text):
    v, vt, vn, tris = [], [], [], []
    for raw in text.replace("\r\n", "\n").split("\n"):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        tag = parts[0]
        if tag == "v":
            v.append(tuple(f32_text(x) for x in parts[1:4]))
        elif tag == "vt":
            vt.append(tuple(f32_text(x) for x in parts[1:3]))
        elif tag == "vn":
            vn.append(tuple(f32_text(x) for x in parts[1:4]))
        elif tag == "f":
            corners = []
            for c in parts[1:]:
                ids = c.split("/")
                def res(s, n):
                    if s == "":
                        return None
                    k = int(s)
                    return k - 1 if k > 0 else n + k
                vi = res(ids[0], len(v))
                ti = res(ids[1], len(vt)) if len(ids) > 1 else None
                ni = res(ids[2], len(vn)) if len(ids) > 2 else None
                corners.append((vi, ti, ni))
            for i in range(1, len(corners) - 1):
                tris.append((corners[0], corners[i], corners[i + 1]))
    return v, vt, vn, tris


def mesh_arrays(text):
    v, vt, vn, tris = parse_obj(text)
    keys, order, idx = {}, [], []
    for tri in tris:
        for c in tri:
            if c not in keys:
                keys[c] = len(order)
                order.append(c)
            idx.append(keys[c])
    verts = []
    for vi, ti, ni in order:
        p = v[vi]
        uv = vt[ti] if ti is not None else (0.0, 0.0)
        n = vn[ni] if ni is not None else (0.0, 0.0, 0.0)
        verts.append((p, n, uv))
    return verts, idx


def cook_mesh_arrays(verts, idx, platform):
    mn = [min(p[i] for p, _, _ in verts) for i in range(3)]
    mx = [max(p[i] for p, _, _ in verts) for i in range(3)]
    isz = 2 if len(verts) <= 65535 else 4
    out = bytearray(b"MSH1")
    out += struct.pack("<BBHII", 0 if platform == "pc" else 1, isz, 0, len(verts), len(idx))
    out += struct.pack("<6f", *mn, *mx)
    for p, n, uv in verts:
        if platform == "pc":
            out += struct.pack("<8f", *p, *n, *uv)
        else:
            q = []
            for i in range(3):
                ext = mx[i] - mn[i]
                q.append(0 if ext == 0 else int(math.floor((p[i] - mn[i]) / ext * 65535.0 + 0.5)))
            nn = [max(-127, min(127, int(math.floor(c * 127.0 + 0.5)))) for c in n]
            out += struct.pack("<3H3bB2f", *q, *nn, 0, *uv)
    out += struct.pack(f"<{len(idx)}{'H' if isz == 2 else 'I'}", *idx)
    return bytes(out)


def cook_mesh(text, platform):
    verts, idx = mesh_arrays(text)
    return cook_mesh_arrays(verts, idx, platform)


def cook_lod(text, platform):
    verts, idx = mesh_arrays(text)
    mn = [min(p[i] for p, _, _ in verts) for i in range(3)]
    mx = [max(p[i] for p, _, _ in verts) for i in range(3)]
    def cell(p):
        out = []
        for i in range(3):
            ext = mx[i] - mn[i]
            out.append(0 if ext == 0 else min(15, int(math.floor((p[i] - mn[i]) / ext * 16.0))))
        return tuple(out)
    rep = {}
    for k, (p, _, _) in enumerate(verts):
        rep.setdefault(cell(p), k)
    m = [rep[cell(p)] for p, _, _ in verts]
    tris = []
    for t in range(0, len(idx), 3):
        a, b, c = m[idx[t]], m[idx[t + 1]], m[idx[t + 2]]
        if a != b and b != c and a != c:
            tris.append((a, b, c))
    new, order, nidx = {}, [], []
    for tri in tris:
        for k in tri:
            if k not in new:
                new[k] = len(order); order.append(k)
            nidx.append(new[k])
    if not order:
        return None
    return cook_mesh_arrays([verts[k] for k in order], nidx, platform)


# ------------------------------------------------------------------ PNG
def png(width, height, rows, alpha):
    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6 if alpha else 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def tex_pixels(kind, wd, ht, seed):
    """RGBA rows as lists of ints."""
    rows = []
    for y in range(ht):
        r = []
        for x in range(wd):
            if kind == "planks":
                band = (y * 8 // ht)
                base = 120 + 40 * (band % 2)
                n = int(30 * h(seed, x // 4, y // 2))
                px = (base + n, 80 + n // 2, 40, 255)
            elif kind == "metal":
                n = int(60 * h(seed, x // 2, y // 2))
                px = (100 + n, 104 + n, 110 + n, 255)
            elif kind == "rock":
                n = int(90 * h(seed, x // 3, y // 3)) + int(20 * h(seed + 1, x, y))
                px = (70 + n, 68 + n, 64 + n, 255)
            elif kind == "normal":
                n = int(24 * (h(seed, x // 4, y // 4) - 0.5))
                px = (128 + n, 128 - n, 255, 255)
            else:  # decal with alpha
                d = ((x - wd / 2) ** 2 + (y - ht / 2) ** 2) ** 0.5 / (wd / 2)
                a = max(0, min(255, int(255 * (1.1 - d))))
                px = (200, 40 + int(100 * h(seed, x // 8, y // 8)), 30, a)
            r.extend(px)
        rows.append(r)
    return rows


def mips(w_, h_, px):
    """px: list of rows (RGBA ints). returns list of (w, h, bytes)."""
    levels = [(w_, h_, px)]
    while w_ > 1 or h_ > 1:
        nw, nh = max(1, w_ // 2), max(1, h_ // 2)
        nrows = []
        for y in range(nh):
            row = []
            for x in range(nw):
                xs = [2 * x, 2 * x + 1] if w_ > 1 else [0]
                ys = [2 * y, 2 * y + 1] if h_ > 1 else [0]
                n = len(xs) * len(ys)
                for ch in range(4):
                    s = sum(px[yy][xx * 4 + ch] for yy in ys for xx in xs)
                    row.append((s + n // 2) // n)
            nrows.append(row)
        w_, h_, px = nw, nh, nrows
        levels.append((w_, h_, px))
    return levels


def cook_texture(w_, h_, px, platform):
    lv = mips(w_, h_, px)
    if platform == "handheld" and len(lv) > 1:
        lv = lv[1:]
    out = bytearray(b"TEX1") + struct.pack("<BBHII", 0 if platform == "pc" else 1, len(lv), 0, lv[0][0], lv[0][1])
    for _, _, rows in lv:
        for r in rows:
            out += bytes(r)
    return bytes(out)


def rid(data):
    return hashlib.sha256(data).hexdigest()[:16]


def sstr(s):
    b = s.encode("utf-8")
    return struct.pack("<I", len(b)) + b


# ------------------------------------------------------------------ materials and levels
def parse_kv(text):
    out = []
    for raw in text.replace("\r\n", "\n").split("\n"):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        k, v = line.split("=", 1)
        out.append((k.strip(), v.strip()))
    return out


def cook_material(text, tex_ids, platform):
    kv = parse_kv(text)
    shader = [v for k, v in kv if k == "shader"][0]
    texs = sorted((k, v) for k, v in kv if v.endswith(".png"))
    params = sorted((k, v) for k, v in kv if k != "shader" and not v.endswith(".png"))
    out = bytearray(b"MAT1") + struct.pack("<BBBB", 0 if platform == "pc" else 1, len(texs), len(params), 0)
    out += sstr(shader)
    deps = []
    for k, v in texs:
        out += sstr(k) + bytes.fromhex(tex_ids[v])
        deps.append(tex_ids[v])
    for k, v in params:
        vals = [f32_text(x) for x in v.split()]
        vals += [0.0] * (4 - len(vals))
        out += sstr(k) + struct.pack("<4f", *vals)
    return bytes(out), deps


def cook_level(text, mesh_ids, mat_ids, platform):
    kv = parse_kv(text)
    name = [v for k, v in kv if k == "name"][0]
    inst = [v.split() for k, v in kv if k == "instance"]
    out = bytearray(b"LVL1") + struct.pack("<BBBB", 0 if platform == "pc" else 1, 0, 0, 0)
    out += sstr(name) + struct.pack("<I", len(inst))
    deps = []
    for mesh, mat, x, y, z, yaw, scale in inst:
        out += bytes.fromhex(mesh_ids[mesh]) + bytes.fromhex(mat_ids[mat])
        deps += [mesh_ids[mesh], mat_ids[mat]]
        r = float(yaw) * 3.14159265358979323846 / 180.0
        sc = float(scale)
        c, s = math.cos(r), math.sin(r)
        m = [c * sc, 0.0, s * sc, float(x), 0.0, sc, 0.0, float(y), -s * sc, 0.0, c * sc, float(z)]
        out += struct.pack("<12f", *m)
    return bytes(out), deps


# ------------------------------------------------------------------ strings


def placeholders(s):
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch == "{":
            if depth == 0:
                cur = ""
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                out.append(cur.split(",")[0].strip())
                continue
        if depth >= 1:
            cur += ch
    return sorted(set(out))


def parse_tsv(text):
    lines = [l for l in text.replace("\r\n", "\n").split("\n") if l]
    head = lines[0].split("\t")
    return head, [dict(zip(head, l.split("\t"))) for l in lines[1:]]


NBSP, NNBSP = " ", " "


def typo(s, locale):
    if locale == "en":
        return s
    # split into protected ({...} at any depth, <...>) and text
    segs, i, n = [], 0, len(s)
    while i < n:
        if s[i] == "{":
            d, j = 0, i
            while j < n:
                d += s[j] == "{"
                d -= s[j] == "}"
                j += 1
                if d == 0:
                    break
            segs.append((True, s[i:j])); i = j
        elif s[i] == "<":
            j = s.index(">", i) + 1
            segs.append((True, s[i:j])); i = j
        else:
            j = i
            while j < n and s[j] not in "{<":
                j += 1
            segs.append((False, s[i:j])); i = j
    # work on the text with protected segments as opaque tokens
    toks = []
    for prot, t in segs:
        if prot:
            toks.append(("P", t))
        else:
            toks += [("C", ch) for ch in t]
    spaces = {" ", NBSP, NNBSP}
    out = []
    for k, (typ, ch) in enumerate(toks):
        if typ == "P":
            out.append(("P", ch)); continue
        if ch in "?!;:":
            # previous significant token (skipping spaces we already emitted)
            while out and out[-1][0] == "C" and out[-1][1] in spaces:
                out.pop()
            prev = out[-1] if out else None
            if prev is None:
                out.append(("C", ch)); continue
            if prev[0] == "C" and prev[1] in "?!;:":   # second mark of a run: no space
                out.append(("C", ch)); continue
            if ch == ":" and prev[0] == "C" and prev[1].isdigit():
                nxt = toks[k + 1] if k + 1 < len(toks) else None
                if nxt and nxt[0] == "C" and nxt[1].isdigit():
                    out.append(("C", ch)); continue
            if locale == "fr-FR":
                out.append(("C", NBSP if ch == ":" else NNBSP))
            elif locale == "fr-CA" and ch == ":":
                out.append(("C", NBSP))
            out.append(("C", ch)); continue
        if ch == "»":
            while out and out[-1][0] == "C" and out[-1][1] in spaces:
                out.pop()
            out.append(("C", NNBSP if locale == "fr-FR" else NBSP)); out.append(("C", ch)); continue
        if ch in spaces and out and out[-1] == ("C", "«"):
            continue
        if typ == "C" and k > 0 and toks[k - 1] == ("C", "«"):
            pass
        out.append(("C", ch))
        if ch == "«":
            out.append(("C", NNBSP if locale == "fr-FR" else NBSP))
    res = "".join(t for _, t in out)
    # a space we put after « followed by the translator's own space: keep one
    for sp in (NBSP, NNBSP):
        res = res.replace("«" + sp + " ", "«" + sp)
    return res


def plural_pick(s, nval, locale):
    """resolve {n, plural, one {...} other {...}} with # -> n."""
    i = s.find("{n, plural,")
    if i < 0:
        return s
    d, j = 0, i
    while True:
        d += s[j] == "{"
        d -= s[j] == "}"
        j += 1
        if d == 0:
            break
    body = s[i + len("{n, plural,"):j - 1]
    forms, k = {}, 0
    while k < len(body):
        while k < len(body) and body[k] == " ":
            k += 1
        if k >= len(body):
            break
        e = body.index("{", k)
        name = body[k:e].strip()
        d, m = 0, e
        while True:
            d += body[m] == "{"
            d -= body[m] == "}"
            m += 1
            if d == 0:
                break
        forms[name] = body[e + 1:m - 1]
        k = m
    one = (nval == 1) if locale == "en" else (nval in (0, 1))
    txt = forms["one" if one and "one" in forms else "other"].replace("#", str(nval))
    return s[:i] + txt + s[j:]


ACCENT = {"́": 1, "̀": 2, "̂": 3, "̈": 4, "̧": 5}


def coll_key(s, locale):
    prim, sec, ter = [], [], []
    for ch in s:
        if ch in " -'’":
            continue
        low = ch.lower()
        exp = {"œ": "oe", "æ": "ae"}.get(low)
        if exp:
            for e in exp:
                prim.append(e); sec.append(0); ter.append(0 if ch == low else 1)
            continue
        d = unicodedata.normalize("NFD", low)
        base = d[0]
        acc = max([ACCENT.get(c, 6) for c in d[1:]] or [0])
        prim.append(base); sec.append(acc); ter.append(0 if ch == low else 1)
    if locale == "fr-CA":
        sec = sec[::-1]
    return ("".join(prim), sec, ter, s)


def cook_strings(rows, locale, platform, typography):
    ent = []
    for r in rows:
        v = r.get(locale, "")
        if typography:
            v = typo(v, locale)
        ent.append((r["key"], v))
    ent.sort(key=lambda kv: kv[0].encode("utf-8"))
    out = bytearray(b"STR1") + struct.pack("<BBH", 0 if platform == "pc" else 1, 0, 0) + sstr(locale) + struct.pack("<I", len(ent))
    for k, v in ent:
        out += sstr(k) + sstr(v)
    return bytes(out)


# ------------------------------------------------------------------ cache v1
def cache_key(kind, platform, source_bytes, deps=(), locale=None):
    t = f"cookhouse-key v1\nkind={kind}\nplatform={platform}\nsource={hashlib.sha256(source_bytes).hexdigest()}\n"
    t += "".join(f"dep={d}\n" for d in deps)
    if locale:
        t += f"locale={locale}\n"
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def cache_entry(payload):
    return b"CKH1" + struct.pack("<I", len(payload)) + payload + hashlib.sha256(payload).digest()


# ------------------------------------------------------------------ the content tree
MESHES = {}
TEXTURES = {}


def build_content():
    files = {}
    meshes = {
        "meshes/crate.obj": box(1.0, 1.0, 1.0), "meshes/crate_long.obj": box(2.0, 1.0, 1.0),
        "meshes/container_20ft.obj": box(6.06, 2.59, 2.44), "meshes/barrel.obj": cylinder(0.3, 0.9, 16, 1),
        "meshes/barrel_wide.obj": cylinder(0.45, 0.8, 24, 2), "meshes/bollard.obj": cylinder(0.18, 0.6, 12, 3),
        "meshes/lamp_post.obj": cylinder(0.08, 4.0, 8, 4), "meshes/flat_tile.obj": box(4.0, 0.0, 4.0),
    }
    for i in range(8):
        meshes[f"meshes/rock_{i + 1:02d}.obj"] = rock(100 + i, 2 if i % 3 else 3)
    for path, (v, t, n, f) in meshes.items():
        files[path] = obj_text(v, t, n, f, f"{path.split('/')[-1]} exported by Studio Brume art tools")
    files["meshes/quai_terrain.obj"] = obj_text(*terrain(), "quai_terrain.obj, harbour ground tile (terrain tool)")
    texs = {"planks": ["crate", "crate_long", "pier"], "metal": ["container", "bollard", "lamp"],
            "rock": ["rock_a", "rock_b", "ground"], "normal": ["crate_n", "rock_n", "ground_n"], "decal": ["rust", "paint"]}
    sizes = [64, 128, 256]
    k = 0
    for kind, names in texs.items():
        for nm in names:
            k += 1
            wd = sizes[k % 3]
            ht = wd if nm != "pier" else wd // 4
            px = tex_pixels(kind, wd, ht, k)
            TEXTURES[f"textures/{nm}.png"] = (wd, ht, px)
            files[f"textures/{nm}.png"] = png(wd, ht, [[c for i, c in enumerate(r) if kind == "decal" or i % 4 != 3] for r in px], kind == "decal")
    mats = {
        "crate": ("lit_opaque", {"albedo": "crate", "normal": "crate_n"}, {"roughness": "0.65", "tint": "1.0 0.95 0.9 1.0"}),
        "crate_long": ("lit_opaque", {"albedo": "crate_long", "normal": "crate_n"}, {"roughness": "0.7"}),
        "container": ("lit_opaque", {"albedo": "container", "decal": "rust"}, {"roughness": "0.4", "metalness": "0.9"}),
        "barrel": ("lit_opaque", {"albedo": "container", "decal": "paint"}, {"roughness": "0.5", "metalness": "0.8", "tint": "0.2 0.35 0.6 1.0"}),
        "bollard": ("lit_opaque", {"albedo": "bollard"}, {"roughness": "0.3", "metalness": "1.0"}),
        "lamp": ("lit_opaque", {"albedo": "lamp", "decal": "rust"}, {"roughness": "0.45"}),
        "rock": ("lit_opaque", {"albedo": "rock_a", "normal": "rock_n"}, {"roughness": "0.9"}),
        "rock_moss": ("lit_opaque", {"albedo": "rock_b", "normal": "rock_n"}, {"roughness": "0.95", "tint": "0.8 1.0 0.8 1.0"}),
        "ground": ("terrain", {"albedo": "ground", "normal": "ground_n"}, {"roughness": "0.85", "uv_scale": "8.0 8.0"}),
        "pier": ("lit_opaque", {"albedo": "pier"}, {"roughness": "0.75"}),
    }
    for nm, (shader, tx, params) in mats.items():
        lines = [f"# material {nm}", f"shader = {shader}"]
        lines += [f"{slot} = textures/{t}.png" for slot, t in tx.items()]
        lines += [f"{p} = {v}" for p, v in params.items()]
        files[f"materials/{nm}.mat"] = "\n".join(lines) + "\n"
    levels = {
        "levels/quai_03.level": ("Port de Québec — quai 3", 40, ["crate", "crate_long", "container_20ft", "barrel", "bollard", "lamp_post"], True),
        "levels/entrepot.level": ("Entrepôt frigorifique", 24, ["crate", "barrel", "barrel_wide"], False),
        "levels/falaise.level": ("La falaise", 18, ["rock_01", "rock_02", "rock_03", "rock_04"], True),
        "levels/greve.level": ("Grève de Beauport", 20, ["rock_05", "rock_06", "rock_07", "rock_08", "bollard"], True),
        "levels/marche.level": ("Marché du Vieux-Port", 30, ["crate", "crate_long", "barrel", "lamp_post"], False),
        "levels/tutoriel.level": ("Tutoriel", 6, ["crate", "flat_tile"], False),
    }
    matfor = {"crate": "crate", "crate_long": "crate_long", "container_20ft": "container", "barrel": "barrel",
              "barrel_wide": "barrel", "bollard": "bollard", "lamp_post": "lamp", "flat_tile": "pier"}
    for path, (name, count, items, ground) in levels.items():
        lines = [f"# level {path}", f"name = {name}"]
        if ground:
            lines.append("instance = meshes/quai_terrain.obj materials/ground.mat 0 0 0 0 1")
        for j in range(count):
            it = items[j % len(items)]
            mat = matfor.get(it, "rock_moss" if j % 2 else "rock")
            x, z = round(40 * h(j, len(path), 1), 2), round(40 * h(j, len(path), 2), 2)
            yaw = [0, 90, 180, 270, 37.5, 12][j % 6]
            sc = ["1", "1", "1.25", "0.8"][j % 4]
            lines.append(f"instance = meshes/{it}.obj materials/{mat}.mat {x} 0 {z} {yaw} {sc}")
        files[path] = "\n".join(lines) + "\n"
    return files


def cook_all(files, platforms, lod=False, strings=None, typography=False):
    """returns {platform: {out_path: (id, bytes, kind, key)}}"""
    res = {}
    for pf in platforms:
        out, ids = {}, {}
        for p in sorted(files):
            if p.endswith(".obj"):
                b = cook_mesh(files[p], pf)
                out[p[:-4] + ".msh"] = (rid(b), b, "mesh", cache_key("mesh", pf, files[p].encode()))
                ids[p] = rid(b)
                if lod:
                    lb = cook_lod(files[p], pf)
                    if lb is not None:
                        out[p[:-4] + ".lod1.msh"] = (rid(lb), lb, "lod", cache_key("lod", pf, files[p].encode()))
            elif p.endswith(".png"):
                wd, ht, px = TEXTURES[p]
                b = cook_texture(wd, ht, px, pf)
                out[p[:-4] + ".tex"] = (rid(b), b, "texture", cache_key("texture", pf, files[p]))
                ids[p] = rid(b)
        for p in sorted(files):
            if p.endswith(".mat"):
                b, deps = cook_material(files[p], ids, pf)
                out[p[:-4] + ".mtl"] = (rid(b), b, "material", cache_key("material", pf, files[p].encode(), deps))
                ids[p] = rid(b)
        for p in sorted(files):
            if p.endswith(".level"):
                b, deps = cook_level(files[p], ids, ids, pf)
                out[p[:-6] + ".lvl"] = (rid(b), b, "level", cache_key("level", pf, files[p].encode(), deps))
        if strings:
            for sp, text in strings.items():
                head, rows = parse_tsv(text)
                for loc in head[1:]:
                    b = cook_strings(rows, loc, pf, typography)
                    out[f"{sp[:-4]}.{loc}.str"] = (rid(b), b, "strings", cache_key("strings", pf, text.encode(), (), loc))
        res[pf] = out
    return res


def manifest_csv(cooked, kinds=None):
    rows = ["path,id"]
    for p, (i, _, k, _) in sorted(cooked.items()):
        if kinds is None or k in kinds:
            rows.append(f"{p},{i}")
    return "\n".join(rows) + "\n"


# ------------------------------------------------------------------ notes
FORMATS = """# Runtime formats the engine reads (engine team, Mathieu Roy; cooker must write exactly this)

General: little-endian. A string is u32 byte length + UTF-8 bytes. An asset id is the first 8 bytes of the SHA-256
of the cooked file; in text (manifests) it is written as 16 lowercase hex digits, in binary as those 8 raw bytes.
Platform byte: 0 = pc, 1 = handheld. Output path: out/<platform>/<source path> with the extension replaced
(.obj -> .msh, .png -> .tex, .mat -> .mtl, .level -> .lvl). out/<platform>/manifest.tsv lists path TAB id for every
cooked file, sorted by path.

## Mesh (.msh) from Wavefront OBJ
Reading: lines v x y z, vt u v, vn x y z, f with corners v, v/vt, v//vn or v/vt/vn (1-based; negative = relative
to the end of the list so far). Other lines and anything after # are ignored. Numbers are parsed to float32
(nearest). Faces with more than three corners are fanned: (c0, ci, ci+1). A vertex is one distinct corner triplet
(v, vt, vn indices) in order of first appearance over the faces in file order; a missing vt gives uv (0, 0), a
missing vn the normal (0, 0, 0).
Layout: "MSH1", u8 platform, u8 index size (2 when vertex count <= 65535, else 4), u16 0, u32 vertex count,
u32 index count, f32 min x y z, f32 max x y z (over the vertices' positions), vertices, indices (u16 or u32).
- pc vertex (32 bytes): f32 position x y z, f32 normal x y z, f32 u v.
- handheld vertex (18 bytes): u16 quantised position x y z, i8 normal x y z, u8 0, f32 u v.
  q = floor((p - min) / (max - min) * 65535.0 + 0.5) per axis in double (0 when max == min);
  n8 = clamp(floor(n * 127.0 + 0.5), -127, 127) in double.

## Texture (.tex) from PNG
Only 8-bit RGB or RGBA, non-interlaced; RGB gets alpha 255. Width and height must be powers of two; anything else
is an error naming the file. Mip chain from the source down to 1 x 1: next size max(1, w/2) x max(1, h/2); each
texel is the average of its 2 x 2 block (2 x 1 or 1 x 2 once a side is 1), per channel, (sum + n/2) / n in integers.
Layout: "TEX1", u8 platform, u8 mip count, u16 0, u32 width, u32 height (of the first stored mip), then the mips,
largest first, RGBA8 rows top to bottom. handheld stores the chain from the second level on (half size).
"""

FORMATS_2 = """# Runtime formats, part 2: materials and levels (engine team, Mathieu Roy)

## Material (.mtl) from .mat
.mat is key = value lines (# comments). shader = <name> is required. A value ending in .png is a texture slot
(path relative to the content root); any other key is a parameter of 1 to 4 numbers (float32).
Layout: "MAT1", u8 platform, u8 texture count, u8 parameter count, u8 0, string shader,
texture slots sorted by slot name: string slot + 8-byte id of the cooked texture (same platform),
parameters sorted by name: string name + 4 x f32 (missing values 0).

## Level (.lvl) from .level
key = value lines: name = <text>, then instance = <mesh.obj> <material.mat> x y z yaw_deg scale, in order.
Layout: "LVL1", u8 platform, 3 x u8 0, string name, u32 instance count, per instance: 8-byte mesh id, 8-byte material
id, 12 x f32 matrix 3 x 4 row-major: r = yaw_deg * 3.14159265358979323846 / 180 in double, c = cos r, s = sin r,
rows [c*scale, 0, s*scale, x], [0, scale, 0, y], [-s*scale, 0, c*scale, z], each product in double, then float32.

## Platforms
Every asset is cooked for pc and handheld (cookhouse.ini lists them).
"""

LOD_NOTE = """# Auto LOD (request from Geneviève, lead artist, 3 Feb 2026)

For every mesh also cook a first LOD next to it: <name>.lod1.msh, same format and platform rules.
Vertex clustering on a 16 x 16 x 16 grid over the mesh's bounding box: cell = min(15, floor((p - min) / (max - min)
* 16)) per axis (0 when max == min). Each cell's representative is its first vertex in the cooked vertex order;
every triangle is mapped to representatives and dropped if two corners coincide; the LOD's vertices are the
representatives in order of first appearance in the surviving triangles. A mesh with no surviving triangle has no
LOD. LODs are listed in the manifest like any cooked file.
"""

CACHE_V1 = """# Shared cook cache, entry format v1 (Mathieu Roy, for the team drive)

The cache is a folder (the team drive; --cache DIR). One file per cooked result:
  DIR/<key[0:2]>/<key>.ckh   where key = SHA-256 hex of this UTF-8 text:
    cookhouse-key v1\\n
    kind=<mesh|lod|texture|material|level|strings>\\n
    platform=<pc|handheld>\\n
    source=<SHA-256 hex of the source file's bytes>\\n
    dep=<16-hex id>\\n        one line per dependency id, in the order they appear in the cooked file
    locale=<locale>\\n        string tables only
Entry: "CKH1", u32 payload length, payload (the cooked file), 32-byte SHA-256 of the payload.
A cook looks the key up first; on a hit it writes the payload as the output without cooking. Several people and
machines share the folder.
"""

STRINGS_NOTE = """# String tables (localisation, Montreal; for the cooker)

strings/*.tsv: UTF-8, tab separated, header row key, en, fr-CA (more locales may follow as columns).
Cook one file per locale: out/<platform>/strings/<name>.<locale>.str
Layout: "STR1", u8 platform, u8 0, u16 0, string locale, u32 count, entries sorted by key bytes: string key,
string value (the text as written; the engine resolves placeholders at run time).

Placeholders: {name} or {n, plural, one {...} other {...}} (# inside a form is the number). The en and fr-CA texts of
one key must use the same placeholder names; a mismatch must be reported (key and the names that differ) and must
fail the cook unless --allow-mismatch.

Plural forms (as the engine picks them): en uses "one" for 1 and "other" for everything else; French uses "one" for
0 and 1 ("0 vie restante"), "other" from 2.

Since 2023 the Charter of the French language requires our games sold in Québec to ship complete French; QA from
the Office's checklist reads every fr-CA string, so the preview must show exactly what the engine will show.
"""

TYPO_FR = """# French typography for cooked strings (loc team Montreal + the publisher's style sheet, March 2026)

The European publisher wants fr-FR as well. The two French locales do NOT follow the same rules:

fr-FR (publisher's style sheet)
- narrow no-break space U+202F before ; ! ?   and U+00A0 (no-break space) before :
- « and » with U+202F inside: « Bonjour »

fr-CA (Office québécois de la langue française usage, our loc team)
- U+00A0 before :   and NO space before ; ! ?  (remove a space a translator typed)
- « and » with U+00A0 inside

Both
- Any space the translator typed before the mark (U+0020, U+00A0, U+202F) is replaced by the right one (or removed).
- A run of marks (?! or !!!) gets the space before the first mark only; a mark at the start of a text gets none.
- A colon between two digits (10:30) is left alone.
- Text inside {...} placeholders (any depth) and inside <tags> is never touched; the marks around them are.
- en is never changed.
Apply at cook time to the cooked string tables; the preview shows the cooked text.

Sorted lists (the codex menu, keys codex.*): cooked as <name>.<locale>.idx, the keys in the order of their values:
- primary: letters compared without accents and case; œ = oe, æ = ae; spaces, hyphens and apostrophes ignored;
- then accents: none < acute < grave < circumflex < diaeresis < cedilla < any other, letter by letter -
  fr-FR and en from the start of the word, fr-CA from the END of the word (côte before coté);
- then case: lowercase before uppercase, letter by letter; last, the text's code points.
"""

CACHE_V2 = """# Cache entries v2 (Mathieu Roy, April 2026)

Why: we want to see what an entry is (cookhouse cache explain), and the Québec City office still runs the older
cookhouse for two more months on the same team drive.

- New entries are written as DIR/v2/<key[0:2]>/<key>.ckh2 (same key as v1):
  "CKH2", u16 header length, header (UTF-8 lines: kind=, platform=, source=, dep= lines, locale=, tool=cookhouse
  <version>), u32 payload length, payload, 32-byte SHA-256 of header + payload.
- v1 entries (DIR/<key[0:2]>/<key>.ckh) are still read on lookup (after v2) and never rewritten or deleted: the
  older cookhouse keeps using them.
- An entry whose magic is neither CKH1 nor CKH2 (someone's experimental branch wrote CKH3) is a miss: leave the file
  alone, cook, write the v2 entry, and warn once per run.
- A corrupt entry of either version is a miss as well (as in the v1 verification).
"""

TORN_REPORT = """From: Sophie (gameplay), 12 Mar 2026
Subject: engine crash loading quai_03 after a cook

My laptop died in the middle of a cook yesterday. Today the engine crashes loading quai_03 on pc. Mathieu found a
half-written file in the team cache (crate_long's entry, 2 KB instead of 600) that the next cook served as a hit.
Everyone's cooks now copy the broken file out of the cache. Can the cooker never leave a half-written entry, and
never trust one it finds?
"""

EXPORTER_REPORT = """From: Geneviève (art), 20 May 2026
Subject: new Blender exporter files don't cook

We moved to the Blender 4 exporter. Files in exporter/ don't cook or come out wrong: they have CRLF line endings,
negative (relative) indices, quads and five-sided faces, vt lines with a third number, l (line) records, o/s/usemtl
lines and comments at the end of lines. Some faces have no texture coordinates (v//vn). Same meshes as before, the
cooked result should be the same as the format note says.
"""


def main():
    T.mkdir(parents=True, exist_ok=True)
    files = build_content()
    truth = {}
    raw = {p: (v if isinstance(v, bytes) else v.encode("utf-8")) for p, v in files.items()}
    for p, b in raw.items():
        w(f"content/{p}", b)
    w("content/cookhouse.ini", "[project]\nname = Brume\nplatforms = pc\n")
    w("notes/formats_mesh_texture.md", FORMATS)
    w("notes/formats_material_level.md", FORMATS_2)
    w("notes/cache_v1.md", CACHE_V1)
    w("notes/auto_lod.md", LOD_NOTE)
    w("notes/strings.md", STRINGS_NOTE)
    w("notes/typographie_fr.md", TYPO_FR)
    w("notes/cache_v2.md", CACHE_V2)
    w("notes/sophie_2026-03-12.txt", TORN_REPORT)
    w("notes/genevieve_2026-05-20.txt", EXPORTER_REPORT)
    w("notes/genevieve_2026-04-28.txt", """From: Geneviève (art), 28 Apr 2026
Subject: auto LODs

The auto LODs have to go. Since we author LOD meshes by hand in Blender now, the cooker's LOD1 files are unused,
they break silhouettes on the rocks when someone forgets to override them, and they double the mesh cook time and
the size of the team cache. Please remove the feature: no .lod1.msh files, no option, no cache entries for them.
""")
    meshes_textures = {p: v for p, v in raw.items() if p.endswith((".obj", ".png"))}
    # s1: meshes and textures, pc
    s1 = cook_all({p: (files[p]) for p in files if p.endswith((".obj", ".png"))}, ["pc"])
    w("manifest_s1_pc.csv", manifest_csv(s1["pc"]), T)
    v_terr, i_terr = mesh_arrays(files["meshes/quai_terrain.obj"])
    truth["terrain"] = {"vertices": len(v_terr), "indices": len(i_terr), "index_size": 4 if len(v_terr) > 65535 else 2}
    assert len(v_terr) > 65535
    inspect = {}
    for p in ("meshes/crate.obj", "meshes/barrel.obj", "meshes/quai_terrain.obj", "meshes/rock_01.obj"):
        v, i = mesh_arrays(files[p])
        mn = [min(q[0][k] for q in v) for k in range(3)]
        mx = [max(q[0][k] for q in v) for k in range(3)]
        inspect[p] = {"vertices": len(v), "indices": len(i), "min": mn, "max": mx}
    truth["inspect"] = inspect
    w("inspect_meshes.csv", "path,vertices,indices,min_x,min_y,min_z,max_x,max_y,max_z\n" + "".join(
        f"{p[:-4]}.msh,{d['vertices']},{d['indices']}," + ",".join(f"{x:.4f}" for x in d["min"] + d["max"]) + "\n"
        for p, d in inspect.items()), T)
    # s2: everything, both platforms, with LOD
    full = cook_all(files, ["pc", "handheld"], lod=True)
    full_nolod = cook_all(files, ["pc", "handheld"], lod=False)
    for pf in ("pc", "handheld"):
        w(f"manifest_s2_{pf}.csv", manifest_csv(full_nolod[pf], {"mesh", "texture", "material", "level"}), T)
        w(f"manifest_lod_{pf}.csv", manifest_csv(full[pf], {"lod"}), T)
    w("manifest_lod_none.csv", "path,id\n", T)
    truth["lod_count"] = sum(1 for v in full["pc"].values() if v[2] == "lod")
    truth["counts"] = {k: sum(1 for v in full_nolod["pc"].values() if v[2] == k) for k in ("mesh", "texture", "material", "level")}
    # s3: edits
    def users_of(mat):
        return sorted(p for p in files if p.endswith(".level") and f"materials/{mat}.mat" in files[p])
    edits = {}
    crate_v2 = files["materials/crate.mat"].replace("roughness = 0.65", "roughness = 0.55")
    crate_ws = "# crate material, reviewed by Olivier\n" + files["materials/crate.mat"].replace("shader = lit_opaque", "shader   =   lit_opaque   # PBR")
    w("edits/crate_v2.mat", crate_v2)
    w("edits/crate_commentaire.mat", crate_ws)
    rust_px = tex_pixels("decal", 64, 64, 999)
    TEXTURES["edits/rust_v2.png"] = (64, 64, rust_px)
    w("edits/rust_v2.png", png(64, 64, rust_px, True))
    ed1 = dict(files); ed1["materials/crate.mat"] = crate_v2
    c1 = cook_all(ed1, ["pc"])
    w("manifest_edit_crate_pc.csv", manifest_csv(c1["pc"], {"mesh", "texture", "material", "level"}), T)
    ed2 = dict(files); ed2["materials/crate.mat"] = crate_ws
    c2 = cook_all(ed2, ["pc"])
    assert manifest_csv(c2["pc"]) == manifest_csv(full_nolod["pc"])
    TEXTURES["textures/rust.png"], orig_rust = (64, 64, rust_px), TEXTURES["textures/rust.png"]
    ed3 = dict(files); ed3["textures/rust.png"] = png(64, 64, rust_px, True)
    c3 = cook_all(ed3, ["pc"])
    w("manifest_edit_rust_pc.csv", manifest_csv(c3["pc"], {"mesh", "texture", "material", "level"}), T)
    TEXTURES["textures/rust.png"] = orig_rust
    rust_mats = sorted(p for p in files if p.endswith(".mat") and "textures/rust.png" in files[p])
    rust_levels = sorted({l for m in rust_mats for l in users_of(m.split("/")[-1][:-4])})
    truth["edits"] = {"crate_v2": {"cooked": 1 + len(users_of("crate")), "levels": users_of("crate")},
                      "crate_comment": {"cooked": 1, "levels": []},
                      "rust_v2": {"cooked": 1 + len(rust_mats) + len(rust_levels), "materials": rust_mats, "levels": rust_levels},
                      "sources_total": len(files)}
    # s4: strings (the tree's table is clean; the loc team's January draft has placeholder mismatches)
    ui = STRINGS_UI
    w("content/strings/ui.tsv", ui)
    draft = (ui.replace("dialog.cold\tIt is {temp} degrees out there!\tIl fait {temp} degrés dehors !",
                        "dialog.cold\tIt is {temp} degrees out there!\tIl fait {temperature} degrés dehors !")
               .replace("Appuie sur {key} pour la déposer.", "Appuie sur {button} pour la déposer.")
               .replace("Impossible de sauvegarder ({reason}).", "Impossible de sauvegarder ({raison})."))
    assert draft != ui
    w("loc_drop_2026-01/ui.tsv", draft)
    head, rows = parse_tsv(draft)
    mism = sorted(r["key"] for r in rows if placeholders(r["en"]) != placeholders(r["fr-CA"]))
    assert len(mism) == 3, mism
    truth["placeholder_mismatch"] = mism
    w("placeholder_mismatch.csv", "key\n" + "".join(f"{k}\n" for k in mism), T)
    head, rows = parse_tsv(ui)
    assert not [r for r in rows if placeholders(r["en"]) != placeholders(r["fr-CA"])]
    st = cook_all({}, ["pc"], strings={"strings/ui.tsv": ui})
    st_t = cook_all({}, ["pc"], strings={"strings/ui.tsv": ui}, typography=True)
    w("manifest_strings_pc.csv", manifest_csv(st["pc"]), T)
    w("manifest_strings_typo_pc.csv", manifest_csv(st_t["pc"]), T)
    prev = []
    for key, n in (("hud.lives", 0), ("hud.lives", 1), ("hud.lives", 2), ("hud.crates", 0), ("hud.crates", 1), ("hud.crates", 5)):
        r = [x for x in rows if x["key"] == key][0]
        for loc in ("en", "fr-CA"):
            prev.append((key, loc, n, plural_pick(r[loc], n, loc)))
    w("plural_preview.csv", "key,locale,n,text\n" + "".join(f"{k},{l},{n},{t}\n" for k, l, n, t in prev), T)
    truth["plural"] = prev
    # s8: the loc drop with fr-FR, typography and the codex
    w("loc_drop_2026-03/ui.tsv", LOC_DROP)
    head8, rows8 = parse_tsv(LOC_DROP)
    typo_rows = []
    for r in rows8:
        if r["key"].startswith("typo."):
            for loc in ("en", "fr-CA", "fr-FR"):
                typo_rows.append((r["key"], loc, typo(r[loc], loc)))
    esc = lambda t: t.replace(NBSP, "<NBSP>").replace(NNBSP, "<NNBSP>")
    w("typography.tsv", "key\tlocale\ttext\n" + "".join(f"{k}\t{l}\t{esc(t)}\n" for k, l, t in typo_rows), T)
    truth["typography"] = [(k, l, esc(t)) for k, l, t in typo_rows]
    orders = {}
    for loc in ("en", "fr-CA", "fr-FR"):
        cod = [(r["key"], r[loc]) for r in rows8 if r["key"].startswith("codex.")]
        cod.sort(key=lambda kv: coll_key(kv[1], loc))
        orders[loc] = [v for _, v in cod]
        w(f"codex_{loc}.txt", "\n".join(v for _, v in cod) + "\n", T)
    assert orders["fr-CA"] != orders["fr-FR"]
    assert orders["fr-CA"].index("côte") < orders["fr-CA"].index("coté")
    assert orders["fr-FR"].index("coté") < orders["fr-FR"].index("côte")
    truth["codex"] = orders
    # s6: torn cache (v1 entries for the pc cook of s2 content, without LODs)
    def cache_tree(cooked, base, skip=()):
        for p, (i, b, kind, key) in cooked.items():
            if kind in skip:
                continue
            w(f"{base}/{key[:2]}/{key}.ckh", cache_entry(b), C)
    pc = full_nolod["pc"]
    cache_tree(pc, "cache_torn")
    torn = pc["materials/crate_long.mtl"]
    w(f"cache_torn/{torn[3][:2]}/{torn[3]}.ckh", cache_entry(torn[1])[: len(torn[1]) // 2], C)
    bad = pc["textures/bollard.tex"]
    ent = bytearray(cache_entry(bad[1])); ent[40] ^= 0xFF
    w(f"cache_torn/{bad[3][:2]}/{bad[3]}.ckh", bytes(ent), C)
    truth["torn"] = {"truncated": "materials/crate_long.mtl", "bad_checksum": "textures/bollard.tex", "entries": len(pc),
                     "files": sorted([f"{torn[3]}.ckh", f"{bad[3]}.ckh"])}
    w("corrupt_entries.csv", "entry\n" + "".join(f"{x}\n" for x in truth["torn"]["files"]), T)
    # s9: a v1 cache from the Québec City office (every pc mesh, texture, material and level) + one CKH3 entry
    cache_tree(pc, "cache_v1_quebec")
    x3 = pc["meshes/barrel.msh"]
    w(f"cache_v1_quebec/{x3[3][:2]}/{x3[3]}.ckh", b"CKH3" + struct.pack("<I", len(x3[1])) + x3[1] + bytes(32), C)
    truth["cache_v1"] = {"entries": len(pc), "ckh3": "meshes/barrel.msh", "expected_cooked": 1 + 2}
    # s10: exporter files (same meshes, Blender-4 style)
    exp = {}
    for name in ("crate", "barrel", "rock_03"):
        exp[name] = blender_style(files[f"meshes/{name}.obj"], name)
        w(f"exporter/{name}.obj", exp[name])
        assert cook_mesh(exp[name], "pc") == cook_mesh(files[f"meshes/{name}.obj"], "pc")
    nouv = blender_style(files["meshes/barrel.obj"], "barrel_novt", drop_vt=True)
    w("exporter/barrel_novt.obj", nouv)
    rows_e = ["path,id"]
    for name in sorted(list(exp) + ["barrel_novt"]):
        b = cook_mesh(exp[name] if name in exp else nouv, "pc")
        rows_e.append(f"exporter/{name}.msh,{rid(b)}")
    w("manifest_exporter_pc.csv", "\n".join(rows_e) + "\n", T)
    # check-only: broken inputs
    w("bad/content/textures/odd_size.png", png(100, 60, [[90, 90, 90] * 100 for _ in range(60)], False), C)
    w("bad/content/textures/gray.png", b"\x89PNG\r\n\x1a\n" + b"\x00" * 20, C)
    w("bad/content/meshes/broken.obj", "v 0 0 0\nv 1 0 0\nf 1/1/1 2/1/1 7/1/1\n", C)
    w("cookhouse.json", json.dumps(truth, ensure_ascii=False, indent=1, sort_keys=True) + "\n", T)


def blender_style(text, name, drop_vt=False):
    """the same mesh written like the Blender 4 exporter: CRLF, negative indices, comments, o/s/usemtl, l records,
    vt with a third number, quads kept as written."""
    lines = [l for l in text.split("\n") if l]
    v = [l for l in lines if l.startswith("v ")]
    vt = [l for l in lines if l.startswith("vt ")]
    vn = [l for l in lines if l.startswith("vn ")]
    fs = [l for l in lines if l.startswith("f ")]
    out = ["# Blender 4.1.1", f"mtllib {name}.mtl", f"o {name}"]
    nv = nt = nn = 0
    out += [l + "  # pos" if k == 0 else l for k, l in enumerate(v)]
    nv = len(v)
    out += [l + " 0.0000" for l in vt]
    nt = len(vt)
    out += vn
    nn = len(vn)
    out += ["s 0", "usemtl Material.001"]
    for f in fs:
        corners = []
        for c in f.split()[1:]:
            a, b, cc = c.split("/")
            if drop_vt:
                corners.append(f"{int(a) - nv - 1}//{int(cc) - nn - 1}")
            else:
                corners.append(f"{int(a) - nv - 1}/{int(b) - nt - 1}/{int(cc) - nn - 1}")
        out.append("f " + " ".join(corners))
    out.append("l 1 2")
    return "\r\n".join(out) + "\r\n"


STRINGS_UI = "\n".join([
    "key\ten\tfr-CA",
    "menu.play\tPlay\tJouer",
    "menu.options\tOptions\tOptions",
    "menu.quit\tQuit game\tQuitter la partie",
    "hud.lives\t{n, plural, one {# life left} other {# lives left}}\t{n, plural, one {# vie restante} other {# vies restantes}}",
    "hud.crates\t{n, plural, one {# crate delivered} other {# crates delivered}}\t{n, plural, one {# caisse livrée} other {# caisses livrées}}",
    "hud.time\tTime: {time}\tTemps : {time}",
    "dialog.foreman\tThe ship leaves at {hour}. Move it!\tLe navire part à {hour}. Grouille !",
    "dialog.harbour\tWelcome to the Port of Québec, {player}.\tBienvenue au port de Québec, {player}.",
    "dialog.cold\tIt is {temp} degrees out there!\tIl fait {temp} degrés dehors !",
    "tutorial.pick\tPress {key} to pick up a crate.\tAppuie sur {key} pour ramasser une caisse.",
    "tutorial.drop\tPress {key} to drop it.\tAppuie sur {key} pour la déposer.",
    "shop.price\tPrice: {amount} $\tPrix : {amount} $",
    "save.done\tGame saved.\tPartie sauvegardée.",
    "save.fail\tCould not save ({reason}).\tImpossible de sauvegarder ({reason}).",
    "achv.first\tFirst delivery!\tPremière livraison !",
    "level.quai\tQuay 3\tQuai 3",
    "level.falaise\tThe Cliff\tLa falaise",
]) + "\n"

LOC_DROP = "\n".join([
    "key\ten\tfr-CA\tfr-FR",
    "typo.quit\tQuit?\tQuitter ?\tQuitter ?",
    "typo.time\tTime: {time}\tTemps : {time}\tTemps: {time}",
    "typo.clock\tLeaves at 10:30\tDépart à 10:30\tDépart à 10:30",
    "typo.really\tReally?!\tVraiment ?!\tVraiment?!",
    "typo.alarm\t<color=red>Danger!</color>\t<color=red>Danger !</color>\t<color=red>Danger!</color>",
    "typo.semi\tLeft; right\tGauche ; droite\tGauche; droite",
    "typo.quote\t\"Hello\"\t« Bonjour »\t«Bonjour»",
    "typo.start\t?\t?\t?",
    "typo.place\tCrates: {n, plural, one {# left!} other {# left!}}\tCaisses : {n, plural, one {# reste !} other {# restent !}}\tCaisses: {n, plural, one {# reste!} other {# restent!}}",
    "typo.wow\tWow!!!\tOuah !!!\tOuah!!!",
    "codex.01\tcote\tcote\tcote",
    "codex.02\tcôte\tcôte\tcôte",
    "codex.03\tcoté\tcoté\tcoté",
    "codex.04\tcôté\tcôté\tcôté",
    "codex.05\tpêche\tpêche\tpêche",
    "codex.06\tpéché\tpéché\tpéché",
    "codex.07\tpèche\tpèche\tpèche",
    "codex.08\tpeche\tpeche\tpeche",
    "codex.09\tŒuvre\tŒuvre\tŒuvre",
    "codex.10\toeuvre\toeuvre\toeuvre",
    "codex.11\tÉlan\tÉlan\tÉlan",
    "codex.12\télan\télan\télan",
    "codex.13\tEland\tEland\tEland",
    "codex.14\tbouée\tbouée\tbouée",
    "codex.15\tbouee\tbouee\tbouee",
    "codex.16\tgrue\tgrue\tgrue",
    "codex.17\tgrué\tgrué\tgrué",
    "codex.18\tquai-sud\tquai-sud\tquai-sud",
    "codex.19\tquais\tquais\tquais",
    "codex.20\tcap\tcap\tcap",
]) + "\n"


if __name__ == "__main__":
    main()
