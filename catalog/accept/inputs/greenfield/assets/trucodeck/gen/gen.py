#!/usr/bin/env python3
"""Builds samples/ (deals, partidas, bar, uy, barrio), check_inputs/ and truth/ for trucodeck. Seeded, standard library.
  python3 -I gen/gen.py        (from assets/trucodeck/, about 20 s)"""
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(ROOT, "check_inputs", "tools"), HERE]
import truco as T
import zorro as Z

os.chdir(ROOT)
REF = [sys.executable, "-I", "gen/trucodeck.py"]
os.environ.pop("REF_BUG", None)
for d in ("samples/deals", "samples/partidas", "samples/bar", "samples/uy", "samples/barrio", "truth"):
    shutil.rmtree(d, ignore_errors=True)
for k in range(1, 11):
    shutil.rmtree(f"check_inputs/s{k}", ignore_errors=True)


def put(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="").write(t)


def ref(*a, ok=True):
    r = subprocess.run(REF + list(a), capture_output=True, text=True)
    if ok and r.returncode:
        raise SystemExit(f"{a}: {r.stderr}")
    return r.stdout


def wild(rng, mazo=8, quiet=False):
    """a lively person: any legal thing, mostly cards; folds only where the old and the new mazo rule agree"""
    def f(h, s, _=None):
        leg = h.legal()
        if h.pend is None:
            calls = [x for x in leg if x not in h.cards[s] and x != "mazo"]
            r = rng.next() % 100
            safe = len(h.tricks) > 1 or h.env_done or h.flor_sung
            if r < mazo and safe and "mazo" in leg:
                return "mazo"
            if r < 45 and calls and not quiet:
                return calls[rng.next() % len(calls)]
            return h.cards[s][rng.next() % len(h.cards[s])]
        leg = [x for x in leg if x != "mazo"]
        if rng.next() % 100 < 50 and "quiero" in leg:
            return "quiero"
        return leg[rng.next() % len(leg)]
    return f


def play(names, fs, seed, to=15, flor=False, uy=False, keep=False, stop=None, deals=None):
    m = T.Match(names, to, flor, uy, seed if keep else None)
    n = len(names)
    while m.winner() is None:
        k = len(m.hands) + 1
        c, mu = T.deal(seed, k, n)
        h = m.new_hand(c, mu)
        rn = [T.bot_rng(seed, k, s) for s in range(n)]
        while not h.over:
            if stop and m.actions >= stop:
                return m
            s = h.actor()
            m.do(s, fs[s](h, s, rn[s]))
    return m


def human(seed, style=0):
    """a person close to how Joaco plays: the Zorro, with a wild moment now and then"""
    w = wild(T.Rng(seed))
    r = T.Rng(seed + 1)

    def f(h, s, rn=None):
        a = w(h, s) if r.next() % 100 < 20 else Z.zorro(h, s)
        if a == "mazo" and len(h.tricks) == 1 and not h.env_done:
            return h.legal()[0]
        return a
    return f


def decorate(text, title):
    return text.replace("truco 1\n", f"truco 1\n# {title}\n", 1).replace("truco 2\n", f"truco 2\n# {title}\n", 1)


# ---------- s1 ----------
L = []
for k in range(1, 41):
    c, _ = T.deal(2026, 2 * k - 1)
    L.append(f"{k}: {' '.join(c[0])} | {' '.join(c[1])}")
put("samples/deals/jueves.txt", "# Thursday 4 June, Elsa noted the cards of every hand. J1 is the mano.\n" + "\n".join(L) + "\n")
D = {int(x.split(":")[0]): [y.split() for y in x.split(": ")[1].split(" | ")] for x in L}
raras = {
    1: "7b 1c 3e | 7c 5o 4b",     # parda first, then J1
    2: "2e 3o 4c | 6b 3b 4o",     # J1 wins first, second parda: over
    3: "1e 4b 12c | 5c 6c 12b",   # 1-1, third parda: first winner
    4: "3e 2b 11c | 3b 2o 11e",   # three pardas: mano
    5: "4b 5c 7e | 6o 7o 2c",     # J2 wins both
    6: "7o 1b 1e | 1o 2c 3c",     # J1 2-0
    7: "10c 2c 4e | 10o 4o 3o",
    8: "3c 12o 5b | 2o 12c 1b",   # J2 gets the third
}
put("check_inputs/s1/raras.txt", "".join(f"{k}: {v}\n" for k, v in raras.items()))
for k, v in raras.items():
    a = [x.split() for x in v.split(" | ")]
    put(f"check_inputs/s1/raras-{k}.txt", "\n".join(a[0]) + "\n")
S1 = {"j3": (3, None), "j12": (12, [2, 0, 1]), "j27": (27, [1, 2, 0])}
for nm, (k, order) in S1.items():
    c = D[k][0]
    put(f"check_inputs/s1/{nm}.txt", "\n".join(c[i] for i in (order or [0, 1, 2])) + "\n")
# truco and envido scripts, found by looking for the outcome in 300 more hands
M = []
for k in range(1, 301):
    c, _ = T.deal(2027, 2 * k - 1)
    M.append(f"{k}: {' '.join(c[0])} | {' '.join(c[1])}")
MAS = "check_inputs/s1/mas.txt"
put(MAS, "\n".join(M) + "\n")
E = {int(x.split(":")[0]): [y.split() for y in x.split(": ")[1].split(" | ")] for x in M}
def find(words, want, used):
    for k in E:
        if k in used:
            continue
        c = E[k][0]
        sc = [c[int(w)] if w.isdigit() else w for w in words]
        put("check_inputs/s1/_x.txt", "\n".join(sc) + "\n")
        r = subprocess.run(REF + ["hand", MAS, str(k), "--script", "check_inputs/s1/_x.txt"], capture_output=True, text=True)
        if r.returncode == 0 and "sin terminar" not in r.stdout and re.search(want, r.stdout, re.S):
            used.add(k)
            return k, sc
    raise SystemExit(f"no hand for {words} {want}")


calls = {
    "truco-no": (["truco"], "no quiero"),
    "truco-si": (["truco", "0", "1", "2"], "quiero.*mano: J2"),
    "truco-tarde": (["0", "1", "truco", "2"], "baza 2.*truco\nJ2: quiero"),
    "envido-buenas": (["envido", "0", "1", "2"], "son buenas"),
    "envido-pierde": (["envido", "2", "1", "0"], r"envido: J2 \+2"),
    "envido-no": (["real envido", "1", "0", "2"], r"envido: J1 \+1"),
    "real-si": (["real envido", "1", "2", "0"], r"envido: J\d \+3"),
    "falta-si": (["falta envido"], r"envido: J\d \+15"),
    "los-dos": (["envido", "truco", "0", "1", "2"], r"envido: J2 \+2.*J2: quiero"),
    "mazo": (["0", "mazo"], r"baza 1.*mazo\nmano: J2 \+1"),
}
idx = []
for nm, (w, want) in calls.items():
    k, sc = find(w, want, set())
    put(f"check_inputs/s1/{nm}.txt", "\n".join(sc) + "\n")
    idx.append((nm, k))
    S1[nm] = (k, None)
os.remove("check_inputs/s1/_x.txt")
os.makedirs("truth", exist_ok=True)
for nm, (k, _) in S1.items():
    ref("hand", MAS if nm in calls else "samples/deals/jueves.txt", str(k), "--script", f"check_inputs/s1/{nm}.txt", "--acta", f"truth/s1_{nm}.txt")
for k in raras:
    ref("hand", "check_inputs/s1/raras.txt", str(k), "--script", f"check_inputs/s1/raras-{k}.txt", "--acta", f"truth/s1_raras_{k}.txt")
c5 = D[5][0]
put("check_inputs/s1/mal-carta.txt", f"{c5[0]}\n# now a card I do not have\n{D[5][1][2]}\n{c5[1]}\n")
put("check_inputs/s1/mal-retruco.txt", f"truco\n{E[S1['truco-si'][0]][0][0]}\nretruco\n")
idx.append(("mal-retruco", S1["truco-si"][0]))
put("check_inputs/s1/INDEX.txt", "".join(f"{a} {b}\n" for a, b in idx + [("j3", 3), ("j12", 12), ("j27", 27), ("mal-carta", 5)]))

# ---------- s2 ----------
TR = {}
def save(path, m, title=None, truth=None):
    t = m.file()
    put(path, decorate(t, title) if title else t)
    if truth:
        put(f"truth/{truth}.txt", T.parse(t).text())
    return m


save("samples/partidas/jueves-04-junio.truco", play(["Joaco", "Tincho"], [human(11), human(12)], 4061), "bar de la esquina, with Tincho", "s2_junio04")
save("samples/partidas/jueves-11-junio.truco", play(["Elsa", "Joaco"], [human(21), human(22)], 4062), "at Elsa's", "s2_junio11")
save("samples/partidas/jueves-18-junio.truco", play(["Joaco", "Rulo"], [human(31), human(32)], 4063, 30), "to 30, it took all night", "s2_junio18")
for i, (to, fl, sd) in enumerate(((15, False, 1), (15, False, 2), (30, False, 3), (15, True, 4), (15, True, 5), (30, True, 6)), 1):
    nm = f"suelta-{i}" if not fl else f"flor-{i}"
    best = None
    for t in range(200):
        m = play(["Ana", "Beto"], [wild(T.Rng(900 + sd * 1000 + t)), wild(T.Rng(5900 + sd * 1000 + t))], 100 * sd + t, to, fl)
        x = m.text()
        sc = len(m.hands) + 20 * ("falta envido" in x) + 15 * ("vale cuatro" in x) + (40 * ("contraflor" in x) + 25 * ("achico" in x) if fl else 0) + 10 * ("parda" in x) + 30 * x.rstrip().split("\n")[-2].startswith("puntos") * (x.rstrip().split("\n")[-3][:4] in ("envi", "flor"))
        if best is None or sc > best[0]:
            best = (sc, m)
    save(f"check_inputs/s2/{nm}.truco", best[1], None, f"s2_{nm}")
base = open("check_inputs/s2/suelta-1.truco").read().split("\n")
def broken(name, fn):
    L = base[:]
    i = fn(L)
    put(f"check_inputs/s2/{name}.truco", "\n".join(L))
    try:
        T.parse("\n".join(L))
        raise SystemExit(name + " is not broken")
    except T.Bad as x:
        assert str(x).startswith(f"linea {i + 1}:"), (name, i + 1, x)
        idx.append((name, i + 1))
def b_card(L):
    i = [k for k, x in enumerate(L) if re.fullmatch(r"J\d: \d+[eboc]", x)][20]
    cur = max(k for k in range(i) if L[k].startswith("mano "))
    other = [x for x in L[cur + 1:cur + 3] if not x.startswith(L[i][:2])][0].split()[1]
    L[i] = L[i][:4] + other
    return i
def b_turn(L):
    i = [k for k, x in enumerate(L) if re.fullmatch(r"J1: \d+[eboc]", x) and L[k - 1].startswith("J2 ")][1]
    L[i] = "J2" + L[i][2:]
    return i
def b_twice(L):
    i = [k for k, x in enumerate(L) if re.match(r"J2 \d", x)][3]
    a = L[i - 1].split()
    b = L[i].split()
    b[2] = a[3]
    L[i] = " ".join(b)
    return i
def b_answer(L):
    i = [k for k, x in enumerate(L) if x.endswith(": quiero")][2]
    L.insert(i + 1, L[i])
    return i + 1
idx = []
for n, f in (("rota-carta", b_card), ("rota-turno", b_turn), ("rota-repetida", b_twice), ("rota-respuesta", b_answer)):
    broken(n, f)
put("check_inputs/s2/INDEX.txt", "".join(f"{a} line {b}\n" for a, b in idx))
put("check_inputs/s2/cortada.truco", "\n".join(base[:60]) + "\n")
put("truth/s2_cortada.txt", T.parse("\n".join(base[:60]) + "\n").text())


def scripted(seed, rival, to=15, flor=False, uy=False, n=2, me=None, name="Joaco"):
    """a whole match of me (a person) against a bot; returns the match and my script"""
    f = me or human(seed * 7 + 1)
    log = []

    def mine(h, s, _=None):
        a = f(h, s)
        log.append(a)
        return a
    names = [name, rival.capitalize()] if n == 2 else ["Joaco", "Elsa", "Rulo", "Tincho"]
    fs = [mine, dict(T.BOTS, zorro=Z.zorro)[rival]] if n == 2 else [mine, T.timbero, T.manso, T.timbero]
    m = play(names, fs, seed, to, flor, uy, keep=True)
    return m, log


for nm, sd, to, fl in (("muda-15", 77, 15, False), ("muda-30", 501, 30, False), ("muda-flor", 88, 15, True)):
    m, log = scripted(sd, "muda", to, fl)
    put(f"check_inputs/s2/{nm}.txt", "\n".join(log) + "\n")
    put(f"truth/s2_{nm}.txt", m.text())
    h = len(log) // 2
    if nm == "muda-15":
        put("check_inputs/s2/muda-15-a.txt", "\n".join(log[:h]) + "\n")
        put("check_inputs/s2/muda-15-b.txt", "\n".join(log[h:]) + "\n")

# ---------- s3 ----------
def twin(m):
    """the same match for J1 with other hidden cards for J2 wherever a card was never shown"""
    t = m.file()
    L = t.split("\n")
    r = T.Rng(424242)
    ch = 0
    for k, h in enumerate(m.hands):
        hid = [c for c in h.dealt[1] if not any(c == x for tr in h.tricks for _, x in tr)]
        if not hid:
            continue
        i = [j for j, x in enumerate(L) if x == f"mano {k + 1}"][0] + 2
        used = set(h.dealt[0]) | set(h.dealt[1])
        pub = m_public(T.parse("\n".join(L)))
        for _ in range(60):
            new = h.dealt[1][:]
            pool = [c for c in T.DECK if c not in used]
            for c in hid:
                x = pool.pop(r.next() % len(pool))
                new[new.index(c)] = x
            L2 = L[:]
            L2[i] = "J2 " + " ".join(new)
            try:
                q = T.parse("\n".join(L2))
            except T.Bad:
                continue
            if m_public(q) == pub and (T.tanto(new) != T.tanto(h.dealt[1]) or not h.said):
                L = L2
                ch += 1
                break
    return "\n".join(L), ch


def m_public(m):
    return [x for x in m.acta if not re.match(r"J2 \d", x)]


for nm, sd, fl in (("g1", 31, False), ("g2", 32, True)):
    m = play(["Joaco", "Tincho"], [human(sd), human(sd + 50)], sd * 11, 15, fl, keep=False)
    m.seed = 1234500 + sd
    a = m.file()
    b, ch = twin(m)
    b = b.replace(f"semilla {1234500 + sd}", f"semilla {99000 + sd}")
    ma, mb = T.parse(a), T.parse(b)
    assert ch >= 4, ch
    for k in range(1, ma.actions + 1):
        assert T.view(T.parse(a, k), 0) == T.view(T.parse(b, k), 0), k
    put(f"check_inputs/s3/{nm}-a.truco", a)
    put(f"check_inputs/s3/{nm}-b.truco", b)
    put(f"truth/s3_{nm}_n.txt", f"jugadas={ma.actions} distintas=0\n")
    print("twin", nm, "hands changed", ch, "of", len(m.hands), "actions", ma.actions)
for nm, f, seat, at in (("junio04_j1", "samples/partidas/jueves-04-junio.truco", "J1", 23), ("junio04_j2", "samples/partidas/jueves-04-junio.truco", "J2", 23),
                        ("suelta1_j1", "check_inputs/s2/suelta-1.truco", "J1", 41), ("suelta3_j2", "check_inputs/s2/suelta-3.truco", "J2", 70)):
    put(f"truth/s3_{nm}.txt", ref("view", f, "--seat", seat, "--at", str(at)))
# one view after every action of a match, for both seats: compared as a whole
for s in ("J1", "J2"):
    f = "check_inputs/s2/suelta-2.truco"
    t = open(f).read()
    n = T.parse(t).actions
    put(f"truth/s3_todas_{s.lower()}.txt", "".join(T.view(T.parse(t, k), int(s[1]) - 1) + "\n" for k in range(1, n + 1)))
# twin deals for the machine: only J1's cards differ, J1 never shows one
r = T.Rng(777)
L = []
pairs = 0
while pairs < 20:
    d = T.DECK[:]
    for i in range(39, 0, -1):
        j = r.next() % (i + 1)
        d[i], d[j] = d[j], d[i]
    j2 = d[:3]
    rest = sorted(d[3:], key=T.rank)
    if T.tanto(j2) >= 26:
        continue
    weak = [rest[2], rest[5], rest[9]]
    strong = [rest[-1], rest[-2], rest[-4]]
    L += [f"{2 * pairs + 1}: {' '.join(weak)} | {' '.join(j2)}", f"{2 * pairs + 2}: {' '.join(strong)} | {' '.join(j2)}"]
    pairs += 1
put("check_inputs/s3/mellizas.txt", "\n".join(L) + "\n")
put("check_inputs/s3/mellizas-script.txt", "truco\nmazo\n")
# two people on one keyboard
logs = []
f1, f2 = human(61), human(62)
m = play(["Joaco", "Tincho"], [lambda h, s, _: logs.append(f1(h, s)) or logs[-1], lambda h, s, _: logs.append(f2(h, s)) or logs[-1]], 606, keep=True)
put("check_inputs/s3/dos.txt", "\n".join(logs[:60]) + "\n")

# ---------- s4 ----------
for nm, rv, sd, to, fl in (("manso-15", "manso", 210, 15, False), ("manso-flor", "manso", 211, 30, True), ("timbero-15", "timbero", 220, 15, False), ("timbero-flor", "timbero", 221, 30, True)):
    m, log = scripted(sd, rv, to, fl)
    put(f"check_inputs/s4/{nm}.txt", "\n".join(log) + "\n")
    put(f"truth/s4_{nm}.txt", m.text())
    if nm == "timbero-15":
        # stop in the middle of a hand, just after the die was thrown for an answer
        # (a stop where starting the die again would give another match)
        for h in range(len(log) // 2, len(log)):
            put("check_inputs/s4/timbero-15-a.txt", "\n".join(log[:h]) + "\n")
            put("check_inputs/s4/timbero-15-b.txt", "\n".join(log[h:]) + "\n")
            ref("match", "--seed", "220", "--rival", "timbero", "--script", "check_inputs/s4/timbero-15-a.txt", "--save", "check_inputs/s4/_a")
            os.environ["REF_BUG"] = "resume_rng"
            ref("match", "--resume", "check_inputs/s4/_a", "--script", "check_inputs/s4/timbero-15-b.txt", "--save", "check_inputs/s4/_b", ok=False)
            del os.environ["REF_BUG"]
            x = open("check_inputs/s4/_b").read() if os.path.exists("check_inputs/s4/_b") else ""
            for q in ("_a", "_b"):
                if os.path.exists("check_inputs/s4/" + q):
                    os.remove("check_inputs/s4/" + q)
            if x != m.file():
                break
put("truth/s4_arena.txt", ref("arena", "manso", "timbero", "--matches", "60", "--seed", "300"))
put("truth/s4_dichos.txt", "".join(x + "\n" for x in ref("match", "--seed", "220", "--rival", "timbero", "--script", "check_inputs/s4/timbero-15.txt", "--dichos", "samples/dichos").split("\n") if " dice: " in x))
h3 = D[3][0]
put("check_inputs/s4/pista.txt", f"pista\n{h3[1]}\npista\n{h3[0]}\n{h3[2]}\n")
os.environ["REF_STAGE"] = "5"
put("truth/s4_pista.txt", "".join(x + "\n" for x in ref("hand", "samples/deals/jueves.txt", "3", "--script", "check_inputs/s4/pista.txt").split("\n") if x.startswith("pista ")))
del os.environ["REF_STAGE"]
def with_hints(m, every):
    out, n = [], 0
    for x in m.file().split("\n"):
        if re.match(r"J1: ", x):
            n += 1
            if n % every == 0:
                out.append("J1: pista")
        out.append(x)
    return "\n".join(out)
m, _ = scripted(230, "manso")
put("samples/partidas/manso-con-pista.truco", with_hints(m, 4))
put("truth/s4_con_pista.txt", m.text())
m, _ = scripted(231, "timbero", 30)
put("check_inputs/s4/pista-larga.truco", with_hints(m, 3))
put("truth/s4_pista_larga.txt", m.text())

# ---------- s5 ----------
put("check_inputs/s5/primera.txt", "truco\n")

# ---------- s6 ----------
for nm, f in (("junio18", "samples/partidas/jueves-18-junio.truco"), ("con_pista", "samples/partidas/manso-con-pista.truco"), ("suelta3", "check_inputs/s2/suelta-3.truco"), ("flor5", "check_inputs/s2/flor-5.truco")):
    put(f"truth/s6_repaso_{nm}.txt", ref("repaso", f))
src = T.parse(open("samples/partidas/manso-con-pista.truco").read())
log, me = [], human(6001)
q = T.Match(src.names[::-1], src.to, seed=src.seed)
while q.winner() is None:
    k = len(q.hands) + 1
    h = q.new_hand(src.hands[k - 1].dealt if k <= len(src.hands) else T.deal(src.seed, k)[0])
    while not h.over:
        s = h.actor()
        a = me(h, s) if s == 1 else T.manso(h, s)
        if s == 1:
            log.append(a)
        q.do(s, a)
put("check_inputs/s6/revancha.txt", "\n".join(log) + "\n")
put("truth/s6_revancha.txt", q.text())
print("revancha hands", len(q.hands), "of", len(src.hands))

# ---------- s7 ----------
WORD = {"1": "ancho", "10": "sota", "11": "caballo", "12": "rey"}
SW = {"e": "espada", "b": "basto", "o": "oro", "c": "copa"}
def phone(t, seed, crlf):
    r = T.Rng(seed)
    out = []
    for x in t.split("\n"):
        g = re.fullmatch(r"(J\d): (.+)", x)
        if g:
            a = g[2]
            c = re.fullmatch(r"(\d+)([eboc])", a)
            if c and r.next() % 3 == 0:
                w = WORD.get(c[1], c[1])
                if c[1] == "1" and c[2] in "oc":
                    w = "as"
                a = f"{w} de {SW[c[2]]}" + ("s" if c[2] in "oc" and r.next() % 3 == 0 else "")
            elif a == "mazo":
                a = ["me voy al mazo", "al mazo", "Mazo"][r.next() % 3]
            elif a in ("retruco", "vale cuatro") and r.next() % 2:
                a = "quiero " + a
            k = r.next() % 6
            a = a.upper() if k == 0 else a.capitalize() if k < 3 else a
            x = f"{g[1].lower() if r.next() % 5 == 0 else g[1]}{' ' if r.next() % 6 == 0 else ''}:{' ' * (1 + r.next() % 2)}{a}" + ["", "", "", ".", "!", " "][r.next() % 6]
        out.append(x)
        if x.startswith("puntos") or r.next() % 25 == 0:
            out.append("")
    return ("\r\n" if crlf else "\n").join(out)


def folder(seed, p):
    w = wild(T.Rng(seed))
    r = T.Rng(seed + 9)

    def f(h, s, _=None):
        if "mazo" in h.legal() and r.next() % 100 < p:
            return "mazo"
        return w(h, s) if r.next() % 3 == 0 else Z.zorro(h, s)
    return f


def has_open_fold(m):
    """a fold that the two versions of the rule count differently"""
    for h in m.hands:
        if any(a == "mazo" for _, a in h.calls) and len(h.tricks) == 1 and not h.env_done and not h.flor_sung:
            return True
    return False


def find_match(names, mk, seeds, cond, **kw):
    for s in seeds:
        m = play(names, mk(s), s, **kw)
        if cond(m):
            return m
    raise SystemExit("no match")


for nm, names, cond, kw, crlf, samp in (
        ("viernes-1", ["Tincho", "Elsa"], lambda m: not has_open_fold(m) and "mazo" in m.text() and "retruco" in m.text(), {}, True, True),
        ("viernes-2", ["Rulo", "Tincho"], lambda m: not has_open_fold(m) and "vale cuatro" in m.text(), {}, False, True),
        ("viernes-3", ["Tincho", "Joaco"], lambda m: has_open_fold(m) and m.text().count("mazo") > 3, {}, True, True),
        ("sabado-1", ["Gorda", "Flaco"], lambda m: not has_open_fold(m) and "mazo" in m.text() and "vale cuatro" in m.text() and "retruco" in m.text(), {}, True, False),
        ("sabado-2", ["Gorda", "Flaco"], lambda m: has_open_fold(m) and m.text().count("mazo") > 4, {"to": 30}, False, False),
        ("sabado-3", ["Gorda", "Flaco"], lambda m: has_open_fold(m) and "flor" in m.text(), {"flor": True}, True, False)):
    m = find_match(names, lambda s: [folder(s, 5 if "viernes-1" in nm or "viernes-2" == nm else 7), folder(s + 3, 4)], range(7000, 7400), cond, **kw)
    p = ("samples/bar/" if samp else "check_inputs/s7/") + nm + ".truco"
    put(p, phone(m.file(), len(nm) + ord(nm[-1]), crlf))
    assert T.parse(open(p, newline="").read()).text() == m.text()
    put(f"truth/s7_{nm}.txt", m.text())
# the bar closed
m = play(["Tincho", "Manso"], [folder(7501, 3), T.manso], 640, 15, keep=True, stop=44)
put("samples/bar/viernes-cerraron.truco", phone(m.file(), 5, True).rstrip())
put("truth/s7_cerraron.txt", m.text())
full, log = None, []
me = human(8123)
q = T.parse(m.file())
def mine(h, s, _=None):
    log.append(me(h, s))
    return log[-1]
while q.winner() is None:
    h = q.hands[-1]
    if h.over:
        h = q.new_hand(*T.deal(640, len(q.hands) + 1))
    while not h.over:
        s = h.actor()
        q.do(s, mine(h, s) if s == 0 else T.manso(h, s))
put("check_inputs/s7/seguir.txt", "\n".join(log) + "\n")
put("truth/s7_seguir.txt", q.text())
t = open("samples/bar/viernes-1.truco", newline="").read().split("\r\n")
i = [k for k, x in enumerate(t) if re.match(r"(?i)j\d ?: +.*(de|\d+[eboc])", x)][15]
t[i] = t[i][:t[i].index(":") + 1] + " ancho de bastos" if "ancho de basto" not in " ".join(t[max(0, i - 8):i]).lower() else t[i][:t[i].index(":") + 1] + " 9 de oro"
put("check_inputs/s7/mal-viernes.truco", "\r\n".join(t))
try:
    T.parse("\r\n".join(t))
    raise SystemExit("mal-viernes is fine")
except T.Bad as x:
    put("check_inputs/s7/INDEX.txt", f"mal-viernes {x} (line {i + 1})\n")
    assert str(x).startswith(f"linea {i + 1}:")

# ---------- s8 ----------
def uy_rich(m):
    x = m.text()
    n12 = sum(1 for h in m.hands if any(T.pieza(c, h.m) and T.num(c) == 12 for d in h.dealt for c in d))
    return n12 >= 1 and "parda" in x and "tanto" in x


for i, (nm, names, to, fl, samp) in enumerate((("nacho-1", ["Nacho", "Tia Bea"], 15, False, True), ("nacho-2", ["Nacho", "Santi"], 30, False, True), ("nacho-3", ["Santi", "Tia Bea"], 30, True, True),
                                               ("otra-1", ["Pablo", "Lucia"], 30, False, False), ("otra-2", ["Pablo", "Lucia"], 30, True, False), ("otra-3", ["Pablo", "Lucia"], 30, True, False))):
    cond = uy_rich if not fl else (lambda m: uy_rich(m) and m.text().count("flor:") >= 2 and ("contraflor" in m.text() if i == 4 else "achico" in m.text() if i == 5 else True) and any(sum(bool(T.pieza(c, h.m)) for c in d) >= 2 for h in m.hands for d in h.dealt))
    m = find_match(names, lambda s: [wild(T.Rng(s)), wild(T.Rng(s + 7))], range(8000 + 5000 * i, 13000 + 5000 * i), cond, to=to, flor=fl, uy=True)
    save(("samples/uy/" if samp else "check_inputs/s8/") + nm + ".truco", m, "Nacho" if samp else None, f"s8_{nm}")
m, log = scripted(310, "manso", 30, True, True)
put("check_inputs/s8/uy-manso.txt", "\n".join(log) + "\n")
put("truth/s8_uy_manso.txt", m.text())
m, log = scripted(311, "timbero", 15, False, True)
put("check_inputs/s8/uy-timbero.txt", "\n".join(log) + "\n")
put("truth/s8_uy_timbero.txt", m.text())
put("check_inputs/s8/version-3.truco", open("samples/uy/nacho-1.truco").read().replace("truco 2", "truco 3"))
put("truth/s8_vista.txt", ref("view", "samples/uy/nacho-1.truco", "--seat", "J2", "--at", "25"))

# ---------- s9 ----------
N4 = ["Joaco", "Elsa", "Rulo", "Tincho"]
def with_signs(m, seed):
    r = T.Rng(seed)
    out, k = [], 0
    for x in m.file().split("\n"):
        out.append(x)
        if re.fullmatch(r"mano \d+", x):
            k += 1
        if x.startswith("J4 "):
            for s in range(4):
                if r.next() % 3 == 0:
                    c = max(m.hands[k - 1].dealt[s], key=T.rank)
                    out.append(f"J{s + 1} seña {c if T.rank(c) > 10 else '3' if T.rank(c) == 10 else 'nada'}")
    return "\n".join(out)
def four_rich(m):
    x = m.text()
    return "parda" in x and "retruco" in x and x.count("son buenas") > 2
for i, (nm, to, samp, uy) in enumerate((("cuatro-1", 15, True, False), ("cuatro-2", 30, True, False), ("mesa-1", 30, False, False), ("mesa-2", 15, False, True))):
    m = find_match(N4, lambda s: [wild(T.Rng(s + 13 * j), 2) for j in range(4)], range(9000 + 300 * i, 9300 + 300 * i), four_rich, to=to, uy=uy)
    t = with_signs(m, i)
    p = ("samples/partidas/" if samp else "check_inputs/s9/") + nm + ".truco"
    put(p, t)
    put(f"truth/s9_{nm}.txt", T.parse(t).text())
t = open("check_inputs/s9/mesa-1.truco").read()
put("check_inputs/s9/mesa-1-sin.truco", "\n".join(x for x in t.split("\n") if not (" seña " in x and x[:2] in ("J2", "J4"))))
n = T.parse(t).actions
put("truth/s9_mesa1_n.txt", f"jugadas={n} distintas=0\n")
# signs written after the K-th play of the previous hand never matter: views are taken at the end of a play
for nm, s, at in (("j1", "J1", 33), ("j3", "J3", 52), ("j2", "J2", 33)):
    put(f"truth/s9_vista_{nm}.txt", ref("view", "check_inputs/s9/mesa-1.truco", "--seat", s, "--at", str(at)))
def me4(seed):
    f = wild(T.Rng(seed), 2)
    return f
for nm, sd, to in (("cuatro-15", 410, 15), ("cuatro-30", 411, 30)):
    m, log = scripted(sd, "timbero", to, n=4, me=me4(sd))
    put(f"check_inputs/s9/{nm}.txt", "\n".join(log) + "\n")
    put(f"truth/s9_{nm}.txt", m.text())

# ---------- s10 ----------
put("samples/barrio/2026.txt", "campeonato Barrio Echesortu 2026\nsemilla 4100\na 15\nElsa: manso\nRulo: timbero\nNilda: manso\nTincho: timbero\nDon Pedro: timbero\nLa Gorda: manso\nFlaco: timbero\nMarisa: manso\n")
put("samples/barrio/2026-con-joaco.txt", open("samples/barrio/2026.txt").read().replace("Tincho: timbero", "Joaco: yo"))
put("check_inputs/s10/siete.txt", "campeonato Siete\nsemilla 5200\na 15\nUno: manso\nDos: timbero\nTres: timbero\nCuatro: manso\nCinco: timbero\nSeis: manso\nSiete: timbero\n")
put("check_inputs/s10/seis.txt", "campeonato Seis\nsemilla 77000\na 15\nMora: timbero\nIvo: timbero\nLola: timbero\nBruno: timbero\nPia: timbero\nOtto: timbero\n")
for nm, a in (("ocho_3", ["samples/barrio/2026.txt", "--hasta", "3"]), ("ocho", ["samples/barrio/2026.txt"]), ("seis", ["check_inputs/s10/seis.txt"]), ("siete", ["check_inputs/s10/siete.txt"]), ("siete_final", ["check_inputs/s10/siete.txt", "--final"]), ("ocho_final", ["samples/barrio/2026.txt", "--final"])):
    put(f"truth/s10_{nm}.txt", ref("campeonato", *a))
# Joaco's matches of fechas 1 and 2 are played, fecha 3 was left half way
def his(f, m_, name, rival_style, seed, j1, stop=None):
    fs = [human(seed), dict(T.BOTS)[rival_style]] if j1 else [dict(T.BOTS)[rival_style], human(seed)]
    nm = ["Joaco", name] if j1 else [name, "Joaco"]
    m = play(nm, fs, 4100 + f * 100 + m_, 15, keep=True, stop=stop)
    put(f"check_inputs/s10/fechas/f{f:02d}m{m_}.truco", m.file())
out = ref("campeonato", "samples/barrio/2026-con-joaco.txt", "--hasta", "3")
style = dict(x.strip().split(": ") for x in open("samples/barrio/2026.txt") if ": " in x)
for x in out.split("\n"):
    g = re.match(r"fecha (\d) mesa (\d): (.*) - (.*) pendiente", x)
    if g:
        j1 = g[3] == "Joaco"
        other = g[4] if j1 else g[3]
        his(int(g[1]), int(g[2]), other, style[other], 900 + int(g[1]), j1, stop=30 if g[1] == "3" else None)
put("truth/s10_yo_pendiente.txt", out)
tmp = "check_inputs/s10/_t"
shutil.copytree("check_inputs/s10/fechas", tmp)
put("truth/s10_yo_jugado.txt", ref("campeonato", "samples/barrio/2026-con-joaco.txt", "--hasta", "3", "--dir", tmp))
shutil.rmtree(tmp)
print("ok")
