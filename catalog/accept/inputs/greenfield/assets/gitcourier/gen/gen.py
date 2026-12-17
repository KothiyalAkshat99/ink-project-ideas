#!/usr/bin/env python3
"""Scripts of isles, given sticks, keys, timetables and truth for gitcourier. Seeded; needs git. The truth of a script is what the reference (gen/courier.py)
does after that session, and, where a later session changes it, `_N` for the state after session N. What has to hold in any case does not come from the reference:
`all` and `same` are properties, ferry plans are compared with a slow search below.
  python3 -I gen/gen.py        (from assets/gitcourier/)
Docs, notes and check_inputs/tools are hand-written."""
import os
import random
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(HERE)
os.chdir(A)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import courier as REF  # noqa: E402

PICK = sys.argv[1:]                   # only the truth of these scripts, while working on them
for d in ("truth", "check_inputs/isles", "check_inputs/given", "check_inputs/plans", "samples/sticks"):
    shutil.rmtree(d if d != "truth" or not PICK else "truth/tmp", ignore_errors=True)
    os.makedirs(d, exist_ok=True)
TMP = os.path.join(A, "truth", "tmp")
os.makedirs(TMP + "/bin")
for n, x in (("gitcourier", ""), ("git-remote-courier", " --remote")):
    open(f"{TMP}/bin/{n}", "w").write(f'#!/bin/sh\nexec python3 -B {HERE}/courier.py{x} "$@"\n')
    os.chmod(f"{TMP}/bin/{n}", 0o755)


def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)


def play(script, stage, keep=None, bug=""):
    w = keep or os.path.join(TMP, f"w{random.Random().randrange(10**9)}")
    r = subprocess.run([sys.executable, "-I", "check_inputs/tools/isles.py", TMP + "/bin/gitcourier", w, script, "check_inputs/given"], capture_output=True, text=True, env={**os.environ, "REF_STAGE": str(stage), "REF_BUG": bug})
    if not keep:
        shutil.rmtree(w, ignore_errors=True)
    if r.returncode or "can not be done" in r.stdout or "Traceback" in r.stdout + r.stderr:
        raise SystemExit(f"{script} at {stage}: {r.stdout[-700:]}{r.stderr[-900:]}")
    return r.stdout


TODO = []


def isles(name, text, must=()):
    wr(f"check_inputs/isles/{name}.isles", text.strip("\n") + "\n")
    TODO.append((name, int(name[1:].split("_")[0]), must))


def settle(x):
    name, n, must = x
    f = f"check_inputs/isles/{name}.isles"
    seen = []
    for st in range(n, 11) if "wild" not in name else sorted({n, 7, 10}):      # the long ones not after every session
        out = play(f, st)
        for m in must:
            if m not in out:
                raise SystemExit(f"{name} at {st}: no {m!r} in\n{out[-1500:]}")
        if out not in seen:
            wr(f"truth/{name}{'_%d' % st if st > n else ''}.txt", out)
            seen.append(out)
    return f"{name} {len(seen)}"


def attempt(x):
    if PICK and x[0] not in PICK:
        return ""
    try:
        return settle(x)
    except SystemExit as e:
        return f"WRONG {x[0]}: {e}"


# ---- the lessons ----
NUM = "tasi lua tolu fa lima ono fitu valu iva sefulu".split()
LESSONS = {
    "README.md": "# Lessons for years 1 to 6\n\nWho changes something writes one line about it. Who finds a mistake corrects it.\n",
    "reading/bats.md": "# Reading 3: the flying fox\n\nThe pe'a sleeps in the day and hangs from the branch by its feet.\nAt night it flies to the breadfruit and eats.\nIt drops the seeds on its way, and new trees grow there.\n\n1. When does the pe'a sleep?\n2. What does it eat?\n3. Why is it good for the forest?\n",
    "reading/canoe.md": "# Reading 1: the canoe\n\nThe canoe has one hull and a float.\nTwo people carry it to the water.\n\n1. How many people carry the canoe?\n",
    "reading/turtle.md": "# Reading 5: the turtle\n\nThe laumei comes back to the beach where she was born.\nShe digs a hole, and she covers it again.\n\n1. Where does she go?\n2. What is in the hole?\n",
    "sums/numbers.md": "# Numbers\n\n" + "\n".join(f"{i}  {w}" for i, w in enumerate(NUM, 1)) + "\n",
    "sums/breadfruit.md": "# Sums with breadfruit\n\nThere are 12 ulu in the basket. Four people eat two each.\n\n1. How many are left?\n2. How many days do they last?\n",
    "science/reef.md": "# Science 4: the reef\n\nThe reef breaks the waves before the village.\nIt is alive.\n\n1. What happens when one stands on it?\n2. What lives in it? Name five.\n",
    "science/wind.md": "# Science 2: wind\n\nFrom May to October the wind comes from the south-east.\n\n1. Where does it come from today?\n",
}
first = ["school apia Pita Fonoti"]
for i, (p, t) in enumerate(LESSONS.items()):
    first += [f"write apia {p} " + t.replace("\n", "\\n"), f"commit apia {t.split(chr(10))[0].lstrip('# ')}"]
first += ["line apia reading/bats.md 3 The pe'a sleeps in the day. It hangs from a branch by its feet.", "commit apia Reading 3: two short sentences instead of a long one", "git apia tag term-1",
          "git apia checkout -q -b year-7", "write apia year-7/plan.md # Year 7\\n\\nNot yet.\\n", "commit apia Year 7, a beginning", "git apia checkout -q main"]
wr(TMP + "/first.isles", "\n".join(first) + "\n")
play(TMP + "/first.isles", 1, TMP + "/first")
env = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": TMP + "/first/gitconfig"}
subprocess.run(["git", "bundle", "create", "-q", os.path.join(A, "samples/lessons.bundle"), "main", "year-7", "term-1"], cwd=TMP + "/first/apia", env=env, check=True)
shutil.copyfile("samples/lessons.bundle", "check_inputs/given/lessons.bundle")

THREE = """school apia Pita Fonoti
school manono Losa Ah Kuoi
school safotu Ioane Tuilagi
"""
# ---- s1 ----
isles("s1_first", """school apia Pita Fonoti
lessons apia
school manono Losa Ah Kuoi
stick red
do apia send red
list red
do manono read red
refs manono refs/heads refs/remotes
healthy manono
""")
isles("s1_again", """school apia Pita Fonoti
lessons apia
git apia tag -d term-1
school manono Losa Ah Kuoi
stick red
now 2026-03-02 14:05
do apia send red
do manono read red
do manono read red
write manono reading/boat.md The boat hoots.\\n
commit manono The boat
git manono checkout -q -b songs/new
commit manono A song, not yet
now 2001-01-01 00:00
do manono send red
git apia branch -D year-7
line apia reading/canoe.md 3 The canoe has one hull and one float.
commit apia One float
do apia send red
list red
do manono read red
do apia read red
refs manono refs/heads refs/remotes
refs apia refs/heads refs/remotes
disk apia
letters red
""")
isles("s1_mistakes", """school apia Pita Fonoti
write apia a.md a\\n
commit apia a
do apia send nowhere
stick red
do apia read red
do apia send red
do apia read red
git apia config --unset courier.school
do apia send red
git apia config courier.school "Apia 1"
do apia read red
list red
""")
isles("s1_tags", """school apia Pita Fonoti
lessons apia
school manono Losa Ah Kuoi
write manono a.md a\\n
commit manono a
git manono tag old
git manono tag -a -m big big
stick red
do apia send red
do manono read red
refs manono refs/tags
do manono send red
git apia tag old main
do apia read red
refs apia refs/tags
""")
isles("s1_look", """stick red
do . look red
school safotu Ioane
write safotu a.md a\\n
commit safotu a
now 2026-03-01 07:40
do safotu send red
school salelologa Mele
write salelologa a.md b\\n
commit salelologa b
git salelologa branch reading
now 2026-03-02 14:05
do salelologa send red
do salelologa send red
do . look red
do . look nowhere
""")
isles("s1_open", THREE + """lessons apia
write manono a.md a\\n
commit manono a
stick red
do apia send red
do manono send red
do . open red falealupo --as falealupo
teacher falealupo Sina
refs falealupo
files falealupo
disk falealupo
do . open red falealupo --as falealupo
""")
# ---- s2 ----
isles("s2_clone", """school apia Pita Fonoti
lessons apia
school manono Losa
write manono a.md a\\n
commit manono a
stick red
do apia send red
do manono send red
git . ls-remote courier::@red
git . clone -q courier::@red copy
teacher copy Copy
refs copy
files copy apia/main
git copy remote
""".replace("files copy apia/main", "files copy origin/apia/main"))
isles("s2_fetch", """school apia Pita Fonoti
lessons apia
school manono Losa
stick red
git manono remote add stick courier::@red
git manono ls-remote stick
do apia send red
git manono fetch -q stick
refs manono
line apia sums/numbers.md 3 1  tasi (one)
commit apia tasi
do apia send red
git manono fetch -q stick apia/main
refs manono
do manono read red
healthy manono
""")
isles("s2_push", """school apia Pita Fonoti
lessons apia
school manono Losa
write manono a.md a\\n
commit manono a
stick red
do manono send red
git apia remote add stick courier::@red
git apia push -q stick main
git apia ls-remote stick
do manono read red
refs manono refs/remotes
line apia sums/numbers.md 3 1  tasi (one)
commit apia tasi
git apia push -q stick main:apia/main year-7
list red
do manono read red
refs manono refs/remotes
git apia push -q stick main:manono/main
list red
""")
isles("s2_push_odd", """school apia Pita Fonoti
lessons apia
school manono Losa
stick red
git apia remote add stick courier::@red
git apia push -q stick main year-7 term-1
git apia ls-remote stick
git apia reset -q --hard main~2
git apia push -q stick main
git apia push -q -f stick main
git apia push -q stick :year-7
git apia ls-remote stick
do manono read red
refs manono
list red
""")
isles("s2_name", """school apia Pita Fonoti
lessons apia
school manono Losa
stick red
stick blue
do apia stick st blue
do apia stick st red
do apia send st
do . look blue
do manono read red
do apia look st
git apia fetch -q st
write manono st/courier/x x
git manono remote
do manono send st
do manono stick st red
do manono send red
do apia read st
git apia fetch -q st
refs apia refs/remotes
""")
# ---- s3 ----
isles("s3_passing", THREE + """school salelologa Mele
lessons apia
stick red
stick blue
do apia send red
do manono read red
write manono reading/boat.md The boat hoots.\\n
commit manono The boat
do manono send blue
do safotu read blue
refs safotu
do safotu send red
do salelologa read red
refs salelologa refs/remotes
line apia sums/numbers.md 3 1  tasi (one)
commit apia tasi
do apia send blue
do salelologa read blue
do salelologa read red
refs salelologa refs/remotes
healthy salelologa
""")
isles("s3_join", THREE + """lessons apia
stick red
do apia send red
do manono read red
do manono join
disk manono
do manono join
do safotu read red
do safotu join
line manono reading/bats.md 4 At night it flies to the ulu and eats.
commit manono ulu
write safotu songs/bus.md The bus is late.\\n
commit safotu The bus
line apia reading/bats.md 8 2. What does it eat, and when?
commit apia and when
do manono send red
do safotu send red
do apia send red
do apia read red
do apia join
do manono read red
do manono join
do safotu read red
do safotu join
same
refs apia refs/heads/main
refs safotu refs/heads/main
files safotu
cat manono reading/bats.md
disk manono
""", ("main: the same everywhere",))
isles("s3_crossing", """school apia Pita Fonoti
school manono Losa
lessons apia
stick red
stick blue
do apia send red
do manono read red
do manono join
""" + "".join(f"""say week {k}
write apia notes/a{k}.md week {k} in Apia\\n
commit apia Apia {k}
write manono notes/m{k}.md week {k} in Manono\\n
commit manono Manono {k}
quietly do apia send red
quietly do manono send blue
quietly do apia read blue
quietly do manono read red
do apia join
do manono join
same
""" for k in range(1, 5)) + "all\n", ("main: the same everywhere\nmain: 18 commits",) if False else ("all there",))
isles("s3_disk", """school apia Pita Fonoti
school manono Losa
lessons apia
stick red
do apia send red
do manono read red
do manono join
line apia sums/numbers.md 3 1  tasi (one)
commit apia tasi
do apia send red
write manono sums/numbers.md my own, not finished\\n
write manono new.md also mine\\n
do manono read red
do manono join
refs manono refs/heads
git manono checkout -q sums/numbers.md
do manono join
refs manono refs/heads
disk manono
git manono checkout -q -b year-7
git apia checkout -q year-7
write apia year-7/plan.md # Year 7\\n\\nNow.\\n
commit apia Year 7, now
do apia send red
do manono read red
do manono join year-7
disk manono
do manono join never-heard
""")
isles("s3_dead", THREE + """lessons apia
stick red
stick blue
do safotu send red
write safotu a.md a\\n
commit safotu a
do safotu send red
do safotu send red
do safotu send red
do apia read red
do apia send blue
say the computer in Safotu dies, and they get a new one
die safotu
do . open blue safotu --as safotu
teacher safotu Ioane
write safotu b.md b\\n
commit safotu b
do safotu send blue
do apia read blue
refs apia refs/remotes
""".replace("do safotu send red\nwrite", "write", 1))


def wild(seed, n, trips, clash=False, join="join", extra=""):
    R = random.Random(seed)
    S = ["apia", "apolima", "manono", "safotu", "salelologa"][:n]
    o = [f"school {s} {s.title()}" for s in S] + ["lessons apia", "write apia shared.md " + "\\n".join(f"line {i}" for i in range(1, 61)) + "\\n", "commit apia shared"]
    o += ["stick red", "stick blue", "stick old"]
    o += ["quietly do apia send red"] + [x for s in S[1:] for x in (f"quietly do {s} read red", f"quietly do {s} join")]
    last, k = {}, 0
    rounds = 3 if clash else 1
    for q in range(rounds):
        if clash:
            for s in S:
                if R.random() < .8 or s == S[0]:
                    k += 1
                    t = f"{s} says {k}"
                    o += [f"line {s} shared.md {10 + 7 * q} {t}", f"commit {s} {t}", f"remember {t}"]
        for _ in range(trips):
            s, st = R.choice(S), R.choice(["red", "blue", "old"])
            x = R.random()
            if x < .4 and not clash:
                k += 1
                if R.random() < .5:
                    i = 5 + 10 * S.index(s)
                    last[s] = f"{s} corrects {k}"
                    o += [f"line {s} shared.md {i} {last[s]}", f"commit {s} {last[s]}"]
                else:
                    o += [f"write {s} new/{s}-{k}.md lesson {k} of {s}\\n", f"commit {s} lesson {k}", f"remember lesson {k} of {s}"]
            elif x < .7:
                o += [f"quietly do {s} read {st}"] + ([f"quietly do {s} join"] if R.random() < .7 else [])
            else:
                o += [f"quietly do {s} send {st}"]
            if R.random() < .06:
                o += [f"empty {R.choice(['red', 'blue', 'old'])}"]
        if clash and q < rounds - 1:
            o += [y for _ in range(2) for s in S for y in (f"quietly do {s} read red", f"quietly do {s} join", f"quietly do {s} send red")]
    for t in last.values():
        o.append(f"remember {t}")
    o += [f"say at the end of term"] + [y for _ in range(3) for s in R.sample(S, len(S)) for y in (f"quietly do {s} read red", f"quietly do {s} join", f"quietly do {s} send red")]
    o += ["same", "all"] + [f"healthy {s}" for s in S] + [f"disk {S[-1]}"]
    return "\n".join(o) + "\n"


for k, (n, t) in enumerate(((3, 40), (4, 60), (5, 80), (5, 110)), 1):
    isles(f"s3_wild{k}", wild(f"wild{k}", n, t), ("main: the same everywhere", "all there"))
isles("s3_both", THREE.replace("school safotu Ioane Tuilagi\n", "") + """lessons apia
stick red
do apia send red
quietly do manono read red
quietly do manono join
line apia reading/bats.md 3 The pe'a sleeps in the day, upside down.
write apia Rakefile one\\n
commit apia upside down
line manono reading/bats.md 3 The pe'a sleeps in the day. Its feet hold the branch.
write manono Rakefile two\\n
git manono rm -q --cached sums/breadfruit.md
rm manono sums/breadfruit.md
commit manono feet
line apia sums/breadfruit.md 3 There are 14 ulu in the basket.
commit apia fourteen
do apia send red
do manono read red
do manono join
files manono
cat manono reading/bats.md
cat manono reading/bats.manono.md
cat manono Rakefile.manono
disk manono
do manono send red
do apia read red
do apia join
same main
""")
for k, (n, t) in enumerate(((3, 10), (5, 25)), 1):
    isles(f"s3_both_wild{k}", wild(f"clash{k}", n, t, True), ("main: the same everywhere", "all there"))
isles("s3_visit", THREE + """lessons apia
stick red
now 2026-03-02 14:05
do apia visit red
text red courier/visits.txt
now 2026-03-03 10:55
do manono visit red
write manono reading/boat.md The boat hoots.\\n
commit manono The boat
do manono visit red
do . look red
do safotu visit red
refs safotu
words red by from news
do . look red
""")
# ---- s4 ----
K = lambda n, *k: wr(f"check_inputs/given/keys/{n}.keys", "\n".join(k) + "\n")
K("none")
K("walk", *["down"] * 3, "enter")
K("far", *["down"] * 30, "up", "up")
K("top", *["down"] * 18, *["up"] * 5)
K("read2", "enter", "back", "down", "enter", "back", "quit", "down")
K("file", "down", "down", "enter", "down", "enter")
K("file2", "enter", "down", "enter", *["down"] * 7)
K("picture", "down", "enter", "enter")
K("gone", "down", "down", "down", "enter", "down", "enter", "back", "up")
K("thank", "down", "t", "type Our children laughed.", "type  Malo!", "enter")
K("thank2", "enter", "t", "type no", "back", "t", "type Good one", "enter")
K("one", "enter")
SCREEN = """school apia Pita Fonoti
lessons apia
school manono Losa Ah Kuoi
school salelologa A very long name of a teacher
stick red
do apia send red
quietly do salelologa read red
quietly do salelologa join
""" + "".join(f"write salelologa sums/s{i}.md {'x ' * i}\\n\ncommit salelologa Sums {i}{', with a title that is much longer than the screen is wide here' if i == 5 else ''}\n" for i in range(1, 12)) + """bulk salelologa pictures/ulu.png 2418
write salelologa sums/long.md """ + "\\n".join(("The bus is late. " * (9 if i % 5 == 0 else 2)).strip() + f" {i}" for i in range(1, 25)) + """\\n
commit salelologa A picture and a long text
rm salelologa sums/s3.md
line salelologa reading/canoe.md 4 Three people carry it to the water.
commit salelologa s3 is gone
quietly do salelologa send red
do manono read red
"""
isles("s4_list", SCREEN + "do manono news --keys %/keys/none.keys\ndo manono news --keys %/keys/far.keys\ndo manono news --keys %/keys/top.keys\nschool safotu I\ndo safotu news --keys %/keys/walk.keys\n")
isles("s4_commit", SCREEN + "do manono news --keys %/keys/one.keys\ndo manono news --keys %/keys/walk.keys\ndo manono news --keys %/keys/read2.keys\ndo manono news --keys %/keys/none.keys\n")
isles("s4_ours", SCREEN + """write manono reading/boat.md The boat hoots.\\n
commit manono The boat
do manono join
do manono send red
quietly do salelologa read red
quietly do salelologa join
quietly do salelologa send red
do manono read red
do manono news --keys %/keys/none.keys
do salelologa news --keys %/keys/one.keys
""")
isles("s4_file", SCREEN + "".join(f"do manono news --keys %/keys/{k}.keys\n" for k in ("file", "file2", "picture", "gone")))
isles("s4_thanks", SCREEN + """do manono news --keys %/keys/thank.keys
do manono news --keys %/keys/one.keys
do manono send red
do apia read red
do apia news --keys %/keys/none.keys
do apia send red
do salelologa read red
do salelologa news --keys %/keys/one.keys
do salelologa news --keys %/keys/none.keys
do apia news --keys %/keys/thank2.keys
do apia send red
do salelologa read red
do salelologa news --keys %/keys/one.keys
words red thanks
""")

# ---- s5 ----
PULL = THREE + """lessons apia
git apia tag -d term-1
stick red
do manono send red
write manono reading/boat.md The boat hoots.\\n
commit manono The boat
do manono send red
do apia send red
quietly do manono read red
write manono reading/boat.md The boat hoots twice.\\n
commit manono Twice
"""
fine = ("often enough, fine each time",)
PULL = PULL.replace("do manono send red\nwrite manono", "write manono", 1)
isles("s5_pulled", PULL + "pulls manono safotu red send red\nlist red\n", fine)
isles("s5_pulled_first", PULL + "stick blue\npulls manono safotu blue send blue\n", fine)
isles("s5_pulled_big", PULL + "bulk manono pictures/big.png 30000\ncommit manono A big picture\npulls manono safotu red send red\nhealthy manono\n", fine)
isles("s5_numbers", PULL + "stick blue\ntwice manono red blue\n", ("every number is one letter",))
isles("s5_pulled_git", PULL + """git manono remote add st courier::@red
git manono push -q st main
quietly do safotu read red
refs safotu refs/remotes
""")
BROKEN = PULL + """do manono send red
do apia read red
do apia send red
"""
isles("s5_broken", BROKEN + """cut red courier/manono.2.letter 0
do . look red
do safotu read red
refs safotu
git . ls-remote courier::@red
""")
isles("s5_broken_half", BROKEN + """copy red blue
cut red courier/apia.2.letter -2
do safotu read red
refs safotu refs/remotes
healthy safotu
flip blue courier/manono.2.letter refs/heads/ma
do salelologa read blue
refs salelologa refs/remotes
""".replace("-2", "-1").replace("\ndo sal", "\nschool salelologa Mele\ndo sal", 1))
isles("s5_odd_files", THREE + """lessons apia
stick red
do apia send red
write manono ../s/red/courier/notes.txt not a letter
write manono ../s/red/courier/manono.3.letter courier letter 1\\nfrom manono\\n
write manono ../s/red/courier/safotu.x.letter x
write manono ../s/red/courier/safotu.2.letter.part x
do manono read red
do safotu read red
do . look red
do safotu send red
list red
""")
isles("s5_room", THREE + """lessons apia
bulk apia pictures/p.png 9000
commit apia A picture
stick red
do apia send red
quietly do manono read red
bulk apia pictures/q.png 50000
commit apia Another picture
tight apia red 30000 send red
tight apia red 0 visit red
git apia remote add st courier::@red
set COURIER_ROOM=30000
git apia push -q st main
set COURIER_ROOM=
list red
do manono read red
tight apia red 200000 send red
list red
do manono read red
""")
isles("s5_clean", BROKEN + """copy red blue
do . clean red
cut red courier/manono.2.letter 100
write safotu ../s/red/courier/safotu.4.part half
write safotu ../s/red/courier/homework.txt mine
copy red old
do . clean red
list red
do . clean red
""")
# ---- s6 ----
wr("check_inputs/given/pass/good.txt", "le pe'a ma le ulu 1962\n")
wr("check_inputs/given/pass/bad.txt", "le pe'a ma le ulu 1963\n")
wr("check_inputs/given/pass/each.txt", "manono seven canoes\nsafotu the bus is late\n")
wr("check_inputs/given/pass/manono.txt", "seven canoes\n")
wr("check_inputs/given/pass/safotu.txt", "the bus is late\nsecond line\n")
EXAM = THREE + """lessons apia
git apia checkout -q -b exam-june
write apia exam/june.md Question 7: why does the laumei come back?\\n
commit apia June
bulk apia exam/map.png 4000
commit apia The map of the exam
git apia checkout -q main
stick red
stick blue
"""
isles("s6_sealed", EXAM + """do apia seal exam-june --password %/pass/good.txt
do apia send red
secret red why does the laumei
secret red The map of the exam
do manono read red
refs manono
do manono unseal exam-june --password %/pass/bad.txt
refs manono refs/remotes
do manono unseal exam-june --password %/pass/good.txt
refs manono refs/remotes
files manono apia/exam-june
healthy manono
do manono unseal exam-july --password %/pass/good.txt
""")
isles("s6_passed_on", EXAM + """do apia seal exam-june --password %/pass/good.txt
quietly do apia send red
quietly do manono read red
quietly do manono unseal exam-june --password %/pass/good.txt
do manono send blue
secret blue why does the laumei
do safotu read blue
do safotu unseal exam-june --password %/pass/good.txt
refs safotu refs/remotes
do manono read red
refs manono refs/remotes
""")
isles("s6_changed", EXAM + """do apia seal exam-june --password %/pass/good.txt
do apia send red
copy red blue
git apia checkout -q exam-june
write apia exam/june.md Question 7: why does the laumei come back to her beach?\\n
commit apia Better
do apia send red
list red
do apia seal exam-june --password %/pass/good.txt
do apia send red
do manono read red
do manono unseal exam-june --password %/pass/good.txt
refs manono refs/remotes
secret red her beach
say the same once more
do apia seal exam-june --password %/pass/good.txt
quietly do apia send blue
differ red blue exam-june
""")
isles("s6_each", EXAM + """do apia seal exam-june --for %/pass/each.txt
do apia send red
secret red why does the laumei
secret red seven canoes
do manono read red
do safotu read red
do manono unseal exam-june --password %/pass/safotu.txt
do manono unseal exam-june --password %/pass/manono.txt
do safotu unseal exam-june --password %/pass/safotu.txt
school salelologa Mele
do salelologa read red
do salelologa unseal exam-june --password %/pass/manono.txt
refs safotu refs/remotes
""")
isles("s6_publish", EXAM + """do apia seal exam-june --password %/pass/good.txt
quietly do apia send red
quietly do manono read red
do apia publish exam-june
do apia send red
do manono read red
refs manono refs/remotes
do safotu read red
do safotu unseal exam-june --password %/pass/good.txt
refs safotu refs/remotes
""")
# ---- s7 ----
ROOM = THREE + """lessons apia
bulk apia pictures/one.png 400000
commit apia Photos
stick red
stick blue
do apia send red
quietly do manono read red
quietly do manono join
quietly do manono send red
mark manono-march manono
quietly do apia read red
"""
isles("s7_missing", ROOM + """line apia sums/numbers.md 3 1  tasi (one)
commit apia tasi
do apia send red --to manono
size red apia manono-march
do manono read red
do manono join
write manono reading/boat.md The boat hoots.\\n
commit manono The boat
quietly do manono send red
mark manono-april manono
quietly do apia read red
quietly do apia join
bulk apia pictures/two.png 90000
commit apia More photos
do apia send red
size red apia manono-april
do manono read red
refs manono refs/remotes
healthy manono
""", ("size: within",))
isles("s7_not_joined", ROOM + """bulk apia pictures/two.png 90000
commit apia More photos
quietly do apia send red
quietly do manono read red
quietly do manono send red
mark manono-april manono
quietly do apia read red
line apia sums/numbers.md 3 1  tasi (one)
commit apia tasi
do apia send red
size red apia manono-april
do manono read red
do manono join
healthy manono
""", ("size: within",))
isles("s7_lost", ROOM + """bulk apia pictures/two.png 90000
commit apia More photos
do apia send blue --to manono
say the blue stick falls into the water
empty blue
line apia sums/numbers.md 3 1  tasi (one)
commit apia tasi
do apia send red --to manono
do manono read red
refs manono refs/remotes
healthy manono
size red apia manono-march
""", ("size: within",))
isles("s7_three_weeks", ROOM + """school salelologa Mele
quietly do salelologa read red
quietly do salelologa join
bulk salelologa pictures/ferry.png 200000
commit salelologa The ferry
quietly do salelologa send blue
quietly do manono read blue
quietly do manono join
mark manono-may manono
quietly do manono send blue
quietly do salelologa read blue
quietly do salelologa join
quietly do salelologa send old
say Apia hears of Manono from Salelologa, three weeks later
now 2026-03-24 09:00
do apia read old
quietly do apia join
line apia sums/numbers.md 3 1  tasi (one)
commit apia tasi
do apia send red --to manono
size red apia manono-may
do manono read red
healthy manono
""".replace("quietly do salelologa send old", "stick old\nquietly do salelologa send old"), ("size: within",))
isles("s7_for_all", ROOM + """quietly do safotu read red
quietly do safotu join
mark safotu-march safotu
quietly do safotu send blue
bulk manono pictures/canoe.png 120000
commit manono The canoe
quietly do manono send blue
mark manono-april manono
quietly do apia read blue
quietly do apia join
line apia sums/numbers.md 3 1  tasi (one)
commit apia tasi
do apia send red
size red apia manono-april safotu-march
do safotu read red
do manono read red
do apia send blue --to manono
size blue apia manono-april
""", ("size: within",))
isles("s7_new_school", ROOM + """line apia sums/numbers.md 3 1  tasi (one)
commit apia tasi
do apia send red --to manono
empty blue
copy red blue
do safotu read blue
refs safotu
do safotu send blue
do apia read blue
do apia send blue
do safotu read blue
refs safotu refs/remotes
do apia send blue --to manono
do apia send red --whole
do . open red falealupo --as falealupo
git . clone -q courier::@red copy
""")
isles("s7_wild", wild("thin", 5, 90), ("main: the same everywhere", "all there"))
isles("s7_pulled", ROOM + "line apia sums/numbers.md 3 1  tasi (one)\ncommit apia tasi\npulls apia manono red send red --to manono\n", fine)
isles("s7_who", ROOM + """line apia sums/numbers.md 3 1  tasi (one)
commit apia tasi
do apia who
quietly do safotu read red
quietly do safotu send blue
quietly do apia read blue
quietly do safotu join
do apia who
quietly do manono read red
do manono who
quietly do manono join
do manono send red
do apia read red
do apia who
""")
isles("s7_forget", ROOM + """school falealupo Sina
quietly do falealupo read red
quietly do falealupo send blue
mark falealupo-january falealupo
quietly do apia read blue
quietly do apia send red
quietly do manono read red
do apia forget falealupo
do apia who
refs apia refs/remotes
do apia forget falealupo
do apia send red
do manono read red
do manono who
do manono send blue
words blue gone
do apia read blue
do apia who
say after the cyclone
quietly do falealupo send red
do apia read red
do apia who
""")
# ---- s8 ----
isles("s8_no_names", THREE + """lessons apia
stick red
do apia visit red
do manono visit red
do . look red
list red
words red by from news
write safotu ../s/red/courier/visits.txt 2026-03-02 14:05 manono Losa Ah Kuoi\\n2026-03-02 15:00 apia Pita Fonoti\\n
do . look red
do manono send red
list red
secret red Losa
""")
isles("s8_old_names", """school apia Pita Fonoti
school salelologa Mele
stick red sticks/blue-drawer
list red
do . look red
do salelologa read red
refs salelologa
do salelologa send red
words red by
secret red Ah Kuoi
list red
""".replace("secret red Ah Kuoi\n", ""))
isles("s8_wash", """school apia Pita Fonoti
school salelologa Mele
stick red sticks/blue-drawer
stick blue sticks/old5
stick none
do . wash red blue none
list red
words red by has needs news
words blue by has needs news
letters red
do . wash red blue
do salelologa read red
refs salelologa
healthy salelologa
""".replace("stick blue sticks/old5", "stick blue sticks/broken"))
isles("s8_ways", THREE + """lessons apia
stick red
stick blue
do apia send red
do . look red --ways
do manono read red
do manono send red
do manono send red
do safotu read red
do safotu send red
do apia read red
do apia send blue
do . look red --ways
do . look blue --ways
""")
# ---- s9 ----
OLD = """school apia Pita Fonoti
school salelologa Mele
stick red sticks/{0}
list red
do . look red
do salelologa read red
refs salelologa
do salelologa join
files salelologa
do salelologa send red
letters red
words red speaks sum repository
healthy salelologa
"""
for k in (1, 3, 5, 7):
    isles(f"s9_old{k}", OLD.format(f"old{k}"))
isles("s9_both_kinds", THREE + """lessons apia
stick red
stick blue
do apia send red
letters red
do manono read red
do manono send red
do apia read red
say everybody speaks 2 here
do apia send red
letters red
say Apolima has the old program, and nobody has heard of it yet
stick old sticks/apolima
do apia read old
do apia send old
do apia send red
letters old
letters red
words red speaks
oldread safotu old
do apia send blue --to manono
list blue
do manono read red
do manono send red
list red
oldread safotu red
""", ("apia 3: fine", "apia 4: fine", "manono 2: fine"))
isles("s9_speaks_by_news", THREE + """lessons apia
stick red
stick blue
do manono send red
do safotu read red
do safotu send blue --whole
do apia read blue
do apia send red
letters red
do apia send blue --to manono,safotu
letters blue
""".replace("do manono send red", "write manono a.md a\\n\ncommit manono a\ndo manono send red", 1))
isles("s9_songs", THREE + """lessons apia
git manono config courier.repository songs
write manono songs/boat.md The boat hoots.\\n
commit manono A song
git safotu config courier.repository songs
stick red
do apia send red
do manono send red
list red
do safotu read red
refs safotu
do safotu join
do safotu send red
do manono read red
do apia read red
list red
do manono look red
do apia look red
""")
isles("s9_pulled", """school manono Losa
school apia Pita Fonoti
school safotu Ioane
lessons manono
stick red sticks/apolima
quietly do manono read red
quietly do manono send red
write manono b.md b\\n
commit manono b
pulls manono safotu red send red
""", fine)
isles("s9_all", THREE + """lessons apia
git manono config courier.repository songs
write manono songs/boat.md The boat hoots.\\n
commit manono A song
git safotu config courier.repository posters
write safotu water.md Boil the water.\\n
commit safotu Water
stick red
do manono send red
do . look red
do apia send red
do safotu send red
do . look red
do apia look red
do apia look red --all
cut red courier/songs/manono.1.letter 60
do . clean red
do . look red
""")
isles("s9_tomorrow", THREE + """lessons apia
stick red sticks/tomorrow
list red
do apia read red
refs apia refs/remotes
do . look red
do apia send red
do . clean red
list red
""")


def given(name, stage, script, *after):
    """a stick as the program of that session leaves it"""
    wr(f"{TMP}/{name}.isles", script)
    play(f"{TMP}/{name}.isles", stage, f"{TMP}/{name}")
    d = f"check_inputs/given/sticks/{name}"
    shutil.copytree(f"{TMP}/{name}/s/red", d)


SOME = THREE + """lessons apia
stick red
stick blue
now 2026-02-03 09:15
quietly do apia send red
"""
MORE = """quietly do manono read red
quietly do manono join
write manono reading/boat.md The boat hoots.\\n
commit manono The boat
git manono tag boat
now 2026-02-10 16:40
quietly do manono send red
quietly do safotu read red
quietly do safotu join
line safotu science/wind.md 5 1. Where does it come from today? Look at the palms.
commit safotu Look at the palms
now 2026-02-17 12:10
"""
given("old1", 1, SOME + "write manono reading/boat.md The boat hoots.\\n\ncommit manono The boat\nnow 2026-02-10 16:40\nquietly do manono send red\n")
given("old3", 3, SOME + MORE + "quietly do safotu visit red\n")
given("old5", 5, SOME + MORE + "quietly do safotu visit red\n")
given("old7", 7, SOME + MORE + "quietly do safotu visit red\nquietly do apia read red\nquietly do apia join\n" + "".join(f"quietly do {s} send red --whole\n" for s in ("apia", "manono", "safotu")))
given("blue-drawer", 7, SOME + "".join(f"now 2026-0{3 + i // 4}-{10 + i:02d} 07:5{i % 10}\nquietly do {s} visit red\n" for i, s in enumerate(["manono", "safotu", "apia", "manono", "safotu", "safotu", "apia", "manono"])) + "".join(f"quietly do {s} send red --whole\n" for s in ("manono", "safotu", "apia")))
given("apolima", 5, """school apolima Tavita
stick red
now 2001-01-01 00:07
write apolima reading/passage.md The passage in the reef.\\n
commit apolima The passage
quietly do apolima send red
""")
given("broken", 5, SOME + MORE + "quietly do safotu send red\n")
b = "check_inputs/given/sticks/broken/courier/manono.1.letter"
raw = open(b, "rb").read()
open(b, "wb").write(raw[:len(raw) // 2])
shutil.copytree("check_inputs/given/sticks/old5", "check_inputs/given/sticks/tomorrow")
t = "check_inputs/given/sticks/tomorrow/courier/"
wr(t + "manono.9.letter", "courier letter 3\nthis is how we do it in 2031\n")
wr(t + "lessons/salelologa.2.letter", "courier letter 3\n")
shutil.copytree("check_inputs/given/sticks/blue-drawer", "samples/sticks/from-the-drawer")
shutil.copytree("check_inputs/given/sticks/old7", "samples/sticks/february")
shutil.copytree("check_inputs/given/sticks/broken", "samples/sticks/manono-wharf")
os.remove("samples/sticks/manono-wharf/courier/manono.1.letter")
open("samples/sticks/manono-wharf/courier/manono.8.letter", "wb").close()

with ThreadPoolExecutor(6) as ex:
    wrong = 0
    for x in ex.map(lambda t: attempt(t), TODO):
        print(x, flush=True)
        wrong += x.startswith("WRONG")
assert not wrong

# ---- s10: the ferry ----
shutil.copyfile("samples/notes/ferry.txt", "check_inputs/plans/ferry.txt")


def timetable(seed):
    R = random.Random(seed)
    towns = ["apia", "salelologa", "manono", "apolima", "safotu", "falealupo", "asau", "lotofaga"][:R.choice([5, 7, 8])]
    o = ["# " + seed]
    names = ["ferry", "bus", "Sefo", "canoe", "Mele", "truck", "evening"]
    D = REF.DAYS
    for _ in range(R.randrange(8, 17)):
        a, b = R.sample(towns, 2)
        days = R.choice([lambda: ",".join(sorted(R.sample(D, R.choice([1, 1, 2, 3])), key=D.index)), lambda: "Mon-Sat", lambda: "Sat-Mon", lambda: "Mon-Fri"])()
        x = R.randrange(0, 24 * 4) * 15
        y = (x + R.choice([10, 45, 95, 300, 600])) % 1440
        o.append(f"trip {R.choice(names):<8} {a:<12}{b:<12}{days:<12}{x // 60:02d}:{x % 60:02d}  {y // 60:02d}:{y % 60:02d}")
    for _ in range(R.randrange(5)):
        o.append(f"no {datetime(2026, 5, 25) + timedelta(R.randrange(25)):%Y-%m-%d} {R.choice(['cyclone', 'White Sunday', 'ferry', 'bus', ''])}".rstrip())
    return "\n".join(o) + "\n"


def slow_at(f, src, t0, days=60):
    """minute of arrival only: who has it, trip by trip in the order of arrival and leaving, until nothing changes"""
    rs = REF.runs(REF.timetable(f), t0, t0 + timedelta(days))
    have = {src: t0}
    for _ in range(len(rs)):
        n = dict(have)
        for go, come, _, _, a, b in rs:
            if a in n and n[a] <= go and come <= t0 + timedelta(days) and (b not in n or come < n[b]):
                n[b] = come
        if n == have:
            break
        have = n
    return have


def plans(name, f, *a):
    out = "".join(x + "\n" for x in REF.plan([f, *a]))
    wr(f"truth/{name}.txt", out)
    return out


for seed in ("may", "june", "july"):
    wr(f"check_inputs/plans/{seed}.txt", timetable(seed))
F = lambda t: t.strftime("%Y-%m-%d %H:%M")
for seed, src, at, by in (("ferry", "apia", "2026-06-01 07:00", "2026-06-15 07:30"), ("may", "apia", "2026-06-03 11:11", "2026-06-20 12:00"), ("june", "manono", "2026-05-29 23:50", "2026-06-12 06:00"), ("july", "salelologa", "2026-06-05 08:00", "2026-06-08 08:00")):
    f = f"check_inputs/plans/{seed}.txt"
    towns = REF.timetable(f)[3]
    t0, t1 = datetime.strptime(at, "%Y-%m-%d %H:%M"), datetime.strptime(by, "%Y-%m-%d %H:%M")
    x = plans(f"s10_{seed}_at", f, "--from", src, "--at", at)
    slow = slow_at(f, src, t0)
    assert {l.split()[0]: " ".join(l.split()[1:3]) if "never" not in l else None for l in x.splitlines()} == {t: F(slow[t]) if t in slow else None for t in towns}, (seed, x, slow)
    x = plans(f"s10_{seed}_known", f, "--from", src, "--at", at, "--known")
    for l in x.splitlines()[1:]:
        if "known" in l:
            back = slow_at(f, l.split()[0], slow[l.split()[0]]).get(src)
            assert l.endswith("known " + (F(back) if back else "never")), l
    x = plans(f"s10_{seed}_by", f, "--from", src, "--by", by)
    moments = sorted({r[0] for r in REF.runs(REF.timetable(f), t1 - timedelta(60), t1) if r[4] == src}, reverse=True)
    for l in x.split("\n\n")[0].splitlines():
        t = l.split()[0]
        if t != src:
            m = next((m for m in moments if slow_at(f, src, m).get(t, t1 + timedelta(1)) <= t1), None)
            assert " ".join(l.split()[1:3]) == F(m) if m else l.endswith("never"), (seed, l, m)
    print("plan", seed, "agrees with the slow search")
shutil.rmtree(TMP)
