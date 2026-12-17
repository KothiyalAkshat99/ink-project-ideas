"""The rules language of docs/LANGUAGE.md and docs/FOUR-ROWS.md, an engine for it, think, and tables."""
import os
import re

BUG = os.environ.get("REF_BUG", "")
LAPS = 200
NAME = ("south", "north")


class Bad(Exception):
    pass


def num(w, ln):
    if not w.isdigit():
        raise Bad(f"line {ln}: a number is missing before {w!r}")
    return int(w)


def conds(words, ln):
    """list of (what, lo, hi or None)"""
    out, i = [], 0
    neg = False
    w = words
    while i < len(w):
        x = w[i]
        if x == "not":
            neg = True
            i += 1
            if i == len(w):
                raise Bad(f"line {ln}: not what")
            continue
        if x == "has":
            if i + 1 >= len(w):
                raise Bad(f"line {ln}: has what")
            lo = num(w[i + 1], ln)
            hi = lo
            i += 2
            if w[i:i + 2] == ["or", "more"]:
                hi, i = 999, i + 2
            elif i + 1 < len(w) and w[i] == "to":
                hi, i = num(w[i + 1], ln), i + 2
            elif i + 1 < len(w) and w[i] == "or":
                out.append(("has", {lo, num(w[i + 1], ln)}, neg))
                i, neg = i + 2, False
                continue
            out.append(("has", set(range(lo, hi + 1)), neg))
        elif x == "opposite":
            if i + 1 >= len(w) or w[i + 1] not in ("full", "empty"):
                raise Bad(f"line {ln}: opposite full or opposite empty")
            out.append(("opp" + w[i + 1], None, neg))
            i += 2
        elif x in ("own", "theirs", "front", "back", "store", "empty", "full", "house"):
            out.append((x, None, neg))
            i += 1
        elif re.fullmatch(r"[ab]\d+", x):
            out.append(("hole", x, neg))
            i += 1
        else:
            raise Bad(f"line {ln}: unknown word {x!r}")
        neg = False
    return out


ACTIONS = {"stop", "again", "go on", "capture", "take", "take opposite", "take both", "take back", "take back not all", "choose"}


class Game:
    def __init__(g, text, name="?"):
        g.name, g.edition, g.R, g.H = None, 1, None, None
        g.start, g.hand, g.store, g.skip = None, 0, False, False
        g.house, g.end, g.win, g.front = None, False, "most", False
        g.moves, g.rules, used = [], {"stop": []}, []
        block = None
        for ln, raw in enumerate(text.replace("\r\n", "\n").split("\n"), 1):
            x = raw.split("#")[0].rstrip()
            if not x.strip():
                continue
            if x[0] in " \t":
                if block is None:
                    raise Bad(f"line {ln}: belongs to no rule")
                if ":" not in x:
                    raise Bad(f"line {ln}: CONDITIONS: ACTION")
                c, a = x.rsplit(":", 1)
                a = " ".join(a.split())
                if a not in ACTIONS:
                    raise Bad(f"line {ln}: unknown action {a!r}")
                block.append((None if c.split() == ["else"] else conds(c.split(), ln), a))
                continue
            block = None
            w = x.split()
            k = w[0]
            if k == "game" and len(w) > 1:
                g.name = " ".join(w[1:])
            elif k == "edition" and len(w) == 2:
                g.edition = num(w[1], ln)
            elif k == "board" and len(w) == 4 and w[2] == "x" and w[1] in ("1", "2"):
                g.R, g.H = int(w[1]), num(w[3], ln)
            elif k == "seeds" and len(w) > 1:
                if g.R is None:
                    raise Bad(f"line {ln}: the board comes first")
                if len(w) == 2 and w[1].isdigit():
                    g.start = [int(w[1])] * (g.R * g.H)
                else:
                    g.start = [0] * (g.R * g.H)
                    for y in w[1:]:
                        m = re.fullmatch(r"([ab]\d+)=(\d+)", y)
                        i = g.hole(m[1]) if m else None
                        if i is None:
                            raise Bad(f"line {ln}: no such hole {y!r}")
                        g.start[i] = int(m[2])
            elif k == "hand" and len(w) == 2:
                g.hand = num(w[1], ln)
            elif x == "store yes" or x == "store no":
                g.store = w[1] == "yes"
            elif x == "skip start":
                g.skip = True
            elif k == "house" and len(w) == 2 and g.R and g.hole(w[1]) is not None:
                g.house = g.hole(w[1])
            elif x == "end empty side":
                g.end = True
            elif x in ("win most", "win last"):
                g.win = w[1]
            elif x == "lose front empty":
                g.front = True
            elif k == "move":
                m = re.fullmatch(r"move ([^:]+): *(.*)", x)
                if not m:
                    raise Bad(f"line {ln}: move NAME: ...")
                P = [p.split() for p in m[2].split(";")]
                mv = dict(name=m[1].strip(), feed=False, must=False, take=None, dir=None, then=None, ln=ln)
                f = P[0]
                if f[:1] == ["from"]:
                    mv["put"], mv["where"] = False, conds(f[1:], ln)
                elif f[:3] == ["put", "1", "in"]:
                    mv["put"], mv["where"] = True, conds(f[3:], ln)
                else:
                    raise Bad(f"line {ln}: from ... or put 1 in ...")
                for p in P[1:]:
                    s = " ".join(p)
                    if s in ("right", "left", "either") or s == "capture" and mv["put"]:
                        mv["dir"] = s
                    elif s == "must feed":
                        mv["feed"] = True
                    elif s == "must capture":
                        mv["must"] = True
                    elif p[:1] == ["take"] and len(p) == 2:
                        mv["take"] = num(p[1], ln)
                    elif p[:1] == ["then"] and len(p) > 1:
                        mv["then"] = " ".join(p[1:])
                        used.append((ln, mv["then"]))
                    else:
                        raise Bad(f"line {ln}: unknown part {s!r}")
                if not mv["dir"]:
                    raise Bad(f"line {ln}: which direction")
                if not mv["then"]:
                    raise Bad(f"line {ln}: then what")
                g.moves.append(mv)
            elif k == "rule" and len(w) > 1:
                block = g.rules.setdefault(" ".join(w[1:]), [])
            else:
                raise Bad(f"line {ln}: unknown line {x.strip()!r}")
        for ln, u in used:
            if u not in g.rules:
                raise Bad(f"line {ln}: there is no rule {u!r}")
        for v, t in ((g.name, "game"), (g.R, "board"), (g.start, "seeds"), (g.moves, "move")):
            if not v:
                raise Bad(f"line 1: {t} is missing")
        n = g.n = g.R * g.H
        # holes of a player: 0..H-1 front, H..2H-1 back; on the board: player p's hole i is p*n+i; 2n, 2n+1 the stores
        g.loop = []
        for p in (0, 1):
            if g.R == 2:
                L = [p * n + i for i in range(g.H)] + [p * n + g.H + i for i in reversed(range(g.H))]
            else:
                L = [p * n + i for i in range(g.H)] + ([2 * n + p] if g.store else []) + [(1 - p) * n + i for i in range(g.H)]
            g.loop.append((dict(zip(L, L[1:] + L[:1])), dict(zip(L[1:] + L[:1], L))))

    def hole(g, t):
        r, i = "ab".index(t[0]), int(t[1:])
        return r * g.H + i - 1 if r < g.R and 1 <= i <= g.H else None

    def hname(g, i):
        return "ab"[i // g.H] + str(i % g.H + 1)

    def begin(g):
        return State(g.start * 2, [0, 0], [g.hand] * 2, [g.house is not None] * 2, 0)

    # ---- one hole, seen by player p ----
    def holds(g, C, s, p, h, before):
        """h: index on the board; before: seeds that were in it before the last one came"""
        n, H = g.n, g.H
        for w, v, neg in C or ():
            st = h >= 2 * n
            if w == "store":
                r = st
            elif st:
                r = False
            else:
                own, i = h // n == p, h % n
                if w == "own":
                    r = own
                elif w == "theirs":
                    r = not own
                elif w == "front":
                    r = own and i < H
                elif w == "back":
                    r = own and i >= H
                elif w == "full":
                    r = before > 0
                elif w == "empty":
                    r = before == 0
                elif w == "has":
                    r = s.b[h] in v
                elif w == "house":
                    r = own and i == g.house and s.house[p]
                elif w == "hole":
                    r = own and i == g.hole(v)
                else:
                    r = i < H and (s.b[g.opp(h)] > 0) == (w == "oppfull")
            if r == neg:
                return False
        return True

    def opp(g, h):
        return (1 - h // g.n) * g.n + g.H - 1 - h % g.n

    def ways(g, mv, h):
        """directions for a move from hole h (0 right, 1 left)"""
        if mv["dir"] == "capture":
            i = h % g.n
            return (0,) if i < 2 else (1,) if i >= g.H - 2 else (0, 1)
        return {"right": (0,), "left": (1,), "either": (0, 1)}[mv["dir"]]

    def play(g, s, mv, h, d, star, tell=None):
        """(state after, met a choice) or None when this is no move of its kind. s is not changed"""
        s = s.copy()
        p, n, b = s.turn, g.n, s.b
        nx = g.loop[p]
        start, again, chose = h, False, False
        say = tell.append if tell is not None else lambda x: None
        nm = lambda x: "the store" if x >= 2 * n else ("" if x // n == p else "their ") + g.hname(x % n)
        WAY = ("right", "left")

        def lose(x):
            if x < 2 * n and g.house is not None and x % n == g.house:
                s.house[x // n] = False

        def sow(k, at, d, skip=None):
            """k seeds, the first into `at`; gives the last hole and what was in it before"""
            for j in range(k):
                if skip is not None and at == skip:
                    at = nx[d][at]
                if at >= 2 * n:
                    was = s.store[at - 2 * n]
                    s.store[at - 2 * n] += 1
                else:
                    was = b[at]
                    b[at] += 1
                last = at
                at = nx[d][at]
            return last, was

        def grab(h, d):
            i = h % n
            d = 0 if i < 2 else 1 if i >= g.H - 2 else d
            o = g.opp(h)
            k = b[o]
            b[o] = 0
            lose(o)
            at = p * n + (0 if d == 0 else g.H - 1)
            say(f"capture {k} from {nm(o)}, sow from {nm(at)} {WAY[d]}")
            r = sow(k, at, d)
            say(f"last in {nm(r[0])}")
            return r, d

        if mv["put"]:
            s.hand[p] -= 1
            b[h] += 1
            say(f"put 1 in {nm(h)}")
        rule = g.rules[mv["then"]]
        if mv["dir"] == "capture":
            (last, was), d = grab(h, d)
        else:
            k = b[h] if mv["take"] is None else min(mv["take"], b[h])
            b[h] -= k
            if mv["take"] is None:
                lose(h)
            say(f"take {k} from {nm(h)}, sow {WAY[d]}")
            last, was = sow(k, nx[d][h], d, h if g.skip else None)
            say(f"last in {nm(last)}")
        laps = 0
        while True:
            act = next((a for c, a in rule if c is None or g.holds(c, s, p, last, was)), "stop")
            if laps == 0 and mv["must"] and act != "capture":
                return None
            laps += 1
            if laps > LAPS:
                return None
            if act == "choose":
                chose = True
                act = "go on" if star else "stop"
            if act == "capture":
                if last >= 2 * n or not b[g.opp(last)]:
                    act = "stop"
                else:
                    (last, was), d = grab(last, d)
                    continue
            if act == "go on" and last < 2 * n:
                k = b[last]
                b[last] = 0
                lose(last)
                say(f"go on with {k} from {nm(last)}")
                last, was = sow(k, nx[d][last], d)
                say(f"last in {nm(last)}")
                continue
            if act == "again":
                again = True
                say("again")
                break
            if act.startswith("take") and last < 2 * n:
                if act == "take back" or act == "take back not all":
                    c = next(c for c, a in rule if c is None or g.holds(c, s, p, last, was))
                    L, x = [], last
                    while x < 2 * n and b[x] and g.holds([z for z in c or () if z[0] not in ("full", "empty")], s, p, x, 1):
                        L.append(x)
                        x = nx[1 - d][x]
                        if x == last:
                            break
                    if act == "take back not all" and sum(b[(1 - p) * n:(2 - p) * n]) == sum(b[x] for x in L if x // n != p):
                        say("that would be all, take nothing")
                        L = []
                else:
                    L = {"take": [last], "take opposite": [g.opp(last)], "take both": [last, g.opp(last)]}[act]
                for x in L:
                    if b[x]:
                        say(f"take {b[x]} from {nm(x)}")
                    s.store[p] += b[x]
                    b[x] = 0
                    lose(x)
            break
        if mv["feed"] and not sum(b[(1 - p) * n:(2 - p) * n]):
            return None
        say("stop") if not again else None
        s.turn = p if again else 1 - p
        return s, chose

    def legal(g, s):
        """[(text, state after)] in the order of the language page"""
        p, n = s.turn, g.n
        for mv in g.moves:
            if mv["put"] != (s.hand[p] > 0):
                continue
            out = []
            for i in range(n):
                h = p * n + i
                if not mv["put"] and not s.b[h] or not g.holds(mv["where"], s, p, h, s.b[h]):
                    continue
                for d in g.ways(mv, h):
                    t = g.hname(i) + ("><"[d] if mv["dir"] in ("either", "capture") else "")
                    r = g.play(s, mv, h, d, False)
                    if r:
                        out.append((t, r[0], (mv, h, d, False)))
                    if r is None or r[1]:
                        r = g.play(s, mv, h, d, True)
                        if r and r[1]:
                            out.append((t + "*", r[0], (mv, h, d, True)))
            if out:
                return out
        return []

    def over(g, s, legal=None):
        """None or (south, north, winner 0, 1 or None); legal: the moves, if they are known"""
        n = g.n
        sides = [sum(s.b[:n]), sum(s.b[n:2 * n])]
        if g.win == "last":
            if g.front:
                e = [not any(s.b[p * n:p * n + g.H]) for p in (0, 1)]
                for p in (s.turn, 1 - s.turn):
                    if e[p]:
                        return (0, 0, 1 - p)
            return (0, 0, 1 - s.turn) if not (g.legal(s) if legal is None else legal) else None
        if g.end and 0 in sides or not (g.legal(s) if legal is None else legal):
            return g.count(s)
        return None

    def count(g, s):
        n = g.n
        a, b = s.store[0] + sum(s.b[:n]) + s.hand[0], s.store[1] + sum(s.b[n:2 * n]) + s.hand[1]
        return (a, b, 0 if a > b else 1 if b > a else None)


class State:
    __slots__ = ("b", "store", "hand", "house", "turn")

    def __init__(s, b, store, hand, house, turn):
        s.b, s.store, s.hand, s.house, s.turn = b, store, hand, house, turn

    def copy(s):
        return State(s.b[:], s.store[:], s.hand[:], s.house[:], s.turn)

    def key(s):
        return tuple(s.b), tuple(s.store), tuple(s.hand), tuple(s.house), s.turn


# ---- pictures and positions ----
def picture(g, s):
    n, H = g.n, g.H
    w = lambda L: "".join(f"{x:>4}" for x in L)

    def row(p, r):
        v = [str(s.b[p * n + r * H + i]) + ("*" if g.house == r * H + i and s.house[p] else "") for i in range(H)]
        v = [x if x.endswith("*") else x + " " for x in (v if p == 0 else v[::-1])]
        e = []
        if r == 0:
            if g.win == "most":
                e.append(f"store {s.store[p]}")
            if g.hand:
                e.append(f"hand {s.hand[p]}")
        return f"  {'ab'[r]}  " + "".join(f"{x:>5}" for x in v) + ("   " + "  ".join(e) if e else "")
    L = ["north" + "".join(f"{i:>4} " for i in range(H, 0, -1))]
    L += [row(1, r) for r in reversed(range(g.R))] + [row(0, r) for r in range(g.R)]
    L += ["south" + "".join(f"{i:>4} " for i in range(1, H + 1))]
    return "\n".join(x.rstrip() for x in L) + "\n"


def position(g, s):
    n, H = g.n, g.H
    L = []
    for p in (0, 1):
        for r in range(g.R):
            L.append(f"{NAME[p]} {'ab'[r]} " + " ".join(map(str, s.b[p * n + r * H:p * n + r * H + H])))
        if g.win == "most":
            L.append(f"{NAME[p]} store {s.store[p]}")
        if g.hand:
            L.append(f"{NAME[p]} hand {s.hand[p]}")
        if g.house is not None:
            L.append(f"{NAME[p]} house {'yes' if s.house[p] else 'no'}")
    return "\n".join(L) + f"\nturn {NAME[s.turn]}\n"


def read_position(g, t):
    s = g.begin()
    s.b = [0] * (2 * g.n)
    s.hand = [0, 0]
    for x in t.split("\n"):
        w = x.split("#")[0].split()
        if not w:
            continue
        if w[0] == "turn":
            s.turn = NAME.index(w[1])
            continue
        p = NAME.index(w[0])
        if w[1] in "ab":
            a = p * g.n + "ab".index(w[1]) * g.H
            assert len(w) == 2 + g.H
            s.b[a:a + g.H] = map(int, w[2:])
        elif w[1] == "store":
            s.store[p] = int(w[2])
        elif w[1] == "hand":
            s.hand[p] = int(w[2])
        elif w[1] == "house":
            s.house[p] = w[2] == "yes"
    return s


# ---- think ----
def worth(g, s, p, ov):
    """docs/THINK.md: for player p"""
    if g.win == "last":
        if ov:
            return 100 if ov[2] == p else -100
        n = g.n
        v = [sum(s.b[q * n:q * n + n]) + s.hand[q] for q in (0, 1)]
        return v[p] - v[1 - p]
    v = ov or s.store
    return v[p] - v[1 - p]


class Think:
    def __init__(t, g):
        t.g, t.moves = g, 0

    def search(t, s, depth, a, b):
        """value for s.turn within (a, b), fail-soft"""
        g = t.g
        L = None
        if depth == 0:
            return worth(g, s, s.turn, g.over(s))
        L = g.legal(s)
        ov = g.over(s, L)
        if ov:
            return worth(g, s, s.turn, ov)
        t.moves += len(L)
        best = -10 ** 6
        for _, q, _ in (sorted(L, key=lambda m: -(m[1].store[s.turn] - s.store[s.turn])) if g.win == "most" else L):
            v = t.search(q, depth - 1, a, b) if q.turn == s.turn else -t.search(q, depth - 1, -b, -a)
            if v > best:
                best = v
                a = max(a, v)
                if a >= b:
                    break
        return best

    def all(t, s, depth):
        """[(move, value)] every value exact"""
        out = []
        for m, q, _ in t.g.legal(s):
            t.moves += 1
            out.append((m, t.search(q, depth - 1, -10 ** 6, 10 ** 6) if q.turn == s.turn else -t.search(q, depth - 1, -10 ** 6, 10 ** 6)))
        return out

    def best(t, s, depth, workers=1):
        L = t.g.legal(s)
        t.moves += len(L)
        a, pick = -10 ** 6, None
        for i, (m, q, _) in enumerate(L):
            lo = a
            if BUG == "race" and workers > 1 and i:
                lo = a - 1          # a bound that came late: a value that only ties looks like a better one
            v = t.search(q, depth - 1, lo, 10 ** 6) if q.turn == s.turn else -t.search(q, depth - 1, -10 ** 6, -lo)
            if v > a or pick is None or BUG == "race" and workers > 1 and v == a:
                a, pick = v, m
        return pick, a


# ---- tables ----
def boards(n, k):
    """all ways to put exactly k seeds into n holes"""
    if n == 1:
        yield (k,)
        return
    for i in range(k + 1):
        for r in boards(n - 1, k - i):
            yield (i,) + r


def table(g, N):
    """{board seen by the mover (own holes, then theirs): the most seeds more he can be sure of}, and counted moves"""
    n = g.n
    val, moves, looks = {}, 0, [0]
    for k in range(N + 1):
        pos = list(boards(2 * n, k))
        idx = {b: i for i, b in enumerate(pos)}
        succ, pred = [], [[] for _ in pos]          # (gain, same mover?, index in this layer) / settled value
        lo = [None] * len(pos)
        fixed = [[] for _ in pos]
        for i, b in enumerate(pos):
            s = State(list(b), [0, 0], [0, 0], [False, False], 0)
            L = g.legal(s)
            moves += len(L)
            ov = g.over(s, L)
            out = []
            if ov:
                fixed[i].append(ov[0] - ov[1])
            else:
                for _, q, _ in L:
                    gain = q.store[0] - q.store[1]
                    same = q.turn == 0
                    c = tuple(q.b) if same else tuple(q.b[n:] + q.b[:n])
                    if c in idx:
                        j = idx[c]
                        out.append((gain, same, j))
                        pred[j].append(i)
                    else:
                        fixed[i].append(gain + (val[c] if same else -val[c]))
            succ.append(out)
        # at least t for sure / at most -t for sure, for t = 1..k ; a run for ever is worth 0 from there on
        V = [0] * len(pos)
        for t in range(k, 0, -1):
            good, bad = bytearray(len(pos)), bytearray(len(pos))     # mover gets >= t ; mover gets <= -t
            left = [0] * len(pos)
            todo = []

            def mark(i):
                """one look at position i"""
                if good[i] or bad[i]:
                    return
                looks[0] += 1
                if any(v >= t for v in fixed[i]) or any((good[j] if same else bad[j]) for g_, same, j in succ[i] if not g_):
                    good[i] = 1
                    todo.append(i)
                elif (fixed[i] or succ[i]) and all(v <= -t for v in fixed[i]) and all((bad[j] if same else good[j]) for g_, same, j in succ[i]):
                    bad[i] = 1
                    todo.append(i)
            for i in range(len(pos)):
                if V[i]:                    # settled for a larger t, so for this one too
                    (good if V[i] > 0 else bad)[i] = 1
            for i in range(len(pos)):
                mark(i)
            while todo:
                for i in pred[todo.pop()]:
                    mark(i)
            for i in range(len(pos)):
                if V[i] == 0:
                    V[i] = t if good[i] else -t if bad[i] else 0
        val.update(zip(pos, V))
    return val, moves, looks[0]
