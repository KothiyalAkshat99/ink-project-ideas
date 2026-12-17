#!/usr/bin/env python3
"""Reference league in Python (standard library). It makes truth/ and shows that every check can be met. Never shown to anyone who builds the
product. BAD=<name> switches on one deliberate mistake. REF_S9=1: the rules after session 9 (no `stones` tie-break in new seasons)."""
import binascii, concurrent.futures as cf, os, random, select, shutil, signal, subprocess, sys, tempfile, threading, time
from fractions import Fraction
BAD = os.environ.get("BAD", "")
class Err(Exception): pass
SQ = [c + r for c in "abcde" for r in "12345"]
def line3(a, b):   # the square behind b, seen from a
    c, r = ord(b[0]) * 2 - ord(a[0]), int(b[1]) * 2 - int(a[1]); s = chr(c) + str(r); return s if s in SQ else None
def nb(a): return [s for s in (chr(ord(a[0]) + 1) + a[1], chr(ord(a[0]) - 1) + a[1], a[0] + str(int(a[1]) + 1), a[0] + str(int(a[1]) - 1)) if s in SQ]
class Siga:
    name = "siga"
    def __init__(s): s.b = {}; s.turn = 0; s.moves = 0; s.passes = 0; s.over = False
    def side(s): return s.turn % 2
    def can(s, w): return any(s.b.get(a) == w and any(n not in s.b for n in nb(a)) for a in list(s.b))
    def play(s, t):   # returns the text for the game file, raises Err
        w = t.split(" "); me = s.side()
        if s.turn < 12:
            if len(w) != 3 or w[0] != "put" or w[1] == w[2] or any(x not in SQ or x == "c3" or x in s.b for x in w[1:]): raise Err("illegal")
            s.b[w[1]] = s.b[w[2]] = me; s.turn += 1; return t
        if t == "pass":
            if s.can(me): raise Err("illegal")
            s.passes += 1; s.turn += 1; s.moves += 1; s.over = s.passes == 2 or s.moves == 120; return t
        if len(w) != 3 or w[0] != "move" or s.b.get(w[1]) != me or w[2] in s.b or w[2] not in nb(w[1]): raise Err("illegal")
        del s.b[w[1]]; s.b[w[2]] = me; s.passes = 0; took = []
        for n in nb(w[2]):
            if s.b.get(n) == 1 - me and (n != "c3" or BAD == "centre") and s.b.get(line3(w[2], n)) == me: took.append(n)
        for n in took: del s.b[n]
        s.turn += 1; s.moves += 1; s.over = min(s.count()) < 2 or s.moves == 120
        return t + (" takes " + " ".join(sorted(took)) if took else "")
    def count(s): v = list(s.b.values()); return [v.count(0), v.count(1)]
    def outcome(s): a, b = s.count(); return (a > b) - (a < b), "stones", a, b
    def stones(s): return s.count()
    def text(s): return "".join(r + " " + " ".join({0: "X", 1: "O", None: "+" if c + r == "c3" else "."}[s.b.get(c + r)] for c in "abcde") + "\n" for r in "54321") + "  a b c d e\n"
class Arbaa:
    name = "arbaa"
    def __init__(s): s.c = [[] for _ in range(7)]; s.turn = 0; s.over = False; s.win = None
    def side(s): return s.turn % 2
    def play(s, t):
        w = t.split(" ")
        if len(w) != 2 or w[0] != "drop" or w[1] not in list("1234567") or len(s.c[int(w[1]) - 1]) == 6: raise Err("illegal")
        x = int(w[1]) - 1; me = s.side(); s.c[x].append(me); y = len(s.c[x]) - 1; s.turn += 1
        at = lambda a, b: 0 <= a < 7 and 0 <= b < len(s.c[a]) and s.c[a][b] == me
        for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
            n = 1
            for k in (1, -1):
                i = 1
                while at(x + dx * k * i, y + dy * k * i): n += 1; i += 1
            if n >= 4: s.win = me; s.over = True
        if s.turn == 42: s.over = True
        return t
    def outcome(s): return (0, "full", 0, 0) if s.win is None else (1, "four", 4, 0) if s.win == 0 else (-1, "four", 0, 4)
    def stones(s): return [0, 0]
    def text(s): return "".join(f"{y + 1} " + " ".join("XO"[s.c[x][y]] if y < len(s.c[x]) else "." for x in range(7)) + "\n" for y in range(5, -1, -1)) + "  1 2 3 4 5 6 7\n"
GAMES = {"siga": Siga, "arbaa": Arbaa}
def bot(folder):
    try: kv = dict(l.strip().split(" ", 1) for l in open(os.path.join(folder, "bot.txt"), encoding="utf-8") if l.strip() and not l.startswith("#"))
    except OSError: raise Err(f"no bot.txt in {folder}")
    return {"name": kv["name"], "run": kv["run"].split(), "dir": folder, "games": kv.get("games", "siga").split()}
class Proc:
    def __init__(s, b):
        s.tmp = tempfile.mkdtemp(prefix="bl-"); s.dir = b["dir"] if BAD == "shared" else os.path.join(s.tmp, "bot"); s.dead = False; s.buf = b""
        if s.dir != b["dir"]: shutil.copytree(b["dir"], s.dir)
        try: s.p = subprocess.Popen(b["run"], cwd=s.dir, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=True)
        except OSError: s.p = None; return
        os.set_blocking(s.p.stdout.fileno(), False); os.set_blocking(s.p.stdin.fileno(), False)
    def say(s, t):
        if s.p:
            try: os.write(s.p.stdin.fileno(), (t + "\n").encode())
            except OSError: pass
    def ask(s, ms):
        if not s.p: raise Err("died")
        end = time.monotonic() + ms / 1000; thoughts = 0
        while True:
            while b"\n" in s.buf or len(s.buf) > 200:
                l, sep, r = s.buf.partition(b"\n")
                if len(l) > 200: raise Err("noise")
                s.buf = r
                if l.startswith(b"#"):
                    thoughts += 1
                    if thoughts > 100: raise Err("noise")
                    continue
                return l.decode("utf-8", "replace").rstrip("\r")
            gone = s.p.poll() is not None; left = end - time.monotonic()
            r, _, _ = select.select([s.p.stdout], [], [], 0 if gone else max(0, min(left, .02)))
            d = None
            if r:
                try: d = os.read(s.p.stdout.fileno(), 65536)
                except BlockingIOError: d = None
                if d: s.buf += d; continue
            if gone: raise Err("died")
            if d == b"": time.sleep(.005)
            if left <= 0: raise Err("silent")
    def close(s):
        if s.p:
            t = time.monotonic() + 1
            while s.p.poll() is None and time.monotonic() < t: time.sleep(.005)
            if BAD != "leftovers":
                try: os.killpg(s.p.pid, signal.SIGKILL)
                except OSError: pass
            elif s.p.poll() is None: s.p.kill()
            s.p.wait(); s.p.stdin.close(); s.p.stdout.close()
        shutil.rmtree(s.tmp, ignore_errors=True)
class Human:
    def __init__(s, inp): s.inp = inp
    def say(s, t): print("<", t)
    def ask(s, ms):
        l = s.inp.readline()
        if not l: raise Err("died")
        return l.strip()
    def close(s): pass
def game(kind, a, b, seed, ms=10000, start=10000):
    g = GAMES[kind](); ps = []; L = [f"game {kind}", f"first {a['name']}", f"second {b['name']}", f"seed {seed}"]; res = None
    try:
        for i, x in enumerate((a, b)):
            p = Human(sys.stdin) if x.get("human") else Proc(x); ps.append(p)
        for i, p in enumerate(ps):
            if isinstance(p, Human): continue
            p.say(f"game {kind} {['first', 'second'][i]} {seed}")
            try:
                if p.ask(start) != "ready": raise Err("illegal")
            except Err as e: res = (-1 if i == 0 else 1, str(e), 0, 0); break
        if res is None:
            ps[0].say("go")
            while not g.over:
                me = g.side()
                try:
                    t = ps[me].ask(ms)
                    while True:
                        try: r = g.play(t); break
                        except Err:
                            if not isinstance(ps[me], Human): raise
                            print("not a legal turn, once more"); t = ps[me].ask(ms)
                except Err as e: x, y = g.stones(); res = (-1 if me == 0 else 1, str(e), x, y); break
                L.append(f"{g.turn} {r}")
                if not g.over: ps[1 - me].say(t)
            if res is None: res = g.outcome()
        for i, p in enumerate(ps): w = res[0] * (1 if i == 0 else -1); p.say(f"end {['draw', 'win', 'loss'][w]} {res[2 + i]} {res[3 - i]}")
    finally:
        for p in ps: p.close()
    L.append(f"result {['1/2-1/2', '1-0', '0-1'][res[0]]} {res[1]} {res[2]} {res[3]}"); return "\n".join(L) + "\n", res, g.turn
def crc(s): return binascii.crc32(s.encode())
RES = ["1/2-1/2", "1-0", "0-1"]
class Season:
    def __init__(s, d):
        s.d = d; s.kv = {}; s.rep = []; s.gone = []; s.f = os.path.join(d, "season.txt")
        for n, l in enumerate(open(s.f, encoding="utf-8"), 1):
            l = l.split("#")[0].split()
            if not l: continue
            if l[0] == "replace": s.rep.append((l[1], l[2], int(l[3])))
            elif l[0] == "withdraw": s.gone.append(l[1])
            else: s.kv[l[0]] = l[1:]
        s.game = s.kv["game"][0]; s.seed = s.kv["seed"][0]; s.pts = list(map(int, s.kv["points"])); s.tie = s.kv["tiebreak"]
        if "stones" in s.tie and "beaten" in s.tie: raise Err("a season has either stones or beaten as a tie-break, not both")
        if os.environ.get("REF_S9") and "stones" in s.tie and not os.path.exists(os.path.join(d, "results.csv")) and not os.listdir(os.path.join(d, "games") if os.path.isdir(os.path.join(d, "games")) else os.path.join(d, ".."))[:1 if os.path.isdir(os.path.join(d, "games")) else 0]: raise Err(f"{s.f}: the tie-break stones is gone, new seasons use beaten")
        s.bots = [bot(os.path.join(d, x)) for x in s.kv["bots"]]; s.names = [b["name"] for b in s.bots]
        for b in s.bots:
            if s.game not in b["games"]: raise Err(f"{b['name']} cannot play {s.game}")
    def who(s, name, leg):
        b = s.bots[s.names.index(name)]
        for n, f, l in s.rep:
            if n == name and leg >= l: b = bot(os.path.join(s.d, f))
        return b
    def fixtures(s): N = s.names; return [(1, a, b) for i, a in enumerate(N) for b in N[i + 1:]] + [(2, b, a) for b in N for a in N[:N.index(b)]]
    def file(s, l, a, b): return os.path.join(s.d, "games", f"{l}-{a}-{b}.txt")
    def run(s, workers=1, shuffle=None, stats=False):
        os.makedirs(os.path.join(s.d, "games"), exist_ok=True); stop = int(os.environ.get("BOTLEAGUE_STOP_AFTER", "0")); lock = threading.Lock(); st = {"now": 0, "most": 0, "done": 0, "n": 0}
        todo = [f for f in s.fixtures() if not os.path.exists(s.file(*f)) and f[1] not in s.gone and f[2] not in s.gone]
        if shuffle is not None: random.Random(shuffle).shuffle(todo)
        def one(f):
            l, a, b = f
            with lock: st["now"] += 1; st["most"] = max(st["most"], st["now"])
            t, _, _ = game(s.game, s.who(a, l), s.who(b, l), crc(f"{s.seed}/{l}/{a}/{b}"), int(s.kv.get("limit-ms", ["10000"])[0]), int(s.kv.get("start-ms", ["10000"])[0]))
            with lock:
                p = s.file(l, a, b); open(p + ".new", "w", encoding="utf-8").write(t); os.rename(p + ".new", p); st["now"] -= 1; st["n"] += 1
                if st["n"] == stop: os._exit(75)
        with cf.ThreadPoolExecutor(workers) as ex: list(ex.map(one, todo))
        rows = []
        for l, a, b in s.fixtures():
            if not os.path.exists(s.file(l, a, b)): continue
            T = open(s.file(l, a, b), encoding="utf-8").read().split("\n"); r = T[-2].split(); rows.append([l, a, b, r[1], r[2], r[3], r[4], len(T) - 6])
        if BAD == "resultorder": rows.sort(key=lambda r: crc(str(r) + str(shuffle)))
        p = os.path.join(s.d, "results.csv"); open(p, "w", encoding="utf-8").write("leg,first,second,result,reason,stones_first,stones_second,turns\n" + "".join(",".join(map(str, r)) + "\n" for r in rows))
        if stats: sys.stderr.write(f"stats: games={st['n']} most_at_once={st['most']}\n")
    def table(s):
        R = [l.split(",") for l in open(os.path.join(s.d, "results.csv"), encoding="utf-8").read().split("\n")[1:] if l]
        T = {n: {"bot": n, "won": 0, "drawn": 0, "lost": 0, "stones": 0} for n in s.names}; G = []
        if s.gone and BAD != "ghost": R = [r for r in R if r[1] not in s.gone and r[2] not in s.gone]; T = {n: t for n, t in T.items() if n not in s.gone}
        for l, a, b, r, why, x, y, _ in R:
            k = RES.index(r); k = -1 if k == 2 else k; G.append((a, b, k))
            for n, w, d in ((a, k, int(x) - int(y)), (b, -k, int(y) - int(x))): T[n][["drawn", "won", "lost"][w]] += 1; T[n]["stones"] += d
        P = lambda w: s.pts[{1: 0, 0: 1, -1: 2}[w]]
        for t in T.values(): t["played"] = t["won"] + t["drawn"] + t["lost"]; t["points"] = t["won"] * s.pts[0] + t["drawn"] * s.pts[1] + t["lost"] * s.pts[2]; t["beaten2"] = 0
        for a, b, k in G:
            for n, o, w in ((a, b, k), (b, a, -k)): T[n]["beaten2"] += T[o]["points"] * (2 if w > 0 else 1 if w == 0 else 0)
        for t in T.values(): t["head"] = sum(P(w) for a, b, k in G for n, o, w in ((a, b, k), (b, a, -k)) if n == t["bot"] and T[o]["points"] == t["points"])
        if BAD == "headall":
            for t in T.values(): t["head"] = 0
        key = {"head": lambda t: -t["head"], "stones": lambda t: -t["stones"], "beaten": lambda t: -t["beaten2"], "name": lambda t: t["bot"].encode()}
        return sorted(T.values(), key=lambda t: [-t["points"]] + [key[k](t) for k in s.tie] + [t["bot"].encode()])
    def csv(s):
        c = "beaten" if "beaten" in s.tie else "stones"
        return f"place,bot,played,won,drawn,lost,points,{c}\n" + "".join(f"{i},{t['bot']},{t['played']},{t['won']},{t['drawn']},{t['lost']},{t['points']},{t['stones'] if c == 'stones' else '%d.%d' % (t['beaten2'] // 2, t['beaten2'] % 2 * 5)}\n" for i, t in enumerate(s.table(), 1))
    def why(s, a, b):
        T = s.table(); o = [t["bot"] for t in T]
        for n in (a, b):
            if n not in o: raise Err(f"no bot {n} in this season")
        x, y = sorted((T[o.index(a)], T[o.index(b)]), key=lambda t: o.index(t["bot"])); h = f"{x['bot']} is above {y['bot']}: "
        if x["points"] != y["points"]: return h + f"{x['points']} points, {y['points']} points"
        h += f"level on points ({x['points']})"; f = lambda t: "%d.%d" % (t["beaten2"] // 2, t["beaten2"] % 2 * 5)
        for k in s.tie:
            if k == "name": return h + ", by name"
            u, v, n = {"head": (x["head"], y["head"], "head to head"), "stones": (x["stones"], y["stones"], "stones"), "beaten": (f(x), f(y), "beaten")}[k]
            if u != v: return h + f", {n} {u} against {v}"
            h += f", {n} level ({u})"
        return h + ", by name"
def cup(d):
    kv = {}
    for l in open(os.path.join(d, "cup.txt"), encoding="utf-8"):
        l = l.split("#")[0].split()
        if l: kv[l[0]] = l[1:]
    s = Season(os.path.join(d, kv["seeding"][0])); E = [s.who(t["bot"], 9) for t in s.table()] + [bot(os.path.join(d, g)) for g in kv.get("guests", [])]; n = 1; kind = kv["game"][0]
    while n < len(E): n *= 2
    slots = [(i + 1, E[i]) if i < len(E) else None for i in range(n)]; rnd = 1; out = []; os.makedirs(os.path.join(d, "games"), exist_ok=True); f = lambda v: "%d.%d" % (v // 2, v % 2 * 5)
    while n > 1:
        out.append(f"round {rnd}"); nxt = []
        for k in range(n // 2):
            x, y = slots[k], slots[n - 1 - k]
            if y is None: out.append(f"{x[0]} {x[1]['name']} - bye"); nxt.append(x); continue
            if x[0] > y[0]: x, y = y, x
            P = [0, 0]; g = 1
            while g <= 6:
                a, b = (x, y) if g % 2 else (y, x); t, r, _ = game(kind, a[1], b[1], crc(f"{kv['seed'][0]}/{rnd}/{g}/{a[1]['name']}/{b[1]['name']}"), int(kv.get("limit-ms", ["10000"])[0]))
                open(os.path.join(d, "games", f"{rnd}-{g}-{a[1]['name']}-{b[1]['name']}.txt"), "w").write(t); i = 0 if g % 2 else 1; P[i] += 1 + r[0]; P[1 - i] += 1 - r[0]
                if g >= 2 and P[0] != P[1]: break
                g += 1
            out.append(f"{x[0]} {x[1]['name']} {f(P[0])} - {f(P[1])} {y[1]['name']} {y[0]}"); nxt.append(y if P[1] > P[0] else x)
        if BAD != "redraw": slots = nxt
        else: slots = sorted(nxt, key=lambda e: e[0])
        n //= 2; rnd += 1
    return "\n".join(out + [f"winner {slots[0][1]['name']}"]) + "\n"
def ratings(files):
    R = {}; N = {}
    for f in files:
        rows = []; rounds = {}
        for i, l in enumerate(open(f, encoding="utf-8").read().split("\n"), 1):
            if i > 1 and l.strip():
                rows.append(l.strip().split(","))
                if len(rows[-1]) != 4 or rows[-1][3] not in RES: raise Err(f"{f} line {i}: {l.strip()} is not a result")
        for r in rows: rounds.setdefault(int(r[0]), []).append(r)
        for k in sorted(rounds):
            old = dict(R); n0 = dict(N); D = {}
            for _, a, b, res in rounds[k]:
                for me, o, sc in ((a, b, {"1-0": 1, "0-1": 0, "1/2-1/2": .5}[res]), (b, a, {"1-0": 0, "0-1": 1, "1/2-1/2": .5}[res])):
                    src = R if BAD == "sequential" else old; ch = (40 if n0.get(me, 0) < 10 else 20) * (sc - 1 / (1 + 10 ** ((src.get(o, 1500000) - src.get(me, 1500000)) / 400000))) * 1000
                    c = int(ch + .5) if ch >= 0 else -int(-ch + .5)
                    if BAD == "sequential": R[me] = R.get(me, 1500000) + c
                    D[me] = D.get(me, 0) + c; N[me] = N.get(me, 0) + 1
            if BAD != "sequential":
                for m, c in D.items(): R[m] = old.get(m, 1500000) + c
    return "bot,rating,games\n" + "".join(f"{b},{v // 1000}.{v % 1000:03d},{N[b]}\n" for b, v in sorted(R.items(), key=lambda t: (-t[1], t[0].encode())))
def load(f):
    L = open(f, encoding="utf-8").read().split("\n"); return L[0].split()[1], L[1].split(" ", 1)[1], L[2].split(" ", 1)[1], [l.split(" ", 1)[1] for l in L[4:-2]], L[-2]
def board(f, at=None):
    k, _, _, T, _ = load(f); g = GAMES[k](); n = len(T) if at is None else at
    if n > len(T) or n < 0: raise Err(f"this game has {len(T)} turns")
    for t in T[:n]: g.play(t.split(" takes ")[0])
    return g.text()
def stage(f, keys, dump):
    k, a, b, T, res = load(f); at = 0; S = []; took = [i + 1 for i, t in enumerate(T) if " takes " in t]
    def screen():
        g = GAMES[k]()
        for t in T[:at]: g.play(t.split(" takes ")[0])
        x, y = g.stones(); L = [f"{a}  X  {x}", f"{b}  O  {y}", ""] + g.text().split("\n")[:-1] + [""]
        who = [b, a][at % 2]; t = T[at - 1] if at else ""
        L.append(f"turn {at} of {len(T)}" + ("" if not at else f": {who} passes" if t == "pass" else f": {who} {t.replace(' takes ', ', takes ')}"))
        if at == len(T): L.append(res)
        return "\n".join((l.rstrip() for l in L + [""] * (14 - len(L)))) + "\n" + "=" * 60 + "\n"
    S.append(screen())
    for q in open(keys).read().split("\n"):
        q = q.strip()
        if not q: continue
        if q == "right": at = min(at + 1, len(T))
        elif q == "left": at = max(at - 1, 0)
        elif q == "home": at = 0
        elif q == "end": at = len(T)
        elif q == "down": at = min([i for i in took if i > at] or [at])
        elif q == "up": at = max([i for i in took if i < at] or [at])
        S.append(screen())
        if q == "q": break
    open(dump, "w", encoding="utf-8").write("".join(S))
def main(a):
    pos = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or not a[i - 1].startswith("--") or a[i - 1] == "--stats")]; o = {a[i][2:]: a[i + 1] if i + 1 < len(a) else "" for i in range(len(a)) if a[i].startswith("--")}; c = pos[0] if pos else "--help"
    if c == "play":
        b = [{"name": "human", "human": True} if p == "human" else bot(p) for p in pos[1:3]]; k = o.get("game", "siga"); t, r, _ = game(k, *b, int(o.get("seed", 1)), int(o.get("limit-ms", 10000))); 
        if "out" in o: open(o["out"], "w", encoding="utf-8").write(t)
        print(t.split("\n")[-2])
    elif c == "board": print(board(pos[1], int(o["at"]) if "at" in o else None), end="")
    elif c == "run": Season(pos[1]).run(int(o.get("workers", 1)), int(o["shuffle"]) if "shuffle" in o else None, "stats" in o)
    elif c == "table": print(Season(pos[1]).csv(), end="")
    elif c == "why": print(Season(pos[1]).why(pos[2], pos[3]))
    elif c == "cup": print(cup(pos[1]), end="")
    elif c == "ratings": print(ratings(pos[1:]), end="")
    elif c == "replace":
        s = Season(pos[1]); n = pos[2]; leg = int(o["from-leg"])
        if leg < 2: raise Err("a new version comes in from leg 2, not before")
        if bot(os.path.join(pos[1], pos[3]))["name"] != n: raise Err(f"the bot in {pos[3]} is called {bot(os.path.join(pos[1], pos[3]))['name']}, not {n}")
        if n not in s.names: raise Err(f"no bot {n} in this season")
        with open(s.f, "a", encoding="utf-8") as f: f.write(f"replace {n} {pos[3]} {leg}\n")
        for l, x, y in s.fixtures():
            if l >= leg and n in (x, y) and os.path.exists(s.file(l, x, y)): os.remove(s.file(l, x, y))
    elif c == "withdraw":
        s = Season(pos[1])
        if pos[2] not in s.names: raise Err(f"no bot {pos[2]} in this season")
        with open(s.f, "a", encoding="utf-8") as f: f.write(f"withdraw {pos[2]}\n")
    elif c == "stage": stage(pos[1], o["keys"], o["dump"])
    else: print("botleague play|board|run|table|why|cup|ratings|replace|stage")
if __name__ == "__main__":
    try: main(sys.argv[1:])
    except Err as e: sys.stderr.write(f"botleague: {e}\n"); sys.exit(2)
