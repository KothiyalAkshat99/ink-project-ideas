#!/usr/bin/env python3
"""Checks a quiz paper against a key of every question that may be asked. usage: quizcheck.py PAPER KEY.json K [MINKINDS]
Prints what is wrong, or "fair". Standard library only."""
import json, re, sys
key = json.load(open(sys.argv[2], encoding='utf-8')); K = int(sys.argv[3]); out = []; qs = []
for l in open(sys.argv[1], encoding='utf-8'):
    l = l.rstrip()
    m = re.match(r'(\d+)\. (.*)', l)
    if m: qs.append([int(m[1]), m[2], []]); continue
    m = re.match(r'\s+([a-d])\) (.*)', l)
    if m and qs: qs[-1][2].append((m[1], m[2])); continue
    if l.strip(): out.append('a line that does not belong: ' + l[:60])
if [q[0] for q in qs] != list(range(1, min(K, len(key)) + 1)): out.append(f'{len(qs)} questions, numbered {[q[0] for q in qs][:5]}..., wanted 1 to {min(K, len(key))}')
if len({q[1] for q in qs}) != len(qs): out.append('a question twice')
for n, q, a in qs:
    if q not in key: out.append(f'{n}. may not be asked: {q}'); continue
    if [x for x, _ in a] != list('abcd'): out.append(f'{n}. does not have answers a to d'); continue
    v = [t for _, t in a]; good = [t for t in v if t.lower() == key[q]['right'].lower()]
    if len(good) != 1: out.append(f'{n}. {len(good)} right answers: {q}')
    if len({t.lower() for t in v}) != 4: out.append(f'{n}. the same answer twice')
    year = key[q]['right'].isdigit()
    for t in v:
        if t in good: continue
        if year and not re.fullmatch(r'1[78]\d\d|19\d\d|20\d\d', t): out.append(f'{n}. not a year: {t}')
        if not year and t not in key[q]['wrong']: out.append(f'{n}. arguable or from nowhere: {t} ({q})')
pos = [next((x for x, t in a if t.lower() == key[q]['right'].lower()), '') for n, q, a in qs if q in key]
if len(pos) >= 12 and max(pos.count(x) for x in 'abcd') > len(pos) * .6: out.append('the right answer is nearly always the same letter')
print('\n'.join(out) or 'fair')
