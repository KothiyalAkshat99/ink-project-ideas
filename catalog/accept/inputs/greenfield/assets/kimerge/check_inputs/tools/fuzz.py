"""Files somebody had a text editor on. fuzz.py KIMERGE BASE OURS THEIRS SEED COUNT: a broken one is refused and nothing happens; one that is not broken is merged right."""
import os
import random
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import km  # noqa: E402
from kc import Bad  # noqa: E402

exe, *files = sys.argv[1:5]
seed, count = map(int, sys.argv[5:7])
T = [open(p, encoding="utf-8").read() for p in files]
R = random.Random(seed)
KM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "km.py")


def hurt(s):
    k = R.randrange(9)
    L = s.split("\n")
    i = R.randrange(3, len(L) - 1)
    if k == 0:
        return s[:R.randrange(200, len(s))]
    if k == 1:
        a = R.randrange(200, len(s) - 30)
        return s[:a] + s[a + R.randrange(1, 30):]
    if k == 2:
        del L[i]
    elif k == 3:
        L.insert(i, L[i])
    elif k == 4:
        j = R.randrange(3, len(L) - 1)
        L[i], L[j] = L[j], L[i]
    elif k == 5:
        m = R.choice(list(re.finditer(r"\(net (\d+)", s)))
        return s[:m.start(1)] + str(R.randrange(30)) + s[m.end(1):]
    elif k == 6:
        m = R.choice(list(re.finditer(r"\((?:at|start|end) ([-\d.]+)", s)))
        return s[:m.start(1)] + R.choice(["nan", "1e999", "12mm", "-5", "99999", "71.5", ""]) + s[m.end(1):]
    elif k == 7:
        m = R.choice(list(re.finditer(r"tstamp ([0-9a-f-]+)", s)))
        o = R.choice(list(re.finditer(r"tstamp ([0-9a-f-]+)", s)))
        return s[:m.start(1)] + o[1] + s[m.end(1):]
    else:
        a = R.randrange(200, len(s))
        return s[:a] + R.choice(['"', "(", ")", "\\", "x", " "]) + s[a:]
    return "\n".join(L)


def usable(s):
    try:
        d = km.Doc(s)
        km.strict(s, d)
        d.pre = ""
        return d
    except (Bad, RecursionError):
        return None


bad = broken = 0
for n in range(count):
    which = R.randrange(3)
    s = list(T)
    s[which] = hurt(T[which])
    if km.loose_place(s[which]):
        continue
    with tempfile.TemporaryDirectory() as d:
        p = [os.path.join(d, x) for x in ("base.kicad_pcb", "ours.kicad_pcb", "theirs.kicad_pcb")]
        for x, t in zip(p, s):
            open(x, "w", encoding="utf-8", newline="").write(t)
        r = subprocess.run([exe, "merge", *p, "board.kicad_pcb"], cwd=d, capture_output=True, text=True, errors="replace")
        got = open(p[1], encoding="utf-8", errors="replace").read()
        D = [usable(t) for t in s]
        say = None
        if None in D:
            broken += 1
            if r.returncode != 2:
                say = f"a broken file, exit {r.returncode}"
            elif got != s[1] or os.path.exists(p[1] + ".conflicts"):
                say = "a broken file, and something was written"
            elif len(r.stderr.strip().split("\n")) != 1:
                say = "a broken file, and not one line about it"
        else:
            m = km.Merge(*D)
            km.renumber(m)
            if r.returncode != (1 if m.conf else 0):
                say = f"not broken, exit {r.returncode} instead of {1 if m.conf else 0}"
            else:
                say = km.same(got, m.out.text())
                c = p[1] + ".conflicts"
                if not say and m.conf and (not os.path.exists(c) or len(km.blocks(open(c, encoding="utf-8").read())) != len(m.conf)):
                    say = "the conflicts are not all there"
        if say:
            bad += 1
            if bad < 4:
                print(f"{n} ({['BASE', 'OURS', 'THEIRS'][which]}): {say}")
print(f"bad={bad} broken={'many' if broken > count / 4 else 'few'}")
