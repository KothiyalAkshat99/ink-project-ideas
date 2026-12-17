"""Three versions of a big board: big.py DIR SEED N"""
import os
import random
import sys

d, seed, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
R = random.Random(seed)


def uid():
    h = "%032x" % R.getrandbits(128)
    return f"{h[:8]}-{h[8:12]}-4{h[13:16]}-a{h[17:20]}-{h[20:]}"


NETS = [f"N{i}" for i in range(1, 201)]
T = [dict(id=uid(), net=R.choice(NETS), p=[round(R.uniform(20, 280), 2) for _ in range(4)], w=R.choice([.2, .25, .5])) for _ in range(n)]


def text(ts, nets):
    s = '(kicad_pcb (version 20221018) (generator pcbnew)\n  (general (thickness 1.6))\n  (paper "A3")\n  (layers\n    (0 "F.Cu" signal)\n    (31 "B.Cu" signal)\n  )\n  (net 0 "")\n'
    k = {x: i + 1 for i, x in enumerate(nets)}
    s += "".join(f'  (net {i} "{x}")\n' for x, i in k.items())
    for t in ts:
        a, b, c, e = t["p"]
        s += f'  (segment (start {a:g} {b:g}) (end {c:g} {e:g}) (width {t["w"]:g}) (layer "F.Cu") (net {k[t["net"]]}) (tstamp {t["id"]}))\n'
    return s + ")\n"


def change(who):
    r = random.Random(f"{seed} {who}")
    ts = [dict(t) for t in T]
    for t in r.sample(ts, n // 50):
        t["w"] = r.choice([.3, .4, .8])
    gone = set(r.sample(range(n), n // 100))
    ts = [t for i, t in enumerate(ts) if i not in gone]
    nets = [who] + NETS
    ts += [dict(id=uid(), net=who, p=[10, i, 12, i], w=.25) for i in range(n // 100)]
    r.shuffle(ts)
    return text(ts, nets)


os.makedirs(d, exist_ok=True)
for name, s in (("base", text(T, NETS)), ("ours", change("SEUN")), ("theirs", change("HALIMA"))):
    open(os.path.join(d, name + ".kicad_pcb"), "w").write(s)
