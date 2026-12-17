#!/usr/bin/env python3
"""Boards, schematics, what two people did with them, broken files and truth for kimerge. Seeded; standard library only.
  python3 -I gen/gen.py        (from assets/kimerge/)
Docs, notes and check_inputs/tools are hand-written."""
import copy
import os
import random
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(A, "check_inputs", "tools")]
os.chdir(A)
import boards as B  # noqa: E402
import km  # noqa: E402

TMP = os.path.join(A, "truth", "tmp")
GEN = os.path.join(A, "gen", "kimerge.py")
for d in ("truth", "samples/boards", "check_inputs/b", "check_inputs/broken", "check_inputs/open"):
    shutil.rmtree(d, ignore_errors=True)
os.makedirs(TMP)


def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="").write(s)


def rd(p):
    return open(p, encoding="utf-8").read()


def cli(*a, stage=10, cwd=A, ok=(0, 1), **env):
    r = subprocess.run([sys.executable, "-B", GEN, *map(str, a)], capture_output=True, text=True, cwd=cwd, env={**os.environ, "REF_STAGE": str(stage), **env})
    if r.returncode not in ok or "Traceback" in r.stderr:
        raise SystemExit(f"{a}: {r.returncode} {r.stderr[-900:]}")
    return r


class Proj:
    """a board and its schematic"""

    def __init__(p, b, seed):
        p.b, p.s = b, B.Sheet(b, seed)

    def copy(p):
        return copy.deepcopy(p)

    def write(p, stem, sch=True):
        wr(stem + ".kicad_pcb", p.b.text())
        if sch:
            wr(stem + ".kicad_sch", p.s.text())


sun = Proj(B.sunbox(), "sunbox")


def add(p, who, ref, val, shape, x, y, a, nets, **k):
    u, p.b.u = p.b.u, B.Uid(f"{who} {ref} {x}")
    p.b.part(ref, val, shape, x, y, a, nets, **k)
    p.b.u = u


def track(p, who, net, *pts, **k):
    u, p.b.u = p.b.u, B.Uid(f"{who} {net} {pts}")
    p.b.net(net)
    p.b.track(net, *pts, **k)
    p.b.u = u


def via(p, who, net, x, y):
    u, p.b.u = p.b.u, B.Uid(f"{who} via {net} {x} {y}")
    p.b.via(net, x, y)
    p.b.u = u


V = lambda p, r, **k: B.part(p.b, r).update(k)


# ---- some answers go through the same actions as in the checks ----
wr(os.path.join(TMP, "proj/target/release/kimerge"), f'#!/bin/sh\nexec "{sys.executable}" -B "{GEN}" "$@"\n')
os.chmod(os.path.join(TMP, "proj/target/release/kimerge"), 0o755)


class Ctx:
    def __init__(c, name):
        c.out, c.src = os.path.join(TMP, name), os.path.join(TMP, "proj")
        os.makedirs(c.out)

    def run(c, cmd, cwd=None, env=None, **k):
        r = subprocess.run(cmd, cwd=cwd or A, env={**os.environ, **(env or {})}, capture_output=True, text=True)
        assert "Traceback" not in r.stderr, r.stderr
        return {"rc": r.returncode, "out": r.stdout, "err": r.stderr}


ACT = {}
exec(open("../../checks/kimerge/reference_adapter.py", encoding="utf-8").read(), ACT)
T_ = os.path.join(A, "check_inputs", "tools")


def act(name, what, *a, stage=10, **k):
    os.environ["REF_STAGE"] = str(stage)
    r = ACT["act_" + what](Ctx("a_" + name), *a, **k)["result"]
    os.environ["REF_STAGE"] = "10"
    return t(name, r)


# ---- triples ----
def nets(base):
    """both add a net: number 23 twice"""
    o, t = base.copy(), base.copy()
    add(o, "seun", "J5", "FAN", "J2", 150, 76, 180, ["FAN+", "GND"])
    add(o, "seun", "R20", "100", "R", 140, 78, 0, ["LOADEN", "FAN+"])
    track(o, "seun", "FAN+", ("R20", "2"), (145, 78), (145, 76), ("J5", "1"), w=.5)
    add(t, "halima", "J6", "DOOR", "J2", 70, 106, 0, ["DOOR", "GND"])
    add(t, "halima", "R30", "10k", "R", 80, 108, 90, ["VCC", "DOOR"])
    track(t, "halima", "DOOR", ("J6", "1"), (80, 106), ("R30", "2"))
    track(t, "halima", "DOOR", (80, 106), (112, 106), w=.3)
    via(t, "halima", "GND", 76, 112)
    V(t, "C5", val="2.2u")
    return base, o, t


def renamed(base):
    """one renames N$1, the other one lays a track on it and puts a part there"""
    o, t = base.copy(), base.copy()
    B.rename_net(o.b, "N$1", "VIN")
    V(o, "R4", val="47")
    add(t, "halima", "C30", "100n", "C", 72, 72, 90, ["N$1", "GND"])
    track(t, "halima", "N$1", ("C1", "1"), (70, 68), ("C30", "2"), w=1.5)
    B.rename_net(t.b, "N$6", "LEDG")
    B.drop(t.b, "TH1")
    t.b.rest = [r for r in t.b.rest if r[1] != "NTC"]
    return base, o, t


def week(base):
    """everything that can be merged without asking"""
    o, t = base.copy(), base.copy()
    B.move(o.b, "R5", 2.54, -1.27)
    V(o, "R1", val="12k")
    V(o, "U3", shape="U8", val="INA180A2")
    B.widen(o.b, "VBAT", 1.2)
    B.drop(o.b, "C4")
    o.b.rev = "4"
    V(o, "J3", x=158, y=62, a=180)
    V(t, "R5", val="4.7k")
    B.move(t.b, "R1", 0, 3)
    V(t, "U3", ry=3.5)
    V(t, "J3", val="COOLER")
    V(t, "C3", a=180)
    B.part(t.b, "U1")["nets"][11] = "SPARE"
    t.b.net("SPARE")
    t.b.title = "sunbox 12"
    t.b.rest = [r for r in t.b.rest if r[1] != "SHUNT-"]
    track(t, "halima", "SHUNT-", ("R3", "1"), (148, 62.95), ("Q2", "3"), w=2)
    return base, o, t


def quarrel(base):
    """they did not talk"""
    o, t = base.copy(), base.copy()
    V(o, "R3", val="5m 1W")
    V(t, "R3", val="20m 1W")
    B.move(o.b, "R5", 0, 3)
    B.move(t.b, "R5", 5, 0)
    B.drop(o.b, "D4")
    V(t, "D4", val="amber")
    V(o, "C2", val="1000u 16V", x=110)
    B.drop(t.b, "C2")
    o.b.rev, t.b.rev = "4", "3b"
    B.widen(o.b, "PV+", 2)
    B.widen(t.b, "PV+", 2.5)
    B.rename_net(o.b, "N$1", "VIN")
    B.rename_net(t.b, "N$1", "PVIN")
    track(t, "halima", "PVIN", (76, 50), (76, 46), (90, 46), w=1)
    V(t, "R6", val="680")
    B.move(o.b, "R6", 1, 1)
    return base, o, t


def same9(base):
    """two R21, two C20, and both gave something else a name that is taken"""
    o, t = base.copy(), base.copy()
    add(o, "seun", "R9", "22k", "R", 146, 80, 0, ["VCC", "SDA"])
    add(o, "seun", "R10", "22k", "R", 146, 84, 0, ["VCC", "SCL"])
    add(o, "seun", "C6", "100n", "C", 134, 74, 0, ["VCC", "GND"])
    add(t, "halima", "R9", "0R", "R", 88, 100, 0, ["VBAT", "AUX"])
    add(t, "halima", "R11", "1k", "R", 94, 100, 0, ["AUX", "GND"])
    add(t, "halima", "C6", "10u", "C", 100, 104, 0, ["AUX", "GND"])
    add(t, "halima", "C7", "10u", "C", 104, 104, 0, ["AUX", "GND"])
    for p, r in ((o, o.s), (t, t.s)):
        for i, q in enumerate(p.b.parts[28:]):
            r.where[q["id"]] = (60 + 25.4 * i + (12.7 if p is t else 0), 200 if p is t else 180, 0)
    return base, o, t


VAL = ["1k", "2.2k", "4.7k", "10k", "22k", "100n", "1u", "10u", "BC847", "LM358", "red", "470u 35V"]


def wild(base, seed, n=16, close=.5, old=("N$1", "N$1", "SW"), wide=("VBAT", "PV+", "VCC", "TX")):
    """two weeks in which each did what they liked"""
    out = [base]
    pool = random.Random(f"pool {seed}").sample([p["ref"] for p in base.b.parts], 9)
    for who, refs, names in (("seun", range(20, 40) if n < 60 else range(2000, 2040), ("VIN", "ALERT", "S1")), ("halima", range(40, 60) if n < 60 else range(2040, 2090), ("PWR", "HEAT", "H1"))):
        p, r = base.copy(), random.Random(f"{who} {seed}")
        refs = iter(refs)
        for _ in range(n):
            have = [x["ref"] for x in p.b.parts]
            c = [x for x in pool if x in have]
            x = r.choice(c) if c and r.random() < close else r.choice(have)
            k = r.randrange(10)
            if k in (0, 1):
                V(p, x, val=r.choice(VAL))
            elif k in (2, 3):
                B.move(p.b, x, r.choice([-2.54, 1.27, 2.54, 5]), r.choice([0, 0, 1.27, -2.54]))
            elif k == 4:
                V(p, x, a=(B.part(p.b, x)["a"] + r.choice([90, 180, 270])) % 360)
            elif k == 5:
                B.drop(p.b, x)
            elif k == 6:
                m = r.choice(names[1:])
                add(p, f"{who}{seed}", f"{r.choice('RC')}{next(refs)}", r.choice(VAL), "R", r.randrange(60, 160), r.randrange(45, 115), 0, [m, r.choice(p.b.nets[1:])])
                track(p, f"{who}{seed}", m, (r.randrange(60, 160), 50), (r.randrange(60, 160), 60))
            elif k == 7:
                B.widen(p.b, r.choice(wide), r.choice([.4, .6, 1]))
            elif k == 8 and r.random() < .6 and names[0] not in p.b.nets:
                B.rename_net(p.b, r.choice(old), names[0])
            else:
                p.b.rest.pop(r.randrange(len(p.b.rest)))
        out.append(p)
    return out


def three(stem, t, sch=False):
    for n, p in zip(("base", "ours", "theirs"), t):
        p.write(f"{stem}/{n}", sch)


# ---- answers ----
def merged(stem, ext="kicad_pcb", stage=10, takes=None, rules=None):
    """as the action prints it: exit code, stderr, the conflicts, what is in the board, and the other way round"""
    d = os.path.join(TMP, "m")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    for x in ("base", "ours", "theirs"):
        shutil.copyfile(f"{stem}/{x}.{ext}", f"{d}/{x}.{ext}")
    if rules:
        shutil.copyfile(rules, f"{d}/kimerge.rules")
    r = cli("merge", *(f"{x}.{ext}" for x in ("base", "ours", "theirs")), f"board.{ext}", stage=stage, cwd=d)
    cf = f"{d}/ours.{ext}.conflicts"
    c = rd(cf) if os.path.exists(cf) else ""
    if takes is None:
        return f"exit {r.returncode}\n{r.stderr}{km.confs(c)}" + km.dump(rd(f"{d}/ours.{ext}"))
    if takes == "keep":
        return r, d
    i = iter(takes * 99)
    W = {"o": "ours", "t": "theirs", "b": "base"}
    wr(cf, re.sub(r"^take$", lambda m: "take " + W[next(i)], c, flags=re.M))
    cli("settle", f"ours.{ext}", stage=stage, cwd=d, ok=(0,))
    return km.dump(rd(f"{d}/ours.{ext}"))


def t(name, s):
    wr(f"truth/{name}.txt", s)
    return s


BI = "check_inputs/b"
# s1, s2
sun.write("samples/boards/sunbox")
small = Proj(B.Board("blink", "blink"), "blink")
small.b.edge = [small.b.u() for _ in range(6)]
small.b.rev = "0.1"
for a in (("J1", "5V", "J2", 60, 50, 90, ["5V", "GND"]), ("R10", "330", "R6", 72.5, 51.25, 45, ["5V", "A"]), ("R2", "1k", "R", 80, 60.125, 270, ["A", "B"]), ("D1", "blue \\\"HB\\\"", "LED", 92, 60, 0, ["GND", "B"]), ("Q1", "BC817", "Q", 100, 70, 180, ["B", "GND", "C"])):
    small.b.part(*a)
small.b.part("C1", "10n", "C", 110, 70, 90, ["C", "GND"], "B.Cu")
small.b.net("UNUSED")
small.b.track("5V", ("J1", "1"), (66, 50), (66, 52.5), ("R10", "1"), w=.5)
small.b.track("B", ("R2", "1"), (80, 64), (91, 64), ("D1", "2"))
small.b.via("B", 99, 64)
small.b.via("B", 91, 64)
small.b.track("B", (91, 64), (99, 64), layer="B.Cu")
small.b.track("B", (99, 64), ("Q1", "1"), w=.4)
small.write(f"{BI}/blink")
for n, f in (("sunbox", "samples/boards/sunbox"), ("blink", f"{BI}/blink")):
    t(f"s1_{n}", cli("show", f + ".kicad_pcb", stage=1).stdout)
    t(f"s1_{n}_nets", cli("show", f + ".kicad_pcb", "--nets", stage=1).stdout)
    t(f"s1_{n}_sch", cli("show", f + ".kicad_sch", stage=1).stdout)
    t(f"s1_{n}_map", cli("show", f + ".kicad_pcb", "--map", stage=1).stdout)

# Halima's power stage: another order of nets, other parts and places
hal = Proj(B.Board("halima", "sunbox"), "halima")
hal.b.__dict__.update(copy.deepcopy(sun.b.__dict__))
hal.b.nets = ["", "GND", "SW", "GATE", "BOOT", *[n for n in sun.b.nets if n not in ("", "GND", "SW", "GATE")][::-1]]
V(hal, "Q1", val="SiR626", x=82, y=51)
V(hal, "L1", val="33u 8A", x=97, y=52)
V(hal, "D2", val="SS84", x=87, y=62)
hal.b.rest = [r for r in hal.b.rest if r[1] not in ("SW", "N$1", "GATE")]
add(hal, "halima", "C9", "100n 50V", "C", 90, 44, 0, ["BOOT", "SW"])
add(hal, "halima", "R12", "4.7", "R", 78, 60, 0, ["GATE", "BOOT"])
track(hal, "halima", "SW", ("Q1", "3"), (86, 51), (92, 52), ("L1", "1"), w=2)
track(hal, "halima", "SW", (86, 51), (87, 56), ("D2", "2"), w=2)
track(hal, "halima", "SW", (90.95, 44), (92, 46), (92, 52), w=.5)
track(hal, "halima", "BOOT", ("C9", "1"), (74, 44), (74, 56), w=.3)
via(hal, "halima", "BOOT", 74, 56)
track(hal, "halima", "BOOT", (74, 56), (84, 64), w=.3, layer="B.Cu")
via(hal, "halima", "BOOT", 84, 64)
track(hal, "halima", "BOOT", (84, 64), ("R12", "2"), w=.3)
track(hal, "halima", "GATE", ("Q1", "1"), ("R12", "1"))
track(hal, "halima", "GATE", ("R12", "1"), (77.0875, 81), ("U1", "6"))
hal.write("samples/boards/halima-power", False)
H, M = "samples/boards/halima-power.kicad_pcb", "samples/boards/sunbox.kicad_pcb"


def taken(name, frm, mine, *a):
    o = os.path.join(TMP, "o.kicad_pcb")
    cli("take", frm, *a, "--into", mine, "--out", o, stage=2, ok=(0,))
    refs = a[a.index("--parts") + 1]
    if "--as" in a:
        s = km.copies(rd(frm), rd(mine), rd(o), refs.split(","), a[a.index("--as") + 1].split(",")) + "\n"
    else:
        s = km.kept(rd(mine), rd(o), refs.split(",")) + "\n" + km.dump(rd(o))
    return t(name, s)


taken("s2_one", H, M, "--parts", "C9")
taken("s2_power", H, M, "--parts", "Q1,L1,D2,C9,R12")
taken("s2_tracks", H, M, "--parts", "C9,R12", "--tracks")
taken("s2_stage", H, M, "--parts", "Q1,L1,D2,C9,R12", "--tracks")
act("s2_blink", "take", os.path.join(A, BI, "blink.kicad_pcb"), "Q1,C1", os.path.join(A, M), "--tracks --as Q20,C20", T_)
act("s2_there", "take", os.path.join(A, H), "Q1,L1,D2,C9,R12", os.path.join(A, M), "--tracks --at 120,100 --as Q11,L11,D12,C19,R22", T_)

# s3
T3 = {"nets": nets(sun), "renamed": renamed(sun), "week": week(sun), "quarrel": quarrel(sun)}
for s in (1, 2, 3, 4, 5, 6):
    T3[f"wild{s}"] = wild(sun, s)
T3["wild7"] = wild(sun, 7, 55, .8)
three("samples/boards/monday", T3["nets"])
for n, x in T3.items():
    three(f"{BI}/{n}", x)
    t(f"s3_{n}", merged(f"{BI}/{n}"))
for n in ("quarrel", "wild2", "wild4"):
    t(f"s3_{n}_otb", merged(f"{BI}/{n}", takes="otb"))
    t(f"s3_{n}_t", merged(f"{BI}/{n}", takes="t"))
    t(f"s3_{n}_b", merged(f"{BI}/{n}", takes="b"))
for n in ("nets", "quarrel"):
    act(f"s3_git_{n}", "git", os.path.join(A, BI, n), "kicad_pcb", T_)

# s4
def sheets(x):
    """what they did on the schematic besides"""
    b, o, h = (p.copy() for p in x)
    V(o, "R3", val="5m 1W")
    h.s.where[B.part(h.b, "R3")["id"]] = (200.66, 99.06, 0)
    h.s.where[B.part(h.b, "Q2")["id"]] = (210.82, 60.96, 90)
    V(h, "Q2", val="AO3400")
    return b, o, h


T4 = {"sheet": sheets(T3["nets"]), "sheetq": T3["quarrel"], "two9": same9(sun)}
for n, x in T4.items():
    three(f"{BI}/{n}", x, True)
    t(f"s4_{n}", merged(f"{BI}/{n}", "kicad_sch", 5))
t("s4_sheetq_settled", merged(f"{BI}/sheetq", "kicad_sch", 5, takes="to"))
three("samples/boards/tuesday", T4["two9"], True)
t("s4_two9_board", merged(f"{BI}/two9", "kicad_pcb", 5))
wr("check_inputs/rules/kimerge.rules", "# silk and places are Halima's\nprefer theirs at\nprefer theirs words   # texts\nprefer ours rev\nprefer theirs width\n")
t("s4_rules", merged(f"{BI}/quarrel", "kicad_pcb", 5, rules="check_inputs/rules/kimerge.rules"))
t("s4_rules_after", merged(f"{BI}/quarrel", "kicad_pcb", 10, rules="check_inputs/rules/kimerge.rules"))
t("s4_rules_clean", merged(f"{BI}/week", "kicad_pcb", 5, rules="check_inputs/rules/kimerge.rules"))

# s5
new = T3["week"][1].copy()
V(new, "R7", a=90)
V(new, "Q2", layer="B.Cu")
V(new, "D3", a=270, x=140.5)
V(new, "C1", ref="C11", val="470u 50V")
add(new, "seun", "C12", "100n", "C", 120, 80, 0, ["VCC", "GND"])
B.rename_net(new.b, "N$1", "VIN")
V(new, "U1", ry=-6)
track(new, "seun", "VIN", (76, 50), (76, 46), (90, 46), w=1)
via(new, "seun", "VIN", 90, 46)
B.part(new.b, "R8")["nets"] = ["GND", "NTC"]
new.write("samples/boards/rev4", False)
whole = sun.copy()
for p in whole.b.parts:
    p["x"], p["y"] = round(p["x"] + 10, 4), round(p["y"] - 2.5, 4)
whole.b.rest = [(r[0], r[1], *[(round(q[0] + 10, 4), round(q[1] - 2.5, 4)) if isinstance(q, tuple) else q for q in r[2:]]) for r in whole.b.rest]
V(whole, "R2", val="3.6k")
V(whole, "R8", a=180)
whole.write(f"{BI}/whole", False)
mess = sun.b.text()                                    # saved by somebody else: other numbers, other blanks, other order
x = sun.copy()
x.b.nets = [""] + sorted(x.b.nets[1:], reverse=True)
x.b.parts.reverse()
x.b.rest.reverse()
wr(f"{BI}/resaved.kicad_pcb", re.sub(r"\n +", "\n\t", x.b.text()).replace("(at 160 60 180)", "(at 160.000 60.0 180.00)").replace("(width 1.5)", "(width 1.500)"))
D5 = {"rev4": (M, "samples/boards/rev4.kicad_pcb"), "back": ("samples/boards/rev4.kicad_pcb", M), "whole": (M, f"{BI}/whole.kicad_pcb"), "resaved": (M, f"{BI}/resaved.kicad_pcb"), "power": (M, H),
      "week": (f"{BI}/week/ours.kicad_pcb", f"{BI}/week/theirs.kicad_pcb"), "wild1": (f"{BI}/wild1/base.kicad_pcb", f"{BI}/wild1/ours.kicad_pcb"), "wild3": (f"{BI}/wild3/ours.kicad_pcb", f"{BI}/wild3/theirs.kicad_pcb"), "wild5": (f"{BI}/wild5/base.kicad_pcb", f"{BI}/wild5/theirs.kicad_pcb")}
for n, (a, b) in D5.items():
    act(f"s5_{n}_parts", "diff", a, b, "parts")
    print("diff", n, t(f"s5_{n}", cli("diff", a, b).stdout))

# s6: what a rule decided in January
three("samples/boards/january", T3["quarrel"])
r, d = merged(f"{BI}/quarrel", "kicad_pcb", 5, takes="keep", rules="check_inputs/rules/kimerge.rules")
wr(f"{d}/ours.kicad_pcb.conflicts", re.sub(r"^take$", "take ours", rd(f"{d}/ours.kicad_pcb.conflicts"), flags=re.M))
cli("settle", "ours.kicad_pcb", stage=5, cwd=d, ok=(0,))
jan = rd(f"{d}/ours.kicad_pcb")
wr("samples/boards/january/merged.kicad_pcb", jan)
wr(f"{BI}/quarrel/other.kicad_pcb", re.sub(r'20m 1W', "10m 2W", jan.replace('(rev "4")', '(rev "5")')))
q3 = [f"{BI}/quarrel/{x}.kicad_pcb" for x in ("base", "ours", "theirs")]
F = lambda *x: [os.path.join(A, z) for z in x]
print(act("s6_january", "recheck", *F(*q3, "samples/boards/january/merged.kicad_pcb")))
act("s6_other", "recheck", *F(*q3, f"{BI}/quarrel/other.kicad_pcb"))
act("s6_wild2", "recheck", *F(*(f"{BI}/wild2/{x}.kicad_pcb" for x in ("base", "ours", "theirs", "base"))))
act("s6_clean", "recheck", *F(*(f"{BI}/nets/{x}.kicad_pcb" for x in ("base", "ours", "theirs", "ours"))))
for n, f in (("quarrel", "hw/sunbox.kicad_pcb"), ("wild2", "hw/old/charger v2.kicad_pcb"), ("wild4", "display.kicad_pcb")):
    r, d = merged(f"{BI}/{n}", takes="keep")
    wr(f"check_inputs/open/{f}", rd(f"{d}/ours.kicad_pcb"))
    c = rd(f"{d}/ours.kicad_pcb.conflicts")
    k = iter([" ours", "", " theirs", " both", " base", ""] * 20)
    wr(f"check_inputs/open/{f}.conflicts", re.sub(r"^take$", lambda m: "take" + (" ours" if n == "wild4" else next(k)), c, flags=re.M))
print(act("s6_pending", "pending", os.path.join(A, "check_inputs/open")))

# s7: the same boards from KiCad 8
import kimerge as K  # noqa: E402


def eight(text, salt):
    """as version 8 writes it: tabs, one bracket per line, ids for the new properties made up"""
    d = K.to8(km.Doc(text))
    r = random.Random(f"8 {salt}")

    def walk(n, depth, up):
        flat = not any(isinstance(x, km.Node) and x.items and any(isinstance(y, km.Node) for _, y in x.items) for _, x in n.items) and len(km.flat(n)) < 60
        if n.head == "property" and up == "footprint" and n.atoms()[0] not in ("Reference", "Value"):
            for k in n.kids("uuid"):
                k.items[1] = (" ", '"%s"' % B.Uid(r.random())())
        out = []
        for i, (w, x) in enumerate(n.items):
            if isinstance(x, km.Node):
                walk(x, depth + 1, n.head)
                out.append((" " if flat else "\n" + "\t" * (depth + 1), x))
            else:
                out.append(("" if i == 0 else " ", x))
        n.items, n.tail = out, "" if flat or not n.kids() else "\n" + "\t" * depth
    walk(d.root, 0, "")
    d.pre, d.post, d.at, d.netw = "", "\n", next(i for i, (_, x) in enumerate(d.root.items) if isinstance(x, km.Node) and x.head in ("footprint", "lib_symbols")), "\n\t"
    return d.text()


def up(stem, to, which, ext="kicad_pcb"):
    for x in ("base", "ours", "theirs"):
        s = rd(f"{stem}/{x}.{ext}")
        wr(f"{to}/{x}.{ext}", eight(s, f"{to} {x}") if x in which else s)


wr("samples/boards/friday8/sunbox.kicad_pcb", eight(sun.b.text(), "friday"))
wr("samples/boards/friday8/sunbox.kicad_sch", eight(sun.s.text(), "friday"))
wr(f"{BI}/sunbox8b.kicad_pcb", eight(sun.b.text(), "once more"))
for n, (src, which, ext) in {"v_nets": ("nets", ["theirs"], "kicad_pcb"), "v_renamed": ("renamed", ["ours"], "kicad_pcb"), "v_week": ("week", ["ours", "theirs"], "kicad_pcb"), "v_quarrel": ("quarrel", ["theirs"], "kicad_pcb"), "v_wild2": ("wild2", ["ours", "theirs"], "kicad_pcb"),
                            "v_wild5": ("wild5", ["base", "ours", "theirs"], "kicad_pcb"), "v_sheet": ("sheet", ["theirs"], "kicad_sch"), "v_two9": ("two9", ["ours"], "kicad_sch")}.items():
    up(f"{BI}/{src}", f"{BI}/{n}", which, ext)
    t(f"s7_{n}", merged(f"{BI}/{n}", ext))
t("s7_v_quarrel_t", merged(f"{BI}/v_quarrel", takes="t"))
t("s7_show", cli("show", "samples/boards/friday8/sunbox.kicad_pcb").stdout)
t("s7_show_sch", cli("show", "samples/boards/friday8/sunbox.kicad_sch").stdout)
t("s7_diff", cli("diff", M, "samples/boards/friday8/sunbox.kicad_pcb").stdout)
t("s7_diff2", cli("diff", "samples/boards/friday8/sunbox.kicad_pcb", f"{BI}/sunbox8b.kicad_pcb").stdout)
wr(f"{BI}/rev4_8.kicad_pcb", eight(rd("samples/boards/rev4.kicad_pcb"), "rev4").replace('"Datasheet" ""', '"Datasheet" "ds/ina180.pdf"', 1))
t("s7_diff3", cli("diff", M, f"{BI}/rev4_8.kicad_pcb").stdout)
assert rd("truth/s7_show.txt") == rd("truth/s1_sunbox.txt") and rd("truth/s7_diff.txt") == "no changes\n" == rd("truth/s7_diff2.txt")


def back(name, f):
    o = os.path.join(TMP, "b." + f.split(".")[-1])
    cli("back", f, "--out", o, ok=(0,))
    return t(name, km.dump(rd(o)))


assert back("s7_back", f"{BI}/v_wild5/ours.kicad_pcb") == km.dump(rd(f"{BI}/wild5/ours.kicad_pcb")), "back"
assert back("s7_back_sch", "samples/boards/friday8/sunbox.kicad_sch") == km.dump(sun.s.text()), "back sch"
back("s7_back_seven", M)
back("s7_back_ds", f"{BI}/rev4_8.kicad_pcb")
s8 = rd("samples/boards/friday8/sunbox.kicad_sch")
p = s8.split("(exclude_from_sim no)")
wr(f"{BI}/nosim.kicad_sch", "(exclude_from_sim no)".join(p[:3]) + "(exclude_from_sim yes)" + "(exclude_from_sim no)".join(p[3:9]) + "(exclude_from_sim yes)" + "(exclude_from_sim no)".join(p[9:]))
act("s7_back_no", "back", os.path.join(A, BI, "nosim.kicad_sch"), T_)
for v, n in (("20171130", "old"), ("20230620", "between"), ("20241229", "new")):
    wr(f"{BI}/version_{n}.kicad_pcb", small.b.text().replace("20221018", v))

# s9
tri = []
for p_, f in ((small, None), (small.copy(), "o"), (small.copy(), "t")):
    if f == "o":
        V(p_, "R2", val="1.5k")
        add(p_, "seun", "R20", "10k", "R", 120, 60, 0, ["C", "OUT"])
        track(p_, "seun", "OUT", ("R20", "2"), (130, 60))
        p_.b.rev = "0.2"
    if f == "t":
        V(p_, "R2", a=90)
        add(p_, "halima", "J30", "IN", "J4", 130, 80, 0, ["IN1", "IN2", "GND", "5V"])
        track(p_, "halima", "IN1", ("J30", "1"), (120, 80), (120, 70))
        p_.b.rev = "0.3"
    tri.append(p_)
three(f"{BI}/blinks", tri)
t("s9_blinks", merged(f"{BI}/blinks"))
g = tri[2].b.text()
first = re.findall(r"tstamp ([0-9a-f-]+)", g)
bad = {
    "cut": g[:len(g) * 2 // 3], "cut-clean": g[:g.index("\n\n  (footprint", 3000)] + "\n", "one-more": g + ")\n", "behind": g + "(net 4 \"X\")\n", "string": g.replace('"Edge.Cuts")', '"Edge.Cuts)', 1),
    "noword": g.replace("(attr smd)", "(() smd)", 1), "empty": "", "blank": "\n\n  \n", "nul": g[:900] + "\0" + g[901:], "other": "(gerber_job (version 20221018))\n", "lines": g.replace("\n  (gr_text", "\n<<<<<<< HEAD\n  (gr_text").replace("\n\n  (segment", "\n=======\n>>>>>>> halima\n\n  (segment", 1),
    "id-twice": g.replace(re.findall(r"\(via .*tstamp ([0-9a-f-]+)", g)[0], re.findall(r"\(segment .*tstamp ([0-9a-f-]+)", g)[0]), "no-id": re.sub(r"(\(segment .*?) \(tstamp [0-9a-f-]+\)", r"\1", g, count=1), "id-short": g.replace(first[0], first[0][:-2], 1),
    "net-twice": g.replace('(net 3 "', '(net 2 "', 1), "name-twice": g.replace('(net 3 "A")', '(net 3 "GND")', 1), "net-none": re.sub(r"(\(segment .*\(net )\d+", r"\g<1>77", g, count=1), "net-name": g.replace('(net 2 "GND") (pintype', '(net 2 "5V") (pintype', 1),
    "nan": g.replace("(at 80 60.125 90)", "(at nan 60.125 90)"), "far": g.replace("(at 80 60.125 90)", "(at 80000 60.125 90)"), "mm": re.sub(r"\(end ([\d.]+) ", r"(end \1mm ", g, count=1), "huge": g.replace("(at 80 60.125 90)", "(at 1e999 60.125 90)"),
    "version": g.replace("(version 20221018) ", ""), "pad-twice": g}
pads = re.findall(r'\(pad "\d" smd.*?tstamp ([0-9a-f-]+)', g, re.S)
bad["pad-twice"] = g.replace(pads[1], pads[0])
for n, s in bad.items():
    assert s != g, n
    wr(f"check_inputs/broken/{n}.kicad_pcb", s)
open("check_inputs/broken/latin.kicad_pcb", "wb").write(g.replace("5V", "5V \xe9", 1).encode("latin-1"))
wr("check_inputs/broken/deep.kicad_pcb", "(kicad_pcb (version 20221018) " + "(a " * 100000 + ")" * 100001)
wr("check_inputs/broken/sheet.kicad_pcb", small.s.text())
for f in sorted(os.listdir("check_inputs/broken")):
    r = cli("check", "check_inputs/broken/" + f, ok=(0, 2))
    assert (r.returncode == 2) == (f != "sheet.kicad_pcb"), (f, r.stdout)
    print(r.stdout.strip())
fine = g.replace("\n", "\r\n").replace("  (general", "  (embedded_fonts no)\r\n  (general", 1)
wr(f"{BI}/fine.kicad_pcb", "﻿" + fine)
shutil.copytree(f"{BI}/blinks", f"{BI}/fine", dirs_exist_ok=True)
wr(f"{BI}/fine/theirs.kicad_pcb", "﻿" + fine)
t("s9_fine", merged(f"{BI}/fine"))
two = same9(sun)
tw = two[1].copy()
add(tw, "x", "R9", "1R", "R", 60, 110, 0, ["VCC", "GND"])
wr(f"{BI}/twoR9.kicad_pcb", tw.b.text().replace('(net_name "GND")', '(net_name "VCC")'))
act("s9_check", "check", " ".join(F(M, f"{BI}/twoR9.kicad_pcb")))
s = jan
wr("samples/boards/light.kicad_pcb", rd("samples/boards/rev4.kicad_pcb")[:31007])
wr("samples/boards/from-jos.kicad_pcb", small.b.text().replace(first[0], first[9]).replace("(at 72.5 51.25 45)", "(at 72,5 51.25 45)"))
r, d = merged(f"{BI}/blinks", takes="keep")
wr(f"{BI}/half/board.kicad_pcb", rd(f"{d}/ours.kicad_pcb"))
wr(f"{BI}/half/board.kicad_pcb.conflicts", re.sub(r"^take$", "take theirs", rd(f"{d}/ours.kicad_pcb.conflicts"), flags=re.M))

# s8: twelve sunboxes on one panel
def panel():
    p = Proj(B.Board("panel", "sunbox panel"), "panel")
    p.b.edge = [p.b.u() for _ in range(6)]
    for k in range(12):
        dx, dy = 130 * (k % 4), 90 * (k // 4)
        m = lambda n: n and (n if n == "GND" else f"{n}_{k + 1}")
        for q in sun.b.parts:
            p.b.part(re.sub(r"\d+", lambda z: str(100 * (k + 1) + int(z[0])), q["ref"]), q["val"], q["shape"], q["x"] + dx, q["y"] + dy, q["a"], [m(n) for n in q["nets"]])
        for r in sun.b.rest:
            mv = lambda z: (round(z[0] + dx, 4), round(z[1] + dy, 4))
            p.b.net(m(r[1]))
            if r[0] == "segment":
                p.b.track(m(r[1]), mv(r[2]), mv(r[3]), w=r[4], layer=r[5])
            else:
                p.b.via(m(r[1]), *mv(r[2]))
        for i in range(120):
            p.b.via("GND", dx + 52 + 4 * (i % 29), dy + 42 + 15 * (i // 29))
    return p


P8 = wild(panel(), "panel", 60, .15, ["N$1_3", "SW_7"], ["VBAT_2", "VCC_9", "PV+_5"])
three("samples/boards/panel", P8)
t("s8_panel", merged("samples/boards/panel"))
print("panel", km.Merge(*(km.Doc(x.b.text()) for x in P8)).compared, len(km.Doc(P8[1].b.text()).things()))

# s10
for n, src in (("friday", "quarrel"), ("long", "wild7"), ("eight", "v_wild2")):
    r, d = merged(f"{BI}/{src}", takes="keep")
    wr(f"{BI}/{n}/sunbox.kicad_pcb", rd(f"{d}/ours.kicad_pcb"))
    wr(f"{BI}/{n}/sunbox.kicad_pcb.conflicts", rd(f"{d}/ours.kicad_pcb.conflicts"))
for x in ("", ".conflicts"):
    shutil.copyfile(f"{BI}/friday/sunbox.kicad_pcb{x}", f"samples/boards/friday.kicad_pcb{x}")
R = random.Random("keys")
KEYS = {"all": "j j k o t b x t o o o o o o o o o", "some": "t j b u u k w j o w q", "wild": "o t o t " + " ".join(R.choice("jjjkkotbuuzw") for _ in range(70)) + " q"}
for n, k in KEYS.items():
    wr(f"check_inputs/keys/{n}.keys", k.replace(" ", "\n") + "\n")


wr("check_inputs/keys/done.keys", "o\nt\nb\n" * 40 + "w\n")
wr("check_inputs/keys/view.keys", "\n".join("j j j k o j j j j j j j j j j t b k k k k k k k k u u x o q".split()) + "\n")
for n, stem, keys, k in (("friday", "friday", "all", {}), ("some", "friday", "some", {}), ("wild", "long", "wild", {}), ("done", "friday", "done", {"end": True}), ("saved", "friday", "some", {"end": True}),
                         ("view", "friday", "view", {"small": "no"}), ("view_long", "long", "view", {"small": "no"}), ("view_eight", "eight", "view", {"small": "no"})):
    act(f"s10_{n}", "screen", os.path.join(A, BI, stem), os.path.join(A, f"check_inputs/keys/{keys}.keys"), T_, **k)
print("long", rd("truth/s10_view_long.txt")[:80])

later = [x.copy() for x in T3["quarrel"]]                 # the next commit: R5 went further, a new quarrel about R7
B.move(later[2].b, "R5", 1, 0)
V(later[1], "R7", val="820")
V(later[2], "R7", val="560")
three(f"{BI}/quarrel2", later)
for n, a in (("again", (f"{BI}/quarrel", f"{BI}/quarrel2", "otb")), ("wild", (f"{BI}/wild4", "", "t")), ("v8", (f"{BI}/v_quarrel", "", "tbo"))):
    print(t(f"s8_{n}", ACT["act_again"](Ctx("a" + n), *(os.path.join(A, x) if "/" in x else x for x in a), T_)["result"]))
i5 = B.part(sun.b, "R5")["id"]
print(t("s8_forget", ACT["act_again"](Ctx("f"), f"{A}/{BI}/quarrel", "", "o", T_, i5)["result"]))
t("s8_forget_all", ACT["act_again"](Ctx("g"), f"{A}/{BI}/quarrel", "", "o", T_, "--all")["result"])
print(t("s8_cat", ACT["act_cat"](Ctx("c"), f"{A}/{BI}/quarrel", f"{A}/{BI}/wild2", T_)["result"]), i5)
shutil.rmtree(TMP)
