#!/usr/bin/env python3
"""Builds records, positions, unseen games and truth for bao. Seeded, standard library.
  python3 -I gen/gen.py        (from assets/bao/, about two minutes)"""
import os
import random
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for k in ("REF_BUG", "REF_STAGE", "BAO_CUT"):
    os.environ.pop(k, None)
sys.path.insert(0, HERE)
import mancala as M

os.chdir(ROOT)
for d in ("truth", "samples/records", "samples/positions", *(f"check_inputs/s{i}" for i in range(1, 11)), "check_inputs/games"):
    shutil.rmtree(d, ignore_errors=True)
OW, KA, BA = (f"samples/games/{n}.game" for n in ("oware", "kalah", "bao"))


def put(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="").write(t)


def ref(*a, stage=10, rc=(0,)):
    r = subprocess.run([sys.executable, "-I", "gen/bao.py", *map(str, a)], capture_output=True, text=True, env={**os.environ, "REF_STAGE": str(stage)})
    assert r.returncode in rc, (a, r.returncode, r.stdout[-300:], r.stderr[-500:])
    return r


def game(p):
    return M.Game(open(p).read())


def rand(g, seed, stop=999, good=0.0, avoid=None):
    """moves of a played game: some thought, some not; avoid: a game file whose rules must agree at every move"""
    for t in range(500):
        R = random.Random(f"{seed} {t}")
        s, L, seen, same = g.begin(), [], {}, True
        while len(L) < stop:
            ms = g.legal(s)
            if g.over(s, ms):
                break
            k = s.key()
            seen[k] = seen.get(k, 0) + 1
            if seen[k] == 3:
                break
            m = next(x for x in ms if x[0] == M.Think(g).best(s, 2)[0]) if R.random() < good else R.choice(ms)
            if avoid:
                o = {x[0]: x[1].key() for x in avoid.legal(s)}
                if o.get(m[0]) != m[1].key():
                    same = False
                    break
            L.append(m[0])
            s = m[1]
        if same and (stop == 999 or len(L) == stop):
            return L, s
    raise SystemExit("no such game")


def lines(L, w=12):
    return "\n".join(" ".join(L[i:i + w]) for i in range(0, len(L), w)) + "\n"


G = {"oware": game(OW), "kalah": game(KA), "bao": game(BA)}
OW2, KA2, BA2 = (game(f"samples/corrected/{n}.game") for n in ("oware", "kalah", "bao"))

# ---- s1: Oware ----
L, _ = rand(G["oware"], "first", 14, .5, OW2)
put("samples/records/office-1.txt", "# Monday, me against Juma. He said a6 at the end and then he had to answer the phone\n" + lines(L))
L, _ = rand(G["oware"], "whole", good=.7, avoid=OW2)
put("check_inputs/s1/whole.txt", lines(L))
# one that goes round until the same position comes for the third time
for s in range(4000):
    L, q = rand(G["oware"], f"round{s}", good=.9, avoid=OW2)
    if not G["oware"].over(q) and len(L) < 260:
        break
put("check_inputs/s1/round.txt", lines(L))
# twelve seeds in a hole
for s in range(4000):
    L, q = rand(G["oware"], f"big{s}", 40, .1, OW2)
    t, big = G["oware"].begin(), 0
    for x in L:
        i = int(x[1:]) - 1 + 6 * t.turn
        big += t.b[i] >= 12
        t = next(z[1] for z in G["oware"].legal(t) if z[0] == x)
    if big:
        break
put("check_inputs/s1/twelve.txt", lines(L))
L, q = rand(G["oware"], "stop", 9, 0, OW2)
no = next(f"a{i}" for i in range(1, 7) if f"a{i}" not in [x[0] for x in G["oware"].legal(q)])
put("check_inputs/s1/not-possible.txt", lines(L[:5]) + lines(L[5:] + [no, "a1", "a2"]))
for n, f in (("office-1", "samples/records/office-1.txt"), ("whole", "check_inputs/s1/whole.txt"), ("round", "check_inputs/s1/round.txt"), ("twelve", "check_inputs/s1/twelve.txt"), ("not-possible", "check_inputs/s1/not-possible.txt")):
    put(f"truth/s1_{n}.txt", ref("play", "--moves", f, rc=(0, 1)).stdout)

def paper(g, moves, at):
    """what save_and_replay of the adapter shows"""
    f = tempfile.mktemp()
    ref("play", g, "--moves", moves, "--save", f, "--south", "Neema", "--north", "Juma")
    t = "south Neema\nnorth Juma\n" + ref("replay", f).stdout + ref("replay", f, "--at", at).stdout
    os.remove(f)
    return t


put("truth/s1_paper.txt", paper(OW, "samples/records/office-1.txt", 5))

# ---- games nobody has shown to the person ----
GAMES = {
    "saba": "# seven holes, both ways\ngame Saba\nboard 1 x 7\nseeds 3\nwin most\n\nmove any: from own; either; must feed; then eat\n\nrule eat\n  theirs not has 1 has 2 to 4: take back\n  own opposite full a4: take opposite\n",
    "mtoni": "game Mtoni\nboard 1 x 5\nseeds 4\nend empty side\nwin most\n\nmove big: from own has 4 or more; right; then run\nmove any: from own; right; then run\n\nrule run\n  full not has 4: go on\n  own empty opposite full: take both\n  has 4: take\n  else: stop\n",
    "kushoto": "game Kushoto\nboard 1 x 8\nseeds a1=3 a3=3 a5=3 a7=3 a8=1\nstore yes\nskip start\nwin most\n\nmove far: from own has 3 or more opposite empty; left; then home\nmove any: from own; right; then home\n\nrule home\n  store: again\n  theirs has 2: take\n  own full opposite empty: go on\n",
    "dogo": "game Bao dogo\nboard 2 x 6\nseeds a1=1 a3=4 a4=1 a5=2 b2=1\nhand 10\nhouse a3\nwin last\nlose front empty\n\nmove catch: put 1 in front full opposite full; capture; then eat\nmove lay: put 1 in front not house; left; then eat\nmove home: put 1 in house; take 2; either; then quiet\n\nmove catch later: from own has 2 to 9; either; must capture; then eat\nmove quiet: from own has 2 or more; either; then quiet\n\nrule eat\n  front full opposite full: capture\n  house: choose\n  full not has 8: go on\n\nrule quiet\n  house: stop\n  full: go on\n",
    "nne": "# four rows without a hand\ngame Nne\nboard 2 x 7\nseeds 2\nwin last\n\nmove any: from own has 2 or more; right; then war\n\nrule war\n  front full opposite full: capture\n  back full: go on\n  front full has 3 or more: go on\n",
    "hesabu": "# four rows, but the seeds are counted\ngame Hesabu\nboard 2 x 5\nseeds 2\nwin most\n\nmove front: from front has 2 or more; either; then count\nmove back: from back has 2 or more; either; then count\n\nrule count\n  front full opposite full: take opposite\n  front empty opposite full: take both\n  full: go on\n",
}
for n, t in GAMES.items():
    put(f"check_inputs/games/{n}.game", t)
    G[n] = M.Game(t)
PATH = {"oware": OW, "kalah": KA, "bao": BA, **{n: f"check_inputs/games/{n}.game" for n in GAMES}}


def plays(sess, n, k, good, stop=999, avoid=None):
    for i in range(k):
        L = []
        for j in range(50):
            if len(L) < 14:
                L, q = rand(G[n], f"{n} {sess} {i} {j}", stop, good, avoid)
        assert len(L) >= 14, n
        f = f"check_inputs/s{sess}/{n}-{i + 1}.txt"
        put(f, lines(L))
        put(f"truth/s{sess}_{n}-{i + 1}.txt", ref("play", PATH[n], "--moves", f).stdout)


# ---- s2 ----
L, _ = rand(G["kalah"], "toy", 20, .5)
put("samples/records/kalah-1.txt", lines(L))
put("truth/s2_toy.txt", ref("play", KA, "--moves", "samples/records/kalah-1.txt").stdout)
plays(2, "kalah", 1, .6)
for n in ("saba", "mtoni", "kushoto"):
    plays(2, n, 2, .4)


def positions(n, k, seed, lo=0, hi=999):
    """positions out of played games, all different, with lo..hi seeds in the holes"""
    g, out, seen, i = G[n], [], set(), 0
    while len(out) < k:
        L, _ = rand(g, f"pos {seed} {i}", good=.3)
        i += 1
        s, R, C = g.begin(), random.Random(i), []
        for x in L:
            s = next(z[1] for z in g.legal(s) if z[0] == x)
            if lo <= sum(s.b) <= hi and g.legal(s) and not g.over(s):
                C.append(s)
        if C:
            s = R.choice(C)
            if s.key() not in seen:
                seen.add(s.key())
                out.append(s)
    return out


def movelists(sess, n, k):
    P = positions(n, k, f"moves{sess}")
    for i, s in enumerate(P, 1):
        put(f"check_inputs/s{sess}/{n}-pos{i}.pos", M.position(G[n], s))
    put(f"truth/s{sess}_{n}-moves.txt", "".join(ref("moves", PATH[n], f"check_inputs/s{sess}/{n}-pos{i}.pos").stdout for i in range(1, k + 1)))


movelists(2, "saba", 3)
movelists(2, "kushoto", 3)
BROKEN = {
    "word": (OW, "own; right", "own; rihgt", 8), "rule": (KA, "then kalah", "then kalha", 8), "action": (OW, "take back", "take bakc", 11),
    "hole": (KA, "seeds 4", "seeds a7=4", 4), "condition": (KA, "opposite full", "oposite full", 12), "lonely": (OW, "rule harvest\n", "", 10),
}
for n, (f, a, b, ln) in BROKEN.items():
    t = open(f).read()
    assert a in t
    t = t.replace(a, b)
    put(f"check_inputs/s2/bad-{n}.game", t)
    e = ref("play", f"check_inputs/s2/bad-{n}.game", "--moves", "samples/records/kalah-1.txt", rc=(2,)).stderr
    want = int(e.split("line ")[1].split(":")[0])
    put(f"truth/s2_bad-{n}.txt", f"line {want}:\nexit 2\n")

# ---- s3 ----
L, _ = rand(G["bao"], "juma", 16, .5, BA2)
put("samples/records/juma-1.txt", "# with Mzee Juma, on the bench, he let me begin\n" + lines(L))
put("truth/s3_juma-1.txt", ref("play", BA, "--moves", "samples/records/juma-1.txt").stdout)
plays(3, "bao", 4, .6, avoid=BA2)
for n in ("dogo", "nne", "hesabu"):
    plays(3, n, 2, .4)
movelists(3, "bao", 3)
movelists(3, "dogo", 3)
P = []
for n, w in (("bao", "capture"), ("bao", "go on"), ("dogo", "capture"), ("kushoto", "again"), ("oware", "take")):
    best = None
    for s in positions(n, 30, f"tell {n} {w}"):
        for x, _, (mv, h, d, st) in G[n].legal(s):
            T = []
            G[n].play(s, mv, h, d, st, T)
            c = sum(t.startswith(w) for t in T)
            if c and len(T) < 16 and (best is None or c > best[0]):
                best = c, s, x
    P.append((n, best[1], best[2]))
for i, (n, s, x) in enumerate(P, 1):
    put(f"check_inputs/s3/tell{i}.pos", M.position(G[n], s))
    put(f"truth/s3_tell{i}.txt", ref("tell", PATH[n], f"check_inputs/s3/tell{i}.pos", x).stdout)
    print("tell", i, n, x)

# ---- s4 ----
TH = [("oware", 5, 2), ("kalah", 5, 2), ("bao", 3, 4), ("saba", 4, 2), ("dogo", 3, 2)]
for n, dep, k in TH:
    out = ""
    for i, s in enumerate(positions(n, k, f"think {n}"), 1):
        put(f"check_inputs/s4/{n}-think{i}.pos", M.position(G[n], s))
        out += ref("think", PATH[n], f"check_inputs/s4/{n}-think{i}.pos", "--depth", dep).stdout
        if n == "bao" and i % 2 == 0:
            put(f"truth/s4_bao-think{i - 1}.txt", out)
            out = ""
    if n != "bao":
        put(f"truth/s4_{n}-think.txt", out)
put("truth/s4_all-bao.txt", ref("think", BA, "check_inputs/s4/bao-think1.pos", "--depth", 3, "--all").stdout)
for n, dep in (("oware", 3), ("kalah", 4), ("bao", 2)):
    put(f"truth/s4_{n}-both.txt", ref("play", PATH[n], "--south", "computer", "--north", "computer", "--depth", dep).stdout)
# against a person: the person's moves from a file, answered by the computer
for n, dep, lv in (("kalah", 3, []), ("kalah", 3, ["--level", "easy"])):
    g, s, mine, R = G[n], G[n].begin(), [], random.Random("person")
    cnt = 0
    while len(mine) < 12:
        L = g.legal(s)
        if g.over(s, L):
            break
        if s.turn == 0:
            x = R.choice(L)
            mine.append(x[0])
        else:
            cnt += 1
            t = M.Think(g)
            w = min(t.all(s, dep), key=lambda z: z[1])[0] if lv and cnt % 3 == 0 else t.best(s, dep)[0]
            x = next(z for z in L if z[0] == w)
        s = x[1]
    f = f"check_inputs/s4/person-{'easy' if lv else 'plain'}.txt"
    put(f, lines(mine))
    put(f"truth/s4_person-{'easy' if lv else 'plain'}.txt", ref("play", PATH[n], "--north", "computer", "--depth", dep, *lv, "--moves", f, stage=7).stdout)

# ---- s5 ----
put("check_inputs/games/dar.game", "game Dar\nboard 1 x 4\nseeds 3\nstore yes\nend empty side\nwin most\n\nmove any: from own; either; then x\n\nrule x\n  store: again\n  theirs has 2 or 4: take\n  own empty opposite full: take both\n")
G["dar"] = game("check_inputs/games/dar.game")
PATH["dar"] = "check_inputs/games/dar.game"
TMP = tempfile.mkdtemp()


def ends(n, k, seeds, stores=True):
    """positions with few seeds, of all kinds, not only those that chance reaches"""
    g, R, out = G[n], random.Random(f"ends {n}"), []
    while len(out) < k:
        s = g.begin()
        s.b = [0] * (2 * g.n)
        for _ in range(R.randint(max(2, seeds - 3), seeds)):
            s.b[R.randrange(2 * g.n)] += 1
        s.turn = R.randrange(2)
        if stores:
            s.store = [R.randint(10, 25), R.randint(10, 25)]
        out.append(s)
    return out


for n, seeds, k in (("oware", 7, 60), ("kalah", 6, 40), ("dar", 8, 40)):
    f = f"check_inputs/s5/{n}-ends.txt"
    put(f, "---\n".join(M.position(G[n], s) for s in ends(n, k, seeds)))
    r = ref("table", PATH[n], "--seeds", seeds, "--out", f"{TMP}/{n}.tab", "--stats")
    print(n, r.stdout.strip(), r.stderr.strip(), flush=True)
    put(f"truth/s5_{n}-ends.txt", ref("value", PATH[n], f, "--table", f"{TMP}/{n}.tab").stdout)
shutil.copy("check_inputs/s5/kalah-ends.txt", "check_inputs/s5/kalah-more.txt")
put("check_inputs/s5/kalah-more.txt", "---\n".join(M.position(G["kalah"], s) for s in ends("kalah", 6, 6)[:3] + [G["kalah"].begin()]))
put("truth/s5_kalah-more.txt", ref("value", KA, "check_inputs/s5/kalah-more.txt", "--table", f"{TMP}/kalah.tab").stdout)
shutil.rmtree(TMP)

# ---- s6 ----
for n, k in (("oware", 12), ("bao", 12)):
    L, _ = rand(G[n], f"power {n}", k, .5, {"oware": OW2, "bao": BA2}[n])
    put(f"check_inputs/s6/{n}.txt", lines(L))

put("truth/s6_paper.txt", paper(KA, "samples/records/kalah-1.txt", 7))

# ---- s7: from the middle of a game ----
for n, dep in (("oware", 8), ("kalah", 8), ("bao", 7)):
    P = positions(n, 16 if n == "bao" else 12, f"middle {n}", 30 if n == "oware" else 28 if n == "kalah" else 30)
    best = None
    for s in P:
        a, b = M.Think(G[n]), M.Think(G[n])
        x, v = a.best(s, dep)
        ties = sum(z[1] == v for z in b.all(s, min(dep, 5)))
        w = (ties > 1, a.moves < {"oware": 18000, "kalah": 27000, "bao": 12000}[n], a.moves)
        if best is None or w > best[0]:
            best = w, s, a.moves
    print(n, "middle", best[0], "moves", best[2], flush=True)
    put(f"samples/positions/{n}-middle.pos", M.position(G[n], best[1]))
    put(f"truth/s7_{n}-middle.txt", ref("think", PATH[n], f"samples/positions/{n}-middle.pos", "--depth", 9 if n == "bao" else dep).stdout)
# positions in which several moves are worth the same: the place where a bound is taken for a value
out, k = "", 0
for n, dep in (("oware", 5), ("kalah", 5), ("bao", 3), ("saba", 4)):
    for s in positions(n, 80, f"ties {n}"):
        L = M.Think(G[n]).all(s, dep)
        v = max(z[1] for z in L)
        if sum(z[1] == v for z in L) > 1 and len(L) > 3 and L[0][1] != v:
            k += 1
            put(f"check_inputs/s7/{n}-tie{k}.pos", M.position(G[n], s))
            out += f"{n} {dep} " + f"best {next(z[0] for z in L if z[1] == v)} value {v}\n"
            if k % 6 == 0:
                break
put("check_inputs/s7/ties.txt", out)
print("ties", k)

# ---- s8 ----
put("truth/s8_depth1.txt", ref("play", OW, "--south", "computer", "--north", "computer", "--depth", 1).stdout)
f = "samples/records/rehema-4.rec"
put("check_inputs/s8/rehema.txt", open("check_inputs/s4/person-easy.txt").read())
ref("play", KA, "--north", "computer", "--depth", 3, "--level", "easy", "--south", "Rehema", "--moves", "check_inputs/s8/rehema.txt", "--save", f, stage=7)
shutil.rmtree("check_inputs/s8")
put("truth/s8_rehema.txt", ref("replay", f).stdout)

# ---- s9: records from before, and the two corrections ----
shutil.copytree("samples/games", "check_inputs/s9/games")
os.rename("check_inputs/s9/games/oware.game", "check_inputs/s9/games/oware-before.game")
os.rename("check_inputs/s9/games/bao.game", "check_inputs/s9/games/juma.game")
os.rename("check_inputs/s9/games/kalah.game", "check_inputs/s9/games/kalah-1.game")
for n in ("oware", "kalah", "bao"):
    shutil.copy(f"samples/corrected/{n}.game", f"check_inputs/s9/games/{n}.game")


def differs(g, g2, L):
    """first move that is different under the other rules"""
    a, b = g.begin(), g2.begin()
    for i, x in enumerate(L):
        a = next(z[1] for z in g.legal(a) if z[0] == x)
        b = next((z[1] for z in g2.legal(b) if z[0] == x), None)
        if b is None or a.key() != b.key():
            return i + 1
    return None


def record(n, L, stage, who=("Neema", "Juma"), out=None):
    f = tempfile.mktemp()
    m = tempfile.mktemp()
    open(m, "w").write(" ".join(L))
    ref("play", PATH[n], "--moves", m, "--save", f, "--south", who[0], "--north", who[1], stage=stage)
    t = open(f).read()
    os.remove(f), os.remove(m)
    put(out, t)


for n, g2 in (("oware", OW2), ("kalah", KA2), ("bao", BA2)):
    full = cut = same = None
    for s in range(3000):
        L, q = rand(G[n], f"old {n} {s}", good=.4)
        d = differs(G[n], g2, L)
        if d and d > 12 and d < len(L) - 6 and not full and G[n].over(q):
            full = L
        elif d and d > 8 and d < len(L) - 8 and not cut and L != full:
            cut = L[:d + 2]
            rest = L[d + 2:d + 8]
        elif not d and not same and len(L) > 20:
            same = L
        if (n == "oware" or full and cut) and same:
            break
    assert same, n
    record(n, same, 8, ("Rehema", "Neema"), out=f"check_inputs/s9/{n}-same.rec")
    D = "check_inputs/s9/games"
    if full:
        record(n, full, 8, out=f"samples/records/{n}-31.rec")
        record(n, cut, 8, ("Juma", "Neema"), out=f"check_inputs/s9/{n}-unfinished.rec")
        put(f"check_inputs/s9/{n}-rest.txt", lines(rest))
        f = tempfile.mktemp()
        shutil.copy(f"check_inputs/s9/{n}-unfinished.rec", f)
        put(f"truth/s9_{n}-goes-on.txt", ref("play", f"{D}/{n}.game", "--save", f, "--games", D, "--moves", f"check_inputs/s9/{n}-rest.txt").stdout)
        os.remove(f)
    for k, f in () if not full else ((f"{n}-31", f"samples/records/{n}-31.rec"), (f"{n}-unfinished", f"check_inputs/s9/{n}-unfinished.rec")):
        put(f"truth/s9_{k}.txt", ref("replay", f, "--games", D).stdout)
        put(f"truth/s9_{k}-convert.txt", ref("convert", f, "--games", D, rc=(1,)).stdout)
    put(f"truth/s9_{n}-same-convert.txt", ref("convert", f"check_inputs/s9/{n}-same.rec", "--games", D).stdout)
    # new games by the corrected rules, in which the correction matters
    for s in range(3000):
        L, q = rand(g2, f"new {n} {s}", good=.4)
        o, hit = g2.begin(), 0
        for x in L:
            a = next((z[1] for z in G[n].legal(o) if z[0] == x), None)
            o = next(z[1] for z in g2.legal(o) if z[0] == x)
            hit += a is None or a.key() != o.key()
        if hit >= 1:
            break
    put(f"check_inputs/s9/{n}-new.txt", lines(L))
    put(f"truth/s9_{n}-new.txt", ref("play", f"{D}/{n}.game", "--moves", f"check_inputs/s9/{n}-new.txt").stdout)
for n in ("kalah", "bao"):
    put(f"truth/s9_{n}-31-convert-file.txt", open(f"truth/s9_{n}-31-convert.txt").read() + "file no\n")
put("check_inputs/s9/three.pos", M.position(G["kalah"], ends("kalah", 1, 3)[0]))
put("check_inputs/s9/future.rec", "record\ngame Oware\nedition 3\n1 south a3\n")

# ---- s10 ----
for n, dep, stop in (("oware", 4, 999), ("kalah", 4, 999), ("bao", 3, 999)):
    L, _ = rand(G[n], f"review {n}", good=.75, avoid={"oware": OW2, "bao": BA2}.get(n))
    record(n, L, 8, out=f"check_inputs/s10/{n}.rec")
    put(f"truth/s10_{n}.txt", ref("review", f"check_inputs/s10/{n}.rec", "--depth", dep).stdout)
    put(f"truth/s10_{n}-worst.txt", ref("review", f"check_inputs/s10/{n}.rec", "--depth", dep, "--worst", 3).stdout)
    put(f"truth/s10_{n}-puzzles.txt", ref("review", f"check_inputs/s10/{n}.rec", "--depth", dep, "--puzzles", 4).stdout)
L, _ = rand(G["kalah"], "sunday", good=.8)
record("kalah", L, 10, out="samples/records/kalah-sunday.rec")
print("ok")
