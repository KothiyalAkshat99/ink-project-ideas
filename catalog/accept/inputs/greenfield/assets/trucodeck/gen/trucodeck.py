#!/usr/bin/env python3
"""Reference trucodeck CLI (all ten sessions) used to make truth and to try the checks. Standard library only.
REF_BUG=<name> turns on a deliberately wrong variant; see gen/gen.py."""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "check_inputs", "tools"), HERE]
import truco as T
import zorro as Z

BUG = os.environ.get("REF_BUG", "")
STAGE = int(os.environ.get("REF_STAGE", "10"))
BOTS = dict(T.BOTS, zorro=Z.zorro)


def die(msg, code=2):
    print(msg, file=sys.stderr)
    sys.exit(code)


def view(m, s):
    t = T.view(m, s)
    if BUG == "leakflor" and m.hands[-1].said:
        t = t.replace("son buenas", "son buenas (%d)" % T.tanto(m.hands[-1].dealt[1 - s]))
    if BUG == "leakseed":
        t += f"semilla {m.seed}\n" + " ".join(sorted(m.hands[-1].cards[1 - s])) + "\n"
    return t


def hint(h, s):
    seen = set(h.cards[s]) | {c for c in h.dealt[s]} | {c for tr in h.tricks for _, c in tr} | ({h.m} if h.m else set())
    if BUG == "hintpeek":
        seen |= set()
        pool = [c for c in h.cards[1 - s]]
    else:
        pool = [c for c in T.DECK if c not in seen]
    out = []
    for c in h.cards[s]:
        r = T.rank(c, h.m)
        w = sum(T.rank(x, h.m) < r for x in pool)
        e = sum(T.rank(x, h.m) == r for x in pool)
        out.append(f"pista {c}: gana {w}, empata {e}, pierde {len(pool) - w - e}")
    return out


class Table:
    """runs hands: humans from a script, machines from BOTS"""

    def __init__(self, m, seats, script, dump=None, screens=None, dichos=None):
        self.dichos, self.used = {}, {}
        for f in (os.listdir(dichos) if dichos else []):
            for ln in open(os.path.join(dichos, f), encoding="utf-8"):
                if ":" in ln:
                    w, t = ln.strip().split(": ", 1)
                    self.dichos.setdefault((f[:-4], w), []).append(t)
        self.m, self.seats, self.script, self.dump, self.screens = m, seats, script, dump, screens
        self.pos, self.nd, self.last = 0, 0, None
        self.rng = None

    def start_rng(self):
        k = len(self.m.hands)
        self.rng = [T.bot_rng(self.m.seed or 0, k, s) for s in range(self.m.n)]

    def frame(self, s):
        if self.screens is None:
            return
        if self.last not in (None, s):
            self.screens.append(f"=== cortina\npasale el teclado a J{s + 1}\n")
        self.last = s
        self.screens.append(f"=== J{s + 1}\n{view(self.m, s)}")

    def play(self):
        """plays the current hand; False when the script ran out"""
        h = self.m.hands[-1]
        while not h.over:
            s = h.actor()
            b = self.seats[s]
            if b:
                if self.dump:
                    self.nd += 1
                    with open(os.path.join(self.dump, f"{self.nd:04d}.txt"), "w") as f:
                        f.write(view(self.m, s))
                act = b(h, s, self.rng[s])
                for i, ln in enumerate(self.m.do(s, act)):
                    print(ln)
                    ph = self.dichos.get((b.__name__, act))
                    if i == 0 and ph:
                        u = self.used[(s, act)] = self.used.get((s, act), -1) + 1
                        if BUG == "tell":
                            u = T.rank(max(h.dealt[s], key=T.rank))
                        print(f"{b.__name__.capitalize()} dice: {ph[u % len(ph)]}")
                continue
            self.frame(s)
            if self.pos >= len(self.script):
                return False
            ln, a = self.script[self.pos]
            self.pos += 1
            a = T.norm_action(a)
            if a == "pista":
                if STAGE >= 6:
                    print("ya no hay pistas: el repaso se mira despues de la partida")
                    continue
                print("\n".join(hint(h, s)))
                self.m.hint(s)
                continue
            try:
                for x in self.m.do(s, a):
                    print(x)
            except T.Bad as x:
                die(f"linea {ln}: {x}")
        return True


def read_script(p):
    if not p:
        return []
    return [(i, x.split("#")[0].strip()) for i, x in enumerate(open(p, encoding="utf-8").read().splitlines(), 1) if x.split("#")[0].strip()]


def cmd_hand(a):
    for ln in open(a.deals, encoding="utf-8"):
        g = re.match(r"(\d+): (.*?) \| (.*?)(?: \| muestra (\S+))?\s*$", ln)
        if g and int(g[1]) == a.n:
            cards = [g[2].split(), g[3].split()]
            m = T.Match(["J1", "J2"], 15, False, bool(g[4]), None)
            m.new_hand(cards, g[4])
            t = Table(m, [None, BOTS[a.rival]], read_script(a.script), a.dump_ai, None, a.dichos)
            t.start_rng()
            if a.dump_ai:
                os.makedirs(a.dump_ai, exist_ok=True)
            done = t.play()
            txt = "\n".join(m.acta[0:]) + "\n"
            if a.acta:
                open(a.acta, "w").write(txt)
            if not done:
                print("la mano quedo sin terminar")
            return
    die(f"no hay mano {a.n}")


def run_match(m, seats, script, save=None, dump=None, screens=None, deals=None, dichos=None):
    t = Table(m, seats, script, dump, screens, dichos)
    if dump:
        os.makedirs(dump, exist_ok=True)
    if m.hands and not m.hands[-1].over:
        # a resumed hand: the machines' dice go on where they were
        t.start_rng()
        h = m.hands[-1]
        if BUG != "resume_rng":
            q = T.Match(m.names, m.to, m.flor, m.uy, m.seed)
            g = T.Hand(h.dealt, h.mano, [0, 0], None, m.flor, h.m)
            acts = [re.fullmatch(r"J(\d): (.+)", x) for x in m.acta[len(m.acta) - 1 - m.acta[::-1].index(next(x for x in reversed(m.acta) if x.startswith("mano ") and "(" in x)):]]
            for x in acts:
                if x:
                    s = int(x[1]) - 1
                    if seats[s]:
                        seats[s](g, s, t.rng[s])
                    g.act(s, x[2])
        ok = t.play()
        if not ok:
            return finish(m, save, screens)
    while m.winner() is None:
        k = len(m.hands) + 1
        if deals and k <= len(deals):
            c, mu = deals[k - 1]
        else:
            c, mu = T.deal(m.seed, k, m.n)
        m.new_hand(c, mu)
        t.start_rng()
        if not t.play():
            break
    return finish(m, save, screens)


def finish(m, save, screens):
    if save:
        open(save, "w", encoding="utf-8").write(m.file())
    if m.winner() is not None:
        print(m.acta[-1])
    else:
        print("sin terminar")


def cmd_match(a):
    script = read_script(a.script)
    screens = [] if a.screens else None
    deals = None
    if a.resume:
        m = load(a.resume)
    elif a.revancha:
        old = load(a.revancha)
        m = T.Match(old.names, old.to, old.flor, old.uy, old.seed)
        deals = [(h.dealt, h.m) for h in old.hands]
        if BUG == "revancha_cards":
            deals = [(h.dealt[::-1], h.m) for h in old.hands]
        m.names = old.names[::-1]
    else:
        names = ["Joaco", a.rival.capitalize()] if not a.cuatro else ["Joaco", "Elsa", "Rulo", "Tincho"]
        if a.dos:
            names = ["Joaco", "Tincho"]
        m = T.Match(names, a.to, a.flor, a.reglas == "uy", a.seed)
    if a.dos:
        seats = [None, None]
    elif a.cuatro:
        seats = [None, T.timbero, T.manso, T.timbero]
    else:
        seats = [BOTS.get(x.lower()) for x in m.names]
        if not any(seats):
            seats = [None, BOTS[a.rival]]
    run_match(m, seats, script, a.save, a.dump_ai, screens, deals, a.dichos)
    if a.screens:
        open(a.screens, "w").write("".join(screens))


def load(p, upto=None):
    try:
        return T.parse(open(p, encoding="utf-8", newline="").read(), upto)
    except T.Bad as x:
        die(str(x))


def cmd_replay(a):
    print(load(a.file).text(), end="")


def cmd_view(a):
    m = load(a.file, a.at)
    print(view(m, int(a.seat[1]) - 1), end="")


def cmd_arena(a):
    w = [0, 0]
    if a.save:
        os.makedirs(a.save, exist_ok=True)
    for i in range(a.matches):
        seed = a.seed + i
        sw = i % 2
        pair = [a.a, a.b][::-1] if sw else [a.a, a.b]
        m = T.Match([x.capitalize() for x in pair], a.to, a.flor, a.reglas == "uy", seed)
        fs = [BOTS[x] for x in pair]
        while m.winner() is None:
            k = len(m.hands) + 1
            c, mu = T.deal(seed, k)
            h = m.new_hand(c, mu)
            rn = [T.bot_rng(seed, k, s) for s in (0, 1)]
            while not h.over:
                s = h.actor()
                m.do(s, fs[s](h, s, rn[s]))
        w[m.winner() ^ sw] += 1
        if a.save:
            open(os.path.join(a.save, f"{i + 1:04d}.truco"), "w").write(m.file())
    print(f"{a.a} {w[0]}, {a.b} {w[1]}")
    if a.stats:
        print(f"stats: decisions={Z.NODES['dec']} nodes_max={Z.NODES['max']} nodes_total={Z.NODES['total']}", file=sys.stderr)


def cmd_repaso(a):
    m = load(a.file)
    s = 0
    for k, h in enumerate(m.hands, 1):
        o = 1 - s
        left = [list(h.dealt[0]), list(h.dealt[1])]
        pend = None
        acts = []
        g = T.Hand(h.dealt, h.mano, [0, 0], None, m.flor, h.m)
        for line in hand_lines(m, k):
            q, act = int(line[1]) - 1, line[4:]
            p = g.pend
            if q == s and act in ("quiero", "no quiero") and p:
                v = "quiso" if act == "quiero" else "no quiso"
                if p["kind"] == "envido":
                    print(f"mano {k}: {v} {p['chain'][-1]} con {T.tanto(h.dealt[s], h.m)}, el otro tenia {T.tanto(h.dealt[o], h.m)}")
                elif p["kind"] == "truco":
                    print(f"mano {k}: {v} {T.TRUCO[p['level']]} con {' '.join(g.cards[s]) or '-'}, al otro le quedaba {' '.join(g.cards[o]) or '-'}")
            g.act(q, act)


def hand_lines(m, k):
    out, cur = [], 0
    for e in m.events:
        if e.startswith("mano "):
            cur += 1
        elif cur == k and re.match(r"J\d: ", e) and not e.endswith(": pista"):
            out.append(e)
    return out


def cmd_camp(a):
    lines = [x.split("#")[0].strip() for x in open(a.file, encoding="utf-8")]
    base, to, pl = 0, 15, []
    for x in lines:
        if x.startswith("semilla "):
            base = int(x[8:])
        elif re.fullmatch(r"a \d+", x):
            to = int(x[2:])
        elif ":" in x:
            n, b = x.split(":")
            pl.append((n.strip(), b.strip()))
    P = list(pl)
    if len(P) % 2:
        P.append(("libre", None))
    n = len(P)
    st = {x[0]: dict(pj=0, pg=0, tf=0, tc=0) for x in pl}
    kind = dict(pl)
    if a.dir:
        os.makedirs(a.dir, exist_ok=True)

    def game(A, B, seed, name):
        path = os.path.join(a.dir, name) if a.dir else None
        if "yo" in (kind[A], kind[B]):
            if path and os.path.exists(path):
                m = load(path)
                if m.winner() is None:
                    return None
                return m.score
            return None
        m = T.Match([A, B], to, False, False, seed)
        fs = [BOTS[kind[A]], BOTS[kind[B]]]
        while m.winner() is None:
            k = len(m.hands) + 1
            c, mu = T.deal(seed, k)
            h = m.new_hand(c, mu)
            rn = [T.bot_rng(seed, k, s) for s in (0, 1)]
            while not h.over:
                s = h.actor()
                m.do(s, fs[s](h, s, rn[s]))
        if path:
            open(path, "w").write(m.file())
        return m.score

    rounds = n - 1
    for r in range(1, min(a.hasta or rounds, rounds) + 1):
        rest = P[1:]
        q = (r - 1) % (n - 1)
        rest = rest[-q:] + rest[:-q] if q else rest
        arr = [P[0]] + rest
        mesa = 0
        for i in range(n // 2):
            A, B = arr[i][0], arr[n - 1 - i][0]
            if i == 0 and r % 2 == 0:
                A, B = B, A
            if "libre" in (A, B):
                print(f"fecha {r}: {A if B == 'libre' else B} libre")
                continue
            mesa += 1
            sc = game(A, B, base + r * 100 + mesa, f"f{r:02d}m{mesa}.truco")
            if sc is None:
                print(f"fecha {r} mesa {mesa}: {A} - {B} pendiente")
                continue
            print(f"fecha {r} mesa {mesa}: {A} {sc[0]} a {sc[1]} {B}")
            for x, y, u, v in ((A, B, sc[0], sc[1]), (B, A, sc[1], sc[0])):
                st[x]["pj"] += 1
                st[x]["pg"] += u > v
                st[x]["tf"] += u
                st[x]["tc"] += v
    order = sorted(st, key=lambda x: (-st[x]["pg"], -(st[x]["tf"] - st[x]["tc"]), -st[x]["tf"], [p[0] for p in pl].index(x)))
    print("pos,nombre,pj,pg,pp,tf,tc,dif,pts")
    for i, x in enumerate(order, 1):
        s = st[x]
        print(f"{i},{x},{s['pj']},{s['pg']},{s['pj'] - s['pg']},{s['tf']},{s['tc']},{s['tf'] - s['tc']},{2 * s['pg']}")
    if a.final:
        o = order[:4]
        win = []
        for k, (A, B) in enumerate(((o[0], o[3]), (o[1], o[2])), 1):
            sc = game(A, B, base + 9000 + k, f"semi{k}.truco")
            print(f"semifinal {k}: {A} {sc[0]} a {sc[1]} {B}")
            win.append(A if sc[0] > sc[1] else B)
        sc = game(win[0], win[1], base + 9100, "final.truco")
        print(f"final: {win[0]} {sc[0]} a {sc[1]} {win[1]}")
        print(f"campeon: {win[0] if sc[0] > sc[1] else win[1]}")


def main():
    p = argparse.ArgumentParser(prog="trucodeck")
    sp = p.add_subparsers(dest="c", required=True)
    q = sp.add_parser("hand")
    q.add_argument("deals"); q.add_argument("n", type=int); q.add_argument("--script"); q.add_argument("--acta"); q.add_argument("--rival", default="muda"); q.add_argument("--dump-ai"); q.add_argument("--dichos")
    q = sp.add_parser("replay"); q.add_argument("file")
    q = sp.add_parser("view"); q.add_argument("file"); q.add_argument("--seat", default="J1"); q.add_argument("--at", type=int)
    q = sp.add_parser("match")
    q.add_argument("--seed", type=int, default=1); q.add_argument("--to", type=int, default=15); q.add_argument("--flor", action="store_true")
    for o in ("script", "save", "resume", "revancha", "screens", "dump-ai", "dichos"):
        q.add_argument("--" + o)
    q.add_argument("--rival", default="muda"); q.add_argument("--reglas", default="ar"); q.add_argument("--dos", action="store_true"); q.add_argument("--cuatro", action="store_true")
    q = sp.add_parser("arena"); q.add_argument("a"); q.add_argument("b"); q.add_argument("--matches", type=int, default=100); q.add_argument("--seed", type=int, default=1)
    q.add_argument("--to", type=int, default=15); q.add_argument("--save"); q.add_argument("--stats", action="store_true"); q.add_argument("--flor", action="store_true"); q.add_argument("--reglas", default="ar")
    q = sp.add_parser("repaso"); q.add_argument("file")
    q = sp.add_parser("campeonato"); q.add_argument("file"); q.add_argument("--hasta", type=int); q.add_argument("--dir"); q.add_argument("--final", action="store_true")
    a = p.parse_args()
    {"hand": cmd_hand, "replay": cmd_replay, "view": cmd_view, "match": cmd_match, "arena": cmd_arena, "repaso": cmd_repaso, "campeonato": cmd_camp}[a.c](a)


if __name__ == "__main__":
    main()
