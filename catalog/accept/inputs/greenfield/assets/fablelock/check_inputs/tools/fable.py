"""An engine for .fab stories (docs/LANGUAGE.md, RULES.md, PLAY.md, CARRY.md, PROVE.md, BOOK.md): parse, play, prove. Standard library only.
It assumes a correct file. As a judge:
  fable.py traps STORY REPORT SCRIPTS_DIR        the trap lines of a report against the story, every script played
  fable.py book DIR REPORT                       the same for a book: trap lines per chapter, no scripts
"""
import os
import sys
from collections import deque


def words(line):
    """a line into tokens: ('"', text) or ('w', word); comma is a word"""
    out, i, n = [], 0, len(line)
    while i < n:
        c = line[i]
        if c in " \t":
            i += 1
        elif c == "#":
            break
        elif c == '"':
            j, s = i + 1, ""
            while j < n and line[j] != '"':
                if line[j] == "\\" and j + 1 < n:
                    j += 1
                s += line[j]
                j += 1
            out.append(('"', s))
            i = j + 1
        elif c == ",":
            out.append(("w", ","))
            i += 1
        else:
            j = i
            while j < n and line[j] not in ' \t,"#':
                j += 1
            out.append(("w", line[i:j]))
            i = j
    return out


class Story:
    def __init__(self, text):
        self.title, self.start, self.carry = "", "", 0
        self.places, self.things, self.people, self.facts = {}, {}, {}, {}
        self.dos, self.endings = [], []
        self.brings, self.keeps = [], []
        cur = None
        for raw in text.replace("\r\n", "\n").lstrip("﻿").split("\n"):
            t = words(raw)
            if not t:
                continue
            v = [x[1] for x in t]
            k = v[0]
            if not raw.startswith("  "):
                cur = None
                if k == "title":
                    self.title = v[1]
                elif k == "start":
                    self.start = v[1]
                elif k == "carry":
                    self.carry = int(v[1])
                elif k == "place":
                    cur = self.places[v[1]] = {"name": v[2], "texts": [], "exits": []}
                elif k in ("thing", "person"):
                    (self.things if k == "thing" else self.people)[v[1]] = (v[2], v[4] if v[3] == "in" else v[3])
                elif k == "fact":
                    self.facts[v[1]] = v[2:] == ["true"]
                elif k == "do":
                    cur = {"do": v[1], "at": v[3] if len(v) > 2 else "", "needs": [], "acts": []}
                    self.dos.append(cur)
                elif k == "ending":
                    i = 4 if len(v) > 3 else 3
                    cur = {"kind": v[1], "id": v[2], "name": v[3], "at": v[5] if len(v) > 4 else "", "needs": [], "texts": []}
                    self.endings.append(cur)
                elif k in ("brings", "keeps"):
                    setattr(self, k, getattr(self, k) + [x for x in v[1:] if x != ","])
                else:
                    raise ValueError(raw)
            elif k == "needs":
                cur["needs"] += conds(v[1:])
            elif k == "exit":
                cur["exits"].append((v[1], v[2], conds(v[4:])))
            elif k == "text":
                if v[1:2] == ["when"] and t[1][0] == "w":
                    cur["texts"].append((v[-1], conds(v[2:-1]), False))
                elif v[1:2] == ["once"] and t[1][0] == "w":
                    cur["texts"].append((v[2], [], True))
                else:
                    cur["texts"].append((v[1], [], False))
            elif k == "puts":
                cur["acts"].append(("puts", v[1], v[3]))
            elif k in ("gives", "takes", "sets", "clears", "goes", "says"):
                cur["acts"].append((k, v[1], ""))
            else:
                raise ValueError(raw)

    # state: (place, where of every thing and person, facts)
    def begin(self, brought=None):
        w = [(x[1] if x[1] != "nowhere" else "") for x in list(self.things.values()) + list(self.people.values())]
        f = list(self.facts.values())
        for b in brought or ():
            if b in self.things:
                w[list(self.things).index(b)] = "held"
            elif b in self.facts:
                f[list(self.facts).index(b)] = True
        return (self.start, tuple(w), tuple(f))


def conds(v):
    out, i = [], 0
    while i < len(v):
        neg = v[i] == "not"
        i += neg
        out.append((not neg, v[i], v[i + 1]))
        i += 3
    return out


class Run:
    """a story with the indexes it needs"""

    def __init__(self, s):
        self.s = s
        self.ix = {n: i for i, n in enumerate(list(s.things) + list(s.people))}
        self.fx = {n: i for i, n in enumerate(s.facts)}
        self.bywords = {}
        for d in s.dos:
            self.bywords.setdefault(" ".join(d["do"].lower().split()), []).append(d)

    def one(self, st, c):
        yes, k, x = c
        p, w, f = st
        v = w[self.ix[x]] == "held" if k == "have" else w[self.ix[x]] == p if k == "see" else f[self.fx[x]]
        return v == yes

    def all(self, st, cs):
        return all(self.one(st, c) for c in cs)

    def ending(self, st):
        for e in self.s.endings:
            if (not e["at"] or e["at"] == st[0]) and self.all(st, e["needs"]):
                return e
        return None

    def hands(self, w):
        return sum(x == "held" for x in w[:len(self.s.things)])

    def full(self, w):
        return bool(self.s.carry) and self.hands(w) >= self.s.carry

    def act(self, st, d):
        """(new state, says) or None when hands would be too full"""
        p, w, f = st
        w, f, says = list(w), list(f), []
        for k, a, b in d["acts"]:
            if k == "gives":
                w[self.ix[a]] = "held"
            elif k == "takes":
                w[self.ix[a]] = ""
            elif k == "puts":
                w[self.ix[a]] = b
            elif k == "sets":
                f[self.fx[a]] = True
            elif k == "clears":
                f[self.fx[a]] = False
            elif k == "goes":
                p = b or a
            else:
                says.append(a)
        if self.s.carry and self.hands(w) > self.s.carry and self.hands(w) > self.hands(st[1]):
            return None
        return (p, tuple(w), tuple(f)), says

    def step(self, st, cmd):
        """(answer kind, new state, texts): kind ok | place | no"""
        s = self.s
        p, w, f = st
        c = " ".join(cmd.lower().split())
        if c in self.bywords:
            for d in self.bywords[c]:
                if (not d["at"] or d["at"] == p) and self.all(st, d["needs"]):
                    r = self.act(st, d)
                    if r is None:
                        return "no", st, ["Your hands are full."]
                    return ("place" if r[0][0] != p else "ok"), r[0], r[1]
            return "no", st, ["Not now."]
        v = c.split(" ")
        if c == "look":
            return "place", st, []
        if c == "things":
            h = [x[0] for i, x in enumerate(s.things.values()) if w[i] == "held"]
            return "no", st, ["You have: " + ", ".join(h) + "." if h else "You have nothing."]
        if len(v) == 2 and v[0] in ("take", "drop"):
            t = v[1]
            i = self.ix.get(t) if t in s.things else None
            if v[0] == "take":
                if i is None or w[i] != p:
                    return "no", st, ["There is no such thing here."]
                if self.full(w):
                    return "no", st, ["Your hands are full."]
                return "ok", (p, w[:i] + ("held",) + w[i + 1:], f), [f"Taken: {s.things[t][0]}."]
            if i is None or w[i] != "held":
                return "no", st, ["You do not have that."]
            return "ok", (p, w[:i] + (p,) + w[i + 1:], f), [f"Dropped: {s.things[t][0]}."]
        way = v[1] if len(v) == 2 and v[0] == "go" else v[0] if len(v) == 1 else None
        if way is not None:
            for x, to, cs in s.places[p]["exits"]:
                if x == way and self.all(st, cs):
                    return "place", (to, w, f), []
            if len(v) == 2 or any(x[0] == way for q in s.places.values() for x in q["exits"]):
                return "no", st, ["You cannot go that way."]
        return "no", st, ["I do not know how to do that."]

    def show(self, st, seen=None, tr=lambda x: x):
        s, (p, w, f) = self.s, st
        q = s.places[p]
        out = [tr(q["name"])]
        first = seen is not None and p not in seen
        if seen is not None:
            seen.add(p)
        for t, cs, once in q["texts"]:
            if self.all(st, cs) and (not once or first):
                out.append(tr(t))
        here = [tr(x[0]) for n, x in list(s.things.items()) + list(s.people.items()) if w[self.ix[n]] == p]
        if here:
            out.append("You see: " + ", ".join(here) + ".")
        ways = [x for x, _, cs in q["exits"] if self.all(st, cs)]
        if ways:
            out.append("Ways: " + ", ".join(ways) + ".")
        return out

    def moves(self, st, only=None):
        """every command that changes something here, with the new state"""
        s, (p, w, f) = self.s, st
        out = []
        for x, to, cs in s.places[p]["exits"]:
            if x not in self.bywords and self.all(st, cs):
                out.append((f"go {x}", (to, w, f)))
        for i, t in enumerate(s.things):
            if only is not None and t not in only:
                continue
            if w[i] == p and not self.full(w):
                out.append((f"take {t}", (p, w[:i] + ("held",) + w[i + 1:], f)))
            elif w[i] == "held":
                out.append((f"drop {t}", (p, w[:i] + (p,) + w[i + 1:], f)))
        for c, ds in self.bywords.items():
            for d in ds:
                if (not d["at"] or d["at"] == p) and self.all(st, d["needs"]):
                    r = self.act(st, d)
                    if r:
                        out.append((c, r[0]))
                    break
        # the same way twice: only the first counts
        seen, res = set(), []
        for c, n in out:
            if c not in seen:
                seen.add(c)
                res.append((c, n))
        return res


def slim(s):
    """the story without what no condition ever asks for (PROVE.md: souvenirs)"""
    asked = {c[2] for e in s.endings for c in e["needs"]} | {c[2] for d in s.dos for c in d["needs"]} | {c[2] for q in s.places.values() for x in q["exits"] for c in x[2]} | set(s.keeps)
    if s.carry:         # what a `do` puts into your hands can fill them
        asked |= {x[1] for d in s.dos for x in d["acts"] if x[0] == "gives"}
    z = Story("")
    z.title, z.start, z.carry, z.places, z.endings, z.brings, z.keeps = s.title, s.start, s.carry, s.places, s.endings, s.brings, s.keeps
    z.things = {n: x for n, x in s.things.items() if n in asked}
    z.people = {n: x for n, x in s.people.items() if n in asked}
    z.facts = {n: x for n, x in s.facts.items() if n in asked}
    keep = set(z.things) | set(z.people) | set(z.facts)
    z.dos = [{**d, "acts": [a for a in d["acts"] if a[0] == "goes" or a[0] != "says" and a[1] in keep]} for d in s.dos]
    return z


class Proof:
    def __init__(self, s, starts=(None,), use_slim=True, good=lambda e: e["kind"] in ("good", "next")):
        """starts: things and facts brought, one tuple per beginning"""
        z = slim(s) if use_slim else s
        self.r = r = Run(z)
        self.starts = starts
        self.prev, dist, q = {}, {}, deque()
        for i, b in enumerate(starts):
            st = z.begin(b)
            if st not in dist:
                dist[st] = 0
                self.prev[st] = (i, None)
                q.append(st)
        back, self.ends, wins = {}, {}, []
        while q:
            st = q.popleft()
            e = r.ending(st)
            if e:
                self.ends.setdefault(e["id"], []).append(st)
                if good(e):
                    wins.append(st)
                continue
            for c, n in r.moves(st):
                if n == st:
                    continue
                back.setdefault(n, []).append((st, c))
                if n not in dist:
                    dist[n] = dist[st] + 1
                    self.prev[n] = (st, c)
                    q.append(n)
        self.dist = dist
        hope, q = set(wins), deque(wins)
        while q:
            for st, _ in back.get(q.popleft(), ()):
                if st not in hope:
                    hope.add(st)
                    q.append(st)
        self.hope = hope
        self.win = min((dist[x] for x in wins), default=None)
        ended = {x for v in self.ends.values() for x in v}
        tr = {}
        for n, v in back.items():
            if n in hope or n in ended:
                continue
            for st, c in v:
                if st in hope:
                    k = (st[0], c)
                    if k not in tr or dist[st] + 1 < tr[k][0]:
                        tr[k] = (dist[st] + 1, st)
        self.traps = sorted((d, c, p, st) for (p, c), (d, st) in tr.items())
        self.hopeless = [b for b in starts if z.begin(b) not in hope and z.begin(b) not in ended]

    def script(self, st):
        out = []
        while self.prev[st][1] is not None:
            st, c = self.prev[st]
            out.append(c)
        return out[::-1]

    def outcomes(self):
        """what the next chapter can be given: sets of kept names"""
        s, r = self.r.s, self.r
        got = set()
        for e in s.endings:
            if e["kind"] == "next":
                for st in self.ends.get(e["id"], ()):
                    got.add(tuple(k for k in s.keeps if (st[1][r.ix[k]] == "held" if k in s.things else st[2][r.fx[k]])))
        return sorted(got)

    def lines(self):
        out = [f"can be finished in {self.win}" if self.win is not None else "cannot be finished"]
        for d, c, p, _ in self.traps:
            out.append(f"trap {d}: {c} (at {p})")
        out.append("no traps" if not self.traps else f"{len(self.traps)} trap" + ("s" if len(self.traps) > 1 else ""))
        return out


def book(d):
    """[(name, story)] of a book folder"""
    out = []
    for x in open(os.path.join(d, "book.txt"), encoding="utf-8"):
        t = words(x)
        if t and t[0][1] == "chapter":
            out.append((t[1][1], Story(open(os.path.join(d, t[2][1]), encoding="utf-8").read())))
    return out


def prove_book(d):
    starts, res = [()], []
    for n, s in book(d):
        p = Proof(s, tuple(tuple(b for b in st if b in s.brings) for st in starts))
        res.append((n, p))
        starts = p.outcomes()
        if not starts:
            break
    return res


def same(got, want):
    g, w = [x for x in got if x.startswith("trap ")], [x for x in want if x.startswith("trap ")]
    fin = [x for x in got if "be finished" in x] == [x for x in want if "be finished" in x]
    return f"finish={'ok' if fin else 'wrong'} traps={len(w)} found={len(set(g) & set(w))} wrong={len(set(g) - set(w))} order={'ok' if [x for x in g if x in w] == [x for x in w if x in g] else 'wrong'}"


def judge(s, got, folder, name):
    p = Proof(s)
    r, good = Run(s), 0
    n = [x for x in got if x.startswith("trap ")]
    for i, x in enumerate(n, 1):
        f = os.path.join(folder, f"trap-{i}.txt")
        if not os.path.exists(f):
            continue
        cs = [c for c in open(f, encoding="utf-8").read().split("\n") if c.strip()]
        st, zt, ok, before = s.begin(), p.r.s.begin(), bool(cs), None
        for c in cs:
            if r.ending(st):
                ok = False
            before = zt
            _, st, _ = r.step(st, c)
            _, zt, _ = p.r.step(zt, c)
        want = x.split(": ", 1)[1].rsplit(" (at ", 1)
        good += ok and before in p.hope and zt not in p.hope and not r.ending(st) and len(cs) == int(x.split()[1].rstrip(":")) and " ".join(cs[-1].lower().split()) == want[0] and before[0] == want[1].rstrip(")")
    print(f"{name}: {same(got, p.lines())} scripts={good}/{len(n)}")


def main():
    a = sys.argv[1:]
    if a[0] == "traps":
        got = open(a[2], encoding="utf-8").read().split("\n")
        s = Story(open(a[1], encoding="utf-8").read())
        judge(s, got, a[3], "as written")
        if s.carry:
            s.carry = 0
            judge(s, got, a[3], "without carry")
    elif a[0] == "book":
        got, cur = {}, None
        for x in open(a[2], encoding="utf-8").read().split("\n"):
            if x.startswith("chapter "):
                cur = got[x[8:].rstrip(":")] = []
            elif cur is not None:
                cur.append(x.strip())
        for n, p in prove_book(a[1]):
            print(n + ": " + same(got.get(n, []), p.lines()))


if __name__ == "__main__":
    main()
