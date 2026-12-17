#!/usr/bin/env python3
"""Gardens, things to do, saves and truth for beltworks. Seeded; standard library only. From the card's folder:
  python3 -I gen/gen.py
Docs, notes, samples/days/first.do, samples/books/second.book, check_inputs/hand and check_inputs/tools are hand-written."""
import os
import random
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(A, "check_inputs", "tools")]
os.chdir(A)
import plan as P
import works as W

for d in ("truth", "samples/gardens", "samples/stamps", "check_inputs/gardens", "check_inputs/do", "check_inputs/stamps"):
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
TMP = tempfile.mkdtemp(dir="truth")


def wr(p, s):
    open(p, "w", encoding="utf-8").write(s)


def cli(stage, *a, ok=True, **env):
    r = subprocess.run([sys.executable, "-B", "gen/beltworks.py", *map(str, a)], capture_output=True, text=True, env={**os.environ, "REF_STAGE": str(stage), **env})
    if ok and r.returncode:
        raise SystemExit(f"{a}: {r.returncode} {r.stderr[-600:]}")
    return r


def clean(s):
    """what the checks compare: no lines of one's own, no `made=`"""
    L, part = [], 0
    for x in s.rstrip("\n").split("\n"):
        if x == "things":
            part = 1
        if part and x != "things" and not (x[0].isdigit() or x.startswith(("left ", "bag "))):
            continue
        L.append(" ".join(w for w in x.split(" ") if not w.startswith("made=")) if part else x)
    return "\n".join(L) + "\n"


def both(name, stage, f):
    """the answer after session `stage`, and _v5 when it is another one after machines stopped being tired"""
    r = f(stage)
    wr(f"truth/{name}.txt", r)
    if stage < 5:
        q = f(10)
        if q != r:
            wr(f"truth/{name}_v5.txt", q)


def play(garden, do, show="screen", *more):
    def f(stage):
        o = [os.path.join(TMP, x) for x in ("a.screen", "a.save")]
        r = cli(stage, "play", garden, "--do", do, "--screen", o[0], "--save", o[1], *more)
        return r.stdout if show == "said" else open(o[0]).read() if show == "screen" else clean(open(o[1]).read())
    return f


def away(garden, n, *more):
    def f(stage):
        o = os.path.join(TMP, "b.save")
        cli(stage, "away", garden, "--ticks", n, "--out", o, *more)
        return clean(open(o).read())
    return f


G = {}


def garden(n, text, sample=False):
    G[n] = f"check_inputs/gardens/{n}.garden"
    wr(G[n], text)
    if sample:
        wr(f"samples/gardens/{n}.garden", text)


def do(n, text):
    wr(f"check_inputs/do/{n}.do", text)
    return f"check_inputs/do/{n}.do"


garden("seoah", P.small().text(), True)
garden("corner", P.corner().text(), True)
garden("kitchen", P.kitchen().text(), True)
garden("twins", P.twins().text())
garden("twins-long", P.twins(90000, "Two mills, for ever").text())
garden("party", P.party().text(), True)
garden("party-plain", P.party(box=False, name="For the party, without a box").text())
garden("party-long", P.party(400000, 400000, 400000, 90000, "The party does not end").text())
empty = P.Plan("Grandmother's field", 20, 9, rice=500, beans=80)
empty.field("rice", 2, 2, 3, 3).field("beans", 12, 6, 4, 2).stone((9, 4), (10, 4))
garden("empty", empty.text())

# ---- s1 ----
F = "samples/days/first.do"
shutil.copy(F, "check_inputs/do/first.do")
both("s1_first", 1, play(G["seoah"], F))
both("s1_said", 1, play(G["seoah"], F, "said"))
w = lambda n: do(f"wait{n}", f"wait {n}\n")
both("s1_corner", 1, play(G["corner"], w(57)))
both("s1_corner_late", 1, play(G["corner"], w(903)))
both("s1_alone", 1, play(G["seoah"], w(373)))
build = do("build", """go 4 3
put picker right
go 5 3
put belt right
go 6 3
put belt right
go 7 3
put mill up
go 7 2
put belt up
go 7 1
put belt right
go 8 1
put house up
go 9 4
put belt up
go 20 4
go 3 3
put picker left
go 2 8
put picker up
go 7 3
put belt up
wait 130
""")
both("s1_build", 1, play(G["empty"], build))
both("s1_build_said", 1, play(G["empty"], build, "said"))
both("s1_party", 1, play(G["party-plain"], w(1300)))
both("s1_party_late", 1, play(G["party-plain"], w(4001)))
take = do("take", "wait 45\ngo 9 2\nturn\nwait 20\ngo 7 2\ntake\nwait 11\ngo 3 2\nturn\nturn\nturn\nwait 9\ngo 0 0\ntake\nturn\ngo 9 2\ntake\nput belt right\ngo 7 2\nput belt right\ngo 3 2\nturn\nwait 100\ngo 9 2\n")
for s in ("screen", "said", "save"):
    both(f"s1_take_{s}", 1, play(G["seoah"], take, s))
both("s1_save_party", 1, play(G["party-plain"], w(2222), "save"))
w(922)

# ---- s2 ----
both("s2_twins", 2, play(G["twins"], w(331)))
both("s2_twins_save", 2, play(G["twins"], w(1207), "save"))
both("s2_kitchen", 2, play(G["kitchen"], w(905), "save"))
both("s2_full", 2, play(G["twins-long"], w(9000), "save"))
mix = do("mix", "wait 400\ngo 8 5\ntake\nput box down\ngo 8 6\nwait 200\ngo 8 5\nturn\nturn\nturn\nwait 300\ngo 11 5\nturn\nwait 90\nturn\nturn\nturn\nwait 301\n")
both("s2_mix", 2, play(G["twins"], mix, "save"))
both("s2_tired", 2, play(G["kitchen"], w(5000)))
both("s2_tired_save", 2, play(G["kitchen"], w(7001), "save"))
pet = do("pet", "wait 4200\ngo 20 4\npet\ngo 9 5\npet\ngo 20 10\npet\ngo 0 0\npet\ngo 20 4\nwait 2900\n")
both("s2_pet", 2, play(G["kitchen"], pet, "save"))
both("s2_pet_said", 2, play(G["kitchen"], pet, "said"))

# ---- s3 ----
R = random.Random("min-jun")


def bang(text, n, kinds, undo=False, seed=0):
    """somebody who builds and takes away without a plan"""
    R = random.Random(f"bang {seed}")
    g = W.Garden().read(text)
    T = list(g.things)
    L = []
    for _ in range(n):
        x, y = R.choice(T) if R.random() < .55 else (R.randrange(len(g.map[0])), R.randrange(len(g.map)))
        L.append(R.choice([f"go {x} {y}\ntake", f"go {x} {y}\nput {R.choice(kinds)} {R.choice(W.TURN)}", f"go {x} {y}\nturn", f"wait {R.randrange(5, 90)}", f"wait {R.randrange(5, 90)}"] + (["undo", "undo", "redo"] if undo else [])))
    return "\n".join(L) + "\n"


KINDS = ["belt", "belt", "box", "sharer", "mill", "house", "picker", "steamer", "pot"]
BANG = {"corner": ("corner", 1), "twins": ("twins", 2), "kitchen": ("kitchen", 3), "party": ("party", 4)}
for n, (g, seed) in BANG.items():
    t = do("bang-" + n, bang(open(G[g]).read(), 60, KINDS, seed=seed))
    both(f"s3_bang_{n}", 3, play(G[g], t, "save"))

    def f(stage, t=t, g=g):
        o = os.path.join(TMP, "c.save")
        cli(stage, "play", G[g], "--do", t, "--save", o)
        return cli(stage, "count", o, ok=False).stdout
    both(f"s3_count_{n}", 3, f)
wr("check_inputs/gardens/by-hand.garden", "garden Min-jun's train\nfields\nmap\n......\n......\nthings\n1 0 belt right has=flour\n2 0 belt down has=flour\n2 1 belt left has=tteok\n1 1 belt up\n4 0 box right of=rice:17\n5 0 belt down\nbag beans=3\n")
wr("truth/s3_by_hand.txt", cli(3, "count", "check_inputs/gardens/by-hand.garden").stdout)

wr("truth/s3_minjun.txt", play(G["seoah"], "check_inputs/hand/minjun.do", "said")(3))

# ---- s4 ----
for n, (g, t) in {"kitchen": ("kitchen", 1036800), "party": ("party", 1036800), "twins": ("twins-long", 691200), "corner": ("corner", 345607), "long": ("party-long", 1036800), "short": ("kitchen", 1234)}.items():
    both(f"s4_{n}", 4, away(G[g], t))
    print(n, "steps", *(cli(s, "away", G[g], "--ticks", t, "--out", "/dev/null", "--stats").stderr.strip() for s in (4, 10)))
for n, g, t in (("kitchen", "kitchen", 3), ("party", "party", 3), ("twins", "twins-long", 2)):
    both(f"s4_diary_{n}", 4, lambda s, g=g, t=t: cli(s, "away", G[g], "--days", t, "--diary").stdout)
long = do("long", "wait 500000\ngo 20 4\ntake\nwait 300000\nput steamer right\nwait 236800\n")
both("s4_long_do", 4, play(G["kitchen"], long, "save"))
print("long", cli(4, "play", G["kitchen"], "--do", long, "--stats").stderr.strip(), cli(10, "play", G["kitchen"], "--do", long, "--stats").stderr.strip())

# ---- s5 ----
cli(4, "play", G["kitchen"], "--do", w(7001), "--save", "check_inputs/gardens/tired.garden")
cli(4, "play", G["party"], "--do", w(6500), "--save", "samples/gardens/tuesday-night.garden")
shutil.copy("samples/gardens/tuesday-night.garden", "check_inputs/gardens/")
for n in ("tired", "tuesday-night"):
    G[n] = f"check_inputs/gardens/{n}.garden"
    both("s5_" + n, 5, away(G[n], 20000))
both("s5_pet", 5, play(G["tired"], do("pet2", "go 20 4\npet\nwait 50\ngo 0 0\npet\n"), "said"))
wr("check_inputs/stamps/corner.stamp", "stamp corner 3 2\n0 0 belt right\n1 0 mill down\n1 1 belt left\n2 1 sharer up\n")
wr("check_inputs/stamps/farm.stamp", "stamp farm 3 1\n0 0 picker right\n1 0 belt right\n2 0 mill right\n")
st = do("stamp", "go 4 3\nput picker right\ngo 5 3\nput belt right\ngo 6 3\nput mill down\ngo 6 4\nput house up\nwait 30\ngo 4 2\ncopy 3 3 kitchen\ngo 13 1\nstamp corner\ngo 14 5\nstamp kitchen\ngo 12 4\nstamp kitchen\ngo 9 1\ncopy 2 2 nothing\nstamp nothing\ngo 18 7\nstamp corner\ngo 8 3\nstamp corner\nwait 77\n")
tu = do("turned", "go 4 3\nput picker right\ngo 5 3\nput belt right\ngo 6 3\nput mill down\ngo 6 4\nput house up\nwait 30\ngo 4 2\ncopy 3 4 tall\ngo 13 4\nstamp corner turned\ngo 15 1\nstamp tall turned\ngo 8 5\nstamp tall turned\ngo 4 4\nstamp farm turned\ngo 1 1\nstamp farm turned\nwait 77\n")
for n, t in (("stamp", st), ("turned", tu)):
    for s in ("save", "said"):
        d = tempfile.mkdtemp(dir=TMP)
        for x in os.listdir("check_inputs/stamps"):
            shutil.copy("check_inputs/stamps/" + x, d)
        both(f"s5_{n}_{s}", 5, play(G["empty"], t, s, "--stamps", d))
        if s == "save":
            for x in ("kitchen", "tall"):
                if os.path.isfile(f"{d}/{x}.stamp"):
                    shutil.copy(f"{d}/{x}.stamp", f"truth/s5_{x}.txt")

# ---- s6 ----
U = {
    "box": ("twins", "wait 700\ngo 8 5\ntake\nwait 30\nundo\nwait 10\nredo\nundo\nundo\nundo\nwait 100\n"),
    "short": ("twins", "wait 700\ngo 8 5\ntake\ngo 9 9\nput box right\nwait 5\ngo 9 9\ntake\nundo\nundo\nundo\nwait 44\ngo 14 2\ntake\nwait 3\nundo\nredo\nput belt right\nredo\nundo\nundo\nwait 60\n"),
    "turn": ("twins", "wait 333\ngo 11 5\nturn\nwait 40\nundo\ngo 14 8\nturn\nturn\nundo\nwait 70\nundo\nredo\nredo\n"),
    "stamp": ("empty", "go 2 3\nstamp farm\ngo 4 4\nput picker up\nwait 60\nundo\nwait 5\nundo\nredo\nwait 30\nundo\nundo\nredo\nredo\nredo\nwait 25\n"),
    "bag": ("corner", "wait 200\ngo 18 5\ntake\ngo 19 5\ntake\ngo 20 5\ntake\nwait 10\nundo\nundo\nundo\nwait 9\ngo 10 4\ntake\nundo\nwait 50\n"),
}
for n, (g, t) in U.items():
    both(f"s6_{n}", 6, play(G[g], do("undo-" + n, t), "save", "--stamps", "check_inputs/stamps"))
    both(f"s6_{n}_said", 6, play(G[g], f"check_inputs/do/undo-{n}.do", "said", "--stamps", "check_inputs/stamps"))
for n, (g, seed) in BANG.items():
    t = do("undo-bang-" + n, bang(open(G[g]).read(), 90, KINDS, True, seed + 10))

    def f(stage, t=t, g=g):
        o = os.path.join(TMP, "c.save")
        cli(stage, "play", G[g], "--do", t, "--save", o)
        return clean(open(o).read()) + cli(stage, "count", o, ok=False).stdout
    both(f"s6_bang_{n}", 6, f)
    L = open(t).read().split("\n")
    k = len(L) * 2 // 3
    do(f"undo-a-{n}", "\n".join(L[:k]) + "\n")
    at = next((x for x in reversed(L[:k]) if x.startswith("go ")), "go 0 0")
    do(f"undo-b-{n}", at + "\n" + "\n".join(L[k:]) + "\n")
mk = do("marks", "go 14 2\nname Momo\nwait 100\nmark breakfast\ngo 14 8\nname Bori\nname Bobo\ngo 11 5\ntake\nwait 50\ngo 14 2\nturn\nname Dal\nmark lunch\nback breakfast\nwait 20\nback dinner\nredo\nredo\nback breakfast\nundo\nundo\nundo\n")
both("s6_marks", 6, play(G["twins"], mk, "save"))
both("s6_marks_said", 6, play(G["twins"], mk, "said"))
mk = do("marks2", "go 14 2\nname Momo\nmark a\ngo 14 8\nname Bori\nmark a\ntake\nwait 30\nback a\nwait 5\n")
both("s6_marks2", 6, play(G["twins"], mk, "save"))

# ---- s7 ----
B2, B3 = "check_inputs/hand/bakery.book", "check_inputs/hand/third.book"
shutil.copy("samples/books/first.book", "check_inputs/gardens/first.book")
shutil.copy("samples/books/second.book", "check_inputs/gardens/second.book")
both("s7_first", 7, play(G["party"], w(1500), "save", "--book", "samples/books/first.book"))
BK = "check_inputs/gardens/bakery.garden"
wr(BK, P.bakery(open(B2).read()).text().replace("\nfields", "\nbook 7\nfields", 1))
for s in ("save", "screen"):
    both(f"s7_bakery_{s}", 7, play(BK, w(1777), s, "--book", B2))
both("s7_bakery_away", 7, away(BK, 1036800, "--book", B2))


def cnt(g, t, b):
    def f(stage):
        o = os.path.join(TMP, "d.save")
        cli(stage, "play", g, "--do", t, "--save", o, "--book", b)
        return cli(stage, "count", o, "--book", b, ok=False).stdout
    return f


both("s7_bakery_count", 7, cnt(BK, w(1777), B2))
wr("truth/s7_bad.txt", cli(7, "book", "check_inputs/hand/bad.book", ok=False).stdout)
wr("truth/s7_good.txt", cli(7, "book", B2).stdout)
for n, b, i in (("cake", "", "strawberry-tteok"), ("rice", "", "rice"), ("bakery", B2, "birthday-cake"), ("circle", "check_inputs/hand/hen.book", "cake")):
    wr(f"truth/s7_needs_{n}.txt", cli(7, "needs", i, *(["--book", b] if b else []), ok=False).stdout)

# ---- s8 ----
garden("halves", P.halves().text())
garden("busy", P.party(30000, 900, 30000, 30000, "Nobody has beans").text())
for n, g, i in (("seoah", "seoah", "flour"), ("kitchen", "kitchen", "tteok"), ("party", "party", "strawberry-tteok"), ("halves", "halves", "rice"), ("busy", "busy", "strawberry-tteok"), ("tuesday", "tuesday-night", "strawberry-tteok"), ("bakery", BK, "birthday-cake"), ("other", "party", "paste")):
    b = ["--book", B2] if n == "bakery" else []
    g = G.get(g, g)
    wr(f"truth/s8_{n}.txt", cli(8, "why", g, i, *b).stdout)
    wr(f"truth/s8_all_{n}.txt", cli(8, "why", g, i, "--all", *b).stdout)
    if n in ("kitchen", "seoah", "halves", "bakery"):
        wr(f"truth/s8_two_{n}.txt", cli(8, "why", g, i, "--two", *b).stdout)
    print(n, cli(8, "why", g, i, "--all", *b).stdout.split("\n"), cli(8, "why", g, i, *b, REF_BUG="busy").stdout.split("\n"))

# ---- s9 ----
S2 = "samples/books/second.book"
for n, g, t in (("party", "party", 2345), ("twins", "twins", 903), ("corner", "corner", 77), ("kitchen", "kitchen", 1200)):
    o = f"check_inputs/gardens/old-{n}.garden"
    cli(8, "play", G[g], "--do", w(t), "--save", o)
    G["old-" + n] = o
    both(f"s9_{n}", 9, play(o, w(0), "save", "--book", S2))
    both(f"s9_{n}_later", 9, away(o, 400000, "--book", S2))
    both(f"s9_{n}_count", 9, cnt(o, w(500), S2))
shutil.copy(G["old-party"], "samples/gardens/may.garden")
both("s9_third", 9, play(G["old-party"], w(0), "save", "--book", B3))
wr("check_inputs/stamps/old.stamp", "stamp old 4 2\n0 0 belt right\n1 0 pot right\n2 0 belt right\n3 0 steamer down\n1 1 mill up\n")
both("s9_stamp", 9, play(G["empty"], do("stamp2", "go 4 5\nstamp old\ngo 13 3\nstamp old turned\nwait 3\n"), "save", "--book", S2, "--stamps", "check_inputs/stamps"))
bu = do("before", "wait 900\ngo 17 14\ntake\nwait 30\ngo 31 9\ntake\nwait 10\ngo 9 3\ntake\ngo 9 3\nput mill down\nturn\nwait 40\n")
cli(8, "play", G["party"], "--do", bu, "--save", "check_inputs/gardens/old-undo.garden")
G["old-undo"] = "check_inputs/gardens/old-undo.garden"
for k in (1, 2, 4, 5):
    both(f"s9_undo{k}", 9, play(G["old-undo"], do(f"undo{k}", "undo\n" * k + "wait 5\n"), "save", "--book", S2))
both("s9_undo_redo", 9, play(G["old-undo"], do("undo-redo", "undo\n" * 5 + "wait 50\n" + "redo\n" * 3 + "undo\nwait 5\n"), "save", "--book", S2))

# ---- s10 ----
HG = {
    "birthday": P.Plan("Seo-ah is nine", 36, 18, rice=5000, sugar=5000, beans=5000, strawberry=5000).field("rice", 1, 1, 4, 3).field("sugar", 16, 1, 4, 2).field("beans", 1, 12, 4, 3).field("strawberry", 20, 14, 4, 3).stone((10, 8), (11, 8), (12, 9), (25, 5)).put(32, 8, "house", "left"),
    "narrow": P.Plan("Between the stones", 34, 14, rice=3000, sugar=3000, strawberry=3000, beans=150).field("rice", 1, 1, 3, 3).field("sugar", 1, 9, 3, 3).field("strawberry", 28, 10, 3, 2).field("beans", 20, 2, 3, 2).stone(*[(14, y) for y in range(14) if y not in (3, 4, 5, 6, 7, 8)]).put(30, 4, "house", "down"),
    "lived-in": P.small(),
}
HG["lived-in"].fields = dict(rice=3000, strawberry=2000, sugar=2000)
HG["lived-in"].field("sugar", 5, 6, 3, 2)
for n, p in HG.items():
    garden("help-" + n, p.text(), n == "birthday")
    for i in ("strawberry", "flour", "tteok", "paste", "strawberry-tteok"):
        o = os.path.join(TMP, "h.do")
        r = cli(10, "helper", G["help-" + n], "--want", i, "--do", o, ok=False)
        print(n, i, r.returncode, r.stderr.strip())
shutil.rmtree(TMP)
