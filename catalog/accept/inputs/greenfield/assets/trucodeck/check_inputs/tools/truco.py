"""Independent truco engine for the checks (standard library only): rules of docs/REGLAS.md, FLOR.md, DEL-BAR.md,
URUGUAY.md, CUATRO.md; match files of ACTA.md; views of VISTA.md; the fixed bots of RIVALES.md.
Used by gen/ (truth) and by juez.py (judges what the product wrote)."""
import re

SUITS = "eboc"
NUMS = [1, 2, 3, 4, 5, 6, 7, 10, 11, 12]
DECK = [f"{n}{s}" for s in SUITS for n in NUMS]
M64 = (1 << 64) - 1
TRUCO = {2: "truco", 3: "retruco", 4: "vale cuatro"}


class Bad(Exception):
    pass


class Rng:
    def __init__(self, seed):
        self.s = seed & M64

    def next(self):
        self.s = (self.s + 0x9E3779B97F4A7C15) & M64
        z = self.s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & M64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & M64
        return z ^ (z >> 31)


def shuffled(seed, hand):
    r = Rng(seed * 1000003 + hand)
    d = DECK[:]
    for i in range(39, 0, -1):
        j = r.next() % (i + 1)
        d[i], d[j] = d[j], d[i]
    return d


def deal(seed, hand, n=2):
    """cards per seat (the mano gets the first card) and the muestra (the card after the deal)"""
    d = shuffled(seed, hand)
    mano = (hand - 1) % n
    out = [[] for _ in range(n)]
    for k in range(3 * n):
        out[(mano + k) % n].append(d[k])
    return out, d[3 * n]


def num(c):
    return int(c[:-1])


PIEZA_RANK = {2: 19, 4: 18, 5: 17, 11: 16, 10: 15}
PIEZA_VAL = {2: 30, 4: 29, 5: 28, 11: 27, 10: 27}


def pieza(c, m):
    """the number whose place this card has as a pieza, or 0"""
    if not m or c[-1] != m[-1]:
        return 0
    n = num(c)
    if n in PIEZA_RANK:
        return n
    if n == 12 and num(m) in PIEZA_RANK:
        return num(m)
    return 0


def rank(c, m=None):
    p = pieza(c, m)
    if p:
        return PIEZA_RANK[p]
    sp = {"1e": 14, "1b": 13, "7e": 12, "7o": 11}
    if c in sp:
        return sp[c]
    return {3: 10, 2: 9, 1: 8, 12: 7, 11: 6, 10: 5, 7: 4, 6: 3, 5: 2, 4: 1}[num(c)]


def face(c):
    return num(c) if num(c) < 10 else 0


def has_flor(h, m=None):
    p = [c for c in h if pieza(c, m)]
    rest = [c for c in h if not pieza(c, m)]
    return len(p) >= 2 or len({c[-1] for c in rest}) == 1 if p else len({c[-1] for c in h}) == 1


def flor_pts(h, m=None):
    v = sorted((PIEZA_VAL[pieza(c, m)] for c in h if pieza(c, m)), reverse=True)
    f = sum(face(c) for c in h if not pieza(c, m))
    if not v:
        return 20 + f
    return v[0] + sum(x % 10 for x in v[1:]) + f


def tanto(h, m=None):
    p = [c for c in h if pieza(c, m)]
    if p:
        best = max(p, key=lambda c: PIEZA_VAL[pieza(c, m)])
        rest = list(h)
        rest.remove(best)
        return PIEZA_VAL[pieza(best, m)] + max(face(c) for c in rest)
    b = max(face(c) for c in h)
    for i in range(3):
        for j in range(i):
            if h[i][-1] == h[j][-1]:
                b = max(b, 20 + face(h[i]) + face(h[j]))
    return b


class Hand:
    """one hand; act(seat, action) -> list of acta lines; score is the list of team points, shared with the match"""

    def __init__(self, cards, mano, score, to, flor=False, muestra=None, bar=True, env_teams=True):
        self.n = len(cards)
        self.dealt = [list(c) for c in cards]
        self.cards = [list(c) for c in cards]
        self.mano, self.score, self.to = mano, score, to
        self.flor_on, self.m, self.bar = flor, muestra, bar
        self.tricks = [[]]
        self.res = []
        self.turn = mano
        self.level, self.right = 1, None
        self.pend = None        # dict(kind, who, ...)
        self.susp = None
        self.env_done = False
        self.flor_sung = False
        self.calls = []         # (seat, word)
        self.said = []          # (seat, text) of the tanto
        self.over = False
        self.signs = []

    team = staticmethod(lambda s: s % 2)

    def actor(self):
        return None if self.over else (self.pend["to"] if self.pend else self.turn)

    def _first(self, s):
        return len(self.tricks) == 1 and not any(p == s for p, _ in self.tricks[0])

    def _env_ok(self, s):
        return (self._first(s) and not self.env_done and not self.flor_sung and self.level == 1
                and (not self.pend or self.pend["kind"] == "truco" and self.pend["level"] == 2))

    def legal(self):
        s = self.actor()
        if s is None:
            return []
        p = self.pend
        out = []
        fl = self.flor_on and has_flor(self.dealt[s], self.m) and self._first(s) and not self.flor_sung and not self.env_done
        if p is None:
            out += list(self.cards[s])
            if self.level == 1:
                out.append("truco")
            elif self.level < 4 and self.right == self.team(s):
                out.append(TRUCO[self.level + 1])
            if self._env_ok(s):
                out += ["envido", "real envido", "falta envido"]
            if fl:
                out.append("flor")
            out.append("mazo")
        elif p["kind"] == "truco":
            out += ["quiero", "no quiero"]
            if p["level"] < 4:
                out.append(TRUCO[p["level"] + 1])
            if self._env_ok(s):
                out += ["envido", "real envido", "falta envido"]
                if fl:
                    out.append("flor")
            out.append("mazo")
        elif p["kind"] == "envido":
            ch = p["chain"]
            out += ["quiero", "no quiero"]
            if ch == ["envido"]:
                out.append("envido")
            if "real envido" not in ch and "falta envido" not in ch:
                out.append("real envido")
            if "falta envido" not in ch:
                out.append("falta envido")
            if fl:
                out.append("flor")
        elif p["kind"] == "flor":
            out += ["achico", "flor", "contraflor al resto"]
        elif p["kind"] == "resto":
            out += ["quiero", "no quiero"]
        return out

    def _pts(self, t, k):
        """add points; the match is cut at the target"""
        self.score[t] += k
        if self.to and self.score[t] >= self.to:
            self.over = True

    def falta(self):
        return max(1, self.to - max(self.score)) if self.to else 1      # to=None: only the moves matter

    def _name(self, t):
        return f"J{t + 1}"

    def act(self, s, a):
        if s != self.actor():
            raise Bad(f"no le toca a J{s + 1}")
        leg = self.legal()
        if a not in leg:
            if re.fullmatch(r"\d+[eboc]", a):
                raise Bad(f"J{s + 1} no tiene {a}" if not self.pend else f"J{s + 1} tiene que contestar")
            raise Bad(f"J{s + 1} no puede decir {a}")
        out = [f"J{s + 1}: {a}"]
        p, nx = self.pend, (s + 1) % self.n
        if re.fullmatch(r"\d+[eboc]", a):
            self.cards[s].remove(a)
            tr = self.tricks[-1]
            tr.append((s, a))
            if len(tr) < self.n:
                self.turn = nx
                return out
            best = max(rank(c, self.m) for _, c in tr)
            top = [q for q, c in tr if rank(c, self.m) == best]
            w = self.team(top[0]) if len({self.team(q) for q in top}) == 1 else None
            self.res.append(w)
            self.turn = top[0]
            out.append(f"baza {len(self.res)}: " + ("parda" if w is None else self._name(w)))
            win = self._hand_winner()
            if win is None:
                self.tricks.append([])
            else:
                out += self._end(win, self.level)
            return out
        self.calls.append((s, a))
        if a == "mazo":
            t = 1 - self.team(s)
            k = self.level if not (p and p["kind"] == "truco") else p["level"] - 1
            if self.bar and len(self.tricks) == 1 and not self.env_done and not self.flor_sung:
                k += 1
            return out + self._end(t, k)
        if a in ("truco", "retruco", "vale cuatro"):
            lv = {v: k for k, v in TRUCO.items()}[a]
            if p:
                self.level = p["level"]
            self.pend = dict(kind="truco", level=lv, who=s, to=nx)
            return out
        if a in ("envido", "real envido", "falta envido"):
            if p and p["kind"] == "truco":
                self.susp = p
                p = None
            ch = (p["chain"] if p else []) + [a]
            self.pend = dict(kind="envido", chain=ch, who=s, to=nx)
            return out
        if a == "flor":
            if p and p["kind"] == "flor":          # flor against flor
                self.pend = None
                return out + self._flor_cmp(6)
            if p and p["kind"] == "truco":
                self.susp = p
            self.flor_sung = True
            o = (s + 1) % self.n
            self.env_done = True
            if has_flor(self.dealt[o], self.m):
                self.pend = dict(kind="flor", who=s, to=o)
                return out
            self.pend = None
            return out + self._score_flor(self.team(s), 3)
        if a == "achico":
            self.pend = None
            return out + self._score_flor(self.team(p["who"]), 4)
        if a == "contraflor al resto":
            self.pend = dict(kind="resto", who=s, to=p["who"])
            return out
        if p["kind"] == "truco":
            if a == "quiero":
                self.level = p["level"]
                self.right = self.team(s)
                self.pend = None
                return out
            return out + self._end(self.team(p["who"]), p["level"] - 1)
        if p["kind"] == "resto":
            self.pend = None
            if a == "quiero":
                return out + self._flor_cmp(6 + self.falta())
            return out + self._score_flor(self.team(p["who"]), 6)
        # envido
        val = {"envido": 2, "real envido": 3}
        ch = p["chain"]
        self.env_done = True
        self.pend = None
        if a == "no quiero":
            k = max(1, sum(val.get(x, 0) for x in ch[:-1]))
            t = self.team(p["who"])
        else:
            k = self.falta() if "falta envido" in ch else sum(val[x] for x in ch)
            best, bt = -1, None
            for i in range(self.n):
                q = (self.mano + i) % self.n
                v = tanto(self.dealt[q], self.m)
                if bt is not None and self.team(q) == self.team(bt):
                    continue
                if v > best:
                    best, bt = v, q
                    self.said.append((q, str(v)))
                else:
                    self.said.append((q, "son buenas"))
                out.append(f"tanto J{q + 1}: {self.said[-1][1]}")
            t = self.team(bt)
        self._pts(t, k)
        out.append(f"envido: {self._name(t)} +{k}")
        if self.over:
            return out + [f"puntos: {self.score[0]} a {self.score[1]}"]
        self._resume()
        return out

    def _resume(self):
        if self.susp:
            self.pend, self.susp = self.susp, None

    def _score_flor(self, t, k):
        self._pts(t, k)
        out = [f"flor: {self._name(t)} +{k}"]
        if self.over:
            return out + [f"puntos: {self.score[0]} a {self.score[1]}"]
        self._resume()
        return out

    def _flor_cmp(self, k):
        o = []
        v = []
        for i in range(2):
            q = (self.mano + i) % 2
            v.append((q, flor_pts(self.dealt[q], self.m)))
            o.append(f"tanto J{q + 1}: {v[-1][1]}")
            self.said.append((q, str(v[-1][1])))
        w = v[1][0] if v[1][1] > v[0][1] else v[0][0]
        return o + self._score_flor(self.team(w), k)

    def _hand_winner(self):
        r = self.res
        if len(r) == 2 and r[0] is not None and r[1] in (r[0], None):
            return r[0]
        if len(r) == 2 and r[0] is None and r[1] is not None:
            return r[1]
        if len(r) == 3:
            if r[2] is not None:
                return r[2]
            return r[0] if r[0] is not None else self.team(self.mano)
        return None

    def _end(self, t, k):
        self._pts(t, k)
        self.over = True
        self.pend = None
        return [f"mano: {self._name(t)} +{k}", f"puntos: {self.score[0]} a {self.score[1]}"]


class Match:
    def __init__(self, names, to=15, flor=False, uy=False, seed=None):
        self.names, self.to, self.flor, self.uy, self.seed = names, to, flor, uy, seed
        self.n = len(names)
        self.score = [0, 0]
        self.hands = []          # (Hand, acta lines)
        self.events = []         # file lines of the body
        self.acta = []
        self.actions = 0

    def head(self, kind="truco"):
        v = 2 if self.uy or self.n == 4 else 1
        h = ([f"truco {v}"] if kind == "truco" else [])
        if kind == "truco":
            h += ["jugadores " + ", ".join(self.names), f"a {self.to}"]
            if self.flor:
                h.append("con flor")
            if self.uy:
                h.append("reglas uruguay")
            if self.seed is not None:
                h.append(f"semilla {self.seed}")
            return h
        nm = " / ".join(self.names) if self.n == 2 else f"{self.names[0]} y {self.names[2]} / {self.names[1]} y {self.names[3]}"
        return [f"partida {nm} a {self.to}"]

    def winner(self):
        return 0 if self.score[0] >= self.to else 1 if self.score[1] >= self.to else None

    def new_hand(self, cards, muestra=None):
        k = len(self.hands) + 1
        h = Hand(cards, (k - 1) % self.n, self.score, self.to, self.flor, muestra if self.uy else None)
        self.hands.append(h)
        L = [f"mano {k} (J{h.mano + 1})"]
        if self.uy:
            L.append(f"muestra {muestra}")
        L += [f"J{i + 1} " + " ".join(c) for i, c in enumerate(cards)]
        self.events += [f"mano {k}"] + L[1:]
        self.acta += L
        return h

    def do(self, s, a):
        out = self.hands[-1].act(s, a)
        self.events.append(out[0])
        self.acta += out
        self.actions += 1
        if self.winner() is not None:
            w = self.winner()
            self.acta.append(f"gana {self.side(w)} {max(self.score)} a {min(self.score)}")
        return out

    def side(self, t):
        return self.names[t] if self.n == 2 else f"{self.names[t]} y {self.names[t + 2]}"

    def sign(self, s, what):
        self.hands[-1].signs.append((s, what))
        self.events.append(f"J{s + 1} seña {what}")
        self.acta.append(f"J{s + 1} seña {what}")

    def hint(self, s):
        self.events.append(f"J{s + 1}: pista")

    def file(self):
        return "\n".join(self.head() + self.events) + "\n"

    def text(self):
        out = self.head("acta") + self.acta
        if self.winner() is None:
            out.append("sin terminar")
        return "\n".join(out) + "\n"


NAMES = {"ancho de espada": "1e", "ancho de basto": "1b"}
SUITN = {"espada": "e", "espadas": "e", "basto": "b", "bastos": "b", "oro": "o", "oros": "o", "copa": "c", "copas": "c"}
NUMN = {"ancho": 1, "as": 1, "sota": 10, "caballo": 11, "rey": 12}


def norm_action(a):
    """a word as the files write it -> canonical (DEL-BAR.md)"""
    a = " ".join(a.strip().lower().split()).rstrip(".!")
    m = re.fullmatch(r"(\w+) de (\w+)", a)
    if m and m[2] in SUITN and (m[1] in NUMN or m[1].isdigit()):
        return f"{NUMN.get(m[1], m[1])}{SUITN[m[2]]}"
    return {"me voy al mazo": "mazo", "al mazo": "mazo", "quiero vale cuatro": "vale cuatro", "quiero retruco": "retruco"}.get(a, a)


def parse(text, upto=None):
    """a match file -> Match, every rule checked; Bad('linea N: ...') on the first broken line"""
    lines = text.replace("\r\n", "\n").split("\n")
    m = None
    names, to, flor, uy, seed, ver = None, 15, False, False, None, None
    pending = None
    for ln, raw in enumerate(lines, 1):
        if upto is not None and m and m.actions >= upto:
            break
        t = raw.split("#")[0].strip()
        if not t:
            continue
        try:
            low = t.lower()
            if ver is None:
                if low not in ("truco 1", "truco 2"):
                    raise Bad("version desconocida")
                ver = int(low[-1])
                continue
            if low.startswith("jugadores "):
                names = [x.strip() for x in t[10:].split(",")]
                if len(names) not in (2, 4):
                    raise Bad("jugadores")
                continue
            if re.fullmatch(r"a \d+", low):
                to = int(low[2:])
                continue
            if low == "con flor":
                flor = True
                continue
            if low == "reglas uruguay":
                uy = True
                continue
            if low.startswith("semilla "):
                seed = int(low[8:])
                continue
            if re.fullmatch(r"mano \d+", low):
                if m is None:
                    m = Match(names, to, flor, uy, seed)
                if m.hands and not m.hands[-1].over:
                    raise Bad("la mano anterior no termino")
                if m.winner() is not None:
                    raise Bad("la partida ya termino")
                if int(low[5:]) != len(m.hands) + 1:
                    raise Bad(f"falta la mano {len(m.hands) + 1}")
                pending = {"c": [], "m": None}
                continue
            if pending is not None and low.startswith("muestra "):
                pending["m"] = low[8:].strip()
                continue
            g = re.fullmatch(r"j(\d) ((?:\d+[eboc] ?){3})", low)
            if g and pending is not None:
                if int(g[1]) != len(pending["c"]) + 1:
                    raise Bad("cartas")
                c = g[2].split()
                used = [x for y in pending["c"] for x in y] + ([pending["m"]] if pending["m"] else [])
                for x in c:
                    if x not in DECK or used.count(x) or c.count(x) > 1:
                        raise Bad(f"carta repetida {x}" if x in DECK else f"no existe la carta {x}")
                pending["c"].append(c)
                if len(pending["c"]) == m.n:
                    m.new_hand(pending["c"], pending["m"])
                    pending = None
                continue
            g = re.fullmatch(r"j(\d) seña (.+)", low)
            if g:
                m.sign(int(g[1]) - 1, g[2])
                continue
            g = re.fullmatch(r"j(\d)\s*:\s*(.+)", low)
            if g and m and m.hands:
                a = norm_action(g[2])
                if a == "pista":
                    m.hint(int(g[1]) - 1)
                    continue
                if m.hands[-1].over:
                    raise Bad("la mano ya termino")
                m.do(int(g[1]) - 1, a)
                continue
            raise Bad(f"no entiendo: {t}")
        except Bad as x:
            raise Bad(f"linea {ln}: {x}") from None
    if m is None:
        raise Bad("linea 1: archivo vacio")
    return m


def view(m, seat):
    """docs/VISTA.md: what one seat knows now"""
    h = m.hands[-1]
    L = [f"vista de J{seat + 1}", m.head("acta")[0], f"mano {len(m.hands)} (J{h.mano + 1})"]
    if h.m:
        L.append(f"muestra: {h.m}")
    L.append(f"puntos: {m.score[0]} a {m.score[1]}")
    L.append("tus cartas: " + (" ".join(h.cards[seat]) or "-"))
    for i, tr in enumerate(h.tricks):
        if tr:
            r = "" if i >= len(h.res) else " -> " + ("parda" if h.res[i] is None else f"J{h.res[i] + 1}")
            L.append(f"baza {i + 1}: " + ", ".join(f"J{s + 1} {c}" for s, c in tr) + r)
    if h.calls:
        L.append("cantos: " + ", ".join(f"J{s + 1} {a}" for s, a in h.calls))
    if h.said:
        L.append("tanto: " + ", ".join(f"J{s + 1} {a}" for s, a in h.said))
    for s, w in h.signs:
        if s != seat and s % 2 == seat % 2:
            L.append(f"seña de J{s + 1}: {w}")
    L.append("te toca: " + ("si" if h.actor() == seat else "no"))
    return "\n".join(L) + "\n"


# ---- the fixed bots ----
def low(cs, m):
    return min(range(len(cs)), key=lambda i: (rank(cs[i], m), i))


def high(cs, m):
    return max(range(len(cs)), key=lambda i: (rank(cs[i], m), -i))


def held(h, s):
    """the cards in hand, or the last one played when the hand is empty"""
    return h.cards[s] or [[c for tr in h.tricks for q, c in tr if q == s][-1]]


def muda(h, s, rng=None):
    """MESA.md: throws its cards in order, never calls"""
    leg = h.legal()
    if h.pend is None:
        return h.cards[s][0]
    if h.pend["kind"] == "truco":
        return "quiero" if any(rank(c, h.m) >= 10 for c in held(h, s)) else "no quiero"
    if h.pend["kind"] == "envido":
        return "quiero" if tanto(h.dealt[s], h.m) >= 27 else "no quiero"
    return "achico" if h.pend["kind"] == "flor" else "no quiero"


def manso(h, s, rng=None):
    leg = h.legal()
    c = h.cards[s]
    t = tanto(h.dealt[s], h.m)
    if "flor" in leg and not (h.pend and h.pend["kind"] == "flor"):
        return "flor"
    if h.pend and h.pend["kind"] == "flor":
        return "flor" if flor_pts(h.dealt[s], h.m) >= 30 else "achico"
    if h.pend and h.pend["kind"] == "resto":
        return "quiero" if flor_pts(h.dealt[s], h.m) >= 35 else "no quiero"
    if h.pend and h.pend["kind"] == "envido":
        return "quiero" if t >= 27 else "no quiero"
    if "envido" in leg and t >= 29:
        return "envido"
    if h.pend:
        return "quiero" if max(rank(x, h.m) for x in held(h, s)) >= 10 else "no quiero"
    if h.level == 1 and len(h.tricks) > 1 and max(rank(x, h.m) for x in c) >= 11:
        return "truco"
    tr = h.tricks[-1]
    if not tr:
        return c[high(c, h.m)]
    best = max(rank(x, h.m) for _, x in tr)
    if any(q % 2 == s % 2 and rank(x, h.m) == best for q, x in tr):
        return c[low(c, h.m)]
    for test in (lambda x: rank(x, h.m) > best, lambda x: rank(x, h.m) == best):
        w = [i for i in range(len(c)) if test(c[i])]
        if w:
            return c[min(w, key=lambda i: (rank(c[i], h.m), i))]
    return c[low(c, h.m)]


def timbero(h, s, rng):
    leg = h.legal()
    c = h.cards[s]
    if "flor" in leg:
        return "flor"
    if h.pend and h.pend["kind"] == "resto":
        return "quiero"
    r = rng.next() % 100
    tr = [x for x in leg if x in ("truco", "retruco", "vale cuatro")]
    if h.pend is None:
        if r < 15 and tr:
            return tr[0]
        if 15 <= r < 30 and "envido" in leg:
            return "envido"
        return c[rng.next() % len(c)]
    if r < 55:
        return "quiero"
    if r < 75:
        up = [x for x in ("retruco", "vale cuatro", "envido", "real envido", "falta envido") if x in leg]
        return up[0] if up else "quiero"
    return "no quiero"


def bot_rng(seed, hand, seat):
    return Rng(seed * 1000003 + 500000 + hand * 64 + seat)


BOTS = {"muda": muda, "manso": manso, "timbero": timbero}
