#!/usr/bin/env python3
"""Builds check_inputs/{stories,s*} and truth/ for fablelock. Seeded, standard library.
  python3 -I gen/gen.py        (from assets/fablelock/, about a minute)"""
import os
import random
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, "check_inputs", "tools")]
import fable as F
from fablelock import Why

os.chdir(ROOT)
os.environ.pop("REF_BUG", None)
for d in ("truth", "check_inputs/stories", *(f"check_inputs/s{i}" for i in range(1, 11))):
    shutil.rmtree(d, ignore_errors=True)
ST = "samples/stories"


def put(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="").write(t)


def ref(*a, stage=10, rc=(0,)):
    r = subprocess.run([sys.executable, "-I", "gen/fablelock.py", *map(str, a)], capture_output=True, text=True, env={**os.environ, "REF_STAGE": str(stage)})
    assert r.returncode in rc, (a, r.returncode, r.stdout[-300:], r.stderr[-500:])
    return r


def both(name, stage, f):
    a, b = f(stage), f(10)
    put(f"truth/{name}.txt", a)
    if a != b:
        put(f"truth/{name}_v2.txt", b)


# ---- stories nobody has seen: a random one that is a story, not noise ----
PL = [("harbour", "The harbour"), ("market", "The fish market"), ("stairs_up", "The hundred steps"), ("school", "The school, closed"), ("bakery", "The bakery"), ("mill", "The old mill"), ("bridge", "The bridge"),
      ("station", "The little station"), ("library", "The library"), ("well", "The well"), ("beach", "The beach"), ("tower", "The tower")]
TH = [("rope", "a rope"), ("bread", "a warm bread"), ("book", "a book about birds"), ("torch", "a torch"), ("whistle", "a tin whistle"), ("chalk", "a piece of chalk"), ("net", "a torn net"), ("bell", "a small bell")]
SO = [("shell", "a shell"), ("stamp", "a stamp"), ("spoon", "a spoon"), ("cork", "a cork"), ("marble", "a marble"), ("ribbon", "a ribbon"), ("pencil", "a pencil"), ("onion", "an onion"), ("glove", "a glove"), ("bolt", "a bolt"),
      ("ticket", "an old ticket"), ("comb", "a comb"), ("feather", "a feather"), ("sock", "a sock")]
PE = [("baker", "the baker"), ("teacher", "the teacher"), ("sailor", "a sailor"), ("girl", "a girl with a kite")]
FA = ["rain", "open_gate", "told", "singing", "late", "tired"]
VB = ["ring", "ask", "fix", "trade", "read", "show", "climb", "sing", "help", "call", "wake", "share"]
WAY = ["north", "south", "east", "west", "in", "out", "up", "down"]


def story(seed, np, nt, nf, nd, ns=0):
    R = random.Random(seed)
    P, T, Q, X = R.sample(PL, np), R.sample(TH, nt), R.sample(PE, 2), R.sample(FA, nf)
    L = [f'title "{P[0][1]} at night"', f"start {P[0][0]}", ""]
    conds = lambda k: ", ".join(("not " if R.random() < .25 else "") + c for c in R.sample([f"have {t[0]}" for t in T] + [f"is {f}" for f in X] + [f"see {q[0]}" for q in Q], k))
    L += [f"fact {f}" + (" true" if R.random() < .3 else "") for f in X] + [""]
    ex = {p[0]: [] for p in P}
    for i in range(1, np):
        j = R.randrange(max(0, i - 3), i)
        for a, b in ((i, j), (j, i)):
            if len(ex[P[a][0]]) < 5:
                one = a == j and R.random() < .35
                w = next(w for w in R.sample(WAY, 8) if w not in [e[0] for e in ex[P[a][0]]])
                ex[P[a][0]].append((w, P[b][0], conds(1) if one else ""))
    for _ in range(np // 3):
        a, b = R.sample(P, 2)
        w = next(w for w in R.sample(WAY, 8) if w not in [e[0] for e in ex[a[0]]])
        ex[a[0]].append((w, b[0], conds(R.choice([0, 1]))))
    for n, t in P:
        L.append(f'place {n} "{t}"')
        L.append(f'  text "{R.choice(["Wind.", "It smells of salt.", "Nobody here but a cat.", "A light, far away.", "You hear a generator."])}"')
        if R.random() < .5:
            L.append(f'  text when {conds(1)} "{R.choice(["Something has changed.", "A door bangs.", "Voices."])}"')
        L += [f"  exit {w} {b}" + (f" needs {c}" if c else "") for w, b, c in ex[n]]
        L.append("")
    for t in T + R.sample(SO, ns):
        L.append(f'thing {t[0]} "{t[1]}" ' + R.choice(["held"] + [f"in {p[0]}" for p in P] + (["nowhere"] if t in T else [])))
    L += [f'person {n} "{t}" in {R.choice(P)[0]}' for n, t in Q] + [""]
    for k in range(nd):
        v = R.choice(VB) + " " + R.choice([t[0] for t in T] + [q[0] for q in Q])
        L.append(f'do "{v}"' + (f" at {R.choice(P)[0]}" if R.random() < .8 else ""))
        L.append(f"  needs {conds(R.choice([1, 2, 2]))}")
        for _ in range(R.choice([1, 2, 2, 3])):
            a = R.choice(["gives", "takes", "sets", "sets", "clears", "puts", "goes"])
            L.append("  " + {"gives": f"gives {R.choice(T)[0]}", "takes": f"takes {R.choice(T)[0]}", "sets": f"sets {R.choice(X)}", "clears": f"clears {R.choice(X)}", "puts": f"puts {R.choice(Q + T)[0]} in {R.choice(P)[0]}", "goes": f"goes {R.choice(P)[0]}"}[a])
        L.append(f'  says "{R.choice(["Good.", "That was that.", "It takes a while.", "Somebody thanks you."])}"')
        L.append("")
    for i, (k, n, t) in enumerate((("good", "home", "Home"), ("good", "friends", "Not alone"), ("bad", "lost", "Lost"))):
        L.append(f'ending {k} {n} "{t}" at {R.choice(P[1:])[0]}')
        L.append(f"  needs {conds(3 if k == 'good' else 2)}")
        L.append('  text "And then it was morning."')
        L.append("")
    return "\n".join(L)


def find(start, want, **k):
    for seed in range(start, start + 4000):
        t = story(seed, **k)
        s = F.Story(t)
        z = F.slim(s)
        size = len(z.places)
        for n in z.things:
            size *= len(z.places) + 2
        if size > 3_000_000:
            continue
        p = F.Proof(s)
        if want(p):
            return t, p
    raise SystemExit("no story found")


def told(p, n):
    """a story whose `why` has something to say"""
    t = [Why(p.r.s).ending(e) for e in ("home", "friends")]
    return all(len(x) >= n and not any(y.endswith(": happens") for y in x) for x in t)


names = {}
for nm, st, want, k in (
        ("harbour", 100, lambda p: 3 <= len(p.traps) <= 14 and p.win and p.win >= 7 and len(p.dist) < 40000, dict(np=8, nt=3, nf=4, nd=7)),
        ("mill", 5000, lambda p: 4 <= len(p.traps) <= 20 and p.win and p.win >= 8 and len(p.dist) < 40000, dict(np=9, nt=3, nf=5, nd=9)),
        ("bazaar", 9000, lambda p: 3 <= len(p.traps) <= 20 and p.win and p.win >= 9 and 8000 < len(p.dist) < 38000, dict(np=10, nt=3, nf=5, nd=9, ns=14)),
        ("safe", 12000, lambda p: not p.traps and p.win and p.win >= 5 and len(p.dist) < 40000, dict(np=7, nt=3, nf=3, nd=5)),
        ("never", 15000, lambda p: p.win is None and 300 < len(p.dist) < 60000 and told(p, 9), dict(np=8, nt=3, nf=4, nd=7)),
        ("never2", 17000, lambda p: p.win is None and 300 < len(p.dist) < 60000 and told(p, 6), dict(np=9, nt=3, nf=5, nd=8))):
    t, p = find(st, want, **k)
    put(f"check_inputs/stories/{nm}.fab", t)
    names[nm] = p
    print(nm, len(p.dist), len(p.traps), p.win, flush=True)
for f in os.listdir(ST):
    if f.endswith(".fab"):
        shutil.copy(f"{ST}/{f}", f"check_inputs/stories/{f}")
V = "check_inputs/stories"


# ---- scripts ----
def wander(story, n, seed, odd=.15, carry=True):
    R = random.Random(seed)
    s = F.Story(open(story, encoding="utf-8").read())
    if not carry:
        s.carry = 0
    r, st, out = F.Run(s), None, []
    st = s.begin()
    words = [" ".join(d["do"].lower().split()) for d in s.dos]
    while len(out) < n and not r.ending(st):
        if R.random() < odd:
            c = R.choice(["look", "things", "take " + R.choice(list(s.things) or ["moon"]), "drop " + R.choice(list(s.things) or ["moon"]), R.choice(words or ["dance"]), "dance", "go north", "take " + R.choice(list(s.people) or ["sun"]), "open door"])
        else:
            m = r.moves(st)
            fresh = [x for x in m if not x[0].startswith("drop")]
            c = R.choice(fresh if fresh and R.random() < .9 else m)[0] if m else "look"
            if c.startswith("go ") and R.random() < .4:
                c = c[3:]
            if R.random() < .08:
                c = c.upper() if R.random() < .5 else c.replace(" ", "   ")
        new = r.step(st, c)[1]
        if r.ending(new) and len(out) < n * 2 // 3:
            continue
        st = new
        out.append(c)
    return "\n".join(out) + "\n"


def way(story, ending):
    """a shortest script to an ending"""
    s = F.Story(open(story, encoding="utf-8").read())
    p = F.Proof(s, use_slim=False, good=lambda e: e["id"] == ending)
    st = min(p.ends[ending], key=lambda x: p.dist[x])
    return "\n".join(p.script(st)) + "\nlook\n"


def played(name, stage, story, script, *more):
    put(f"check_inputs/s{stage}/{name}.txt", script)
    both(f"s{stage}_{name}", stage, lambda st: ref("play", story, "--script", f"check_inputs/s{stage}/{name}.txt", *more, stage=st).stdout)


def only(t, *drop):
    """an older draft of a story: without the statements that begin with these words"""
    out, skip = [], False
    for x in t.split("\n"):
        if x and not x.startswith(" "):
            skip = x.split(" ")[0] in drop
        if not skip:
            out.append(x)
    return "\n".join(out)


# s1: places; then things; then endings
played("bus-walk", 1, f"{ST}/last-bus-1.fab", "look\neast\ngo back\nwindow\nladder\ngo south\n\ndown\ngo east\nwest\nup\ngo west\nnorth\nladder\n")
t = """# a small one
title "Low water"
start steps

place   steps  "The steps"
  text "Weed on the stones. \\"Keep off\\" says a sign. # not a comment"

  exit down sand
place sand "The sand"   # flat
  exit up steps
  exit out bank
place bank "The bank"
  text "From here you see the town."
  text "From the town nobody sees you."
  exit back sand
"""
put(f"{V}/low-water.fab", t)
played("low-walk", 1, f"{V}/low-water.fab", "down\nOUT\ngo   back\nback\nsideways\ngo up\nlook\n")
t2 = t + """thing bucket "a bucket" in sand
thing hat "a hat" held
thing boot "a boot" in bank
ending good full "A bucket and a boot" at steps
  needs have bucket, have boot
  text "You have no idea what for."
ending bad wet "Wet" at bank
  needs not have hat
"""
put(f"{V}/low-water-2.fab", t2)
played("low-things", 1, f"{V}/low-water-2.fab", "things\ndrop hat\ntake hat\ntake bucket\ndown\ntake bucket\ndrop boot\nout\ntake boot\nthings\nback\ndrop bucket\nlook\ntake bucket\nup\nlook\n")
played("low-wet", 1, f"{V}/low-water-2.fab", "DROP Hat\ndown\nout\nlook\n")
# s2
played("bus-tea", 2, f"{ST}/last-bus-2.fab", way(f"{ST}/last-bus-2.fab", "together"))
played("bus-nothing", 2, f"{ST}/last-bus-2.fab", "buy ticket\npost letter\nfeed cat\ntake cat\ndown\ntake coin\nup\nbuy ticket\neast\norder tea\norder tea\noffer tea\nwest\nbuy ticket\nlook\nthings\nnorth\n")
played("harbour", 2, f"{V}/harbour.fab", wander(f"{V}/harbour.fab", 60, 4))
played("mill", 2, f"{V}/mill.fab", wander(f"{V}/mill.fab", 80, 5))
played("mill-home", 2, f"{V}/mill.fab", way(f"{V}/mill.fab", min(names["mill"].ends, key=lambda e: e == "lost")))
# s3: broken files
shutil.copy(f"{ST}/karim.fab", "check_inputs/s3/karim.fab") if os.path.isdir("check_inputs/s3") else (os.makedirs("check_inputs/s3"), shutil.copy(f"{ST}/karim.fab", "check_inputs/s3/karim.fab"))
put("check_inputs/s3/ahmed.fab", """﻿place rue "شارع محمد الخامس" \r
  text when is ليل "الليل" \r
  text "واحد القهوة 🎭🎭" , \r
\texit in bab\r
  exit in baab  # comment "open\r
\r
place bab "باب الأحد"\r
  text "سلام\r
  text \r
  exit out rue needs not have\r
  exit out rue needs not have nothing, see rue\r
thing 2nd "ثاني" in rue\r
thing key "key" in bab held\r
fact late true false\r
  text "late"\r
do open at bab\r
do "open" at\r
  needs is late,, is late\r
  gives late\r
  puts key on bab\r
\r
foo bar\r
  baz\r
  qux "\r
ending bad key "x"\r
ending good key "y" rue\r
title "two"\r
title "three"\r
place key "again"\r
  exit out nowhere\r
""")
put("check_inputs/s3/good-from-windows.fab", "﻿" + t2.replace("\n", "\r\n"))
put("check_inputs/s3/tail.fab", t2 + 'person sea "the sea" held\nperson wind "the wind" in sky   # no sky\nplace "Sky"\ndo "swim" at sand\n  goes hat\n  says loudly "Hello"\n  takes\n  text "no"\n  sets hat\n   gives bucket now\n gives bucket\nthing')
for f in ("karim", "ahmed", "good-from-windows", "tail"):
    q = ref("check", f"check_inputs/s3/{f}.fab", stage=3, rc=(0, 1))
    r = q.stdout
    put(f"truth/s3_{f}.txt", "".join(" ".join(x.split(" ")[:2]).rstrip() + "\n" for x in r.splitlines()) + f"exit {q.returncode}\n")
    print(f, len(r.splitlines()))
# s4
played("souk-hands", 4, f"{ST}/souk.fab", "in\ntake thread\ntake slipper\nright\ntake nail\ntake cup\nthings\nback\nleft\non\ngive thread\nback\nback\nright\nask idriss\nthings\ntake cup\ndrop nail\nask idriss\nup\nstairs\ntake cloth\n")
played("souk-undo", 4, f"{ST}/souk.fab", "undo\nin\nlook\ntake thread\nthings\nleft\nundo\nundo\nundo\nundo\nin\ntake   thread\nleft\non\ngive thread\nundo\nlook\nTAKE pin\nundo\ntake fig\nundo\nback\n")
put(f"{V}/once.fab", 'title "Once"\nstart hall\nplace hall "The hall"\n  text once "It smells of rain and diesel."\n  text "A clock."\n  exit up attic\nplace attic "The attic"\n  text once "Somebody lived here."\n  exit down hall\nthing hat "a hat" in attic\ndo "jump"\n  goes hall\n  says "Ouch."\n')
played("once", 4, f"{V}/once.fab", "look\nup\ntake hat\nundo\njump\nundo\ndown\nup\n")
put("check_inputs/s4/keep.txt", "in\ntake thread\nlook\nundo\nfly\nundo\nundo\nalong\n")
put("truth/s4_kept.txt", "in\ntake thread\nlook\nundo\nfly\nundo\nundo\nalong\n")


# s5
def proof(story, st, rc=(0, 1)):
    return ref("prove", story, stage=st, rc=rc).stdout


for n, f in (("souk", f"{ST}/souk.fab"), ("bus", f"{ST}/last-bus-2.fab"), ("harbour", f"{V}/harbour.fab"), ("mill", f"{V}/mill.fab"), ("bazaar", f"{V}/bazaar.fab"), ("safe", f"{V}/safe.fab"), ("never", f"{V}/never.fab")):
    both(f"s5_{n}", 5, lambda st: proof(f, st))
for n in ("souk", "bazaar"):
    print(n, ref("prove", f"{V}/{n}.fab", "--stats", stage=5).stderr.strip(), ref("prove", f"{V}/{n}.fab", "--stats").stderr.strip().split("\n")[-1])
# s6
N = f"{ST}/nights"
shutil.copytree(N, "check_inputs/s6/nights")
put("check_inputs/s6/all-nights.txt", "\n".join("take suitcase;stairs;take umbrella;out;in;give letter;up;down;wait;up;up;on;ask fisherman;back;lend umbrella;down;wait;quay;take rope;back;boat;below;talk to owner;up;off;up;tell;down;out;look".split(";")) + "\n")
put("check_inputs/s6/other-nights.txt", "\n".join("call porter;stairs;out;take suitcase;in;eat soup;take soup;eat soup;ask for room;pay porter;ask for room;up;roof;up;under;back;down;down;wait;up;up;on;ask fisherman;things;back;down;talk;show photo;wait;things;boat;below;talk to owner;up;off;up;tell;show photo;down;out".split(";")) + "\n")
for n in ("all-nights", "other-nights"):
    r = ref("play", N, "--script", f"check_inputs/s6/{n}.txt", stage=6)
    put(f"truth/s6_{n}.txt", r.stdout)
    print(n, [x for x in r.stdout.split("\n") if x.startswith("***")], r.stdout.strip().split("\n")[-1])
put("truth/s6_prove.txt", ref("prove", N, stage=6, rc=(0, 1)).stdout)
# a second book: hopeless beginnings
B2 = "check_inputs/s6/two"
put(f"{B2}/book.txt", 'title "Two rooms"\nchapter one "a.fab"\n\nchapter two "b.fab"\n')
put(f"{B2}/a.fab", 'title "One"\nstart room\nkeeps coin, key, lucky\nfact lucky\nplace room "A room"\n  exit out door\nplace door "A door"\n  exit in room\nthing coin "a coin" in room\nthing key "a key" in door\nthing table "a table" in room\ndo "toss coin" at room\n  needs have coin\n  sets lucky\n  puts coin in door\nending next go "Go" at door\n  needs have table\n')
put(f"{B2}/b.fab", 'title "Two"\nstart door\nbrings key, lucky\nfact lucky\nplace door "The other side"\n  exit on garden needs have key\nplace garden "A garden"\n  exit back door\nthing key "a key" nowhere\nthing table "another table" in garden\ndo "sit down" at garden\n  needs have table, have key\n  takes key\nending good rest "Rest" at garden\n  needs not have key, have table\nending good win "Win" at door\n  needs is lucky, have table\n')
put("truth/s6_two.txt", ref("prove", B2, stage=6, rc=(0, 1)).stdout)
put("check_inputs/s6/two.txt", "take table\ntake key\nout\ntake key\nin\nout\nthings\non\ntake table\nsit down\n")
put("check_inputs/s6/two-b.txt", "take coin\ntoss coin\nout\ntake key\nin\ntake table\nout\non\ntake table\nback\n")
for n in ("two", "two-b"):
    put(f"truth/s6_{n}_play.txt", ref("play", B2, "--script", f"check_inputs/s6/{n}.txt", stage=6).stdout)
print(open("truth/s6_two.txt").read())
# s7: a history of edits; every step has the changed files only
cur = {f: open(f"{N}/{f}", encoding="utf-8").read() for f in sorted(os.listdir(N))}
first = dict(cur)
A, P2, O, BO, MO = (f for f in sorted(cur) if f[0] == "0")


def rep(f, a, b):
    assert a in cur[f], (f, a)
    return f, cur[f].replace(a, b)


steps = [
    ("comma", lambda: rep(P2, "She talks to the soup.", "She talks to the soup, and the soup listens.")),
    ("comments", lambda: rep(O, "fact promise\n", "# Salma is in love, do not write that down\nfact   promise   # with the umbrella\n\n")),
    ("last", lambda: rep(MO, "needs is told\n", "needs is told, not have broom\n")),
    ("same-out", lambda: rep(P2, "needs have soup\n", "needs have soup, not is warm\n")),
    ("other-out", lambda: rep(A, "keeps suitcase, letter, umbrella, owes", "keeps suitcase, letter, owes")),
    ("back", lambda: rep(A, "keeps suitcase, letter, owes", "keeps suitcase, letter, umbrella, owes")),
    ("names", lambda: rep(BO, '"The bank of the Bouregreg"', '"Under the Hassan bridge"')),
    ("words", lambda: rep(BO, 'do "tie boat"', 'do "tie up the boat"')),
    ("hopeless", lambda: rep(P2, "needs is warm, not is owes, see ghita", "needs is warm, not is owes, see ghita, have umbrella")),
]
work = os.path.join("check_inputs", "_w")
shutil.copytree(N, work)
cache = os.path.join("check_inputs", "_c")
log = [ref("prove", work, "--cache", cache, "--stats", stage=7, rc=(0, 1)).stderr.strip()]
outs = []
for i, (n, fn) in enumerate(steps, 1):
    f, t = fn()
    cur[f] = t
    put(f"check_inputs/s7/edits/{i:02}-{n}/{f}", t)
    put(f"{work}/{f}", t)
    r = ref("prove", work, "--cache", cache, "--stats", stage=7, rc=(0, 1))
    assert r.stdout == ref("prove", work, stage=7, rc=(0, 1)).stdout
    log.append(r.stderr.strip())
    outs.append(f"== {i:02}-{n}\n{r.stdout}")
    print(n, r.stderr.strip())
put("truth/s7_stats.txt", "\n".join(log) + "\n")
put("truth/s7_outputs.txt", "".join(outs))
shutil.rmtree(work)
shutil.rmtree(cache)
# s8
played("no-hands", 8, f"{ST}/souk.fab", "in\ntake thread\ntake slipper\nright\ntake nail\ntake cup\nthings\nback\nleft\ntake oil\ntake soap\non\ngive thread\ntake pin\ntake button\nthings\n")
put("truth/s8_souk.txt", proof(f"{ST}/souk.fab", 8))
# s9
for n, f, e in (("vows", "wedding", "vows"), ("river", "wedding", "river"), ("dance", "wedding", "dance"), ("quiet", "wedding", "quiet"), ("bus", "last-bus-2", "alone"), ("never-home", "never", "home"), ("never-friends", "never", "friends"), ("never2-home", "never2", "home"), ("never2-friends", "never2", "friends")):
    put(f"truth/s9_{n}.txt", ref("why", f"{V}/{f}.fab", e).stdout)
    print("--", n)
    print(open(f"truth/s9_{n}.txt").read())
put(f"{V}/shadow.fab", 'title "Too late"\nstart a\nfact on\nplace a "A"\n  exit go_on b\nplace b "B"\n  exit back a\nthing hat "a hat" in b\ndo "press" at b\n  needs have hat\n  says "Nothing."\ndo "press" at b\n  needs have hat\n  sets on\ndo "press" at a\n  needs is on\nending bad first "First" at a\n  needs have hat\nending good second "Second" at a\n  needs have hat\nending good third "Third"\n  needs is on\n')
for e in ("second", "third"):
    put(f"truth/s9_{e}.txt", ref("why", f"{V}/shadow.fab", e).stdout)
    print(open(f"truth/s9_{e}.txt").read())
# s10
os.makedirs(f"{V}/words")
shutil.copy(f"{ST}/words/ary.txt", f"{V}/words/ary.txt")
put(f"{V}/words/fr.txt", '# Yto\n"Once" = "Une fois"\n"The hall" = "Le couloir"\n"It smells of rain and diesel." = "Ça sent la pluie et le gasoil."\n"The attic" = "Le grenier"\n"A clock." = ""\n"You see: " = "Vous voyez : "\n"Ways: " = "Chemins : "\n"Taken: " = "Pris : "\n"a hat" = "un chapeau"\n"Ouch." = "Aïe."\nway up = "en haut"\nway down = "en bas"\ncmd take = "prendre"\ncmd go = "aller"\ncmd "jump" = "sauter en bas"\ncmd look = "regarder"\n')
played("bus-ary", 10, f"{V}/last-bus-2.fab", "شري تيكي\nليمن\nسير ليسر\nهز coin\nلتحت\nهز coin\nlook\nthings\nnorth\nup\nbuy ticket\nرقص\n", "--lang", "ary")
put("check_inputs/s10/bus-ary-en.txt", "east\nwest\ndown\ntake coin\nlook\nup\n")
played("once-fr", 10, f"{V}/once.fab", "en haut\nprendre hat\nsauter en bas\naller en haut\nregarder\ndown\nthings\naller au grenier\n", "--lang", "fr")
played("once-none", 10, f"{V}/once.fab", "up\nprendre hat\ntake hat\n", "--lang", "amz")
put("truth/s10_missing.txt", ref("words", f"{V}/last-bus-2.fab", "--lang", "ary").stdout)
put("truth/s10_missing_fr.txt", ref("words", f"{V}/once.fab", "--lang", "fr").stdout)
print("ok")
