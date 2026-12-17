"""Working time the slow way: one set of seconds per question, with datetime. Nothing of the C reference in it. Standard library only."""
import re
from datetime import date, datetime, timedelta

DN = "Mon Tue Wed Thu Fri Sat Sun".split()
E = datetime(1970, 1, 1)


def T(s):
    s = s.replace("T", " ")
    for f in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return int((datetime.strptime(s, f) - E).total_seconds())
        except ValueError:
            pass
    raise ValueError(s)


def S(t):
    d = E + timedelta(seconds=t)
    return d.strftime("%Y-%m-%d %H:%M" + (":%S" if d.second else ""))


def union(v):
    out = []
    for a, b in sorted(v):
        if out and a <= out[-1][1]:
            out[-1][1] = max(b, out[-1][1])
        elif a < b:
            out.append([a, b])
    return [tuple(x) for x in out]


def text(v):
    return ",".join(f"{S(a)}/{S(b)}" for a, b in v) or None


def parse(s):
    return union([tuple(T(x) for x in p.split("/")) for p in s.split(",")])


def meet(v, w):
    return union([(max(a, c), min(b, d)) for a, b in v for c, d in w if max(a, c) < min(b, d)])


def minus(v, w):
    for c, d in w:
        v = [p for a, b in v for p in ((a, min(b, c)), (max(a, d), b)) if p[0] < p[1]]
    return union(v)


class Rule:
    def __init__(r, s):
        r.round = r.eve = r.cycle = 0
        r.lines = []
        for ln in re.split(r"[;\n]", s):
            w = ln.split()
            if not w:
                continue
            if w[0] in ("round", "eve"):
                setattr(r, w[0], int(w[1]))
            elif w[0] == "cycle":
                r.cycle, r.day1 = int(w[1]), date.fromisoformat(w[2])
            else:
                days = set()
                for p in w[0].split(","):
                    a, _, b = p.partition("-")
                    if r.cycle:
                        days |= set(range(int(a) - 1, int(b or a)))
                    else:
                        i, j = DN.index(a), DN.index(b or a)
                        days |= {(i + k) % 7 for k in range((j - i) % 7 + 1)}
                name = ""
                for x in w[1:]:
                    if x[0].isalpha():
                        name = x
                        continue
                    p, q = ((int(z[:2]) * 60 + int(z[3:])) * 60 for z in x.split("-"))
                    r.lines.append((days, name, p, q if q > p else q + 86400))
                    name = ""


class Calendar:
    def __init__(c, rule, changes=(), holidays=(), moved=()):
        c.rules = [(date.min, Rule(rule))] + sorted(((date.fromisoformat(d), Rule(r)) for d, r in changes), key=lambda x: x[0])
        c.hol = {date.fromisoformat(h) for h in holidays}
        c.free = {date.fromisoformat(f): date.fromisoformat(w) for f, w in moved}

    def starts(c, d):
        """[(start, stop, name, round)] of one day"""
        if d in c.hol or d in c.free:
            return []
        r = [r for s, r in c.rules if s <= d][-1]
        like = min((f for f, w in c.free.items() if w == d), default=d)
        k = (like - r.day1).days % r.cycle if r.cycle else like.weekday()
        t = int((datetime(d.year, d.month, d.day) - E).total_seconds())
        v = [[t + a, t + b, n, r.round] for days, n, a, b in r.lines if k in days]
        if r.eve and v and d + timedelta(1) in c.hol:
            m = max(x[0] for x in v)
            for x in v:
                if x[0] == m:
                    x[1] -= r.eve * 60
        return [x for x in v if x[0] < x[1]]

    def spans(c, a, b, shift=None):
        d, v = (E + timedelta(seconds=a)).date() - timedelta(2), []
        while True:
            v += [x for x in c.starts(d) if not shift or x[2] == shift]
            d += timedelta(1)
            if int((datetime(d.year, d.month, d.day) - E).total_seconds()) > b:
                break
        return [p for p in meet([(x[0], x[1]) for x in v], [(a, b)])] if a < b else [], v

    def minutes(c, a, b, shift=None, rounded=False):
        u, v = c.spans(a, b, shift)
        t = 0
        for p, q in u:
            n = (q - p) / 60
            r = min((x for x in v if x[1] > p and x[0] < q), key=lambda x: x[0])[3]
            if rounded and r:
                n = n // r * r + (r if 2 * (n % r) >= r else 0)
            t += n
        return int(t) if t == int(t) else t

    def after(c, a, minutes, shift=None):
        need = round(minutes * 60)
        if not need:
            return a
        k = 1
        while k < 8000:
            n = c.minutes(a, a + k * 86400, shift) * 60
            if n >= need:
                for p, q in c.spans(a, a + k * 86400, shift)[0]:
                    if q - p >= need:
                        return p + need
                    need -= q - p
            k *= 2
        return None

    def slot(c, busy, a, minutes):
        for p, q in minus(c.spans(a, a + 400 * 86400)[0], busy):
            if q - p >= minutes * 60:
                return [(p, p + minutes * 60)]
        return None


def depth(v):
    return max((sum(a <= x < b for a, b in v) for x, _ in v), default=0)
