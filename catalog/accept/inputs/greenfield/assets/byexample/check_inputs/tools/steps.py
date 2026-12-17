"""Rules of docs/STEPS.md, DEEP.md, LETTERS.md and COLUMNS.md, carried out by Python: the checks use this to know what a rule gives. It cannot find rules."""
import re, unicodedata
SMALL = "da de do dos das e di del la van von der den bin al el y".split()
class Bad(Exception): pass
def isdig(c): return unicodedata.category(c[0]) == "Nd"
def plain(c): return unicodedata.category(c[0])[0] in "LMN"
def signs(s):
    """what one sees as one sign: marks, joined emojis, skin tones and flags stay together"""
    o = []
    for c in s:
        u = unicodedata.category(c)
        if o and (u in ("Mn", "Me", "Mc") or c in "‍️" or 0x1F3FB <= ord(c) <= 0x1F3FF or o[-1].endswith("‍") and ord(c) > 0x2000 or 0x1F1E6 <= ord(c) <= 0x1F1FF and len(o[-1]) == 1 and 0x1F1E6 <= ord(o[-1]) <= 0x1F1FF): o[-1] += c
        else: o.append(c)
    return o
nfc = lambda s: unicodedata.normalize("NFC", s)
low = lambda s: s.replace("İ", "i").lower()
def cap(s): g = signs(s); return g[0].upper() + "".join(signs(low(s))[1:]) if g else s
def name(s):
    w = re.split(r"(\s+)", s); L = len(w) - 1; o = []
    for i, x in enumerate(w): o.append(x if i % 2 else low(x) if low(x) in SMALL and 0 < i < L else re.sub(r"([-'’])(\w)", lambda m: m[1] + m[2].upper(), cap(x)))
    return "".join(o)
CASE = {"small": low, "BIG": str.upper, "Capital": cap, "Name": name}
def trim(g, a, b):
    while a < b and g[a].isspace(): a += 1
    while b > a and g[b - 1].isspace(): b -= 1
    return a, b
def part(p, g):
    """[from, to) in the list of signs, or None"""
    kind, n, sign, end = p
    if kind == "all": a, b = trim(g, 0, len(g)); return (a, b) if b > a else None
    if kind == "piece":
        if sign not in g: return None
        cut = [-1] + [i for i, c in enumerate(g) if c == sign] + [len(g)]; R = [trim(g, x + 1, y) for x, y in zip(cut, cut[1:])]; R = [r for r in R if r[1] > r[0]]
    else:
        ok = (lambda c: not c.isspace()) if kind == "word" else isdig; R = []; i = 0
        while i < len(g):
            j = i
            while j < len(g) and ok(g[j]): j += 1
            if j > i: R.append((i, j))
            i = j + 1
    i = len(R) - n if end else n - 1; return R[i] if 0 <= i < len(R) else None
class Rule:
    def __init__(s, text):
        s.cols = []; s.into = None; s.forgave = []; s.steps = []; s.lines = []
        for i, l in enumerate(text.splitlines(), 1):
            if not l.strip() or l.startswith("#"): continue
            m = re.fullmatch(r"(column|into|forgave): (.*)", l)
            if m: s.cols.append(m[2]) if m[1] == "column" else s.forgave.append(m[2]) if m[1] == "forgave" else setattr(s, "into", m[2]); continue
            b = re.sub(r"^\s*\d+\s+", "", l).strip(); Q = r'"((?:[^"\\]|\\["\\])*)"'; un = lambda t: re.sub(r"\\(.)", r"\1", t); m = re.fullmatch("write " + Q, b)
            if m: s.steps.append(("write", un(m[1]))); s.lines.append(b); continue
            P = r'(all|(?:word|number) [1-9]|piece [1-9] by ' + Q + r')( from the end)?'; m = re.fullmatch("take " + P + "(?: of " + Q + ")?" + "(?: > " + P + ")?" + r"(?:, (first|last) ([1-9]))?(?:, (small|BIG|Capital|Name))?", b)
            if not m: raise Bad(f"line {i} of the rule cannot be read: {l}")
            def mk(t, q, e): w = t.split(); return (w[0], int(w[1]) if len(w) > 1 else 0, un(q) if q is not None else None, bool(e))
            ps = [mk(m[1], m[2], m[3])] + ([mk(m[5], m[6], m[7])] if m[5] else [])
            if m[4] is not None and un(m[4]) not in s.cols: raise Bad(f"line {i}: no column {m[4]}")
            s.steps.append(("take", s.cols.index(un(m[4])) if m[4] is not None else 0, ps, m[8], int(m[9] or 0), m[10])); s.lines.append(b)
        if not s.cols or not s.into or not s.steps: raise Bad("the rule has no column, no into or no steps")
    def step(s, i, cells):
        """(text, from, to) with places from 1, or None"""
        t = s.steps[i]
        if t[0] == "write": return nfc(t[1]), None, None
        g = signs(nfc(cells[t[1]])); a, b = 0, len(g)
        for p in t[2]:
            r = part(p, g[a:b])
            if r is None: return None
            a, b = a + r[0], a + r[1]
        if t[3]:
            if b - a < t[4]: return None
            a, b = (a, a + t[4]) if t[3] == "first" else (b - t[4], b)
        x = "".join(g[a:b]); return nfc(CASE[t[5]](x) if t[5] else x), a + 1, b
    def run(s, cells):
        o = [s.step(i, cells) for i in range(len(s.steps))]; return None if None in o else "".join(x[0] for x in o)
    def why(s, cells):
        o = []; at = 1
        for i in range(len(s.steps)):
            r = s.step(i, cells)
            if r is None: return [("", "", "", i + 1, "", "")]
            n = len(signs(r[0])); o.append((at, at + n - 1, r[0], i + 1, r[1] or "", r[2] or "")); at += n
        return o
    def cost(s):
        c = 0
        for t in s.steps: c += sum(4 if plain(x) else 1 for x in signs(t[1])) if t[0] == "write" else sum({"all": 1, "word": 2, "number": 2, "piece": 3}[p[0]] for p in t[2]) + 2 * bool(t[3]) + bool(t[5])
        return c
