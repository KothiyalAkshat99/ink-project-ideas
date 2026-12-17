"""Boards and schematics by what is in them: nets by name, things by id, three-way merge. Standard library only.

km.py same A B                      the same board? (nets by name, order and blanks do not count)
km.py sound FILE                    can it be opened: ids once, every net in the table, references once
km.py dump FILE                     what is in it, one line per thing
km.py conflicts FILE               the questions, one line each
km.py kept MINE OUT R1,R2           nothing else changed
km.py copies FROM MINE OUT R1 R9    the same parts under new names somewhere else
km.py swap C1 C2                    two conflict files with ours and theirs exchanged
"""
import copy
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kc import Bad, Node, ident, parse, plain, value  # noqa: E402

BUG = os.environ.get("REF_BUG", "")
NETTED = {"pad", "segment", "arc", "via", "zone"}
INNER = {"general", "title_block", "setup"}                       # of these every line counts for itself
ADDED8 = ("Footprint", "Datasheet", "Description")

IDS = "footprint segment arc via zone symbol wire junction label no_connect gr_line gr_text".split()
POS = {"at", "start", "end", "mid", "center", "xy"}



def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def mk(s):
    return parse(s)[1]


def flat(n):
    """one line, one blank between things"""
    return n if isinstance(n, str) else "(" + " ".join(flat(x) for _, x in n.items) + ")"


class Doc:
    """root without its nets; net references are names; .nets = names in the order of the table"""

    def __init__(d, text):
        d.text0 = text
        d.pre, d.root, d.post = parse(text)
        d.kind = {"kicad_pcb": "board", "kicad_sch": "schematic"}.get(d.root.head)
        if not d.kind:
            raise Bad("line 1: neither a board nor a schematic")
        v = d.root.get("version", "")
        if not v.isdigit():
            raise Bad("no version")
        d.version = int(v)
        d.nets, d.at = [], None
        if d.kind == "board":
            num = {}
            keep = []
            for w, x in d.root.items:
                if isinstance(x, Node) and x.head == "net":
                    a = x.atoms()
                    if len(a) != 2 or not a[0].isdigit():
                        raise Bad(f"net {' '.join(a)}: a number and a name")
                    if a[0] in num or a[1] in d.nets:
                        raise Bad(f"net {a[0]}: twice")
                    num[a[0]] = a[1]
                    d.nets.append(a[1])
                    if d.at is None:
                        d.at, d.netw = len(keep), w
                else:
                    keep.append((w, x))
            if d.at is None:
                d.at, d.netw = min(len(keep), 5), "\n  "
            d.root.items = keep

            def walk(n, depth=0):
                for i, (w, x) in enumerate(n.items):
                    if isinstance(x, Node):
                        if x.head == "net" and n.head in NETTED:
                            a = x.atoms()
                            if not a or a[0] not in num:
                                raise Bad(f"net {a[0] if a else ''}: not in the table")
                            if len(a) > 1 and a[1] != num[a[0]]:
                                raise Bad(f"net {a[0]}: {a[1]} here, {num[a[0]]} in the table")
                            x.items = [x.items[0], (" ", q(num[a[0]]))]
                        else:
                            walk(x)
            walk(d.root)
        d.check()

    def check(d):
        seen = set()
        for x in d.root.kids():
            i = ident(x)
            if x.head in ("footprint", "segment", "arc", "via", "zone", "symbol", "wire", "junction", "label", "gr_line", "gr_text", "no_connect"):
                if not i:
                    raise Bad(f"a {x.head} without an id")
            if i:
                if i in seen:
                    raise Bad(f"{x.head} {i}: twice")
                seen.add(i)

    def text(d):
        """nets get numbers again"""
        root = copy.deepcopy(d.root)
        if d.kind == "board":
            names = [""] + [n for n in d.nets if n]
            num = {n: i for i, n in enumerate(names)}

            def walk(n):
                for w, x in n.items:
                    if isinstance(x, Node):
                        if x.head == "net" and n.head in NETTED:
                            nm = x.atoms()[0]
                            x.items = [x.items[0], (" ", str(num[nm]))] + ([(" ", q(nm))] if n.head == "pad" else [])
                        else:
                            walk(x)
            walk(root)
            root.items[d.at:d.at] = [(d.netw, mk(f"(net {i} {q(n)})")) for i, n in enumerate(names)]
        return d.pre + root.text() + (d.post or "\n")

    def things(d):
        return {ident(x): x for x in d.root.kids() if ident(x)}

    def name(d, i):
        x = d.things().get(i)
        return ref(x) if x else ""


def touch(n):
    n._c = None


def prop(n, name):
    """the node that holds Reference or Value: a property, or in KiCad 7 boards an fp_text"""
    for k in n.kids():
        a = k.atoms()
        if a and (k.head == "property" and a[0] == name or k.head == "fp_text" and a[0] == name.lower()):
            return k


def ref(n):
    k = prop(n, "Reference")
    return k.atoms()[1] if k else ""


def used(root):
    s = set()

    def walk(n):
        for x in n.kids():
            if x.head == "net" and n.head in NETTED:
                s.add(x.atoms()[0])
            else:
                walk(x)
    walk(root)
    return s


def rename(d, a, b):
    d.nets = [b if n == a else n for n in d.nets]

    def walk(n):
        for x in n.kids():
            if x.head == "net" and n.head in NETTED:
                if x.atoms()[0] == a:
                    x.items = [x.items[0], (" ", q(b))]
                    x._c = None
            elif x.head == "net_name" and n.head == "zone" and x.atoms()[:1] == [a]:
                x.items = [x.items[0], (" ", q(b))]
            else:
                walk(x)
        n._c = None
    walk(d.root)


def carriers(d):
    """net -> {(thing, pad)} and the other way round"""
    m = {}
    for i, x in d.things().items():
        if x.head == "footprint":
            for p in x.kids("pad"):
                if p.kid("net"):
                    m[(i, ident(p))] = p.kid("net").atoms()[0]
        elif x.kid("net"):
            m[(i, "")] = x.kid("net").atoms()[0]
    return m


def renamed(base, side):
    """{old: new}: the old name is gone and everything that had it and still exists has one new name that base does not know"""
    if BUG == "norename":
        return {}
    cb, cs, out = carriers(base), carriers(side), {}
    for n in base.nets:
        if n and n not in side.nets:
            to = {cs[k] for k, v in cb.items() if v == n and k in cs}
            if len(to) == 1 and not (to & set(base.nets)):
                out[n] = to.pop()
    for v in [v for v in out.values() if list(out.values()).count(v) > 1]:
        out = {k: w for k, w in out.items() if w != v}
    return out


def keyed(n, many):
    """what a bracket consists of: {key: atoms | Node | [Nodes]}, in order"""
    out = {}
    a = [x for _, x in n.items[1:] if isinstance(x, str)]
    if a:
        out["words"] = a
    for x in n.kids():
        if x.head == "property":
            out.setdefault("property " + (x.atoms() or [""])[0], x)
        elif ident(x):
            out[f"{x.head} {ident(x)}"] = x
        elif n.head == "lib_symbols" or x.head in many:
            out[f"{x.head} " + (x.atoms() or [""])[0]] = x if n.head == "lib_symbols" else None
        else:
            out[x.head] = x
    for h in many:
        if n.head != "lib_symbols":
            for k in [k for k in out if out[k] is None]:
                del out[k]
            g = [x for x in n.kids(h) if not ident(x) and h != "property"]
            if g:
                out[h] = g
    return out


def canon(v):
    return None if v is None else tuple(value(x) for x in v) if isinstance(v, list) and v and isinstance(v[0], str) else tuple(x.canon() for x in v) if isinstance(v, list) else v.canon()


def loose(v):
    """the same whatever the order of its brackets"""
    if v is None:
        return None
    if isinstance(v, list):
        return tuple(value(x) if isinstance(x, str) else loose(x) for x in v)
    if v._c is None:
        k = [loose(x) for _, x in v.items if isinstance(x, Node) and not (x.head == "uuid" and v.head == "property" and BUG != "propids")]
        if v.head not in ("pts", "polygon"):
            k.sort(key=repr)
        v._c = (tuple(value(x) for _, x in v.items if isinstance(x, str)), tuple(k))
    return v._c


def line(v):
    return "-" if v is None else " ".join(v if isinstance(v[0], str) else map(flat, v)) if isinstance(v, list) else flat(v)


class Merge:
    def __init__(m, base, ours, theirs):
        m.conf, m.compared, m.notes = [], 0, []
        base, ours, theirs = (copy.deepcopy(x) for x in (base, ours, theirs))
        m.b, m.o, m.t = base, ours, theirs
        if base.kind == "board":
            ro, rt = renamed(base, ours), renamed(base, theirs)
            for n in list(base.nets):
                x, y = ro.get(n), rt.get(n)
                if x and y and x != y:
                    m.conf.append(dict(thing=f"net {n}", what="name", base=n, ours=x, theirs=y))
                    rename(base, n, x)
                    rename(theirs, y, x)
                elif x or y:
                    for d in (base, ours, theirs):
                        if n in d.nets and (x or y) not in d.nets:
                            rename(d, n, x or y)
        m.root = m.node(base.root, ours.root, theirs.root, None, [], "")
        out = copy.copy(ours)
        out.root, out.pre, out.post = m.root, base.pre, base.post
        if base.kind == "board":
            names = [n for n in base.nets if (n in ours.nets) and (n in theirs.nets)]
            names += sorted(n for n in set(ours.nets) | set(theirs.nets) if n not in base.nets)
            u = used(m.root)
            names += sorted(n for n in u if n not in names)
            out.nets, out.at, out.netw = names, base.at, base.netw
        m.out = out
        m.conf.sort(key=lambda c: (not c["thing"].startswith("net "), c["thing"] != "file", c["thing"].split()[-1] if c["thing"] != "file" else "", c["what"]))

    def eq(m, a, b):
        m.compared += 1
        return a is b or (a is not None and b is not None and loose(a) == loose(b))

    def clash(m, thing, path, b, o, t):
        m.conf.append(dict(thing=thing or "file", what=" / ".join(path) or "all", base=line(b), ours=line(o), theirs=line(t)))

    def pick(m, b, o, t, thing, path):
        """-> value (or None) for one key"""
        if m.eq(o, t):
            return min((o, t), key=line) if o is not None else None
        if m.eq(b, o):
            return t
        if m.eq(b, t):
            return o
        if path and path[-1] == "uuid" and len(path) > 1 and path[-2].startswith("property"):
            return min((o, t), key=line) if o is not None and t is not None else o or t
        if isinstance(o, Node) and isinstance(t, Node) and o.head == t.head and deep(o, path):
            return m.node(b, o, t, thing, path, o.head)
        m.clash(thing, path, b, o, t)
        return o

    def node(m, b, o, t, thing, path, head):
        all3 = [x for x in (b, o, t) if x is not None]
        many = {h for x in all3 for h in {k.head for k in x.kids() if not ident(k)} if sum(1 for k in x.kids(h) if not ident(k)) > 1 and h != "property"}
        kb, ko, kt = (keyed(x, many) if x is not None else {} for x in (b, o, t))
        src = b or o
        got, order = {}, list(kb) + sorted(k for k in set(ko) | set(kt) if k not in kb)
        top = path == [] and thing is None
        for k in order:
            x, y, z = kb.get(k), ko.get(k), kt.get(k)
            node = next((v for v in (y, z, x) if v is not None), None)
            if top and isinstance(node, Node) and ident(node):
                got[k] = m.pick(x, y, z, f"{node.head} {ident(node)}", [])
            else:
                got[k] = m.pick(x, y, z, thing, path + [k])
        # put together again: words, then the brackets in the order of base, with the blanks they had
        r = Node([src.items[0]], src.tail)
        ws = {}
        for x in (t, o, b):
            if x is not None:
                for w, c in x.items[1:]:
                    ws[id(c)] = w
                    if isinstance(c, Node):
                        ws[(c.head, ident(c) or (c.atoms() or [""])[0])] = w
        for k in order:
            v = got[k]
            if v is None:
                continue
            if k == "words":
                r.items += [(" ", a) for a in v]
            else:
                for c in v if isinstance(v, list) else [v]:
                    r.items.append((ws.get(id(c)) or ws.get((c.head, ident(c) or (c.atoms() or [""])[0])) or "\n  ", c))
        return r


def deep(n, path):
    return not path or ident(n) is not None or n.head in INNER | {"property", "lib_symbols", "fp_text"}


def conflicts(m, names=lambda i: ""):
    s = ""
    for k, c in enumerate(m.conf, 1):
        i = c["thing"].split()[-1]
        nm = m.b.name(i) or m.o.name(i) or m.t.name(i) if c["thing"].count(" ") == 1 and not c["thing"].startswith("net ") else ""
        s += f"conflict {k}\nthing {c['thing']}{' ' + nm if nm else ''}\npart {c['what']}\nbase {c['base']}\nours {c['ours']}\ntheirs {c['theirs']}\ntake\n"
    return s


def natural(r):
    m = re.fullmatch(r"(.*?)(\d*)", r, re.S)
    return (m[1], int(m[2] or -1), r)


def strict(s, d):
    if "\0" in s:
        raise Bad("a NUL in it")
    if re.search(r"^(<<<<<<<|=======|>>>>>>>)", s, re.M):
        raise Bad("lines of git in it")

    def walk(n, inner):
        seen = set()
        for k in n.kids():
            if k.head in POS:
                for a in k.atoms():
                    if k.head == "at" and a == "unlocked":
                        continue
                    if not re.fullmatch(r"[-+]?(\d+\.?\d*|\.\d+)", a) or abs(float(a)) > 10000:
                        raise Bad(f"{k.head} {a}: not a place")
            if k.head in ("tstamp", "uuid") and k.atoms() and not re.fullmatch(r"[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}", k.atoms()[0]) and (n.head in IDS + ["pad"]):
                raise Bad(f"id {k.atoms()[0]}: not an id")
            if n.head == "footprint" and k.head == "pad" and ident(k):
                if ident(k) in seen:
                    raise Bad(f"pad {ident(k)}: twice")
                seen.add(ident(k))
            walk(k, True)
    walk(d.root, False)
    top = {"board": 20240108, "schematic": 20231120}[d.kind]
    low = {"board": 20221018, "schematic": 20230121}[d.kind]
    if d.version not in (top, low):
        raise Bad(f"version {d.version}: too {'new' if d.version > top else 'old'}")


def symbol_of(n, kind):
    if kind == "board" and n.get("path") and BUG != "ownid":
        return n.get("path").split("/")[-1].lower()
    return ident(n)


def renumber(m):
    """two R9"""
    head = {"board": "footprint", "schematic": "symbol"}[m.out.kind]
    all_ = {}
    for x in m.out.root.kids(head):
        all_.setdefault(ref(x), []).append(x)
    base = {ident(x): ref(x) for x in m.b.root.kids(head)}
    taken = {ref(x) for d in (m.b, m.o, m.t, m.out) for x in d.root.kids(head)}
    notes = []
    for r in sorted(all_, key=natural):
        xs = all_[r]
        if len(xs) < 2 or not r or r[0] == "#" or r[-1] == "?" or all(base.get(ident(x)) == r for x in xs):
            continue
        xs.sort(key=lambda x: (base.get(ident(x)) != r, symbol_of(x, m.out.kind)))
        for x in [x for x in xs[1:] if base.get(ident(x)) != r]:
            w, k = re.fullmatch(r"(.*?)\d*", r)[1], 1
            while w + str(k) in taken:
                k += 1
            n = w + str(k)
            taken.add(n)
            notes.append(f"{r} is now {n}")
            p = prop(x, "Reference")
            i = [i for i, (_, v) in enumerate(p.items) if isinstance(v, str)][2]
            y = copy.deepcopy(x)
            p = prop(y, "Reference")
            p.items[i] = (p.items[i][0], q(n))

            def inst(z):
                for c in z.kids():
                    if c.head == "reference":
                        c.items[1] = (" ", q(n))
                    inst(c)
            if y.kid("instances"):
                inst(y.kid("instances"))
            for j, (w_, z) in enumerate(m.out.root.items):
                if z is x:
                    m.out.root.items[j] = (w_, y)
    return notes


def same(a, b):
    """None or a sentence"""
    A, B = Doc(a), Doc(b)
    if A.kind != B.kind:
        return "another kind of file"
    if A.version != B.version:
        return f"version {A.version} {B.version}"
    if set(A.nets) | {""} != set(B.nets) | {""}:
        return "nets " + " ".join(sorted(set(A.nets) ^ set(B.nets)))
    x, y = A.things(), B.things()
    for i in sorted(set(x) | set(y)):
        if i not in x or i not in y:
            return f"only in {'one' if i in x else 'two'}: {(x.get(i) or y.get(i)).head} {i}"
        if loose(x[i]) != loose(y[i]):
            return f"not the same: {x[i].head} {i} {ref(x[i])}"
    r = [sorted(repr(loose(k)) for k in d.root.kids() if not ident(k) and k.head not in ("generator", "generator_version", "general" if d.version > 20230000 else "")) for d in (A, B)]
    return None if r[0] == r[1] else "the head of the file is not the same"


def sound(text):
    d = Doc(text)
    r = [ref(x) for x in d.things().values() if x.head == "footprint"]
    r = sorted({x for x in r if x and r.count(x) > 1})
    if r:
        return "two called " + " ".join(r)
    if d.kind == "board":
        for x in d.root.kids("zone"):
            if x.get("net_name") is not None and x.kid("net").atoms()[0] != x.get("net_name"):
                return "a zone with two nets"
    if re.search(r"^(<<<<<<<|=======|>>>>>>>)", text, re.M):
        return "marks of git in the file"
    return None


def loose_place(text):
    """a file of which one can argue whether it is broken: something without all its numbers, a footprint's inside that lost its id"""
    try:
        d = Doc(text)
        strict(text, d)
    except (Bad, RecursionError):
        return False
    want = {"at": 2, "start": 2, "end": 2, "mid": 2, "center": 2, "xy": 2, "size": 2, "net": 1, "tstamp": 1, "uuid": 1, "layer": 1, "width": 1}
    need = {"segment": {"start", "end", "width", "layer", "net"}, "via": {"at", "size", "layers", "net"}, "footprint": {"at", "layer"}, "pad": {"at", "size", "tstamp"}, "fp_text": {"at", "layer", "tstamp"}, "zone": {"net", "net_name", "layer"}, "gr_line": {"start", "end", "layer"}}
    known = set("""kicad_pcb version generator general thickness paper title_block title rev company layers setup pad_to_mask_clearance pcbplotparams usegerberextensions outputdirectory net footprint tstamp at
        property path attr fp_text layer effects font size justify fp_line start end stroke width type pad drill roundrect_rratio pintype gr_line gr_text segment via zone net_name hatch connect_pads clearance min_thickness
        filled_areas_thickness fill thermal_gap thermal_bridge_width polygon pts xy""".split())

    def odd(n):
        heads = [k.head for k in n.kids()]
        if n.head not in known and not n.head.isdigit():
            return True
        if len(n.atoms()) < want.get(n.head, 0) or need.get(n.head, set()) - set(heads):
            return True
        if any(heads.count(h) > 1 for h in ("at", "layer", "size", "net", "tstamp", "start", "end", "version", "general", "setup", "title_block", "layers", "paper", "width", "generator", "net_name")):
            return True
        if n.head in ("footprint",) and (prop(n, "Reference") is None or len(prop(n, "Reference").atoms()) < 2):
            return True
        inner = [ident(k) for k in n.kids() if ident(k)]
        return len(inner) != len(set(inner)) or any(odd(k) for k in n.kids())
    if d.kind == "board" and "" not in d.nets:
        return True
    return odd(d.root)


def f(n):
    """one bracket, quotes only where they are needed, the inner ones in order"""
    s = [f(x) for x in n.kids() if not (x.head == "uuid" and n.head == "property")]
    if n.head not in ("pts", "polygon"):
        s.sort()
    v = [value(x) for _, x in n.items[1:] if isinstance(x, str)]
    return "(" + " ".join([n.head] + [x if re.fullmatch(r"[^\s()\"]+", x) else q(x) for x in v] + s) + ")"


def confs(text):
    """a file of conflicts, the values as they count; a whole thing is only there or not"""
    s = ""
    for k, c in enumerate(blocks(text), 1):
        s += f"{k} | {c.get('thing')} | {c.get('part')}"
        for h in ("base", "ours", "theirs"):
            v = c.get(h, "missing")
            if c.get("part") == "all" and v != "-":
                v = "there"
            elif v != "-" and not str(c.get("thing")).startswith("net "):
                try:
                    v = f(mk(f"(x {v})"))[3:-1]
                except Bad:
                    v = "? " + v
            s += f" | {h} {v}"
        s += f" | take {c.get('take') or '?'}\n"
    return s


def dump(text):
    """one line per thing, whatever order, blanks and net numbers the file has"""
    d = Doc(text)
    L = [f"{d.kind} version {d.version}", "nets " + " ".join(sorted(x for x in d.nets if x))]
    L += sorted(f(x) for x in d.root.kids() if not ident(x) and x.head not in ("version", "generator", "generator_version", "general"))
    return "\n".join(L + [f"{i} {f(x)}" for i, x in sorted(d.things().items())]) + "\n"


def kept(mine, out, refs):
    """are all lines of mine still there, in order, but for the things with these references and the net table's end"""
    d = Doc(mine)
    gone = [flat(x) for x in d.root.kids("footprint") if ref(x) in refs]
    lines = mine.splitlines()
    skip = set()
    _, root, _ = parse(mine)
    pos = 0
    for w, x in root.items:
        t = x if isinstance(x, str) else x.text()
        at = mine.index(t, pos)
        pos = at + len(t)
        if isinstance(x, Node) and x.head == "footprint" and ref(x) in refs:
            a, b = mine.count("\n", 0, at), mine.count("\n", 0, pos)
            skip |= set(range(a, b + 1))
    it = iter(x.rstrip() for x in out.splitlines())
    n = sum(1 for i, x in enumerate(lines) if i not in skip and x.strip() and not any(y == x.rstrip() for y in it))
    return f"lines of mine gone: {'none' if n == 0 else 'some'}"


def copies(frm, mine, out, refs, names):
    """parts that were put down somewhere else under new names"""
    A, B, M = Doc(frm), Doc(out), Doc(mine)
    a, b, m = ({ref(x): x for x in d.root.kids("footprint")} for d in (A, B, M))
    r = []
    off = None
    for x, y in zip(refs, names):
        p, n = a[x], b.get(y)
        if n is None or y in m:
            return f"{y} is not there"
        at = [[float(v) for v in z.kid("at").atoms()] for z in (p, n)]
        o = tuple(round(v - w, 3) for v, w in zip(at[1][:2], at[0][:2]))
        off = off or o
        turned = (at[0] + [0])[2] == (at[1] + [0])[2]

        def bare(z):
            return tuple(sorted(repr((k.head, [value(v) for v in k.atoms() if v not in (x, y)], bare(k))) for k in z.kids() if k.head not in ("tstamp", "uuid", "path") and not (k.head == "at" and z.head == "footprint")))
        r.append(f"{x} -> {y} off {o[0]:g},{o[1]:g} together={'yes' if o == off and turned else 'no'} same={'yes' if bare(p) == bare(n) else 'no'} path={'no' if n.kid('path') is None else 'yes'}")
    ids = set(M.things()) | set(A.things())
    new = [x for i, x in B.things().items() if i not in M.things()]
    r.append(f"new ids={'yes' if not any(i in ids for i in (ident(x) for x in new)) else 'no'} parts={sum(x.head == 'footprint' for x in new)} tracks={sum(x.head in ('segment', 'arc') for x in new)} vias={sum(x.head == 'via' for x in new)} others={len(M.things()) - sum(i in B.things() for i in M.things())} gone")
    nets = sorted({k.atoms()[0] for x in new if x.head != 'footprint' for k in x.kids('net')})
    return "\n".join(r + ["track nets " + " ".join(nets), "file " + (sound(out) or "sound")])


def blocks(text):
    out = []
    for ln in text.splitlines():
        k, _, v = ln.partition(" ")
        if k == "conflict":
            out.append({})
        elif out:
            out[-1][k] = v
    return out


if __name__ == "__main__":
    rd = lambda p: open(p, encoding="utf-8").read()
    try:
        if sys.argv[1] == "same":
            print(same(rd(sys.argv[2]), rd(sys.argv[3])) or "same")
        elif sys.argv[1] == "sound":
            print(sound(rd(sys.argv[2])) or "sound")
        elif sys.argv[1] == "dump":
            sys.stdout.write(dump(rd(sys.argv[2])))
        elif sys.argv[1] == "conflicts":
            sys.stdout.write(confs(rd(sys.argv[2])))
        elif sys.argv[1] == "kept":
            print(kept(rd(sys.argv[2]), rd(sys.argv[3]), sys.argv[4].split(",")))
        elif sys.argv[1] == "copies":
            print(copies(*map(rd, sys.argv[2:5]), sys.argv[5].split(","), sys.argv[6].split(",")))
        elif sys.argv[1] == "swap":
            a, b = blocks(rd(sys.argv[2])), blocks(rd(sys.argv[3]))
            t = lambda x: " ".join(x["thing"].split()[:2])
            ok = len(a) == len(b) and all(t(x) == t(y) and (x["part"], x["base"], x["ours"], x["theirs"]) == (y["part"], y["base"], y["theirs"], y["ours"]) for x, y in zip(a, b))
            print(f"swapped={'yes' if ok else 'no'} n={len(a)}")
    except (Bad, OSError, UnicodeDecodeError) as e:
        print("broken:", e)
