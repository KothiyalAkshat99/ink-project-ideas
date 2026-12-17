#!/usr/bin/env python3
"""Tracks, keys, ghosts, links, logs and truth for driftcart. Seeded; standard library only. From the card's folder:
  python3 -I gen/gen.py
Docs, notes, samples/jam, check_inputs/jam, check_inputs/tools and samples/tables are hand-written."""
import os
import random
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(A, "check_inputs", "tools")]
os.chdir(A)
import cart as C
import links
import tracks as T


def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)


def cli(stage, *a, ok=True, **env):
    r = subprocess.run([sys.executable, "-B", "gen/driftcart.py", *map(str, a)], capture_output=True, text=True, env={**os.environ, "REF_STAGE": str(stage), **env})
    if ok and r.returncode:
        raise SystemExit(f"{a}: {r.returncode} {r.stderr[-600:]}")
    return r


def truth(name, stage, *a, v2=True, pick=lambda s: s):
    """the answer of the product after session `stage`, and _v2 under physics 2"""
    r = pick(cli(stage, *a).stdout)
    wr(f"truth/{name}.txt", r)
    if v2 and stage < 9:
        q = pick(cli(9, *a).stdout)
        if q != r:
            wr(f"truth/{name}_v2.txt", q)
    return r


def want(name, *a):
    """for judges with a tolerance: whole numbers of physics 1, and physics 2"""
    for s, x in ((3, "1"), (9, "2")):
        wr(f"check_inputs/want/{name}-{x}.txt", cli(s, *a).stdout)


def single(text, par, hold, limit=4000, ph=1):
    K, w = T.drive(text, par, limit, ph, hold=hold)
    assert w.k[0].done
    return K


def field(text, levels, seed, hold, ticks, catch=False, slack=(0, 0, 0, 0)):
    """keys of several people in one race; slack: how long each one sleeps at the start"""
    t = C.Track(text)
    w = C.World(t, len(levels), seed, catch, boxes=True)
    D = [T.Driver(t, l, i) for i, l in enumerate(levels)]
    R = random.Random(f"field {seed}")
    K, cur = [[] for _ in levels], [""] * len(levels)
    for f in range(ticks):
        for i, d in enumerate(D):
            if f % hold == i:
                cur[i] = d.keys(w).replace("I", "")
                if w.k[i].item and R.random() < .25:
                    cur[i] += "I"
                if f < slack[i]:
                    cur[i] = ""
            K[i].append(C.norm(cur[i]))
            if "I" in cur[i]:
                cur[i] = cur[i].replace("I", "")
        w.step([k[-1] for k in K])
        if all(k.done for k in w.k):
            break
    return K, w


def wild(seed, ticks):
    """somebody who hits everything"""
    R, K = random.Random(f"wild {seed}"), []
    while len(K) < ticks:
        K += [C.norm(R.choice(["G", "G", "G", "G", "B", "", "GB"]) + R.choice(["", "L", "R", "L", "R", "LR"]) + R.choice(["", "D", ""]))] * R.randint(5, 70)
    return K[:ticks]


for d in ("truth", "samples/tracks", "samples/keys", "samples/ghosts", "samples/links", "samples/logs", "check_inputs/tracks", "check_inputs/keys", "check_inputs/ghosts", "check_inputs/links", "check_inputs/logs", "check_inputs/want", "check_inputs/traces", "check_inputs/junk"):
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)

# ---- tracks ----
TX = {}
for n, kw in T.TRACKS.items():
    TX[n] = T.paint(**kw)
    wr(f"samples/tracks/{n}.track", TX[n])
    wr(f"check_inputs/tracks/{n}.track", TX[n])
HID = {
    "two-laps": dict(T.TRACKS["treino"], laps=2, name="Treino longo"),
    "morro": dict(name="Morro do Espelho", W=72, H=30, P=[(30, 24), (50, 24), (64, 20), (62, 8), (48, 6), (42, 13), (34, 7), (16, 6), (7, 14), (14, 23)], laps=2, boxes=(.2, .55), pads=(.4,), oil=(.8,), checks=5),
    "long": dict(T.TRACKS["vale"], laps=99, name="Vale, for ever"),
    "subida": dict(name="Subida", W=40, H=52, P=[(7, 28), (8, 12), (18, 6), (31, 9), (32, 20), (22, 26), (31, 34), (30, 45), (14, 46), (7, 40)], laps=2, boxes=(.3, .6), checks=4, direction="up"),
    "lago": dict(name="Lago", W=66, H=40, P=[(34, 6), (18, 7), (7, 14), (8, 28), (20, 34), (30, 27), (40, 33), (54, 33), (60, 20), (50, 9)], laps=3, boxes=(.25, .7), pads=(.5,), checks=6, direction="left"),
}
for n, kw in HID.items():
    TX[n] = T.paint(**kw)
    wr(f"check_inputs/tracks/{n}.track", TX[n])
TX["tiny"] = """# the cat walked over it
track Canto
laps 2
start down   # yes, down
map
################
###...=.....#
##..A.=...~..###
##....=.......##
##..######....##
##1111#####3333#
##...##########..#####
##...,,,,,...,##
###..222......#
################
"""
TX["tiny"] = TX["tiny"].replace("##...##########..#####", "##...#####....##")
wr("check_inputs/tracks/tiny.track", TX["tiny"])

# ---- keys ----
KEY = {}


def keys(n, K, where="check_inputs"):
    KEY[n] = f"{where}/keys/{n}.keys"
    wr(KEY[n], C.write_keys(K))
    if where == "samples":
        shutil.copy(KEY[n], f"check_inputs/keys/{n}.keys")


keys("first", single(TX["treino"], (4, 12, 99999, 12000, 9500, 2000, 0), 20), "samples")
keys("calm", single(TX["treino"], (3, 8, 99999, 9000, 9500, 2000, 0), 16))
keys("kick", single(TX["quintal"], (3, 8, 99999, 12000, 9500, 2000, 3000), 16))
keys("kick2", single(TX["quintal"], (3, 8, 8500, 9000, 9500, 600, 3000), 16))
keys("wall", ["G"] * 420)
keys("back", ["B"] * 70 + ["BR"] * 60 + ["B"] * 60 + ["G"] * 90)
keys("short", C.read_keys(open(KEY["calm"]).read())[:300])
for n in ("vale", "feitoria", "rodoviaria"):
    keys(n, single(TX[n], 2, 10))
    keys(n + "-slow", single(TX[n], 1, 12))
    keys(n + "-wild", wild(n, 1500))

keys("vale2", single(TX["vale"], 2, 10, ph=2))
keys("vale2-slow", single(TX["vale"], 1, 12, ph=2))

# ---- s1, s2: tolerant ----
tr = lambda n: f"check_inputs/tracks/{n}.track"
for n, t, k, at in (("corner", "treino", "first", 150), ("round", "treino", "calm", 330), ("wall", "treino", "wall", 260), ("back", "treino", "back", 250), ("kick", "quintal", "kick", 235), ("kick2", "quintal", "kick2", 545)):
    want(n, "drive", tr(t), "--keys", KEY[k], "--at", at)
want("done", "drive", tr("treino"), "--keys", KEY["calm"])
truth("s1_start", 3, "drive", tr("treino"), "--keys", KEY["first"], "--at", 0)
truth("s1_tiny", 3, "drive", tr("tiny"), "--keys", KEY["first"], "--at", 0)
want("film", "drive", tr("treino"), "--keys", KEY["calm"], "--film", 100, "--at", 450)
want("trial", "trial", tr("treino"), "--keys", KEY["calm"])
want("trial-kick", "trial", tr("quintal"), "--keys", KEY["kick"])
want("trial-short", "trial", tr("treino"), "--keys", KEY["short"])
C1 = cli(3, "trial", tr("treino"), "--keys", KEY["first"], "--ghost-out", "check_inputs/ghosts/first.ghost", "--name", "Rafa").stdout
want("against", "trial", tr("treino"), "--keys", KEY["calm"], "--against", "check_inputs/ghosts/first.ghost")
g = open("check_inputs/ghosts/first.ghost").read()
n = int(g.split("ticks ")[1].split("\n")[0])
wr("check_inputs/ghosts/edited.ghost", g.replace(f"ticks {n}", f"ticks {n - 60}"))
wr("check_inputs/ghosts/never.ghost", f"ghost\ntrack Treino\nname Rafa\nticks 300\nkeys\n" + C.write_keys(C.read_keys(g.split("keys\n")[1])[:300]))

# ---- s3: exact ----
for n in ("vale", "feitoria", "rodoviaria"):
    for k in ("", "-slow", "-wild"):
        truth(f"s3_{n}{k}", 3, "race", tr(n), "--keys", KEY[n + k], "--trace", 100)
    truth(f"s3_trial_{n}", 3, "trial", tr(n), "--keys", KEY[n])
truth("s3_screen", 3, "drive", tr("vale"), "--keys", KEY["vale"], "--at", 700)
shutil.copy(KEY["vale"], "samples/keys/vale.keys")
for n, who in (("vale", "Rafa"), ("feitoria", "Bia")):
    f = f"samples/ghosts/{who.lower()}-{n}.ghost"
    cli(3, "trial", tr(n), "--keys", KEY[n], "--ghost-out", f, "--name", who)
    shutil.copy(f, "check_inputs/ghosts/")
    truth(f"s3_ghost_{n}", 3, "ghost", tr(n), f)
base = cli(3, "race", tr("vale"), "--keys", KEY["vale"], "--trace", 60).stdout.split("\n1. ")[0] + "\n"
wr("check_inputs/traces/a.txt", base)
L = base.split("\n")
i = next(i for i, x in enumerate(L) if x.startswith("tick 1080")) + 1
w = L[i].split()
j = w.index("vy") + 1
w[j] = str(int(w[j]) + 1)
w[w.index("speed") + 1] = "777"
wr("check_inputs/traces/b.txt", "\n".join(L[:i] + [" ".join(w)] + L[i + 1:]))
wr("check_inputs/traces/c.txt", "\n".join(L[:i - 1]) + "\n")

# ---- s4: several ----
RACES = {"vale4": ("vale", (2, 1, 1, 0), 7, 8), "feitoria3": ("feitoria", (1, 2, 1), 21, 10), "rodoviaria2": ("rodoviaria", (2, 2), 5, 9), "morro4": ("morro", (2, 2, 2, 2), 99, 11)}
for n, (t, lv, seed, hold) in RACES.items():
    K, w = field(TX[t], lv, seed, hold, 2400)
    print(n, [k.done for k in w.k], len(w.events), [e[2] for e in w.events].count("slips"), [e[2] for e in w.events].count("honks"))
    for i, k in enumerate(K, 1):
        keys(f"{n}-{i}", k)
KS = lambda n: ",".join(KEY[f"{n}-{i + 1}"] for i in range(len(RACES[n][1])))
# bumping only: no boxes on these
for n, t, lv in (("bump2", "treino", (2, 1)), ("bump4", "quintal", (2, 2, 1, 0))):
    RACES[n] = (t, lv, 3, 9)
    K, w = field(TX[t], lv, 3, 9, 1200)
    for i, k in enumerate(K, 1):
        keys(f"{n}-{i}", k)
    truth(f"s4_{n}", 4, "race", tr(t), "--keys", KS(n), "--seed", 3, "--trace", 50)
NAMES = "Thiago,Rafa,Bia,Duda"
nm = lambda n: ",".join(NAMES.split(",")[:len(RACES[n][1])])
for n in ("vale4", "feitoria3", "rodoviaria2", "morro4"):
    t, lv, seed, _ = RACES[n]
    truth(f"s4_{n}", 4, "race", tr(t), "--keys", KS(n), "--seed", seed, "--trace", 100)
    truth(f"s4_events_{n}", 4, "race", tr(t), "--keys", KS(n), "--seed", seed, "--name", nm(n), "--events")
truth("s4_watch", 4, "race", tr("vale"), "--keys", KS("vale4"), "--seed", 7, "--watch", 2, "--at", 640)
K, w = field(TX["vale"], (1, 2, 1), 31, 10, 2400, True, (0, 200, 60))
for i, k in enumerate(K, 1):
    keys(f"catch-{i}", k)
CK = ",".join(KEY[f"catch-{i}"] for i in (1, 2, 3))
wr("truth/s4_catchup.txt", cli(5, "race", tr("vale"), "--keys", CK, "--seed", 31, "--catchup", "--trace", 200).stdout)
wr("truth/s4_catchup_off.txt", cli(6, "race", tr("vale"), "--keys", CK, "--seed", 31, "--catchup", ok=False).stderr)

# ---- the old races ----
for i, (t, lv, seed, sl) in enumerate((("vale", (1, 2, 1), 41, (0, 150, 0)), ("feitoria", (2, 1, 0), 42, (90, 0, 0)), ("rodoviaria", (1, 1, 2), 43, (0, 60, 200)), ("feitoria", (2, 2, 1), 44, (30, 0, 120)), ("vale", (2, 1, 1), 45, (120, 60, 0))), 1):
    K, w = field(TX[t], lv, seed, 10, 4500 if i != 3 else 1747, i != 4, sl)
    for j, k in enumerate(K, 1):
        wr(f"truth/tmp/{j}.keys", C.write_keys(k))
    f = f"samples/logs/night-{i}.log"
    cli(5, "race", tr(t), "--keys", ",".join(f"truth/tmp/{j}.keys" for j in (1, 2, 3)), "--seed", seed, "--name", "Thiago,Rafa,Bia", "--log", f, *(["--catchup"] if i != 4 else []))
    shutil.copy(f, "check_inputs/logs/")
shutil.rmtree("truth/tmp", ignore_errors=True)
LOGS = [f"check_inputs/logs/night-{i}.log" for i in range(1, 6)]
truth("s4_cup", 4, "cup", *LOGS)
truth("s4_cup_two", 4, "cup", LOGS[2], LOGS[3])
wr("truth/s4_replay_catchup.txt", cli(5, "replay", tr("vale"), LOGS[0]).stdout)
wr("truth/s4_replay_catchup_off.txt", cli(6, "replay", tr("vale"), LOGS[0]).stdout)
truth("s4_replay_plain", 4, "replay", tr("feitoria"), LOGS[3])
s = open(LOGS[3]).read()
i = s.index("keys Rafa")
wr("check_inputs/logs/changed.log", s[:i] + s[i:].replace("G", "GB", 1))
truth("s4_changed", 4, "replay", tr("feitoria"), "check_inputs/logs/changed.log")

# ---- s5, s7: net ----
K, w = field(TX["vale"], (2, 1, 1), 61, 10, 1800)
for who, k in zip(("thiago", "rafa", "bia"), K):
    keys(f"flat-{who}", k, "samples")
FK = ",".join(f"check_inputs/keys/flat-{w}.keys" for w in ("thiago", "rafa", "bia"))
wr("samples/links/three-flats.link", links.link(1, 3, 1800, 7, 3, .2))
wr("samples/links/wifi-gone.link", links.link(2, 3, 1800, 7, 4, .2, [(300, 390, 2), (900, 985, 3), (1300, 1390, 2)]))
wr("check_inputs/links/perfect.link", links.link(3, 4, 1500, 0, 0, 0).replace("\n", "\n"))
wr("check_inputs/links/four.link", links.link(4, 4, 1500, 5, 6, .35))
wr("check_inputs/links/two.link", links.link(5, 2, 1400, 12, 5, .1, [(400, 480, 1)]))
wr("check_inputs/links/silent.link", "# nothing ever arrives\n")
for n in ("three-flats", "wifi-gone"):
    shutil.copy(f"samples/links/{n}.link", "check_inputs/links/")
NETS = {"flats": ("vale", FK, 61, "three-flats", 1800), "gone": ("vale", FK, 61, "wifi-gone", 1800), "four": ("morro", KS("morro4"), 99, "four", 1500), "two": ("rodoviaria", KS("rodoviaria2"), 5, "two", 1400), "silent": ("feitoria", KS("feitoria3"), 21, "silent", 300), "perfect": ("vale", KS("vale4"), 7, "perfect", 1500)}
for n, (t, k, seed, l, N) in NETS.items():
    a = ("net", tr(t), "--keys", k, "--seed", seed, "--link", f"check_inputs/links/{l}.link", "--ticks", N)
    s = truth(f"s5_{n}", 5, *a)
    if n not in ("gone", "two"):
        truth(f"s5_trace_{n}", 5, *a, "--trace", 45, pick=lambda s: "".join(x + "\n" for x in s.split("\n") if x.startswith("frame ")))
    if n in ("flats", "four"):
        truth(f"s5_events_{n}", 5, *a, "--events", pick=lambda s: "".join(x + "\n" for x in s.split("\n") if x[:1].isdigit()))
    for b in ("", "always", "noguess", "nobudget"):
        print(n, b or "reference", cli(7, *a, "--stats", REF_BUG=b).stderr.strip())
for n in ("flats", "gone"):
    t, k, seed, l, N = NETS[n]
    a = ("net", tr(t), "--keys", k, "--seed", seed, "--link", f"check_inputs/links/{l}.link", "--ticks", N, "--lead", 3)
    truth(f"s7_lead_{n}", 7, *a)
    print("lead", cli(7, *a, "--stats").stderr.strip())

# ---- s6 ----
truth("s6_best3", 6, "cup", "--best", 3, *LOGS)
truth("s6_best2", 6, "cup", "--best", 2, *LOGS)
truth("s6_wait", 6, "race", tr("feitoria"), "--keys", KS("feitoria3"), "--seed", 21, "--wait", "0,90,45", "--trace", 200)

# ---- s10: what comes in by mail ----
R = random.Random("junk")
os.makedirs("check_inputs/junk", exist_ok=True)
open("check_inputs/junk/noise", "wb").write(bytes(R.randrange(256) for _ in range(4000)))
wr("check_inputs/junk/empty", "")
wr("check_inputs/junk/huge.keys", "99999999999999999999 G\n")
wr("check_inputs/junk/hours.keys", "200000 G\n16001 L\n")
wr("check_inputs/junk/letters.keys", "20 G\n30 GX\n")
g = open("check_inputs/ghosts/rafa-vale.ghost").read()
wr("check_inputs/junk/physics.ghost", g.replace("ticks ", "physics 7\nticks ", 1))
wr("check_inputs/junk/half.ghost", g[:g.index("ticks")])
wr("check_inputs/junk/minus.ghost", g.replace("ticks ", "ticks -", 1))
wr("check_inputs/junk/five.log", "race Feitoria\nseed 1\n" + "".join(f"keys k{i}\n30 G\n" for i in range(5)))
wr("check_inputs/junk/noseed.log", "race Feitoria\nseed x\nkeys k\n30 G\n")

# ---- s9 ----
two = lambda n, *a: truth(n, 9, *a)
for n in ("vale", "feitoria", "rodoviaria"):
    two(f"s9_{n}", "race", tr(n), "--keys", KEY[n], "--trace", 100)
two("s9_wild", "race", tr("vale"), "--keys", KEY["vale-wild"], "--trace", 100)
two("s9_four", "race", tr("morro"), "--keys", KS("morro4"), "--seed", 99, "--trace", 100)
two("s9_against", "trial", tr("vale"), "--keys", KEY["vale2-slow"], "--against", "check_inputs/ghosts/rafa-vale.ghost")
two("s9_old_log", "replay", tr("feitoria"), LOGS[3])
cli(9, "trial", tr("vale"), "--keys", KEY["vale2"], "--ghost-out", "check_inputs/ghosts/new-vale.ghost", "--name", "Duda")
two("s9_new_ghost", "ghost", tr("vale"), "check_inputs/ghosts/new-vale.ghost")
G2 = "check_inputs/ghosts/rafa-vale.ghost,check_inputs/ghosts/new-vale.ghost"
two("s9_along", "race", tr("vale"), "--keys", KEY["vale2-slow"], "--ghosts", G2)
two("s9_along2", "race", tr("vale"), "--keys", KS("vale4"), "--seed", 7, "--name", NAMES, "--ghosts", G2)
two("s9_evening", "trial", tr("vale"), "--keys", KEY["vale"], "--physics", 1)
two("s9_evening2", "race", tr("morro"), "--keys", KS("morro4"), "--seed", 99, "--physics", 1, "--trace", 300)

for d in ("samples", "check_inputs"):
    for f in sorted(os.listdir(d + "/jam")):
        wr(f"truth/s10_{f[:-6]}.txt", cli(10, "check", f"{d}/jam/{f}", ok=False).stdout)
for n in T.TRACKS:
    wr(f"truth/s10_{n}.txt", cli(10, "check", tr(n), ok=False).stdout)
