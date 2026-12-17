#!/usr/bin/env python3
"""sunhoard data. `python3 -I gen/make.py [ROOT]` rewrites samples/ (not docs, notes) and check_inputs/ (not tools/). Seeded, standard library only."""
import math, os, random, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import ref


def put(p, t):
    p = os.path.join(ROOT, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(t)


def j(l): return '\n'.join(l) + '\n'


H1 = '''# measured by me, D. Sibanda, August
battery 4800 Wh
inverter 3000 W
start 80 %
load fridge 120 W
load lights 60 W
load tv 90 W
load kettle 1800 W
load iron 1100 W
load radio 8 W
load geyser 1500 W
load pump 750 W
'''
H2 = H1.replace('fridge 120 W', 'fridge 120 W rank 1').replace('lights 60 W', 'lights 60 W rank 2').replace('tv 90 W', 'tv 90 W rank 4').replace('kettle 1800 W', 'kettle 1800 W rank 5').replace('iron 1100 W', 'iron 1100 W rank 5').replace('geyser 1500 W', 'geyser 1500 W rank 5') + 'shed 5 below 65 back 72\nshed 4 below 60 back 66\nshed 2 below 52 back 56\nrest fridge 5\n'
H4 = H2 + 'room kitchen kettle iron\nroom study tv lights\nallow kitchen 900 Wh\nallow study 500 Wh\n'
H6 = H4.replace('iron 1100 W rank 5', 'iron 1100 W rank 5 can wait').replace('geyser 1500 W rank 5', 'geyser 1500 W rank 5 can wait').replace('pump 750 W', 'pump 750 W can wait')
LI = 'capacity 5120 Wh\nlowest 10 %\nstays 96 % below 90\nstays 80 %\nmost in 2500 W\nmost out 3000 W\n'


def sun(R, peak, cloudy):
    o = []; c = 1.0
    for t in range(370, 1060, 10):
        if R.random() < cloudy: c = R.uniform(.15, 1)
        o.append((t, f'sun {int(peak * c * math.sin(math.pi * (t - 365) / 700) ** 1.2)}'))
    return o + [(1065, 'sun 0')]


def rday(R, loads, peak=1200, cloudy=.15, zesa=None, n=14):
    ev = sun(R, peak, cloudy) + [(0, 'on fridge')]
    for _ in range(n):
        l = R.choice(loads); a = min(1430, max(0, int(R.gauss(*R.choice([(390, 40), (780, 90), (1170, 70)]))))); b = min(1439, a + R.choice([4, 6, 20, 45, 90, 150])); ev += [(a, f'on {l}'), (b, f'off {l}')]
    for _ in range(3): a = R.randint(60, 1300); ev += [(a, 'off fridge'), (a + R.choice([2, 3, 7, 30]), 'on fridge')]
    for a, b in zesa or []: ev += [(a, 'zesa on'), (b, 'zesa off')]
    return [f'{ref.hm(t)} {w}' for t, w in sorted(ev, key=lambda e: e[0])]


def year(R, p, days, peak, zh):
    wet = 0.0; hours = ['day,hour,sun,base,zesa']; fc = ['day,hour,sun,zesa']
    for d in range(days):
        season = 1 + .18 * math.cos(2 * math.pi * (d - 20) / 365); wet = .6 * wet + R.random() * .55; cl = max(.12, 1 - wet * (1.15 if 120 > d % 365 or d % 365 > 320 else .55)); said = min(1.05, max(.1, cl + R.gauss(0, .10)))
        # cuts: two or three long stretches a day, moved about from day to day
        z = [0] * 24
        for _ in range(R.choice([1, 2, 2, 3])):
            a = R.choice(zh); n = R.choice([2, 3, 4])
            for h in range(a, min(24, a + n)): z[h] = 1
        for h in range(24):
            s = max(0, math.sin(math.pi * (h - 5.5) / 13)) if 6 <= h <= 18 else 0
            base = 130 + (260 if h in (5, 6) else 0) + (420 if 18 <= h <= 21 else 0) + (90 if 10 <= h <= 14 else 0) + R.randint(-40, 60)
            hours.append(f'{d},{h},{int(peak * season * s * cl * R.uniform(.85, 1.12))},{base},{z[h]}'); fc.append(f'{d},{h},{int(peak * season * s * said)},{z[h] if R.random() > .06 else 1 - z[h]}')
    put(p + '/house.txt', 'battery 9000\nlowest 3000\nstart 6000\n'); put(p + '/hours.csv', j(hours)); put(p + '/forecast.csv', j(fc)); put(p + '/jobs.csv', 'name,wh,hours,first,last,every\ngeyser,1500,2,5,17,1\npump,750,1,6,18,1\nwash,600,2,7,16,7\n')


def learnlog(R, cap, dust, glitch, days=4):
    o = ['minute,light,sun,load,percent']; c = cap * 60; st = c * .55; hang = 0
    for m in range(days * 1440):
        t = m % 1440; light = 1250 * math.sin(math.pi * (t - 365) / 700) ** 1.2 if 365 < t < 1065 else 0
        if m % 11 == 0: cl = R.uniform(.35, 1) if R.random() < .3 else 1
        light = int(light * cl * R.uniform(.985, 1.015)); load = int(140 + (500 if 1080 < t < 1290 else 0) + (R.choice([0, 0, 0, 1100]) if t % 37 < 6 else 0) + R.uniform(-5, 5)); s = light * dust
        if st > c * .97: s = min(s, load + (c - st) * 1.2)
        x = s - load; st = min(c, max(c * .1, st + (x * .96 if x > 0 else x))); show = int(round(s * R.uniform(.98, 1.02)))
        if hang: hang -= 1; show = 0 if kind else show * 10
        elif R.random() < glitch: hang = R.randint(1, 5); kind = R.random() < .6
        if R.random() < .0015: continue
        o.append(f'{m},{light},{show},{load},{100 * st / c + R.gauss(0, .06):.1f}')
    return o


def main():
    for d in ('samples/house.txt',):
        if os.path.exists(os.path.join(ROOT, d)): os.remove(os.path.join(ROOT, d))
    for d in ['samples/' + x for x in 'days door new-battery year october'.split()] + ['check_inputs/' + x for x in 's1 s2 s3 s4 s6 s7 s8 s9 s10'.split()]: shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    R = random.Random(4477); L = 'lights tv kettle iron radio geyser pump'.split(); LL = 'lights tv kettle radio pump'.split()
    put('samples/house.txt', H1)
    mon = ['00:00 on fridge', '00:00 on radio'] + [f'{ref.hm(t)} {w}' for t, w in sun(random.Random(1), 1150, .1)]
    mon = sorted(mon + ['05:40 on lights', '06:20 off lights', '06:30 on kettle', '06:36 off kettle', '10:15 on pump', '10:55 off pump', '13:00 on kettle', '13:05 off kettle', '17:50 on lights', '18:10 on tv', '19:20 on iron', '20:05 off iron', '20:10 on kettle', '20:16 off kettle', '22:30 off tv', '22:40 off lights'], key=lambda l: l[:5])
    put('samples/days/monday.txt', j(mon)); put('samples/days/tuesday.txt', j(sorted(mon + ['04:30 zesa on', '06:10 zesa off', '20:00 zesa on', '21:15 zesa off', '20:02 on geyser', '20:50 off geyser'], key=lambda l: l[:5])))
    put('samples/days/sunday.txt', j(rday(random.Random(8), LL + ['iron'], 900, .3, n=16)))
    for k in (1, 2, 3): put(f'check_inputs/s1/house{k}.txt', H1.replace('4800', str([4800, 2600, 7130][k - 1])).replace('80 %', f'{[80, 63, 97][k - 1]} %')); put(f'check_inputs/s1/day{k}.txt', j(rday(R, LL, [1200, 700, 2100][k - 1])))
    for k in (4, 5): put(f'check_inputs/s1/day{k}.txt', j(rday(R, L, 1100, .2, [(R.randint(60, 300), R.randint(310, 400)), (R.randint(1000, 1100), R.randint(1150, 1300))], 22)))
    for n, b in (('load', '07:00 on kettel'), ('order', '05:00 on tv'), ('time', '24:10 on tv'), ('minus', '07:00 sun -40')): put(f'check_inputs/s1/bad-{n}.txt', j(['# x', '06:00 on fridge', '', b, '08:00 off fridge']))
    for k in (1, 2, 3): put(f'check_inputs/s2/day{k}.txt', j(rday(R, LL, [1000, 600, 900][k - 1], .25, [(600, 660)] if k == 3 else None, 18)))
    put('check_inputs/s2/house.txt', H2); put('check_inputs/s2/norest.txt', H2.replace('rest fridge 5\n', '')); put('check_inputs/s2/rest.txt', H2.replace('rest fridge 5', 'rest fridge 25\nrest pump 12').replace('80 %', '66 %'))
    put('check_inputs/s3/house.txt', H1 + 'guard tv off when lowest volts in 600 < 48.00\nguard tv on when lowest volts in 3600 >= 48.90\nguard geyser on when average sun in 900 >= 600\nguard geyser off when average sun in 300 < 380\n')
    put('check_inputs/s3/long.txt', H1 + 'guard pump on when highest volts in 20000 < 50.10\nguard pump off when lowest volts in 20000 < 46.80\nguard geyser on when average sun in 43200 >= 250\nguard geyser off when average sun in 7200 < 90\nguard iron on when highest sun in 14400 >= 1180\nguard iron off when highest sun in 14400 < 1100\n')
    put('check_inputs/s3/small.txt', H1 + 'guard tv on when average volts in 4 >= 50.01\nguard tv off when average volts in 3 < 50.00\nguard pump on when highest sun in 5 < 100\nguard pump off when lowest sun in 2 >= 100\n')
    put('check_inputs/s3/small-readings.txt', '1 50.00 100\n2 50.01 99\n3 50.02 98\n4 50.01 100\n5 50.00 100\n9 49.99 20\n10 50.00 30\n11 50.00 30\n12 50.00 30\n60 50.01 700\n61 49.98 99\n62 50.00 99\n63 50.02 120\n64 50.02 120\n')
    put('samples/house-controller.txt', open(os.path.join(ROOT, 'check_inputs/s3/house.txt')).read())
    put('check_inputs/s4/house.txt', H2); put('check_inputs/s4/rooms.txt', H4); put('samples/house-ranks.txt', H2); put('samples/house-rooms.txt', H4)
    for k in (1, 2, 3): put(f'check_inputs/s4/day{k}.txt', j(rday(R, LL, [1300, 800, 1500][k - 1], .2, [(1180, 1250)] if k == 3 else None, 9)))
    put('check_inputs/s4/monday.txt', j(mon))
    put('check_inputs/s6/house.txt', H6); put('samples/house-wait.txt', H6)
    for k in (1, 2, 3): put(f'check_inputs/s6/day{k}.txt', j(rday(R, ['iron', 'geyser', 'pump', 'tv', 'lights', 'kettle'], [1300, 900, 1700][k - 1], .2, None, 8)))
    put('check_inputs/s6/monday.txt', j(mon))
    put('samples/door/rules.txt', '''# the kitchen door. M. Sibanda
fridge always
lights always from 18:00 to 22:00
tv never when battery below 45
pump only from 09:00 to 15:00
geyser never from 18:00 to 05:00
lights never when battery below 30
pump always when battery above 95
kettle and geyser never together
kettle always from 06:00 to 06:10
geyser always from 05:00 to 09:00 when battery above 80
''')
    names = 'fridge lights tv pump geyser kettle iron radio'.split()
    for k in (1, 2, 3, 4):
        o = ['# seed']; n = [12, 22, 34, 26][k - 1]
        while len(o) < n:
            x = R.choice(names); kd = R.choice(['always', 'never', 'never', 'only', 'always', 'together'])
            if kd == 'together': y = R.choice([q for q in names if q != x]); o.append(f'{x} and {y} never together'); 
            else:
                l = f'{x} {kd}'; q = R.random()
                if q < .75 or kd == 'only' and q < .85: a = R.randrange(0, 1440, 15); b = (a + R.randrange(15, 900, 15)) % 1440; l += f' from {ref.hm(a)} to {ref.hm(b)}'
                if q > .45: l += f' when battery {R.choice(["below", "above"])} {R.randint(15, 92)}'
                o.append(l)
            if k == 4 and R.random() < .35: o[-1] += '!' if R.random() < .5 else ' !'
            if R.random() < .1: o.append('')
        put(f'check_inputs/s7/r{k}.txt', j(o))
    put('check_inputs/s7/none.txt', 'tv always from 06:00 to 09:00\ntv never from 09:00 to 06:00\npump always when battery above 80\npump never when battery below 81\nlights only from 18:00 to 23:00\nlights always from 18:00 to 22:59\niron and tv never together\n'); put('check_inputs/s7/odd.txt', 'fridge always\ntv sometimes\n# x\npump from 09:00 to 15:00\npump only\ngeyser never from 25:00 to 03:00\n')
    put('check_inputs/s7/door.txt', open(os.path.join(ROOT, 'samples/door/rules.txt')).read())
    hb = H6.replace('battery 4800 Wh', 'battery file lithium.txt')
    put('samples/new-battery/lithium.txt', LI); put('samples/new-battery/house.txt', hb)
    put('check_inputs/s8/lithium.txt', LI); put('check_inputs/s8/house.txt', hb); put('check_inputs/s8/lead.txt', 'capacity 4800 Wh\nlowest 50 %\nstays 85 %\n'); put('check_inputs/s8/house-lead.txt', H6.replace('battery 4800 Wh', 'battery file lead.txt')); put('check_inputs/s8/house-old.txt', H6)
    put('check_inputs/s8/odd.txt', 'capacity 3000 Wh\nlowest 23 %\nstays 91 % below 50\nstays 77 % below 80\nstays 60 %\nmost in 420 W\nmost out 1150 W\n'); put('check_inputs/s8/house-odd.txt', H6.replace('battery 4800 Wh', 'battery file odd.txt'))
    for k in (1, 2, 3): put(f'check_inputs/s8/day{k}.txt', j(rday(R, L, [2900, 1300, 1500][k - 1], .2, [(200, 320)] if k == 2 else None, 16)))
    for k, (s, pk, zh) in enumerate(((5, 1250, [0, 3, 5, 9, 12, 20, 22]), (6, 1500, [1, 4, 6, 13, 19, 21]), (7, 1000, [0, 2, 5, 8, 11, 15, 22])), 1): year(random.Random(900 + s), f'check_inputs/s9/year{k}', 365, pk, zh)
    year(random.Random(77), 'samples/year', 365, 1200, [0, 3, 5, 9, 12, 20, 22])
    put('check_inputs/s10/house.txt', hb); put('check_inputs/s10/lithium.txt', LI)
    for k, (c, d, g) in enumerate(((4410, .91, .004), (5020, .83, .012), (3650, .97, .008)), 1): put(f'check_inputs/s10/log{k}.csv', j(learnlog(random.Random(60 + k), c, d, g)))
    put('samples/october/readings.csv', j(learnlog(random.Random(3), 4480, .86, .006)))


if __name__ == '__main__': main()
