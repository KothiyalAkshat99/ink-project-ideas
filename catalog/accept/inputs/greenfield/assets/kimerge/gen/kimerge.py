#!/usr/bin/env python3
"""kimerge, the reference: all commands of samples/docs. Standard library only. REF_STAGE=n: as after session n; REF_BUG: wrong on purpose."""
import copy
import json
import math
import os
import re
import sys
from decimal import ROUND_HALF_UP, Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "check_inputs", "tools"))
import km  # noqa: E402
from kc import Bad, Node, ident, plain, value  # noqa: E402
from km import POS, Doc, flat, loose, mk, natural, prop, q, ref, renumber, strict  # noqa: E402

BUG, STAGE = os.environ.get("REF_BUG", ""), int(os.environ.get("REF_STAGE", "10"))


class Stop(Exception):
    def __init__(s, msg, rc=2):
        s.msg, s.rc = msg, rc


# ---- the disk ----
steps = [0]


def step():
    steps[0] += 1
    if str(steps[0]) == os.environ.get("KIMERGE_LIGHT"):
        os._exit(99)


def write(path, text):
    data = text.encode()
    if BUG == "straight":
        step()
        with open(path, "wb") as f:
            f.write(data[:len(data) // 2])
            f.flush()
            step()
            f.write(data[len(data) // 2:])
        return
    t = path + ".kimerge-new"
    step()
    with open(t, "wb") as f:
        f.write(data[:len(data) // 2])
        f.flush()
        step()
        f.write(data[len(data) // 2:])
        f.flush()
        os.fsync(f.fileno())
    step()
    os.replace(t, path)


def drop(path):
    if os.path.exists(path):
        step()
        os.remove(path)


# ---- reading ----
def raw(path):
    try:
        with open(path, "rb") as f:
            b = f.read()
    except OSError:
        raise Stop(f"{path}: cannot be read")
    try:
        s = b.decode("utf-8")
    except UnicodeDecodeError:
        raise Stop(f"{path}: not UTF-8")
    return s[1:] if s[:1] == "﻿" else s


def load(path, as8=False):
    s = raw(path)
    try:
        d = Doc(s)
        if BUG != "trusting":
            strict(s, d)
    except (Bad, RecursionError) as e:
        raise Stop(f"{path}: {e}")
    if STAGE < 7 and d.version > 20230121:
        raise Stop(f"{path}: version {d.version}: too new")
    d.pre = ""
    return to8(d) if as8 else d


# ---- 7 and 8 ----
def new_id(*a):
    import hashlib
    h = hashlib.sha256("|".join(map(str, a)).encode()).hexdigest()
    return f"{h[:8]}-{h[8:12]}-4{h[13:16]}-a{h[17:20]}-{h[20:32]}"


def extra8(name, val, ident_):
    return mk(f'(property {q(name)} {q(val)} (at 0 0 0) (layer "F.Fab") (hide yes)\n      (uuid "{new_id(ident_, name)}")\n      (effects (font (size 1 1) (thickness 0.15)))\n    )')


def to8(d):
    if d.version in (20240108, 20231120):
        return d
    board = d.kind == "board"

    def walk(n, up):
        out = []
        for j, (w, x) in enumerate(n.items):
            if isinstance(x, str):
                if j and x in ("hide", "locked") and n.head not in ("layer",):
                    x = mk(f"({x} yes)")
                elif up == "pcbplotparams" or n.head == "pcbplotparams" or (up == "setup"):
                    x = {"true": "yes", "false": "no"}.get(x, x)
                out.append((w, x))
                continue
            if x.head == "version":
                x = mk(f"(version {20240108 if board else 20231120})")
            elif x.head == "generator":
                out.append((w, mk(f'(generator "{x.atoms()[0]}")')))
                w, x = " ", mk('(generator_version "8.0")')
            elif x.head == "tstamp" or x.head == "uuid":
                x = mk(f'(uuid "{x.atoms()[0]}")')
            elif x.head == "fp_text" and x.atoms()[0] in ("reference", "value"):
                y = walk(x, n.head)
                y.items[0] = ("", "property")
                y.items[1] = (" ", q(x.atoms()[0].capitalize()))
                x = y
            elif board and n.head == "footprint" and x.head == "property":
                k, v = (x.atoms() + [""])[:2]
                x = mk(f"({k.lower()} {q(v)})") if k in ("Sheetfile", "Sheetname") else extra8(k, v, ident(n))
            else:
                x = walk(x, n.head if n.head != "setup" else "setup")
            out.append((w, x))
        r = Node(out, n.tail)
        if board and n.head == "footprint":
            have = {k.atoms()[0] for k in r.kids("property")}
            at = next((i for i, (_, k) in enumerate(r.items) if isinstance(k, Node) and k.head == "pad"), len(r.items))
            r.items[at:at] = [("\n    ", extra8(k, "", ident(n))) for k in km.ADDED8 if k not in have]
        if not board and n.head == "symbol" and up == "kicad_sch" and not n.kid("exclude_from_sim"):
            i = next((i for i, (_, k) in enumerate(r.items) if isinstance(k, Node) and k.head == "in_bom"), len(r.items))
            r.items.insert(i, (" ", mk("(exclude_from_sim no)")))
        return r
    r = copy.copy(d)
    r.root = walk(d.root, "")
    r.version = 20240108 if board else 20231120
    return r


def to7(d):
    if d.version in (20221018, 20230121):
        return d
    board = d.kind == "board"
    if not board:
        no = [ref(x) for x in sorted(d.root.kids("symbol"), key=lambda x: natural(ref(x))) if x.get("exclude_from_sim") == "yes"]
        if no:
            raise Stop("\n".join(f"{r}: exclude_from_sim" for r in no), 1)

    def walk(n, up):
        out = []
        for w, x in n.items:
            if isinstance(x, str):
                if n.head == "pcbplotparams" or up in ("setup", "pcbplotparams"):
                    x = {"yes": "true", "no": "false"}.get(x, x) if n.head in PLOT else x
                out.append((w, x))
                continue
            if x.head == "version":
                x = mk(f"(version {20221018 if board else 20230121})")
            elif x.head == "generator":
                x = mk(f"(generator {x.atoms()[0]})")
            elif x.head in ("generator_version", "exclude_from_sim"):
                continue
            elif x.head in ("hide", "locked") and len(x.items) == 2:
                if x.atoms()[0] != "yes":
                    continue
                x = x.head
            elif x.head == "uuid":
                x = mk(f"({'tstamp' if board else 'uuid'} {x.atoms()[0]})")
            elif board and n.head == "footprint" and x.head in ("sheetname", "sheetfile"):
                x = mk(f"(property {q(x.head.capitalize())} {q(x.atoms()[0])})")
            elif board and n.head == "footprint" and x.head == "property":
                k, v = (x.atoms() + [""])[:2]
                if k in ("Reference", "Value"):
                    y = walk(x, n.head)
                    y.items[0], y.items[1] = ("", "fp_text"), (" ", k.lower())
                    x = y
                elif k in km.ADDED8 and not v:
                    continue
                else:
                    x = mk(f"(property {q(k)} {q(v)})")
            else:
                x = walk(x, n.head)
            out.append((w, x))
        return Node(out, n.tail)
    r = copy.copy(d)
    r.root = walk(d.root, "")
    r.version = 20221018 if board else 20230121
    return r


PLOT = {"usegerberextensions", "usegerberattributes", "creategerberjobfile", "hpglpenoverlay", "mirror", "plotreference", "plotvalue"}


# ---- show ----
def num(x, places=4):
    v = Decimal(str(x)).quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP)
    s = f"{v:f}"
    s = s.rstrip("0").rstrip(".") if "." in s else s
    return "0" if s in ("-0", "") else s


def xy(n):
    a = [float(v) for v in n.kid("at").atoms() if v != "unlocked"]
    return a[0], a[1], (a[2] if len(a) > 2 else 0.0)


def feet(d):
    return sorted(d.root.kids("footprint"), key=lambda x: (natural(ref(x)), ident(x)))


def val(n, name="Value"):
    k = prop(n, name)
    return k.atoms()[1] if k and len(k.atoms()) > 1 else ""


def lib(s):
    return s.split(":")[-1]


def side(n):
    return "back" if n.get("layer") == "B.Cu" else "front"


def netof(p):
    return p.kid("net").atoms()[0] if p.kid("net") else ""


def title(d):
    t = d.root.kid("title_block")
    return (t.get("title", "") if t else "", t.get("rev", "") if t else "")


def show(d, how):
    t, r = title(d)
    head = f"{d.kind} {t} rev {r}\n"
    if d.kind == "schematic":
        if how:
            raise Stop("only for boards")
        s = head
        for x in sorted(d.root.kids("symbol"), key=lambda x: (natural(ref(x)), ident(x))):
            a = xy(x)
            s += f"{ref(x)} | {val(x)} | {x.get('lib_id', '')} | {lib(val(x, 'Footprint'))} | {num(a[0])},{num(a[1])} | {num(a[2])}\n"
        return s
    if how == "--nets":
        s = ""
        for n in sorted(d.nets, key=lambda n: n.encode()):
            if not n:
                continue
            pads = sum(1 for f in d.root.kids("footprint") for p in f.kids("pad") if netof(p) == n)
            segs = [x for x in d.root.kids("segment") if netof(x) == n]
            ln = sum(math.dist([float(v) for v in x.kid("start").atoms()], [float(v) for v in x.kid("end").atoms()]) for x in segs)
            z = [" ".join((x.kid("layer") or x.kid("layers")).atoms()) for x in d.root.kids("zone") if netof(x) == n]
            s += f"{n} | {pads} pads | {len(segs)} tracks {num(ln, 2)} mm | {sum(1 for x in d.root.kids('via') if netof(x) == n)} vias" + (f" | zone {' '.join(z)}" if z else "") + "\n"
        return s
    if how == "--map":
        x0, y0, x1, y1 = box(d)
        c = (x1 - x0) / 78
        rows = math.ceil(round((y1 - y0) / (2 * c), 6))
        g = [[" "] * 78 for _ in range(rows)]
        for f in feet(d):
            x, y, _ = xy(f)
            i, j = math.floor(round((x - x0) / c, 6)), math.floor(round((y - y0) / (2 * c), 6))
            for k, ch in enumerate(ref(f).upper() if side(f) == "front" else ref(f).lower()):
                if 0 <= j < rows and 0 <= i + k < 78 and g[j][i + k] == " ":
                    g[j][i + k] = ch
        e = "+" + "-" * 78 + "+\n"
        return e + "".join("|" + "".join(r) + "|\n" for r in g) + e
    s = head
    for f in feet(d):
        a = xy(f)
        pads = " ".join(f"{p.atoms()[0]}={netof(p)}" for p in f.kids("pad"))
        s += f"{ref(f)} | {val(f)} | {lib(f.atoms()[0])} | {side(f)} | {num(a[0])},{num(a[1])} | {num(a[2])} | {pads}\n"
    return s


def box(d):
    p = [[float(v) for v in x.kid(k).atoms()] for x in d.root.kids("gr_line") if x.get("layer") == "Edge.Cuts" for k in ("start", "end")]
    if not p:
        raise Stop("no outline")
    return min(x for x, _ in p), min(y for _, y in p), max(x for x, _ in p), max(y for _, y in p)


# ---- take ----
def turn(x, y, a):
    t = math.radians(a)
    return x * math.cos(t) + y * math.sin(t), -x * math.sin(t) + y * math.cos(t)


def padpos(f, p):
    X, Y, a = xy(f)
    x, y, _ = xy(p)
    u, v = turn(x, y, a)
    return X + u, Y + v


def layers(n):
    k = n.kid("layers") or n.kid("layer")
    s = set(k.atoms()) if k else set()
    if "*.Cu" in s or n.head == "via":
        s |= {"F.Cu", "B.Cu"}
    return s & {"F.Cu", "B.Cu"}


def ends(n):
    if n.head == "via":
        a = xy(n)
        return [(a[0], a[1])]
    return [tuple(float(v) for v in n.kid(k).atoms()) for k in ("start", "end")]


def take(frm, mine, refs, tracks, at, names, out):
    A, B = load(frm), load(mine)
    if A.version != B.version:
        A, B = to8(A), to8(B)
    src = {ref(x): x for x in A.root.kids("footprint")}
    for r in refs:
        if r not in src:
            raise Stop(f"no {r}", 1)
    got = [src[r] for r in refs]
    ids = {ident(x) for x in got}
    old = {ident(x): x for x in B.root.kids()}
    for r, x in zip(names or refs, got):
        if any(ref(y) == r and (names or ident(y) != ident(x)) for y in B.root.kids("footprint")):
            raise Stop(f"{r} is there already", 1)
    pieces = []
    if tracks:
        near = lambda p, r: abs(p[0] - r[0]) <= .0011 and abs(p[1] - r[1]) <= .0011
        mine_, other = [], []
        for f in A.root.kids("footprint"):
            for p in f.kids("pad"):
                (mine_ if ident(f) in ids else other).append((padpos(f, p), layers(p)))
        rest = [x for x in A.root.kids() if x.head in ("segment", "arc", "via")]
        rest = [x for x in rest if not any(near(e, p) and l & layers(x) for e in ends(x) for p, l in other)]
        front = mine_
        while front:
            hit = [x for x in rest if any(near(e, p) and l & layers(x) for e in ends(x) for p, l in front)]
            rest = [x for x in rest if x not in hit]
            pieces += hit
            front = [(e, layers(x)) for x in hit for e in ends(x)]
        order = [id(x) for x in A.root.kids()]
        pieces.sort(key=lambda x: order.index(id(x)))
    got, pieces = copy.deepcopy(got), copy.deepcopy(pieces)
    if at:
        x, y, _ = xy(got[0])
        dx, dy = at[0] - x, at[1] - y
        for n in got + pieces:
            shift(n, dx, dy)
    if names:
        def fresh(n):
            for k in n.kids():
                if k.head in ("tstamp", "uuid"):
                    i = new_id(k.atoms()[0], names[0])
                    k.items[1] = (" ", q(i) if k.items[1][1][0] == '"' else i)
                else:
                    fresh(k)
        for n, r in zip(got, names):
            fresh(n)
            n.items = [(w, x) for w, x in n.items if not (isinstance(x, Node) and x.head == "path")]
            k = prop(n, "Reference")
            idx = [i for i, (_, v) in enumerate(k.items) if isinstance(v, str)][2]
            k.items[idx] = (k.items[idx][0], q(r))
        for n in pieces:
            fresh(n)
    for n in got + pieces:
        for m in sorted(km.used(Node([("", "x"), ("", n)]))):
            if m not in B.nets:
                B.nets.append(m)
    if BUG == "numbers":
        for n in got + pieces:
            ren = {m: B.nets[A.nets.index(m)] if m in A.nets and A.nets.index(m) < len(B.nets) else m for m in A.nets}
            fake = copy.copy(A)
            fake.root = Node([("", "x"), ("", n)])

            def walk(z):
                for k in z.kids():
                    if k.head == "net" and z.head in km.NETTED:
                        k.items[1] = (" ", q(ren[k.atoms()[0]]))
                    else:
                        walk(k)
            walk(fake.root)
    for n in got + pieces:
        hit = next((i for i, (_, x) in enumerate(B.root.items) if isinstance(x, Node) and ident(x) and ident(x) == ident(n)), None)
        if hit is not None:
            B.root.items[hit] = (B.root.items[hit][0], n)
        else:
            heads = ("footprint",) if n.head == "footprint" else ("segment", "arc", "via", "footprint")
            last = max([i for i, (_, x) in enumerate(B.root.items) if isinstance(x, Node) and x.head in heads] or [len(B.root.items) - 1])
            B.root.items.insert(last + 1, ("\n\n  " if n.head == "footprint" else "\n  ", n))
    write(out, B.text())


def shift(n, dx, dy):
    """a thing of the board itself: its own place, for zones every point"""
    for k in n.kids():
        if k.head in ("at", "start", "end", "mid", "center") or k.head == "xy":
            a = k.atoms()
            k.items[1:3] = [(" ", num(float(a[0]) + dx)), (" ", num(float(a[1]) + dy))]
        elif k.head in ("polygon", "pts", "filled_polygon") and n.head != "footprint":
            shift(k, dx, dy)
        k._c = None
    n._c = None


# ---- merge ----
def rules():
    out = []
    if os.path.exists("kimerge.rules"):
        for ln in open("kimerge.rules", encoding="utf-8", errors="replace"):
            a = ln.split("#")[0].split()
            if len(a) >= 3 and a[0] == "prefer" and a[1] in ("ours", "theirs"):
                out.append((a[1], " ".join(a[2:])))
    return out


def ruled(c, rs):
    for who, part in rs:
        if c["what"] == part or c["what"].endswith(" / " + part):
            return who


def put(d, thing, what, text):
    """one part of one thing gets the value that stands in a conflict"""
    words = thing.split()
    if words[0] == "net":
        raise AssertionError
    top = d.root if words[0] == "file" else None
    path = [] if what == "all" else what.split(" / ")
    new = None if text == "-" else mk(f"(x {text})")
    if top is None:
        i = words[1]
        at = next((j for j, (_, x) in enumerate(d.root.items) if isinstance(x, Node) and ident(x) == i), None)
        if not path:
            if at is not None:
                d.root.items[at:at + 1] = [(d.root.items[at][0], x) for _, x in new.items[1:]] if new else []
            elif new:
                d.root.items.append(("\n  ", new.items[1][1]))
            return
        if at is None:
            return
        top = d.root.items[at][1]
    n, trail = top, [top]
    for k in path[:-1]:
        n = find(n, k)
        if n is None:
            return
        trail.append(n)
    key = path[-1]
    if key == "words":
        k = [i for i, (_, x) in enumerate(n.items) if isinstance(x, str)]
        n.items = [n.items[0]] + [(" ", x) for _, x in (new.items[1:] if new else [])] + [(w, x) for w, x in n.items if isinstance(x, Node)]
    else:
        hit = [i for i, (_, x) in enumerate(n.items) if isinstance(x, Node) and (x is find(n, key) or x.head == key and not ident(x))]
        w = n.items[hit[0]][0] if hit else "\n    "
        pos = hit[0] if hit else len(n.items)
        n.items = [z for i, z in enumerate(n.items) if i not in hit]
        n.items[pos:pos] = [(w, x) for _, x in (new.items[1:] if new else [])]
    for t in trail + [d.root]:
        t._c = None


def find(n, key):
    h, _, a = key.partition(" ")
    for x in n.kids(h):
        if not a and not ident(x) or a and (h == "property" and x.atoms()[0] == a or ident(x) == a or n.head == "lib_symbols" and x.atoms()[0] == a):
            return x
        if not a:
            return x


def decide(d, c, how):
    if c["thing"].startswith("net "):
        km.rename(d, *[x for x in (c["now"], c[how])]) if c["now"] != c[how] else None
        seen = []
        d.nets = [x for x in d.nets if not (x in seen or seen.append(x))]
        c["now"] = c[how]
    else:
        put(d, c["thing"], c["what"], c[how])
        if d.kind == "board":
            d.nets += sorted(x for x in km.used(d.root) if x not in d.nets)


SETTLED = "kimerge.settled"


def memory():
    out = {}
    if STAGE >= 8 and os.path.exists(SETTLED):
        for ln in open(SETTLED, encoding="utf-8"):
            try:
                a = json.loads(ln)
                out[tuple(a[:3]) + (tuple(sorted(a[3:5])),)] = a[5]
            except (ValueError, IndexError):
                pass
    return out


def key(c):
    t = " ".join(c["thing"].split()[:2]) if not c["thing"].startswith("net ") else c["thing"]
    return (t, c["what"], c["base"], tuple(sorted((c["ours"], c["theirs"]))))


def merge(a):
    stats = "--stats" in a
    a = [x for x in a if x != "--stats"]
    bp, op, tp = a[:3]
    path = a[3] if len(a) > 3 else op
    D = [load(p) for p in (bp, op, tp)]
    if len({d.kind for d in D}) > 1:
        raise Stop(f"{op}: not the same kind of file")
    if any(d.version >= 20231120 for d in D):
        D = [to8(d) for d in D]
    m = km.Merge(*D)
    if BUG == "quadratic":
        m.compared += sum(len(x.things()) ** 2 for x in D[:1])
    err = renumber(m) if STAGE >= 4 and BUG != "twins" else []
    rs, kept, byrule, again = rules(), [], 0, []
    mem = memory()
    for c in m.conf:
        c["now"] = c["ours"]
        w = ruled(c, rs)
        if w and 4 <= STAGE < 6:
            byrule += 1
            decide(m.out, c, w)
            continue
        if w:
            byrule += 1
        k = key(c)
        if k in mem:
            v = mem[k]
            how = next((h for h in ("ours", "theirs", "base") if c[h] == v), None)
            if how:
                decide(m.out, c, how)
                nm = (m.b.name(c["thing"].split()[-1]) or m.o.name(c["thing"].split()[-1]) or m.t.name(c["thing"].split()[-1])) if c["thing"] != "file" else ""
                t = c["thing"] if c["thing"].startswith("net ") or c["thing"] == "file" else nm or c["thing"]
                again.append(f"{t} {c['what']}: {v if c['what'] != 'all' else 'gone' if v == '-' else 'kept'} again")
                continue
        kept.append(c)
    if BUG == "lose" and kept:
        kept = kept[:-1]
    m.conf = kept
    err += again
    if byrule:
        err.append(f"{byrule} decided by rule" if STAGE < 6 else "kimerge.rules does not count any more")
    cf = (path if os.path.exists(path) else op) + ".conflicts"
    if BUG == "straight":
        write(op, m.out.text())
    if kept:                                              # OURS is the last one that changes
        write(cf, km.conflicts(m))
    else:
        drop(cf)
    if BUG != "straight":
        write(op, m.out.text())
    for e in err:
        print(e, file=sys.stderr)
    if kept:
        print(f"{os.path.basename(path)}: {len(kept)} conflicts" if len(kept) > 1 else f"{os.path.basename(path)}: 1 conflict", file=sys.stderr)
    if stats:
        print(f"compared={m.compared}", file=sys.stderr)
    return 1 if kept else 0


def readconf(f):
    cf = f + ".conflicts"
    if not os.path.exists(cf):
        raise Stop(f"{f}: no conflicts", 1)
    c = km.blocks(raw(cf))
    for x in c:
        x["what"] = x["part"]
        x["take"] = x.get("take", "").strip()
        if x["take"] not in ("ours", "theirs", "base"):
            x["take"] = ""
        x["now"] = x["ours"]
    return c


def settle(f, cs=None):
    d = load(f)
    cs = cs or readconf(f)
    left = sum(1 for c in cs if not c["take"])
    if left:
        raise Stop(f"{left} of {len(cs)} still open", 1)
    for c in cs:
        decide(d, c, c["take"])
    if STAGE >= 8:
        old = open(SETTLED, encoding="utf-8").read() if os.path.exists(SETTLED) else ""
        new = "".join(json.dumps([key(c)[0], c["what"], c["base"], c["ours"], c["theirs"], c[c["take"]]], ensure_ascii=False) + "\n" for c in cs)
        if not old.endswith(new):
            write(SETTLED, old + new)
    write(f, d.text())
    drop(f + ".conflicts")
    return 0


def recheck(a):
    D = [load(p) for p in a[:4]]
    if any(d.version >= 20231120 for d in D):
        D = [to8(d) for d in D]
    m = km.Merge(*D[:3])
    M = D[3]
    if not m.conf:
        print("nothing was decided")
        return 0
    th = M.things()
    for c in m.conf:
        w = c["thing"].split()
        if c["thing"].startswith("net "):
            b = km.carriers(D[0])
            now = {km.carriers(M).get(k) for k, v in b.items() if v == c["base"] and k in km.carriers(M)}
            got = now.pop() if len(now) == 1 else None
            r = next((h for h in ("ours", "theirs", "base") if c[h] == got), "something else" if now or got else "gone")
            print(f"{c['thing']} name: base {c['base']}, ours {c['ours']}, theirs {c['theirs']} -> {r}")
            continue
        i = w[-1]
        nm = (m.b.name(i) or m.o.name(i) or m.t.name(i) or c["thing"]) if c["thing"] != "file" else "file"
        n = M.root if c["thing"] == "file" else th.get(i)
        if c["what"] == "all":
            print(f"{nm} all: changed and deleted -> {'gone' if n is None else 'kept'}")
            continue
        got, gone = None, n is None
        path = c["what"].split(" / ")
        for k in path[:-1]:
            n = find(n, k) if n is not None else None
            gone = gone or n is None
        if not gone:
            k = path[-1]
            if k == "words":
                got = km.line([x for _, x in n.items[1:] if isinstance(x, str)] or None)
            else:
                x = [y for y in n.kids() if y is find(n, k) or y.head == k and not ident(y)]
                got = km.line(x or None)
        norm = lambda s: None if s == "-" else loose(mk(f"(x {s})"))
        r = "gone" if gone else next((h for h in ("ours", "theirs", "base") if norm(c[h]) == norm(got)), "something else")
        print(f"{nm} {c['what']}: base {c['base']}, ours {c['ours']}, theirs {c['theirs']} -> {r}")
    return 1


def pending(d):
    out = []
    for r, _, fs in os.walk(d):
        for f in fs:
            if f.endswith(".conflicts"):
                p = os.path.relpath(os.path.join(r, f[:-10]), d).replace(os.sep, "/")
                c = readconf(os.path.join(r, f[:-10]))
                k = sum(1 for x in c if not x["take"])
                if k:
                    out.append((p, k, len(c)))
    for p, k, n in sorted(out, key=lambda x: x[0].encode()):
        print(f"{p}: {k} of {n} open")
    return 1 if out else 0


# ---- diff ----
def plural(n, w):
    return f"{n} {w}{'' if n == 1 else 's'}"


def far(dx, dy):
    o = []
    if num(dx) != "0":
        o.append(f"{num(abs(dx))} mm {'right' if dx > 0 else 'left'}")
    if num(dy) != "0":
        o.append(f"{num(abs(dy))} mm {'down' if dy > 0 else 'up'}")
    return ", ".join(o)


def leaves(a, b, path=()):
    """paths of the parts in which two nodes differ"""
    many = {h for x in (a, b) for h in {k.head for k in x.kids() if not ident(k)} if sum(1 for k in x.kids(h) if not ident(k)) > 1 and h != "property"}
    ka, kb, out = km.keyed(a, many), km.keyed(b, many), []
    for k in list(ka) + [k for k in kb if k not in ka]:
        x, y = ka.get(k), kb.get(k)
        if loose(x) == loose(y) or k == "uuid" and path and path[-1].startswith("property"):
            continue
        if isinstance(x, Node) and isinstance(y, Node) and x.head == y.head and km.deep(x, path + (k,)):
            out += leaves(x, y, path + (k,))
        else:
            out.append(path + (k,))
    return out


def relative(f, flip):
    """a footprint on its own: no rotation, on the front"""
    f = copy.deepcopy(f)
    a = xy(f)[2]
    f.items = [(w, x) for w, x in f.items if not (isinstance(x, Node) and x.head == "property" and x.atoms()[0] in km.ADDED8 and x.atoms()[1:] == [""])]

    def walk(n, up):
        if n.head == "at" and up.head != "footprint":
            v = [float(z) for z in n.atoms() if z != "unlocked"]
            r = ((v[2] if len(v) > 2 else 0) - a) % 360 if BUG != "angles" else (v[2] if len(v) > 2 else 0)
            n.items = [n.items[0], (" ", num(v[0])), (" ", num(-v[1] if flip else v[1])), (" ", num(r))]
        elif flip and n.head in POS and n.head != "at":
            v = n.atoms()
            n.items = [n.items[0], (" ", v[0]), (" ", num(-float(v[1])))]
        elif flip and n.head in ("layer", "layers"):
            n.items = [(w, re.sub(r'^"B\.', '"F.', x)) for w, x in n.items]
        elif flip and n.head == "justify":
            n.items = [(w, x) for w, x in n.items if x != "mirror"]
        for k in n.kids():
            walk(k, n)
        n.items = [(w, x) for w, x in n.items if not (isinstance(x, Node) and x.head == "justify" and len(x.items) == 1)]
        n._c = None
    walk(f, Node([("", "x")]))
    return f


def diff(p, r):
    A, B = load(p, True), load(r, True)
    if A.kind != "board" or B.kind != "board":
        raise Stop("only for boards")
    A = copy.deepcopy(A)
    out = []
    ren = km.renamed(A, B)
    for n in sorted(ren, key=str.encode):
        out.append(f"net {n} is now {ren[n]}")
    for n, v in ren.items():
        km.rename(A, n, v)
    out += [f"net {n} is new" for n in sorted(set(B.nets) - set(A.nets), key=str.encode)]
    out += [f"net {n} is gone" for n in sorted(set(A.nets) - set(B.nets), key=str.encode)]
    a, b = A.things(), B.things()
    fa, fb = ({i: x for i, x in z.items() if x.head == "footprint"} for z in (a, b))
    both = [i for i in fa if i in fb]
    mv = {i: tuple(num(v - w) for v, w in zip(xy(fb[i])[:2], xy(fa[i])[:2])) for i in both}
    all_ = len(both) > 1 and len(set(mv.values())) == 1 and mv[both[0]] != ("0", "0")
    if all_:
        dx, dy = map(float, mv[both[0]])
        out.insert(0, f"everything moved {far(dx, dy)}")
    for i, n, o in sorted([(i, ref(x), False) for i, x in fb.items()] + [(i, ref(x), True) for i, x in fa.items() if i not in fb], key=lambda z: (natural(z[1]), z[2], z[0])):
        if o:
            out.append(f"{n} is gone")
            continue
        y = fb[i]
        if i not in fa:
            c = xy(y)
            out.append(f"{n} is new: {val(y)}, {lib(y.atoms()[0])}, {side(y)}, at {num(c[0])},{num(c[1])}")
            continue
        x = fa[i]
        if loose(x) == loose(y):
            continue
        if ref(x) != n:
            out.append(f"{ref(x)} is now called {n}")
        if val(x) != val(y):
            out.append(f"{n}: value {val(x)} -> {val(y)}")
        if x.atoms()[0] != y.atoms()[0]:
            out.append(f"{n}: footprint {lib(x.atoms()[0])} -> {lib(y.atoms()[0])}")
        if side(x) != side(y):
            out.append(f"{n}: moved to the {side(y)}")
        if mv[i] != ("0", "0") and not all_:
            out.append(f"{n}: moved {far(*map(float, mv[i]))}")
        t = (xy(y)[2] - xy(x)[2]) % 360
        if t:
            out.append(f"{n}: turned " + ("180 degrees" if t == 180 else f"{num(t)} degrees left" if t < 180 else f"{num(360 - t)} degrees right"))
        pa = {ident(k): k for k in x.kids("pad")}
        for k in y.kids("pad"):
            if ident(k) in pa and netof(pa[ident(k)]) != netof(k):
                out.append(f"{n} pad {k.atoms()[0]}: net {netof(pa[ident(k)]) or 'nothing'} -> {netof(k) or 'nothing'}")
        fl = [side(z) == "back" for z in (x, y)] if side(x) != side(y) else [False, False]
        rest = [l for l in leaves(relative(x, fl[0]), relative(y, fl[1])) if l not in (("at",), ("layer",), ("words",), ("property Reference", "words"), ("property Value", "words")) and not (l[0].startswith("pad ") and l[-1] == "net")]
        if rest:
            out.append(f"{n}: {plural(len(rest), 'other change')}")
    if all_:
        for i, x in list(a.items()):
            if i in b and x.head != "footprint":
                z = copy.deepcopy(x)
                shift(z, dx, dy)
                if loose(z) == loose(b[i]):
                    a[i] = b[i]
    TR = ("segment", "arc", "via", "zone")
    nets = {}
    for i in set(a) | set(b):
        x, y = a.get(i), b.get(i)
        if (y or x).head in TR and not (x is not None and y is not None and loose(x) == loose(y)):
            nets.setdefault(netof(y or x), []).append((i, x, y))
    for n in sorted(nets, key=str.encode):
        ch = nets[n]
        is_t = lambda z: z.head in ("segment", "arc")
        cnt = lambda f: [c for c in ch if f(*c)]
        o = []
        for w, g in (("new", lambda i, x, y: x is None), ("gone", lambda i, x, y: y is None)):
            t = len(cnt(lambda i, x, y: g(i, x, y) and is_t(x or y)))
            v = len(cnt(lambda i, x, y: g(i, x, y) and (x or y).head == "via"))
            if t or v:
                o.append(" and ".join(([plural(t, "track")] if t else []) + ([plural(v, "via")] if v else [])) + " " + w)
        ws, rest = {}, 0
        for i, x, y in cnt(lambda i, x, y: x is not None and y is not None and is_t(y)):
            if leaves(x, y) == [("width",)]:
                k = (float(y.get("width")), float(x.get("width")))
                ws[k] = ws.get(k, 0) + 1
            else:
                rest += 1
        o += [f"{plural(v, 'track')} now {num(k[0])} mm, were {num(k[1])}" for k, v in sorted(ws.items())]
        if rest:
            o.append(f"{plural(rest, 'track')} changed")
        v = len(cnt(lambda i, x, y: x is not None and y is not None and y.head == "via"))
        if v:
            o.append(f"{plural(v, 'via')} changed")
        for i, x, y in sorted(cnt(lambda i, x, y: (x or y).head == "zone")):
            o.append("zone " + ("new" if x is None else "gone" if y is None else "changed"))
        out.append(f"{n}: " + ", ".join(o))
    d = [0, 0, 0]
    for i in set(a) | set(b):
        x, y = a.get(i), b.get(i)
        if (y or x).head in TR + ("footprint",):
            continue
        if x is None:
            d[0] += 1
        elif y is None:
            d[1] += 1
        elif loose(x) != loose(y):
            d[2] += 1
    if any(d):
        out.append("drawing: " + ", ".join(f"{k} {w}" for k, w in zip(d, ("new", "gone", "changed")) if k))
    ta, tb = (z.root.kid("title_block") or mk("(title_block)") for z in (A, B))
    for k in ("title", "date", "rev", "company"):
        if (ta.get(k) or "") != (tb.get(k) or ""):
            out.append(f"title: {k} {ta.get(k) or 'nothing'} -> {tb.get(k) or 'nothing'}")
    strip = lambda z: Node([z.items[0]] + [(w, x) for w, x in z.items[1:] if isinstance(x, Node) and not ident(x) and x.head not in ("version", "generator", "generator_version", "general")])
    s = [l for l in leaves(strip(A.root), strip(B.root)) if not (l[0] == "title_block" and l[-1] in ("title", "date", "rev", "company"))]
    if s:
        out.append(f"settings: {plural(len(s), 'change')}")
    print("\n".join(out) or "no changes")
    return 0


# ---- check ----
def check(fs):
    worst = 0
    for f in fs:
        try:
            d = load(f)
        except Stop as e:
            print(e.msg)
            worst = 2
            continue
        bad = []
        if d.kind == "board":
            r = [ref(x) for x in d.root.kids("footprint")]
            bad += [f"two {x}" for x in sorted(set(r), key=natural) if x and r.count(x) > 1]
            bad += [f"zone {ident(z)}: {z.get('net_name')} is not its net" for z in d.root.kids("zone") if z.kid("net_name") and z.get("net_name") != netof(z)]
        for b in bad:
            print(f"{f}: {b}")
        if bad:
            worst = max(worst, 1)
        else:
            print(f"{f}: ok")
    return worst


# ---- the screen ----
def screen(f, keys, dump):
    d = load(f)
    cs = readconf(f)
    cur, top, undo, msg, frames = 0, 0, [], "", []
    th = d.things()
    base = os.path.basename(f)
    n = len(cs)

    def name(c):
        w = c["thing"].split()
        return c["thing"] if w[0] == "net" else w[2] if len(w) > 2 else w[0]

    def part(c):
        p = c["what"].split(" / ")
        if p == ["all"]:
            return "deleted or kept"
        if p == ["at"]:
            return "position"
        if len(p) == 2 and p[1] == "words" and p[0].startswith("property "):
            return p[0][9:].lower()
        if len(p) == 2 and p[1] == "words" and p[0].startswith("fp_text "):
            return plain(mk(f"(x {c['ours'] if c['ours'] != '-' else c['theirs']})").items[1][1]).lower()
        if p[0].startswith("pad ") and len(p) == 2:
            x = th.get(c["thing"].split()[1])
            k = find(x, p[0]) if x else None
            if k:
                return f"pad {k.atoms()[0]}, {p[1]}"
        return c["what"]

    def shown(c, h):
        v = c[h]
        if c["what"] == "all":
            return "deleted" if v == "-" else "kept"
        if v == "-":
            return "nothing"
        if c["thing"].startswith("net "):
            return v
        if c["what"].split(" / ")[-1] == "at":
            a = mk(v).atoms()
            return f"{num(a[0])}, {num(a[1])}" + (f", turned {num(a[2])}" if len(a) > 2 and num(a[2]) != "0" else "")
        if c["what"].split(" / ")[-1] == "words":
            a = mk(f"(x {v})").atoms()
            if c["what"].startswith(("property ", "fp_text ")) and len(a) > 1:
                a = a[1:]
            return " ".join(a)
        return v

    def lr(a, b):
        return a[:80 - len(b) - 1].ljust(80 - len(b)) + b

    def draw():
        nonlocal top
        top = min(max(top, cur - 9), cur)
        s = [lr(base, f"{sum(1 for c in cs if c['take'])} of {n} settled"), ""]
        for i in range(top, top + 10):
            s.append(lr(("> " if i == cur else "  ") + name(cs[i]).ljust(6) + " " + part(cs[i]), cs[i]["take"] or "?") if i < n else "")
        s.append("")
        c = cs[cur]
        s += [(h.ljust(8) + shown(c, h))[:80] for h in ("base", "ours", "theirs")] + [""]
        if d.kind == "board" and c["what"] == "at":
            x0, y0, x1, y1 = box(d)
            g = [["."] * 78 for _ in range(5)]
            for h, ch in (("base", "B"), ("ours", "O"), ("theirs", "T")):
                if c[h] != "-":
                    a = [float(v) for v in mk(c[h]).atoms()[:2]]
                    i, j = math.floor(round((a[0] - x0) / ((x1 - x0) / 78), 6)), math.floor(round((a[1] - y0) / ((y1 - y0) / 5), 6))
                    if 0 <= i < 78 and 0 <= j < 5:
                        g[j][i] = ch
            s += [" " + "".join(r) for r in g]
        else:
            s += [""] * 5
        s += ["", msg or "j k  o ours  t theirs  b base  u undo  w write  q quit"]
        frames.append("".join(x.rstrip() + "\n" for x in s) + "=" * 80 + "\n")
    draw()
    rc = 0
    for k in keys:
        msg = ""
        if k == "j":
            cur = min(cur + 1, n - 1)
        elif k == "k":
            cur = max(cur - 1, 0)
        elif k in ("o", "t", "b"):
            undo.append((cur, cs[cur]["take"]))
            cs[cur]["take"] = {"o": "ours", "t": "theirs", "b": "base"}[k]
            cur = next((i for i in list(range(cur + 1, n)) + list(range(cur)) if not cs[i]["take"]), cur)
        elif k == "u" and undo:
            cur, t = undo.pop()
            cs[cur]["take"] = t
        elif k == "w":
            left = sum(1 for c in cs if not c["take"])
            if not left:
                settle(f, cs)
                break
            s = "".join(f"conflict {i}\nthing {c['thing']}\npart {c['part']}\nbase {c['base']}\nours {c['ours']}\ntheirs {c['theirs']}\ntake{' ' + c['take'] if c['take'] else ''}\n" for i, c in enumerate(cs, 1))
            write(f + ".conflicts", s)
            msg = f"saved, {left} open"
        elif k == "q":
            break
        draw()
    if dump:
        write(dump, "".join(frames))
    return rc


def opt(a, k, d=None):
    if k in a:
        i = a.index(k)
        v = a[i + 1]
        del a[i:i + 2]
        return v
    return d


def main(a):
    c, a = a[0], a[1:]
    if c == "show":
        sys.stdout.write(show(load(a[0]), a[1] if len(a) > 1 else ""))
    elif c == "take":
        parts, into, out, at, names = (opt(a, k) for k in ("--parts", "--into", "--out", "--at", "--as"))
        tr = "--tracks" in a
        take(a[0], into, parts.split(","), tr, [float(v) for v in at.split(",")] if at else None, names.split(",") if names else None, out)
    elif c == "merge":
        return merge(a)
    elif c == "settle":
        keys, dump = opt(a, "--keys"), opt(a, "--dump")
        if "--screen" in a:
            return screen(a[0], [x.strip() for x in open(keys)], dump)
        return settle(a[0])
    elif c == "diff":
        return diff(a[0], a[1])
    elif c == "recheck":
        return recheck(a)
    elif c == "pending":
        return pending(a[0])
    elif c == "back":
        out = opt(a, "--out")
        d = load(a[0])
        write(out, raw(a[0]) if d.version in (20221018, 20230121) else to7(d).text())
    elif c == "check":
        return check(a)
    elif c == "forget":
        ls = open(SETTLED, encoding="utf-8").readlines() if os.path.exists(SETTLED) else []
        write(SETTLED, "" if a[0] == "--all" else "".join(x for x in ls if json.loads(x)[0].split()[-1] != a[0]))
    else:
        raise Stop("show take merge settle diff recheck pending back check forget")
    return 0


if __name__ == "__main__":
    try:
        r = main(sys.argv[1:])
    except Stop as e:
        print(e.msg, file=sys.stderr)
        r = e.rc
    sys.stdout.flush()
    sys.exit(r)
