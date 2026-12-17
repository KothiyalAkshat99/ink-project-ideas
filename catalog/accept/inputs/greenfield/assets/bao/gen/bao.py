#!/usr/bin/env python3
"""Reference bao CLI. REF_STAGE=N: the product after session N. REF_BUG: wrong variants."""
import argparse
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mancala as M

STAGE = int(os.environ.get("REF_STAGE", "10"))
BUG = M.BUG
GAMES = os.path.join(HERE, "..", "samples", "games")
CUT = int(os.environ.get("BAO_CUT", "0"))
steps = 0


def die(t, rc=2):
    print(t, file=sys.stderr)
    sys.exit(rc)


def rd(p):
    try:
        return open(p, encoding="utf-8").read()
    except OSError:
        die(f"cannot open {p}")


def load(p):
    try:
        return M.Game(rd(p or os.path.join(GAMES, "oware.game")))
    except M.Bad as e:
        die(f"{p}: {e}")


def step(half=None):
    """before every step that changes something on disk"""
    global steps
    steps += 1
    if steps == CUT:
        if half:
            half()
        os._exit(99)


def put(p, t):
    if BUG == "inplace":
        step()
        f = open(p, "w", encoding="utf-8")
        f.flush()
        step(lambda: (f.write(t[:len(t) // 2]), f.flush()))
        f.write(t)
        f.close()
        return
    step()
    f = open(p + ".new", "w", encoding="utf-8")
    f.flush()
    step(lambda: (f.write(t[:len(t) // 2]), f.flush()))
    f.write(t)
    f.close()
    step()
    os.replace(p + ".new", p)


# ---- a game that is being played ----
class Match:
    def __init__(m, g):
        m.g, m.s, m.n, m.seen, m.end = g, g.begin(), 0, {}, None
        m.look()

    def look(m):
        k = m.s.key()[0], m.s.key()[4], m.s.key()[2], m.s.key()[3]
        m.seen[k] = m.seen.get(k, 0) + 1
        m.legal = m.g.legal(m.s)
        m.end = m.g.over(m.s, m.legal)
        if not m.end and m.seen[k] == 3 and (STAGE > 1 or True):
            m.end = m.g.count(m.s) if m.g.win == "most" else (0, 0, None)

    def do(m, t):
        """the line of a move, or None"""
        for x, s, _ in () if m.end else m.legal:
            if x == t:
                m.n += 1
                L = f"{m.n} {M.NAME[m.s.turn]} {t}"
                m.s = s
                m.look()
                return L
        return None

    def state(m):
        if not m.end:
            return f"{M.NAME[m.s.turn]} to move"
        a, b, w = m.end
        if m.g.win == "last":
            return f"over: {M.NAME[w]} wins" if w is not None else "over: nobody wins"
        return f"over: {a} all" if a == b else f"over: south {a}, north {b}"

    def show(m):
        print(M.picture(m.g, m.s) + m.state())


def wordsof(t):
    return [w for x in t.split("\n") for w in x.split("#")[0].split()]


def read_record(t, games):
    """(match, header lines, [moves]) of a record; a last line without its end does not count"""
    L = t.split("\n")
    L = L[:-1]
    if not L or L[0] != "record":
        die("not a record")
    head = {}
    moves = []
    for x in L[1:]:
        w = x.split()
        if not w or w[0] == "over:":
            continue
        if w[0].isdigit():
            moves.append(w[2])
        else:
            head[w[0]] = " ".join(w[1:])
    return head, moves, find(games, head["game"], int(head.get("edition", 1)))


def find(games, name, edition):
    best = None
    for p in sorted(glob.glob(os.path.join(games or GAMES, "*.game"))):
        try:
            g = M.Game(rd(p))
        except M.Bad:
            continue
        if g.name == name:
            if STAGE < 9 or BUG == "noedition":
                best = g if best is None or g.edition > best.edition else best
            elif edition == 0:
                best = g if best is None or g.edition > best.edition else best
            elif g.edition == edition:
                return g
    if best is None:
        die(f"{name} edition {edition} is not in {games or GAMES}" if STAGE >= 9 else f"{name} is not in {games or GAMES}")
    return best


def whole(head, lines, end):
    return "record\n" + "".join(f"{k} {v}\n" for k, v in head.items()) + "".join(x + "\n" for x in lines) + (end + "\n" if end else "")


def cmd_play(a):
    g = load(a.game)
    head = {"game": g.name}
    if STAGE >= 9:
        head["edition"] = str(g.edition)
    lines = []
    m = None
    if a.save and os.path.exists(a.save) and rd(a.save).strip():
        head, old, g = read_record(rd(a.save), a.games or (os.path.dirname(a.game) if a.game else None))
        m = Match(g)
        lines = [m.do(x) for x in old]
    m = m or Match(g)
    if a.level and (a.level != "easy" or STAGE >= 8):
        die("there is no easy any more; --depth 1 looks one move ahead")
    comp = {}
    for p in (0, 1):
        v = getattr(a, M.NAME[p])
        if v == "computer":
            comp[p] = [a.depth, a.level == "easy", sum(1 for x in lines if x.split()[1] == M.NAME[p])]
            v = f"computer depth {a.depth}" + (" easy" if a.level else "")
        if v:
            head.setdefault(M.NAME[p], v)
    todo = wordsof(rd(a.moves)) if a.moves else []
    rc = 0
    while not m.end:
        p = m.s.turn
        if p in comp:
            t = M.Think(g)
            comp[p][2] += 1
            if comp[p][1] and comp[p][2] % 3 == 0:
                L = t.all(m.s, comp[p][0])
                w = min(L, key=lambda x: x[1])[0]
            else:
                w = t.best(m.s, comp[p][0])[0]
        elif todo:
            w = todo.pop(0)
        else:
            break
        x = m.do(w)
        if not x:
            print(f"{m.n + 1} {M.NAME[p]} {w}: not possible, one of {' '.join(q[0] for q in m.legal)}")
            rc = 1
            break
        lines.append(x)
        if a.save:
            put(a.save, whole(head, lines, m.state() if m.end else ""))
        print(x, flush=True)
    print()
    m.show()
    sys.exit(rc)


def cmd_replay(a):
    head, moves, g = read_record(rd(a.record), a.games)
    m = Match(g)
    for i, x in enumerate(moves):
        if a.at is not None and i >= a.at:
            break
        if not m.do(x):
            die(f"move {i + 1} {M.NAME[m.s.turn]} {x}: not possible", 1)
    m.show()


def where(g, p):
    t = rd(p)
    if t.startswith("record"):
        m = Match(g)
        for x in read_record(t, None)[1]:
            m.do(x)
        return m.s
    return M.read_position(g, t)


def cmd_moves(a):
    g = load(a.game)
    print(" ".join(x[0] for x in g.legal(where(g, a.position))) or "none")


def cmd_tell(a):
    g = load(a.game)
    s = where(g, a.position)
    for x, _, (mv, h, d, star) in g.legal(s):
        if x == a.move:
            T = []
            q, _ = g.play(s, mv, h, d, star, T)
            print("\n".join(T) + "\n\n" + M.picture(g, q), end="")
            return
    die(f"{a.move}: not possible", 1)


def cmd_think(a):
    g = load(a.game)
    s = where(g, a.position)
    t = M.Think(g)
    if not g.legal(s):
        die("no move", 1)
    if a.all:
        for x, v in t.all(s, a.depth):
            print(x, v)
    else:
        x, v = t.best(s, a.depth, a.workers)
        print(f"best {x} value {v}")
    if a.stats:
        print(f"stats: moves={t.moves}", file=sys.stderr)


def cmd_table(a):
    g = load(a.game)
    if g.win != "most":
        die("a table needs a game that counts seeds (win most)")
    v, moves, looks = M.table(g, a.seeds)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(f"table {g.edition} {a.seeds} {g.name}\n" + "".join(" ".join(map(str, k)) + f" {x}\n" for k, x in v.items()))
    print(f"positions {len(v)}")
    if a.stats:
        print(f"stats: moves={moves} looks={looks}", file=sys.stderr)


def cmd_value(a):
    g = load(a.game)
    L = rd(a.table).split("\n")
    w = L[0].split(" ", 3)
    if w[3] != g.name or STAGE >= 9 and BUG != "noedition" and int(w[1]) != g.edition:
        die(f"this table is for {w[3]} edition {w[1]}" if STAGE >= 9 else f"this table is for {w[3]}")
    T = {}
    for x in L[1:]:
        if x:
            k, v = x.rsplit(" ", 1)
            T[k] = int(v)
    n = g.n
    for b in rd(a.position).split("---\n"):
        s = M.read_position(g, b)
        f = lambda q: " ".join(map(str, q.b if q.turn == 0 else q.b[n:] + q.b[:n]))
        if f(s) not in T:
            print("too many seeds")
            continue
        best = None
        for x, q, _ in g.legal(s):
            v = q.store[s.turn] - s.store[s.turn] + (T[f(q)] if q.turn == s.turn else -T[f(q)])
            if best is None or v > best[1]:
                best = (x, v)
        ov = g.over(s)
        print(f"value {T[f(s)]}" + (f" best {best[0]}" if best and not ov else " over"))


def cmd_convert(a):
    head, moves, g = read_record(rd(a.record), a.games)
    new = find(a.games, head["game"], 0)
    p, q = Match(g), Match(new)
    lines = []
    for i, x in enumerate(moves):
        t = f"{i + 1} {M.NAME[p.s.turn]} {x}"
        p.do(x)
        if not q.do(x) or q.s.key() != p.s.key() or q.state() != p.state():
            print(f"move {t}: different in edition {new.edition}")
            sys.exit(1)
        lines.append(t)
    print(f"the same in edition {new.edition}")
    if a.out:
        head2 = {"game": head["game"], "edition": str(new.edition), **{k: v for k, v in head.items() if k not in ("game", "edition")}}
        open(a.out, "w", encoding="utf-8").write(whole(head2, lines, q.state() if q.end else ""))


def cmd_review(a):
    head, moves, g = read_record(rd(a.record), a.games)
    m, t = Match(g), M.Think(g)
    sums = [[0, 0, 0], [0, 0, 0]]
    rows = []
    for i, x in enumerate(moves):
        p = m.s.turn
        L = t.all(m.s, a.depth)
        b = max(v for _, v in L)
        v = dict(L)[x]
        sums[p][0] += 1
        if v < b:
            sums[p][1] += 1
            sums[p][2] += b - v
            rows.append((b - v, i, f"{i + 1} {M.NAME[p]} {x} {v}, best {next(w for w, z in L if z == b)} {b}"))
        if a.puzzles is not None and len(L) > 1 and sorted(z for _, z in L)[-2] <= b - a.puzzles:
            print(("---\n" if a.any else "") + f"# after move {i}: one move is better than all others by {b - sorted(z for _, z in L)[-2]}\n" + M.position(g, m.s), end="")
            a.any = True
        m.do(x)
    if a.puzzles is not None:
        return
    if a.worst:
        rows = sorted(sorted(rows, key=lambda r: (-r[0], r[1]))[:a.worst], key=lambda r: (-r[0], r[1]))
    for r in rows:
        print(r[2])
    for p in (0, 1):
        print(f"{M.NAME[p]}: {sums[p][0]} moves, {sums[p][1]} not the best, {sums[p][2]} given away")


def main():
    p = argparse.ArgumentParser(prog="bao")
    sp = p.add_subparsers(dest="c", required=True)

    def add(c, *pos, **kw):
        q = sp.add_parser(c)
        for x in pos:
            q.add_argument(x)
        return q
    q = sp.add_parser("play")
    q.add_argument("game", nargs="?")
    for o in ("--moves", "--save", "--south", "--north", "--level", "--games"):
        q.add_argument(o)
    q.add_argument("--depth", type=int, default=4)
    q = add("replay", "record"); q.add_argument("--games"); q.add_argument("--at", type=int)
    add("moves", "game", "position"); add("tell", "game", "position", "move")
    q = add("think", "game", "position"); q.add_argument("--depth", type=int, default=4); q.add_argument("--workers", type=int, default=1); q.add_argument("--stats", action="store_true"); q.add_argument("--all", action="store_true")
    q = add("table", "game"); q.add_argument("--seeds", type=int, required=True); q.add_argument("--out", required=True); q.add_argument("--stats", action="store_true")
    add("value", "game", "position").add_argument("--table", required=True)
    q = add("convert", "record"); q.add_argument("--games"); q.add_argument("--out")
    q = add("review", "record"); q.add_argument("--games"); q.add_argument("--depth", type=int, default=4); q.add_argument("--worst", type=int); q.add_argument("--puzzles", type=int)
    a = p.parse_args()
    a.any = False
    globals()["cmd_" + a.c](a)


if __name__ == "__main__":
    main()
