#!/usr/bin/env python3
"""Reference fablelock CLI. REF_STAGE=N: the product after session N. REF_BUG: wrong variants."""
import argparse
import hashlib
import itertools
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "check_inputs", "tools"))
import fable as F

STAGE = int(os.environ.get("REF_STAGE", "10"))
BUG = os.environ.get("REF_BUG", "")
NAME = re.compile(r"[a-z][a-z0-9_]*\Z")
TOP = ["title", "start", "place", "thing", "person", "fact", "do", "ending"] + (["carry"] if STAGE >= 4 else []) + (["brings", "keeps"] if STAGE >= 6 else [])
BODY = {"place": ["text", "exit"], "do": ["needs", "takes", "gives", "puts", "sets", "clears", "goes", "says"], "ending": ["needs", "text"]}
ALLBODY = sorted({x for v in BODY.values() for x in v})


# ---- check ----
def scan(line):
    """tokens with columns: (kind, value, column); kind '!' for an open text. Also where the line ends."""
    out, i, n, end = [], 0, len(line), 0
    while i < n:
        c = line[i]
        if c in " \t":
            i += 1
            continue
        if c == "#":
            break
        j = i
        if c == '"':
            i += 1
            s = ""
            while i < n and line[i] != '"':
                if line[i] == "\\" and i + 1 < n:
                    i += 1
                s += line[i]
                i += 1
            if i >= n:
                out.append(("!", s, j + 1))
                end = n
                break
            i += 1
            out.append(('"', s, j + 1))
        elif c == ",":
            i += 1
            out.append(("w", ",", j + 1))
        else:
            while i < n and line[i] not in ' \t,"#':
                i += 1
            out.append(("w", line[j:i], j + 1))
        end = i
    if BUG == "utf16":
        u = lambda k: len(line[:k - 1].encode("utf-16-le")) // 2 + 1
        out = [(a, b, u(c)) for a, b, c in out]
        end = u(end + 1) - 1
    return out, end


class Bad(Exception):
    pass


class Line:
    def __init__(self, t, end):
        self.t, self.i, self.end, self.uses, self.names = t, 0, end, [], []

    def fail(self, code, what="", col=None):
        raise Bad(col, code, what)

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def next(self):
        x = self.peek()
        if x is None:
            self.fail("missing", "", self.end + 1)
        if x[0] == "!":
            self.fail("open-text", "", x[2])
        self.i += 1
        return x

    def text(self):
        x = self.next()
        if x[0] != '"':
            self.fail("expected", "a text", x[2])
        return x[1]

    def name(self, kinds=None):
        x = self.next()
        if x[0] == '"':
            self.fail("expected", "a name", x[2])
        if x[1] == ",":
            self.fail("expected", "a name", x[2])
        if not NAME.match(x[1]):
            self.fail("bad-name", x[1], x[2])
        (self.uses if kinds else self.names).append((x[1], x[2], kinds))
        return x[1]

    def word(self, *ok):
        x = self.next()
        if x[0] == '"' or x[1] not in ok:
            self.fail("expected", " or ".join(ok), x[2])
        return x[1]

    def conds(self, stop=False):
        while True:
            w = self.word("not", "have", "see", "is")
            if w == "not":
                w = self.word("have", "see", "is")
            self.name({"have": ("thing",), "see": ("thing", "person"), "is": ("fact",)}[w])
            x = self.peek()
            if x is None or stop and x[0] in '"!':
                return
            if x[0] != "w" or x[1] != ",":
                if x[0] == "!":
                    self.fail("open-text", "", x[2])
                self.fail("too-much", "", x[2]) if not stop else self.fail("expected", ", or a text", x[2])
            self.i += 1

    def done(self):
        x = self.peek()
        if x:
            self.fail("open-text" if x[0] == "!" else "too-much", "", x[2])


def statement(L, k):
    if k == "title":
        L.text()
    elif k == "start":
        L.name(("place",))
    elif k == "carry":
        x = L.next()
        if x[0] == '"' or not x[1].isdigit():
            L.fail("expected", "a number", x[2])
    elif k == "place":
        L.name(); L.text()
    elif k in ("thing", "person"):
        L.name(); L.text()
        if L.word(*(("in", "nowhere", "held") if k == "thing" else ("in", "nowhere"))) == "in":
            L.name(("place",))
    elif k == "fact":
        L.name()
        if L.peek():
            x = L.peek()
            if x[1] != "true" or x[0] != "w":
                L.fail("open-text" if x[0] == "!" else "too-much", "", x[2])
            L.i += 1
    elif k == "do":
        L.text()
        at(L)
    elif k == "ending":
        L.word(*(("good", "bad", "next") if STAGE >= 6 else ("good", "bad")))
        L.name(); L.text()
        at(L)
    elif k in ("brings", "keeps"):
        while True:
            L.name(("thing", "fact"))
            if not L.peek():
                break
            if L.peek()[1] != ",":
                break
            L.i += 1
    L.done()


def at(L):
    x = L.peek()
    if x and x[0] == "w" and x[1] == "at":
        L.i += 1
        L.name(("place",))


def under(L, k):
    if k == "needs":
        L.conds()
    elif k == "text":
        x = L.peek()
        if x and x[0] == "w" and x[1] == "when":
            L.i += 1
            L.conds(stop=True)
        elif x and x[0] == "w" and x[1] == "once" and STAGE >= 4:
            L.i += 1
        L.text()
    elif k == "says":
        L.text()
    elif k == "exit":
        L.name()
        L.names.pop()
        L.name(("place",))
        x = L.peek()
        if x and x[0] == "w" and x[1] == "needs":
            L.i += 1
            L.conds()
    elif k == "puts":
        L.name(("thing", "person"))
        L.word("in")
        L.name(("place",))
    else:
        L.name({"takes": ("thing", "person"), "gives": ("thing",), "sets": ("fact",), "clears": ("fact",), "goes": ("place",)}[k])
    L.done()


def near(w, names):
    def d(a, b):
        p = list(range(len(b) + 1))
        for i, x in enumerate(a, 1):
            q = [i]
            for j, y in enumerate(b, 1):
                q.append(min(p[j] + 1, q[-1] + 1, p[j - 1] + (x != y)))
            p = q
        return p[-1]
    c = sorted((d(w, n), n) for n in names)
    return f", did you mean {c[0][1]}?" if c and c[0][0] <= 2 else ""


def check(text):
    """[(line, column, code, more)]"""
    err, uses, decl, ends = [], [], {}, {}
    cur, seen = None, set()
    for no, raw in enumerate(text.removeprefix("﻿").replace("\r\n", "\n").split("\n"), 1):
        t, end = scan(raw)
        if not t:
            continue
        ind = raw[0] in " \t"
        bad_ind = ind and not raw.startswith("  ")
        L = Line(t, end)
        k = t[0][1] if t[0][0] == "w" else None
        e = None
        try:
            L.i = 1
            if t[0][0] == "!":
                raise Bad(t[0][2], "open-text", "")
            if not ind:
                if k in TOP:
                    cur = k
                    if k in ("title", "start"):
                        if k in seen:
                            raise Bad(t[0][2], "twice", k)
                        seen.add(k)
                    try:
                        statement(L, k)
                    finally:
                        if L.names:
                            n, c, _ = L.names[0]
                            d = ends if k == "ending" else decl
                            if n in d:
                                raise Bad(c, "twice", n)
                            d[n] = k
                elif k in ALLBODY:
                    raise Bad(t[0][2], "not-here", k)
                else:
                    cur = "?"
                    raise Bad(t[0][2], "unknown-word", (str(k) if k else "a text") + near(k or "", TOP))
            else:
                if cur == "?":
                    continue
                if bad_ind:
                    raise Bad(1, "bad-indent", "")
                if k not in ALLBODY:
                    raise Bad(t[0][2], "unknown-word", (str(k) if k else "a text") + near(k or "", ALLBODY))
                if k not in BODY.get(cur, ()):
                    raise Bad(t[0][2], "not-here", k)
                under(L, k)
        except Bad as b:
            e = (b.args[0], b.args[1], b.args[2])
        uses += [(no, u, e[0] if e else None) for u in L.uses]
        if e:
            err.append((no, *e))
    for no, (n, c, kinds), limit in uses:
        if limit is not None and limit < c:
            continue
        code = "unknown-name" if n not in decl else "wrong-kind" if decl[n] not in kinds else None
        if code:
            err = [x for x in err if x[0] != no or x[1] < c]
            if not any(x[0] == no for x in err):
                err.append((no, c, code, n + (near(n, [m for m, q in decl.items() if q in kinds]) if code == "unknown-name" else f" is a {decl[n]}")))
    for k in ("start", "title"):
        if k not in seen:
            err.insert(0, (1, 1, "no-" + k, ""))
    err.sort(key=lambda x: (x[0], x[1]))
    if BUG == "first":
        err = err[:1]
    return err


def read(path):
    try:
        t = open(path, encoding="utf-8", newline="").read()
    except FileNotFoundError:
        print(f"no file {path}", file=sys.stderr)
        sys.exit(2)
    if STAGE >= 3:
        e = check(t)
        if e:
            for no, c, code, more in e:
                print(f"{os.path.basename(path)}:{no}:{c}: {code} {more}".rstrip())
            sys.exit(1)
    s = F.Story(t)
    if STAGE >= 8 and s.carry:
        if BUG != "keepcarry":
            s.carry = 0
        no = next(i for i, x in enumerate(t.split("\n"), 1) if x.lstrip("﻿").startswith("carry"))
        print(f"{os.path.basename(path)}:{no}: carry is gone, read as if it were not there", file=sys.stderr)
    return s


# ---- play ----
OWN = ["You see: ", "Ways: ", "Taken: ", "Dropped: ", "You have: ", "You have nothing.", "You cannot go that way.", "There is no such thing here.", "You do not have that.", "Not now.", "I do not know how to do that.", "Taken back: ", "Nothing to take back."]
SIX = ["go", "take", "drop", "look", "things", "undo"]


class Words:
    def __init__(self, path=None):
        self.t, self.way, self.cmd = {}, {}, {}
        if path and os.path.exists(path):
            for x in open(path, encoding="utf-8"):
                v = F.words(x)
                if not v:
                    continue
                if v[0][0] == '"':
                    self.t[v[0][1]] = v[2][1]
                elif v[0][1] == "way":
                    self.way[v[1][1]] = v[3][1]
                elif v[0][1] == "cmd":
                    self.cmd[v[1][1].lower()] = v[3][1]

    def __call__(self, s):
        return self.t.get(s) or s

    def back(self, c):
        """what was typed, into the words of the file"""
        c = " ".join(c.split())
        inv = {v.lower(): k for k, v in self.cmd.items() if v}
        ways = {v.lower(): k for k, v in self.way.items() if v}
        if c.lower() in inv:
            return inv[c.lower()]
        if c.lower() in ways:
            return ways[c.lower()]
        f = c.split(" ", 1)
        if len(f) == 2 and f[0].lower() in inv or len(f) == 2 and f[0].lower() in SIX:
            return inv.get(f[0].lower(), f[0]) + " " + ways.get(f[1].lower(), f[1])
        return c


def show(r, st, seen, w):
    L = r.show(st, seen, w)
    out = []
    for x in L:
        if x.startswith("You see: "):
            x = w("You see: ") + x[9:]
        elif x.startswith("Ways: "):
            x = w("Ways: ") + ", ".join(w.way.get(y) or y for y in x[6:-1].split(", ")) + "."
        out.append(x)
    return out


def answer(x, w, s):
    """the program's own lines in the other language"""
    for p in ("Taken: ", "Dropped: ", "You have: "):
        if x.startswith(p):
            names = [v[0] for v in s.things.values()]
            rest, got = x[len(p):-1], []
            while rest:
                n = max((n for n in names if rest.startswith(n)), key=len)
                got.append(w(n))
                rest = rest[len(n) + 2:]
            return w(p) + ", ".join(got) + "."
    return w(x)


def play(chapters, title, script, w, keep=None, brought=()):
    """chapters: stories; returns the lines"""
    out = [w(title), ""]
    cmds = iter(script)
    kept = []
    for n, s in enumerate(chapters):
        if title != s.title or len(chapters) > 1 or brought:
            if not (len(chapters) == 1 and title == s.title):
                out += [w(s.title), ""]
        r = F.Run(s)
        st, seen, old = s.begin([b for b in brought if b in s.brings]), set(), []
        out += show(r, st, seen, w)
        while True:
            e = r.ending(st)
            if e:
                out += ["", f"*** {w(e['name'])} ***"] + [w(t) for t, cs, _ in e["texts"] if r.all(st, cs)]
                break
            c = next(cmds, None)
            if c is None:
                return out, kept, None
            kept.append(c)
            out += ["", "> " + c]
            c = " ".join(w.back(c).lower().split())
            if c == "undo" and STAGE >= 4 and "undo" not in r.bywords:
                if old:
                    st, was = old.pop()
                    out += [w("Taken back: ") + was + "."] + show(r, st, seen if BUG != "reseen" else set(), w)
                else:
                    out.append(w("Nothing to take back."))
                continue
            k, new, texts = r.step(st, c)
            if new != st:
                old.append((st, kept[-1]))
            own = c not in r.bywords or texts in (["Not now."], ["Your hands are full."])
            st = new
            out += [answer(t, w, s) if own else w(t) for t in texts]
            if k == "place":
                out += show(r, st, seen, w)
        if e["kind"] != "next":
            return out, kept, e
        brought = [x for x in s.keeps if (st[1][r.ix[x]] == "held" if x in s.things else st[2][r.fx[x]])]
        out.append("")
    return out, kept, e


def openbook(d):
    t = ""
    ch = []
    for x in open(os.path.join(d, "book.txt"), encoding="utf-8"):
        v = F.words(x)
        if v and v[0][1] == "title":
            t = v[1][1]
        elif v and v[0][1] == "chapter":
            ch.append((v[1][1], os.path.join(d, v[2][1])))
    return t, ch


def cmd_play(a):
    base = a.story if os.path.isdir(a.story) else os.path.dirname(a.story)
    w = Words(os.path.join(base, "words", a.lang + ".txt") if a.lang else None)
    if os.path.isdir(a.story):
        title, ch = openbook(a.story)
        st = [read(f) for _, f in ch]
    else:
        st = [read(a.story)]
        title = st[0].title
    L = [x.strip("\r\n") for x in open(a.script, encoding="utf-8")] if a.script else [x.strip("\n") for x in sys.stdin]
    out, kept, _ = play(st, title, [x for x in L if x.strip()], w)
    print("\n".join(out))
    if a.keep:
        open(a.keep, "w", encoding="utf-8").write("".join(x + "\n" for x in kept))


def cmd_check(a):
    s = read(a.story)
    print("fine")


# ---- prove ----
def rules(s):
    """what a chapter's result depends on, without texts"""
    j = [s.start, s.carry, {k: v["exits"] for k, v in s.places.items()}, {k: v[1] for k, v in s.things.items()}, {k: v[1] for k, v in s.people.items()}, s.facts,
         [(" ".join(d["do"].lower().split()), d["at"], d["needs"], [x for x in d["acts"] if x[0] != "says"]) for d in s.dos], [(e["kind"], e["id"], e["at"], e["needs"]) for e in s.endings], s.brings, s.keeps]
    if BUG == "texts":
        j.append([v["texts"] for v in s.places.values()])
    return j


def prove_chapter(s, starts):
    p = F.Proof(s, starts, use_slim=BUG != "noslim")
    L = [f"begins {len(starts)} way" + ("s" if len(starts) > 1 else "")]
    L += sorted("cannot be finished with: " + (", ".join(x for x in s.brings if x in b) or "nothing") for b in p.hopeless)
    if BUG == "badtrap":
        p.traps = p.traps[:-1]
    return L + p.lines(), p.outcomes(), len(p.dist), p


def cmd_prove(a):
    if not os.path.isdir(a.story):
        s = read(a.story)
        L, _, n, p = prove_chapter(s, ((),))
        print("\n".join(L[1:]))
        if a.scripts:
            os.makedirs(a.scripts, exist_ok=True)
            for i, (d, c, pl, st) in enumerate(p.traps, 1):
                open(os.path.join(a.scripts, f"trap-{i}.txt"), "w").write("\n".join(p.script(st) + [c]) + "\n")
        if a.stats:
            print(f"stats: situations={n}", file=sys.stderr)
        sys.exit(p.win is None)
    _, ch = openbook(a.story)
    starts, proved, kept, bad = [[]], [], [], False
    if a.cache:
        try:
            os.makedirs(a.cache, exist_ok=True)
        except OSError:
            pass
    for n, f in ch:
        s = read(f)
        st = sorted({tuple(b for b in x if b in s.brings) for x in starts})
        key = hashlib.sha256(json.dumps([rules(s), [list(x) for x in st]], sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        if BUG == "nostarts":
            key = hashlib.sha256(json.dumps(rules(s), sort_keys=True).encode()).hexdigest()
        got = None
        if a.cache:
            try:
                got = json.load(open(os.path.join(a.cache, key)))
                assert got["key"] == key and isinstance(got["lines"], list)
            except Exception:
                got = None
        if got and not (BUG == "chain" and proved):          # chain: after a chapter that was proved all others are too
            kept.append(n)
        else:
            L, o, _, p = prove_chapter(s, tuple(st))
            got = {"key": key, "lines": L, "out": [list(x) for x in o]}
            proved.append(n)
            if a.cache:
                with open(os.path.join(a.cache, key), "w") as g:
                    json.dump(got, g)
        print(f"chapter {n}:")
        for x in got["lines"]:
            print("  " + x)
        bad |= "cannot be finished" in got["lines"]
        starts = got["out"]
        if not starts and n != ch[-1][0]:
            break
    if a.stats:
        print(f"stats: proved={','.join(proved) or '-'} kept={','.join(kept) or '-'}", file=sys.stderr)
    sys.exit(bad)


# ---- why ----
def say(c):
    return ("" if c[0] else "not ") + f"{c[1]} {c[2]}"


class Why:
    def __init__(self, s):
        self.s = s = F.slim(s)
        self.r = r = F.Run(s)
        self.all, q = {s.begin()}, [s.begin()]
        for st in q:
            if r.ending(st):
                continue
            for _, n in r.moves(st):
                if n not in self.all:
                    self.all.add(n)
                    q.append(n)
        self.open = [x for x in self.all if not r.ending(x)]
        self.done = set()
        self.out = []

    def one(self, st, c):
        return (st[0] == c[2]) == c[0] if c[1] == "at" else self.r.one(st, c)

    def never(self, c):
        return not any(self.one(st, c) for st in self.all)

    def verdict(self, cs, things, happens):
        """('never', [c..]) | ('group', [c..]) | ('happens',) | ('late',)"""
        n = [c for c in cs if self.never(c)]
        if n:
            return "never", (n[:1] if BUG == "onereason" else n)
        for k in range(1, len(cs) + 1):
            for g in itertools.combinations(cs, k):
                if not any(all(self.one(st, c) for c in g) for st in things):
                    return "group", list(g)
        return ("happens",) if happens() else ("late",)

    def src(self, head, cs, d, ind, then=None, happens=None):
        v = self.verdict(cs, self.open, happens or (lambda: True))
        if v[0] == "never":
            t = ", ".join(say(c) + ": never" + (" (above)" if c in self.done else "") for c in v[1])
            rest = [c for c in v[1] if c not in self.done]
        elif v[0] == "group":
            t, rest = " + ".join(map(say, v[1])) + ": never together", []
        elif v[0] == "late":
            t, rest = "always too late", []
        else:
            t, rest = "happens", []
            if then and self.never(then):
                t += f", then {say(then)}: never" + (" (above)" if then in self.done else "")
                rest = [then] if then not in self.done else []
        self.out.append("  " * ind + head + ": " + t)
        for c in rest:
            self.explain(c, ind + 1)

    def explain(self, c, ind):
        """what could make c so; c has just been written"""
        if c in self.done:
            return
        self.done.add(c)
        s, n0 = self.s, len(self.out)
        yes, k, x = c

        def dos(*acts, then=False):
            for d in s.dos:
                hit = [a for a in d["acts"] if a[0] in acts and a[1] == x]
                if hit:
                    cs = ([(True, "at", d["at"])] if d["at"] else []) + d["needs"]
                    w = " ".join(d["do"].lower().split())

                    def happens(d=d, w=w):
                        return any(next((e for e in self.r.bywords[w] if (not e["at"] or e["at"] == st[0]) and self.r.all(st, e["needs"])), None) is d for st in self.open)
                    self.src(f'do "{d["do"]}"', cs, d, ind, (True, "at", hit[-1][2]) if then else None, happens)
        if yes and k == "at":
            for p, q in s.places.items():
                for way, to, cs in q["exits"]:
                    if to == x:
                        self.src(f"exit {way} from {p}", [(True, "at", p)] + cs, None, ind)
            dos("goes")
        elif yes and k == "have":
            self.src("take", [(True, "see", x)], None, ind)
            dos("gives")
        elif yes and k == "see":
            w = (s.things.get(x) or s.people.get(x))[1]
            if w not in ("nowhere", "held"):
                self.src(f"lies in {w}", [(True, "at", w)], None, ind)
            dos("puts", then=True)
        elif k == "is":
            dos("sets" if yes else "clears")
        if len(self.out) == n0:
            self.out.append("  " * ind + "nothing does that")

    def ending(self, name):
        s = self.s
        e = next((e for e in s.endings if e["id"] == name), None)
        if not e:
            print(f"no ending {name}", file=sys.stderr)
            sys.exit(2)
        got = [st for st in self.all if self.r.ending(st) is e]
        if got:
            p = F.Proof(s, use_slim=False, good=lambda x: x["id"] == name)
            return [f"{name}: yes, in {p.win}"]
        self.out = [f"{name}: no"]
        cs = ([(True, "at", e["at"])] if e["at"] else []) + e["needs"]
        v = self.verdict(cs, list(self.all), lambda: False)
        if v[0] == "never":
            for c in v[1]:
                if c in self.done:
                    self.out.append(f"  {say(c)}: never (above)")
                else:
                    self.out.append(f"  {say(c)}: never")
                    self.explain(c, 2)
        elif v[0] == "group":
            self.out.append("  " + " + ".join(map(say, v[1])) + ": never together")
        else:
            self.out.append("  always too late")
        return self.out


def cmd_why(a):
    print("\n".join(Why(read(a.story)).ending(a.ending)))


# ---- words ----
def cmd_words(a):
    s = read(a.story)
    w = Words(os.path.join(os.path.dirname(a.story), "words", a.lang + ".txt"))
    t = open(a.story, encoding="utf-8").read()
    texts, ways, cmds = list(OWN), [], list(SIX)
    for raw in t.replace("\r\n", "\n").lstrip("﻿").split("\n"):
        v = F.words(raw)
        if not v:
            continue
        if v[0][1] == "exit":
            ways.append(v[1][1])
        elif v[0][1] == "do":
            cmds.append(" ".join(v[1][1].lower().split()))
        else:
            texts += [x[1] for x in v if x[0] == '"']
    q = lambda x: '"' + x.replace("\\", "\\\\").replace('"', '\\"') + '"'
    out = []
    for x in dict.fromkeys(texts):
        if not w.t.get(x):
            out.append(f'{q(x)} = ""')
    for x in dict.fromkeys(ways):
        if not w.way.get(x):
            out.append(f'way {x} = ""')
    for x in dict.fromkeys(cmds):
        if not w.cmd.get(x):
            out.append(f'cmd {x if x in SIX else q(x)} = ""')
    print("\n".join(out) or "nothing is missing")


def main():
    p = argparse.ArgumentParser(prog="fablelock")
    sp = p.add_subparsers(dest="c", required=True)
    for c, opts in (("play", ("script", "keep", "lang")), ("check", ()), ("prove", ("scripts", "cache")), ("why", ()), ("words", ("lang",))):
        q = sp.add_parser(c)
        q.add_argument("story")
        if c == "why":
            q.add_argument("ending")
        for o in opts:
            q.add_argument("--" + o)
        if c == "prove":
            q.add_argument("--stats", action="store_true")
    a = p.parse_args()
    {"play": cmd_play, "check": cmd_check, "prove": cmd_prove, "why": cmd_why, "words": cmd_words}[a.c](a)


if __name__ == "__main__":
    main()
