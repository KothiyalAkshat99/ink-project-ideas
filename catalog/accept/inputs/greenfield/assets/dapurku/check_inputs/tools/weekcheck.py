#!/usr/bin/env python3
"""Reads a printed week and works it out again. usage: weekcheck.py PRINTED KITCHEN FIRST_DAY KEY.json
KEY: {"kitchen": "<least waste in rupiah as a fraction>"} (the plan must reach it) or {"kitchen": "yes" | "no"} (possible or not; the plan must keep the rules).
Only for kitchens whose log has nothing but `beli` lines in the units of bahan.txt. Prints what is wrong, or "as it should be". Standard library only."""
import json, os, re, sys
from datetime import date, timedelta
from fractions import Fraction as F
printed, K, first, key = sys.argv[1:5]; want = json.load(open(key))[os.path.basename(K.rstrip('/'))]; st = date.fromisoformat(first); bad = []
DAYS = 'senin selasa rabu kamis jumat sabtu minggu'.split()
def rows(f):
    f = os.path.join(K, f); return [l.strip() for l in open(f, encoding='utf-8') if l.strip() and l[0] != '#'] if os.path.exists(f) else []
def num(t): return sum(F(x.replace(',', '.')) for x in t.split())
keep = {a.split('|')[0].strip(): int(a.split()[-2]) for a in rows('bahan.txt')}; price = {a.split()[0]: int(a.split()[1]) for a in rows('harga.txt')}; fixed = dict(a.split() for a in rows('minggu.txt')); rules = [a.split() for a in rows('aturan.txt')]
rec, quick = {}, set()
for f in os.listdir(K + '/resep'):
    r = rows('resep/' + f); n = f[:-4]; rec[n] = {}
    if 'cepat' in r[0]: quick.add(n)
    for l in r[1:]: w = l.split(); rec[n][w[0]] = rec[n].get(w[0], 0) + num(' '.join(w[1:-1]))
inside = {}
for r in rules:
    if len(r) == 3 and r[1] == 'berisi': inside.setdefault(r[0], set()).add(r[2])
def deep(x, s):
    if x not in s:
        s.add(x)
        for y in inside.get(x, ()): deep(y, s)
    return s
lines = [l.rstrip() for l in open(printed, encoding='utf-8') if l.strip()]
def done(): print('\n'.join(bad[:12]) or 'as it should be'); sys.exit()
if not lines: bad.append('nothing printed'); done()
if lines[0] == 'tidak bisa':
    if want != 'no': bad.append('says tidak bisa and there is a week')
    done()
if want == 'no': bad.append('prints a week where there is none')
meals = []
for k in range(7):
    d = st + timedelta(k); f = any(r[0] == 'puasa' and r[1] <= str(d) <= r[3] for r in rules); fx = fixed.get(DAYS[d.weekday()])
    for m in (['sahur', 'buka'] if f else ['']):
        if fx == 'libur' and m != 'sahur': continue
        meals.append((d, m, fx if m != 'sahur' else None))
last = lines.pop(); got = []
if len(lines) != len(meals): bad.append(f'{len(lines)} meals instead of {len(meals)}'); done()
for l, (d, m, fx) in zip(lines, meals):
    q = re.fullmatch(r'(\S+) (\S+)(?: (sahur|buka))?  (\S+)', l)
    if not q or (q[1], q[2], q[3] or '') != (DAYS[d.weekday()], str(d), m): bad.append(f'expected {DAYS[d.weekday()]} {d} {m}: {l}'); done()
    n = q[4]
    if n not in rec: bad.append(f'no such dish: {n}'); done()
    if n in got: bad.append(f'{n} twice')
    if fx and n != fx: bad.append(f'{d} is fixed: {fx}')
    if not fx and n in fixed.values() and any(b == n and DAYS.index(a) in [x.weekday() for x, _, _ in meals] for a, b in fixed.items()): bad.append(f'{n} belongs to another day')
    if m == 'sahur' and n not in quick: bad.append(f'{d}: {n} is not cepat')
    ban = {r[2] for r in rules if r[0] == 'alergi'} | {x for r in rules if r[0] == 'tamu' and r[1] == str(d) for x in r[4:]}
    for i in rec[n]:
        if deep(i, set()) & ban: bad.append(f'{d}: {n} has {i}, and in it {", ".join(sorted(deep(i, set()) & ban))}')
    got.append(n)
lot = []
for l in rows('catatan.txt'): w = l.split(); b = date.fromisoformat(w[0]) + timedelta(keep[w[2]]); lot.append([b, w[0], w[2], num(' '.join(w[3:-1]))])
lot = sorted(x for x in lot if x[0] >= st)
for (d, m, _), n in zip(meals, got):
    for i, need in rec[n].items():
        for x in lot:
            if x[2] == i and x[0] >= d: t = min(x[3], need); x[3] -= t; need -= t
waste = sum((x[3] * price.get(x[2], 0) for x in lot if x[0] <= st + timedelta(6)), F(0)); q = re.match(r'terbuang: Rp ([\d.]+)', last)
if not q: bad.append('last line: ' + last)
elif int(q[1].replace('.', '')) != (2 * waste.numerator + waste.denominator) // (2 * waste.denominator): bad.append(f'this week wastes {float(waste):.2f}, printed {q[1]}')
if want not in ('yes', 'no') and waste > F(want): bad.append(f'wastes {float(waste):.2f}, {float(F(want)):.2f} is possible')
done()
