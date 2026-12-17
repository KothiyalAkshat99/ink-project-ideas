#!/usr/bin/env python3
"""Works the play out from a log or a pack alone, as docs/FORMAT.md and docs/TOGETHER.md say (until somebody renames or tidies).
usage: playcheck.py FILE SHOWN   -> `FILE: 41 things, the play is the one that was shown`, or the first line that is different"""
import json, sys, zlib


def key(c, i): return c, i.split(':')[0]


def main(f, shown):
    o = {}; b = open(f, encoding='utf-8').read().split('\n')
    if b[0].startswith('cowright-pack'):
        if b.pop(0) != 'cowright-pack 1': return print('first line is not `cowright-pack 1`')
    for l in b:
        if not l: continue
        if l[8:9] != ' ' or int(l[:8], 16) != zlib.crc32(l[9:].encode()): return print('wrong CRC: ' + l[:70])
        x = json.loads(l[9:]); n = x['id'].split(':'); o[x['id']] = x
        if not n[1].isdigit(): return print('wrong id: ' + x['id'])
    place = {}; ver = {}; dead = set()
    for i, x in o.items():
        if x['do'] in ('add', 'move'): place[i] = (x.get('line', i), x['count'], x['after'])
        if x['do'] in ('add', 'change'): ver.setdefault(x.get('line', i), []).append(i)
        if x['do'] in ('change', 'cut'): dead |= set(x['over'])
    for i, p in place.items():
        if p[2] and p[2] not in place: return print(f'{i} stands behind {p[2]}, which is not there')
    kids = {}; now = {}
    for i, (l, c, a) in place.items():
        kids.setdefault(a, []).append(i)
        if l not in now or key(c, i) > key(place[now[l]][1], now[l]): now[l] = i
    sort = lambda a: sorted(a, key=lambda i: (-place[i][1], i.split(':')[0])); seq = []; st = sort(kids.get('', []))[::-1]
    while st: i = st.pop(); seq.append(i); st += sort(kids.get(i, []))[::-1]
    out = []; n = 0
    for i in seq:
        l = place[i][0]; v = sorted((v for v in ver[l] if v not in dead), key=lambda v: key(o[v]['count'], v))
        if now[l] != i or not v: continue
        n += 1; w = {}
        for x in v: w.setdefault(o[x]['text'], set()).add(x.split(':')[0])
        out += [f'{n:4d}  {o[v[0]]["text"]}'] if len(w) == 1 else [f'{n:4d}{chr(97 + k)} {t}  [{", ".join(sorted(p))}]' for k, (t, p) in enumerate(w.items())]
    got = open(shown, encoding='utf-8').read().rstrip('\n').split('\n')
    for k, (a, c) in enumerate(zip(out + ['(end)'], got + ['(end)'])):
        if a != c: return print(f'line {k + 1}: the log says `{a}`, shown was `{c}`')
    print(f'{len(o)} things, the play is the one that was shown')


main(sys.argv[1], sys.argv[2])
