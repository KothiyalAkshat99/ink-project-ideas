#!/usr/bin/env python3
"""Reads a printed family book. usage: bookcheck.py BOOK layout|entries|index
layout: every rule of the page that is broken, or "layout ok". entries: the text of every entry, one per line, page breaks and line breaks undone.
index: wrong or missing page numbers of the index, or "index ok". Standard library only."""
import re, sys
raw = open(sys.argv[1], encoding='utf-8').read(); pages = [p.split('\n') for p in raw.rstrip('\n\f').split('\f')]
bad = []; body = []
for n, p in enumerate(pages, 1):
    while p and not p[-1].strip(): p.pop()
    if len(p) > 40: bad.append(f'page {n} has {len(p)} lines')
    for l in p:
        if len(l) > 56: bad.append(f'page {n}: {len(l)} characters: {l.strip()[:30]}')
    if not p or p[-1].strip() != f'page {n}': bad.append(f'page {n} does not end with its number'); body.append(p); continue
    k = (56 - len(p[-1].strip())) / 2
    if abs((len(p[-1]) - len(p[-1].lstrip())) - k) > 1: bad.append(f'the number of page {n} is not in the middle')
    body.append(p[:-1])
ents = []; idx = []; inidx = False
for n, p in enumerate(body, 1):
    first = next((l for l in p if l.strip()), '')
    if not inidx and first and not re.match(r'(\d+(\.\d+)*\. |G[eé]n[eé]ration \d+$|(Names|Noms)$)', first): bad.append(f'page {n} begins in the middle of an entry')
    last = [l for l in p if l.strip()]
    if last and re.match(r'G[eé]n[eé]ration \d+$', last[-1]): bad.append(f'a generation line alone at the end of page {n}')
    for l in p:
        if l.strip() in ('Names', 'Noms') and not l.startswith(' '): inidx = True; continue
        if not l.strip(): continue
        if inidx: idx.append(l.strip()); continue
        if re.match(r'\d+(\.\d+)*\. ', l): ents.append([n, l.strip()])
        elif re.match(r'G[eé]n[eé]ration \d+$', l): ents.append([n, l.strip()])
        elif ents: ents[-1][1] += ' ' + l.strip()
mode = sys.argv[2]
if mode == 'layout': print('\n'.join(bad) or 'layout ok')
elif mode == 'entries': print('\n'.join(re.sub(r'\s+', ' ', t) for _, t in ents))
else:
    got = {}; cur = ''
    for l in idx:
        cur = (cur + ' ' + l).strip(); m = re.match(r'(.*?), ((?:\d+, )*\d+)$', cur)
        if m: got[m[1]] = {int(x) for x in m[2].split(', ')}; cur = ''
    out = []
    true = {}
    for n, t in ents:
        m = re.match(r'[\d.]+\. (.*)', t)
        if not m: continue
        g = max((g for g in got if m[1] == g or m[1].startswith(g + ' ')), key=len, default=None)
        if g is None: out.append(f'not in the index: {m[1][:40]}')
        else: true.setdefault(g, set()).add(n)
    for nm, ps in got.items():
        if true.get(nm, set()) != ps: out.append(f'{nm}: index says {sorted(ps)}, found on {sorted(true.get(nm, set()))}')
    keys = list(got); order = [k.split()[-1] for k in keys]
    import unicodedata
    f = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c))
    if [f(x) for x in order] != sorted(f(x) for x in order): out.append('the index is not in order of the last name')
    print('\n'.join(out) or 'index ok')
