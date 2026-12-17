#!/usr/bin/env python3
"""rainyday data. `python3 -I gen/make.py [ROOT]` rewrites samples/home, samples/mama and check_inputs/ (not tools/). Seeded, standard library only.
docs/ and notes/ are written by hand."""
import json, os, random, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import ref


def put(p, t):
    p = os.path.join(ROOT, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(t)


CASA = '''# Flor and Nico, the flat in Alta Córdoba, as of tonight
start 2026-12
months 18
pesos 640.000
earn flor 1.262.000 pesos
earn nico 846.000 pesos
spend rent 610.000 pesos
spend food 720.000 pesos
spend light-and-gas 85.000 pesos
spend winter-gas 64.000,50 pesos in 5 6 7 8
spend bus-and-fuel 190.000 pesos
spend health 310.000 pesos
spend going-out 120.000 pesos
once 2027-02 spend school 1.420.000 pesos
once 2027-07 spend dentist 350.000 pesos
'''
REAL = '''# the same, with prices. Looks different.
start 2026-12
months 18
pesos 640.000
prices 2,6%
prices 1,9% from 2027-07
earn flor 1.262.000 pesos, follows prices every 3 months, with aguinaldo
earn nico 846.000 pesos, follows prices every 4 months, with aguinaldo
spend rent 610.000 pesos, follows prices every 4 months
spend food 720.000 pesos, follows prices
spend light-and-gas 85.000 pesos, follows prices
spend winter-gas 64.000,50 pesos, in 5 6 7 8, follows prices
spend bus-and-fuel 190.000 pesos, follows prices
spend health 310.000 pesos, follows prices every 2 months
spend going-out 120.000 pesos, follows prices
once 2027-02 spend school 1.420.000 pesos
once 2027-07 spend dentist 350.000 pesos
'''
NIGHT = '''# Tuesday, 2 am
plan casa-prices.plan
idea rent-jumps
  change rent 820.000 pesos from 2027-04
idea no-job
  drop flor from 2027-05
  add once 2027-05 earn severance 4.200.000 pesos
idea no-job-no-car from no-job
  drop bus-and-fuel from 2027-06
  add spend bus 60.000 pesos, from 2027-06, follows prices
idea no-job-and-rent from no-job
  change rent 820.000 pesos from 2027-04
idea everything-up
  set prices 5,5% from 2027-02
  wish calm 2
idea nico-changes-job
  change nico 1.310.000 pesos from 2027-03
  wish calm 4
idea and-we-travel from nico-changes-job
  add once 2028-01 spend mar-del-plata 1.900.000 pesos
'''
FLAT = '''# the bank on Colón says yes to 48.250 UVA
plan casa-dollars.plan
idea flat
  drop rent from 2027-02
  add owe flat 48.250 UVA at 4,9% for 240 months from 2027-02
  add once 2027-02 spend notary 1.750.000 pesos
idea flat-no-job from flat
  drop flor from 2027-09
idea flat-dollar-jumps from flat
  set dollar +9% from 2027-06
'''
DOL = REAL.replace('# the same, with prices. Looks different.', '# with the drawer and the bank').replace('pesos 640.000\n', 'pesos 640.000\ndollars 1.200\ndollar 1.483,50 pesos +1,5%\nuva 1.612,35\n') + '''earn translations 250 dollars, from 2027-03
buy 40 dollars with 30% on top from 2027-08
sell dollars when short
'''
SAVED = '''start 2027-01
months 14
pesos 7.900.000
prices 2%
earn work 1.300.000 pesos, follows prices every 3 months
spend life 1.180.000 pesos, follows prices
spend club 45.000 pesos, until 2027-08
once 2027-09 spend roof 2.500.000 pesos
'''
FLOR = 'prices 3,4%\nprices 4% from 2027-06\ndollar 1.483,50 pesos +3,2%\nuva 1.612,35\n'
NICO = '# optimist\nprices 1,2%\ndollar 1.483,50 pesos +0,5%\nuva 1.612,35\n'
PAPER = '''# what the newspaper printed on Sunday, page 14
prices 1,8%
dollar 1.483,50 pesos +1%
uva 1.612,35
2027-01 prices 2,4%
2027-02 prices 3,1%
2027-03 prices 3,6%
2027-04 prices 2,2%
2027-12 prices 2,9%
'''
STORM = '''prices 1,9%
dollar 1.483,50 pesos +1%
uva 1.612,35
maybe 4% prices +9%
maybe 2,5% dollar +35%
maybe 1% without flor for 5 months
'''
MAMA = '''# mamá, Alta Gracia. Pension on the 8th.
start 2027-01
months 21
pesos 101.000
dollars 2.400
dollar 1.505 pesos +1,2%
prices 2,1%
uva 1.655,20
earn pension 498.000 pesos, follows prices every 3 months, with aguinaldo
earn tia-negra 60.000 pesos
spend pharmacy 173.000 pesos, follows prices
spend food 242.000 pesos, follows prices
spend lady-who-helps 120.000 pesos, follows prices every 2 months
spend building 71.000,50 pesos
owe roof 1.210 UVA at 6,5% for 18 months
sell dollars when short
'''
MAMAI = '''plan mama.plan
idea we-help
  add earn children 180.000 pesos, from 2027-03, follows prices every 3 months
idea new-hip
  add once 2027-06 spend clinic 3.100.000 pesos
idea hip-and-we-help from new-hip
  add earn children 180.000 pesos, from 2027-03, follows prices every 3 months
idea fewer-hours
  change lady-who-helps 60.000 pesos from 2027-04
'''
NAMES = 'rent food light water bus health school sport vet phone gym club repairs books'.split()


def rnd_plan(R, months, dollars=False, debt=False, world=True, tight=1.0):
    y = 2026 + R.randint(0, 1); st = y * 12 + R.randint(0, 11); o = [f'start {ref.ms(st)}', f'months {months}', f'pesos {ref.whole(R.randint(50, 900) * 1000)}']
    if world:
        o.append(f'prices {R.randint(8, 48) / 10:.1f}%'.replace('.', ','))
        if R.random() < .6: o.append(f'prices {R.randint(50, 480) / 100:.2f}% from {ref.ms(st + R.randint(3, months - 3))}'.replace('.', ','))
    if dollars: o += [f'dollars {R.randint(2, 30) * 50}'] + ([f'dollar {ref.show(R.randint(120000, 190000))} pesos +{R.randint(0, 45) / 10:.1f}%'.replace('.1', '.1') if 0 else f'dollar {ref.show(R.randint(120000, 190000))} pesos +{str(R.randint(0, 45) / 10).replace(".", ",")}%'] if world else [])
    if debt and world: o.append(f'uva {ref.show(R.randint(150000, 180000))}')
    inc = R.randint(1500, 2600) * 1000; sp = 0
    o.append(f'earn one {ref.whole(int(inc * .62))} pesos, follows prices every {R.choice([2, 3, 4, 6])} months, with aguinaldo'); o.append(f'earn two {ref.show(int(inc * .38) * 100 + R.randint(0, 99))} pesos' + R.choice([', follows prices', ', follows prices every 3 months']))
    ns = R.sample(NAMES, 8); w = [R.random() + .2 for _ in ns]
    for n, x in zip(ns, w):
        a = int(inc * tight * x / sum(w) * 100); l = f'spend {n} {ref.show(a)} pesos'; q = R.random()
        if q < .5: l += ', follows prices'
        elif q < .75: l += f', follows prices every {R.choice([2, 3, 4])} months'
        if R.random() < .15: l += ', in ' + ' '.join(map(str, sorted(R.sample(range(1, 13), 4))))
        if R.random() < .15: l += f', until {ref.ms(st + R.randint(months // 2, months))}'
        o.append(l)
    o.append(f'once {ref.ms(st + R.randint(2, months - 2))} spend wedding {ref.whole(R.randint(4, 14) * 100000)} pesos')
    if dollars: o += [f'earn abroad {R.randint(5, 30) * 10} dollars, from {ref.ms(st + R.randint(0, 5))}', f'buy {R.randint(2, 12) * 10} dollars with {R.choice([0, 12, 30])}% on top from {ref.ms(st + R.randint(1, 8))}', 'sell dollars when short']
    if debt: o.append(f'owe bank {ref.show(R.randint(200000, 4000000))} UVA at {str(R.randint(30, 89) / 10).replace(".", ",")}% for {R.choice([12, 24, 60, 180])} months from {ref.ms(st + R.randint(0, 4))}')
    return o, ns, st, inc


def rnd_ideas(R, plan, ns, st, months, inc, count, late=0, names=None):
    o = [f'plan {plan}']; ids = ['base']; used = 0
    for k in range(count):
        i = (names or [f'idea-{k + 1}' for k in range(count)])[k]; par = R.choice(ids[-6:]) if R.random() < .65 else 'base'; ids.append(i); o.append(f'idea {i}' + (f' from {par}' if par != 'base' else ''))
        for _ in range(R.choice([1, 1, 2, 3])):
            m = ref.ms(st + R.randint(max(1, late), months - 2)); q = R.random(); n = R.choice(ns); used += 1
            if q < .35: o.append(f'  change {n} {ref.whole(int(inc * R.uniform(.02, .3)) // 100 * 100)} pesos from {m}')
            elif q < .5: o.append(f'  change one {ref.whole(int(inc * R.uniform(.5, .8)) // 1000 * 1000)} pesos from {m}')
            elif q < .65: o.append(f'  add once {m} {R.choice(["spend", "spend", "earn"])} thing-{used} {ref.whole(R.randint(2, 18) * 100000)} pesos')
            elif q < .8: o.append(f'  add {R.choice(["spend", "earn"])} extra-{used} {ref.whole(R.randint(20, 160) * 1000)} pesos, from {m}, follows prices every {R.choice([1, 2, 3])} months')
            elif q < .9: o.append(f'  set prices {str(R.randint(5, 70) / 10).replace(".", ",")}% from {m}')
            else: o.append(f'  drop {R.choice(ns)} from {m}')
    return o


MANY = '''start 2027-01
months 36
pesos 900.000
earn one 1.500.000 pesos, follows prices every 4 months, with aguinaldo
earn two 820.000 pesos, follows prices every 3 months
spend rent 560.000 pesos, follows prices every 4 months
spend food 780.000,50 pesos, follows prices
spend health 298.000 pesos, follows prices
spend bus 205.000 pesos, follows prices
spend school 310.000 pesos, follows prices every 2 months
spend gym 92.000 pesos, follows prices
spend light 118.000 pesos, follows prices
once 2029-08 spend wedding 900.000 pesos
'''


def many_ideas(Q):
    o = ['plan many.plan']; ids=['base']; st=2027*12
    for k in range(1,61):
        p=Q.choice(ids[-12:]) if Q.random()<.6 else 'base'; i=f'idea-{k}'; ids.append(i); o.append(f'idea {i}'+(f' from {p}' if p!='base' else ''))
        for _ in range(Q.choice([1,1,2])):
            m=ref.ms(st+Q.randint(27,32)); q=Q.random(); n,a=Q.choice([('rent',560),('food',702),('health',298),('bus',205),('school',310),('gym',92),('light',118)])
            if q<.4: o.append(f'  change {n} {ref.whole(int(a*Q.uniform(1.1,2.6))*1000)} pesos from {m}')
            elif q<.7: o.append(f'  add once {m} {Q.choice(["spend","earn"])} thing-{k}-{_} {ref.whole(Q.randint(5,30)*100000)} pesos')
            elif q<.85: o.append(f'  add {Q.choice(["spend","earn"])} extra-{k}-{_} {ref.whole(Q.randint(60,290)*1000)} pesos, from {m}, follows prices')
            else: o.append(f'  drop {n} from {ref.ms(st+Q.randint(29,33))}')
    return o
def j(l): return '\n'.join(l) + '\n'


def main():
    for d in ('samples/home', 'samples/mama', *('check_inputs/' + x for x in 's1 s2 s3 s5 s6 s6x s7 s8 s9 s10 home'.split())): shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    for f, t in {'casa.plan': CASA, 'casa-prices.plan': REAL, 'night.ideas': NIGHT, 'casa-dollars.plan': DOL, 'flat.ideas': FLAT, 'worlds/flor.world': FLOR, 'worlds/nico.world': NICO, 'worlds/newspaper.world': PAPER, 'worlds/storm.world': STORM}.items():
        put('samples/home/' + f, t); put('check_inputs/home/' + f, t)
    put('samples/mama/mama.plan', MAMA); put('samples/mama/mama.ideas', MAMAI)
    R = random.Random(2001)
    for k in range(1, 4): put(f'check_inputs/s1/p{k}.plan', j(rnd_plan(R, 24 + 6 * k)[0]))
    put('check_inputs/s1/comma.plan', 'start 2026-12\npesos 1,450,000\n'); put('check_inputs/s1/typo.plan', 'start 2026-12\npesos 1.000\n\n# ours\nearn flor 900.000 pesos\nspent rent 610.000 pesos\n')
    for k in range(1, 4):
        pl, ns, st, inc = rnd_plan(R, 24); put(f'check_inputs/s2/v{k}.plan', j(pl)); put(f'check_inputs/s2/v{k}.ideas', j(rnd_ideas(R, f'v{k}.plan', ns, st, 24, inc, 9)))
    pl, ns, st, inc = rnd_plan(R, 24); put('check_inputs/s2/plain.plan', j(pl)); put('check_inputs/s2/plain.ideas', j([l for l in rnd_ideas(R, 'plain.plan', ns, st, 24, inc, 10) if 'set prices' not in l]))
    put('check_inputs/s2/wrong.ideas', 'plan plain.plan\nidea cheaper\n  add earn aunt 10.000 pesos\n  change rentt 5.000 pesos\n')
    put('check_inputs/s2/saved.plan', SAVED); put('check_inputs/s2/calm.ideas', j(['plan saved.plan', 'idea a', '  wish calm 1', 'idea b from a', f'  add spend aunt 400.000 pesos, from 2027-06', 'idea c from b', '  wish calm 12', 'idea d', '  add earn lottery 90.000.000 pesos', '  wish calm 10', 'idea e from d', '  wish calm 11']))
    for k in range(1, 5): put(f'check_inputs/s3/d{k}.plan', j(rnd_plan(R, [30, 24, 70, 36][k - 1], True, True, tight=1.02 if k != 2 else 1.25)[0]))
    for k, (a, b, n, u) in enumerate((('48.250', '4,9', 24, '1.612,35'), ('7.333,33', '6,35', 36, '1.588,05'), ('913,77', '8,25', 9, '1.700,50'), ('22.910,48', '5,5', 180, '1.655,25')), 1):
        put(f'check_inputs/s3/loan{k}.plan', f'start 2027-01\nmonths {min(n, 40) + 2}\npesos 90.000.000\nprices 2,3%\nprices 1,15% from 2027-08\nuva {u}\nowe bank {a} UVA at {b}% for {n} months from 2027-02\n')
    p = ref.load_plan(os.path.join(ROOT, 'check_inputs/s3/d3.plan')); log = []; ref.run(p, log); k = next(k for k, l in enumerate(log) if any(x[3] == 'dollars-sold' for x in l) and any(x[3] == 'bank' for x in l)) if any(any(x[3] == 'dollars-sold' for x in l) for l in log) else 5
    put('check_inputs/s3/month3.txt', ref.ms(p.start + k) + '\n')
    put('check_inputs/s3/zero.plan', 'start 2027-03\nmonths 14\npesos 5.000.000\nuva 1.600\nprices 2%\nowe friend 1.000 UVA at 0% for 12 months from 2027-04\n')
    put('check_inputs/s3/nouva.plan', 'start 2027-03\npesos 5.000.000\nowe friend 1.000 UVA at 5% for 12 months\n')
    # s5: one file of ideas and the same file after an evening of small edits
    pl, ns, st, inc = rnd_plan(R, 36, True, True); idl = rnd_ideas(R, 'v.plan', ns, st, 36, inc, 14, 4)
    put('check_inputs/s5/v.plan', j(pl)); put('check_inputs/s5/v.ideas', j(idl))
    last = max(k for k, l in enumerate(idl) if l.startswith('idea ')); leaf = idl + [f'  add once {ref.ms(st + 30)} spend surprise 300.000 pesos']; put('check_inputs/s5/leaf.ideas', j(leaf))
    put('check_inputs/s5/more.ideas', j(idl + ['idea new-one', f'  change {ns[0]} 333.000 pesos from {ref.ms(st + 20)}']))
    put('check_inputs/s5/late.plan', j(pl + [f'once {ref.ms(st + 28)} spend boiler 640.000 pesos']))
    put('check_inputs/s5/comment.plan', j(['# nothing changed here', ''] + pl)); put('check_inputs/s5/early.plan', j([('pesos 123.456' if l.startswith('pesos ') else l) for l in pl]))
    # s6: a plan without a world of its own, four worlds
    for sd in range(500):
        Q = random.Random(600 + sd)
        pl, ns, st, inc = rnd_plan(Q, 30, True, True, False, 1.08); put('check_inputs/s6/w.plan', j(pl)); put('check_inputs/s6/w.ideas', j(rnd_ideas(Q, 'w.plan', ns, st, 30, inc, 8)))
        for n, b, c in (('calm', 10, 4), ('flor', 34, 30), ('nico', 12, 5), ('press', 20, 12)):
            w = [f'prices {str(b / 10).replace(".", ",")}%', f'dollar 1.490,35 pesos +{str(c / 10).replace(".", ",")}%', 'uva 1.633,47']
            if n == 'flor': w += [f'prices 5,1% from {ref.ms(st + 9)}', f'dollar +7% from {ref.ms(st + 12)}']
            if n == 'press': w += [f'{ref.ms(st + q)} prices {str(Q.randint(5, 80) / 10).replace(".", ",")}%' for q in (1, 2, 3, 7, 15)]
            put(f'check_inputs/s6/worlds/{n}.world', j(w))
        try: w = [ref.worlds_table(ref.Ideas(os.path.join(ROOT, 'check_inputs/s6/w.ideas')))]
        except ref.Stop: continue
        g = [l.split(' | ')[1:] for l in w[0]]
        if sum(len({x.split(': ')[1] for x in l}) >= 3 for l in g) >= 4 and sum('never' in x for l in g for x in l) >= 6: break
    shutil.copytree(os.path.join(ROOT, 'check_inputs/s6'), os.path.join(ROOT, 'check_inputs/s6x')); os.remove(os.path.join(ROOT, 'check_inputs/s6x/worlds/press.world'))
    # s7: sixty ideas that are alike for more than two years
    put('check_inputs/s7/many.plan', MANY); put('check_inputs/s7/many.ideas', j(many_ideas(random.Random(1)))); put('check_inputs/s7/worlds/gusts.world', 'prices 1,9%\nmaybe 4% prices +9%\nmaybe 3% prices +5%\n')
    T = ref.Ideas(os.path.join(ROOT, 'check_inputs/s7/many.ideas')); N = 12000
    n, sh, h, steps = ref.storms(T, N, 4711, lambda p: ref.load_world(p, os.path.join(ROOT, 'check_inputs/s7/worlds/gusts.world')))
    put('check_inputs/s7/many-key.json', json.dumps([[i, round(100 * sh[i] / N, 2), ref.median_month(h[i], T.base.start) if sh[i] > N / 20 else None] for i, _ in T.tree()], indent=0) + '\n')
    put('check_inputs/s7/certain-key.json', json.dumps([['base', round(100 - 100 * .95 ** 11, 2), None], ['later', 100.0, '2027-09'], ['never', 0.0, None], ['half', round(100 - 100 * .95 ** 12, 2), None], ['twin', round(100 - 100 * .95 ** 11, 2), None, 'base']], indent=0) + '\n')
    put('check_inputs/s7/certain.plan', 'start 2027-01\nmonths 12\npesos 100.000\nearn a 100.000 pesos\nspend b 100.000 pesos\n')
    put('check_inputs/s7/certain.ideas', 'plan certain.plan\nidea later\n  add once 2027-09 spend roof 100.001 pesos\nidea never\n  add earn aunt 10.000.000 pesos\nidea half\n  add spend c 8.333 pesos\nidea twin\n  change b 100.000 pesos\n')
    put('check_inputs/s7/worlds/one.world', 'prices 0%\nmaybe 5% without a for 2 months\n')
    # s8, s9
    put('check_inputs/s8/old.plan', j(rnd_plan(random.Random(31), 18)[0] + ['wish calm 1'])); put('check_inputs/s8/old.ideas', 'plan old.plan\nidea rich\n  add earn lottery 19.000.000 pesos\n  wish calm 5\nidea richer from rich\n  add earn lottery-2 90.000.000 pesos\n  wish calm 14\nidea tight\n  add earn bit 1.100.000 pesos\n  wish 2 months in hand\n')
    put('check_inputs/s8/hand.plan', 'start 2027-01\nmonths 10\npesos 300.000\ndollars 1.000\ndollar 1.500 pesos +2%\nearn work 1.000.000 pesos\nspend life 900.000 pesos\nspend abroad 60 dollars in 4\n')
    put('check_inputs/s8/new.ideas', 'plan hand.plan\nidea two\n  wish 2 months in hand\nidea one\n  wish 1 months in hand\nidea gift from two\n  add once 2027-01 earn gift 400.000 pesos\nidea both-wishes from one\n  wish calm 3\n')
    put('check_inputs/s10/un.plan', 'start 2030-12\nmonths 21\npesos 0\nearn a 1 pesos\n')
    put('check_inputs/s10/un.ideas', 'plan un.plan\nidea a\n  add once 2031-01 earn b 21.000 pesos\n  add once 2031-03 earn c 80.100,50 pesos\n  add once 2032-08 earn d 1.899.877,50 pesos\nidea b\n  change a 1.000.000 pesos\n  add once 2031-11 spend e 11.999.999 pesos\nidea c\n  add once 2030-12 spend f 516.723 pesos\nidea d\n  add once 2030-12 earn g 31.029 pesos\n  add once 2031-05 spend h 31.000 pesos\n  add once 2032-08 earn i 721.021.700 pesos\n')
    got = 0; sd = 0; kinds = {1: 0, 2: 0, 3: 0}
    while min(kinds[1], kinds[2]) < 2 and sd < 4000:
        sd += 1; Q = random.Random(50000 + sd); pl, ns, st, inc = rnd_plan(Q, 24, False, False, True, .88); idl = rnd_ideas(Q, f'y.plan', ns, st, 24, inc, 5, 2)
        put('check_inputs/s9/y.plan', j(pl)); put('check_inputs/s9/y.ideas', j(idl))
        try:
            T = ref.Ideas(os.path.join(ROOT, 'check_inputs/s9/y.ideas'))
            if ref.lasts(T.plan('base')): continue
            for i in T.order[1:]:
                w = ref.why(T, i, None); z = sum(l.startswith('  ') for l in w); n = len([1 for _, op in T.chain(i) if not op.startswith('wish')])
                if z in kinds and kinds[z] < 2 and n >= z + 2 and not ref.lasts(T.plan('base')):
                    first = [op for _, op in T.chain(i)]; early = first[0] in w[2]
                    if z == 1 and early: continue
                    kinds[z] += 1; got += 1; put(f'check_inputs/s9/c{z}{kinds[z]}.plan', j(pl)); put(f'check_inputs/s9/c{z}{kinds[z]}.ideas', j(idl).replace('y.plan', f'c{z}{kinds[z]}.plan')); put(f'check_inputs/s9/c{z}{kinds[z]}.which', i + '\n'); break
        except ref.Stop: continue
    for f in ('y.plan', 'y.ideas'): os.remove(os.path.join(ROOT, 'check_inputs/s9', f))
    put('check_inputs/s9/c31.plan', 'start 2027-01\nmonths 12\npesos 60.000\nprices 1%\nearn work 900.000 pesos, follows prices\nspend life 880.000 pesos, follows prices\n')
    put('check_inputs/s9/c31.ideas', 'plan c31.plan\nidea small-things\n  add earn bottles 4.000 pesos\n  add spend streaming 38.000 pesos\n  change life 881.000 pesos from 2027-03\nidea more from small-things\n  add spend dance 41.000 pesos from 2027-02\n  drop bottles from 2027-06\nidea even-more from more\n  add spend second-phone 39.500 pesos from 2027-02\n  wish 1 months in hand\n'); put('check_inputs/s9/c31.which', 'even-more\n')
    put('check_inputs/s9/hopeless.plan', 'start 2027-01\nmonths 12\npesos 60.000\nearn work 500.000 pesos\nspend life 540.000 pesos\n'); put('check_inputs/s9/hopeless.ideas', 'plan hopeless.plan\nidea sell-car\n  add once 2027-02 earn car 90.000 pesos\nidea rescue\n  add earn mother 45.000 pesos\n  add once 2027-08 spend trip 200.000 pesos\n')
    print('why cases', kinds, 'tried', sd)


main()
