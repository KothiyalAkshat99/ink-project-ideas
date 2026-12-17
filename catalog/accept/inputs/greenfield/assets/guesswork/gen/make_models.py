#!/usr/bin/env python3
"""The big models, the data files and the check models that are too long to type. usage: make_models.py [OUTDIR]"""
import os, random, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def w(p, s): p = os.path.join(OUT, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(s)
# ---- 52 weeks of one municipality
def weeks(n, seed, asks):
    r = random.Random(seed); lv = 0; obs = []
    for k in range(1, n + 1):
        lv = max(0, min(4, lv + r.choice([-1, -1, 0, 0, 0, 1, 1]))); c = min(8, max(0, round(r.gauss(1 + 1.6 * lv, 1)))); obs.append(f"observe reports[{k}] == {c}" if r.random() < .85 else f"# week {k}: nobody sent the form")
    return f"""# {n} weeks: how bad is it out there (level 0 to 4), seen only through the forms the health posts send
level[0] = 0
for w in 1..{n} {{
  level[w] ~ if level[w - 1] == 0 then pick(0: 8, 1: 2)
             else if level[w - 1] == 4 then pick(3: 4, 4: 6)
             else pick(level[w - 1] - 1: 2, level[w - 1]: 6, level[w - 1] + 1: 2)
  reports[w] ~ count(8, 0.08 + 0.2 * level[w])
}}
""" + "\n".join(obs) + "\n" + "".join(f"ask {a}\n" for a in asks)
w("samples/models/big/weeks.gw", weeks(52, 5, ["level[52]", "level[26]"])); w("check_inputs/models/big/weeks-b.gw", weeks(80, 91, ["level[40]", "level[80] >= 3"]))
# ---- a ward: beds in rows, it goes to the next bed and the bed behind
def ward(R, C, seed, asks):
    r = random.Random(seed); o = []
    for _ in range(R * C // 3):
        a, b = r.randint(1, R), r.randint(1, C); t = f"observe {'' if r.random() < .4 else 'not '}fever[{a}, {b}]"
        if not any(x.endswith(f"[{a}, {b}]") for x in o): o.append(t)
    return f"""# the fever ward in Turbo, {R} rows of {C} beds, and a cough that goes to the next bed
for r in 1..{R} {{
  for c in 1..{C} {{
    ill[r, c] ~ if r == 1 and c == 1 then flip(0.1)
                else if r == 1 then if ill[r, c - 1] then flip(0.3) else flip(0.05)
                else if c == 1 then if ill[r - 1, c] then flip(0.2) else flip(0.05)
                else table(ill[r, c - 1], ill[r - 1, c]) {{
                  yes, yes: flip(0.45)
                  yes, no: flip(0.3)
                  no, yes: flip(0.2)
                  no, no: flip(0.05)
                }}
    fever[r, c] ~ if ill[r, c] then flip(0.8) else flip(0.04)
  }}
}}
""" + "\n".join(o) + "\n" + "".join(f"ask {a}\n" for a in asks)
w("samples/models/big/ward.gw", ward(5, 12, 8, ["ill[1, 1]", "ill[3, 7]", "ill[5, 12]"])); w("check_inputs/models/big/ward-b.gw", ward(6, 11, 77, ["ill[4, 6]", "ill[6, 11] and ill[6, 10]"]))
# ---- who got it from whom
def chain(n, seed, asks):
    r = random.Random(seed); L = [f"# contact tracing, {n} people, who sat next to whom", "case[1] ~ flip(0.5)"]; src = {}
    for k in range(2, n + 1):
        src[k] = r.randint(max(1, k - 25), k - 1); L.append(f"case[{k}] ~ if case[{src[k]}] then flip({r.choice(['0.2', '0.35', '0.5'])}) else flip(0.02)")
    L += [f"for p in 1..{n} {{", "  test[p] ~ if case[p] then flip(0.9) else flip(0.03)", "}"]
    for k in sorted(r.sample(range(2, n + 1), n // 4)): L.append(f"observe {'' if r.random() < .35 else 'not '}test[{k}]")
    return "\n".join(L) + "\n" + "".join(f"ask {a}\n" for a in asks)
w("samples/models/big/contacts.gw", chain(150, 3, ["case[1]", "case[75]"])); w("check_inputs/models/big/contacts-b.gw", chain(220, 44, ["case[1]", "case[111] or case[200]"]))
# ---- how many houses
def houses(n, seen): return f"""# {n} houses, one rain for all of them
rain ~ pick(dry: 3, normal: 5, flood: 2)
for h in 1..{n} {{
  larvae[h] ~ if rain == dry then flip(0.04) else if rain == normal then flip(0.15) else flip(0.4)
}}
""" + "".join(f"observe {'' if h in seen else 'not '}larvae[{h}]\n" for h in range(1, 11)) + f"ask rain\nask how_many(h in 1..{n}: larvae[h]) >= 12\nask how_many(h in 11..{n}: larvae[h])\n"
w("samples/models/big/houses.gw", houses(40, (2, 7))); w("check_inputs/models/big/houses-b.gw", houses(60, (1, 2, 9)))
# ---- data
def visits(n, seed, share, places):
    r = random.Random(seed); L = ["visit,date,place,fever,test"]
    for i in range(1, n + 1):
        d = r.random() < share; f = r.random() < (.9 if d else .35); t = r.random() < (.85 if d else .04); L.append(f"{i},2026-{3 + i * 5 // n:02d}-{r.randint(1, 28):02d},{r.choice(places)},{'yes' if f else 'no'},{'yes' if t else 'no'}")
    return "\n".join(L) + "\n"
w("samples/data/visits.csv", visits(300, 12, .3, ["Bello", "Itagüí", "Santa Elena"])); w("samples/data/visits-2025.csv", visits(4000, 13, .25, ["Bello", "Itagüí", "Santa Elena", "Caldas"])); w("check_inputs/data/visits-b.csv", visits(3000, 99, .45, ["Quibdó", "Istmina"]))
SH = """# how many of the people with fever have dengue, from the quick tests alone
data visits from "../data/{f}"

k ~ roll(0..20)
share = k / 20
for v in visits {{
  dengue[v] ~ flip(share)
  test[v] ~ if dengue[v] then flip(0.85) else flip(0.04)
  observe test[v] == v.test
}}
ask share
"""
w("samples/models/share.gw", SH.format(f="visits.csv")); w("samples/models/share-2025.gw", SH.format(f="visits-2025.csv")); w("check_inputs/models/share-b.gw", SH.format(f="visits-b.csv"))
w("check_inputs/models/quality.gw", """# how good is the test really, per place, two things at once
data visits from "../data/visits-small.csv"
s ~ roll(10..20)
k ~ pick(1: 1, 2: 1, 3: 1, 4: 1, 5: 1)
for v in visits {
  dengue[v] ~ if v.place == Bello then flip(k / 10) else flip(k / 20)
  fever[v] ~ if dengue[v] then flip(0.9) else flip(0.35)
  test[v] ~ if dengue[v] then flip(s / 20) else flip(0.04)
  observe fever[v] == v.fever and test[v] == v.test
}
ask s / 20
ask k
ask dengue[1]
""")
w("check_inputs/data/visits-small.csv", visits(120, 21, .3, ["Bello", "Caldas"]))
