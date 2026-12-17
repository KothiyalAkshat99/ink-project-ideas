#!/usr/bin/env python3
"""Somebody with one key and a pile of sticks: prints everything that can be read with them (docs/WIRE.md).
usage: onlooker.py [--old] ME.key STICK...     --old: an old program, which knows version 1 only. With KEY `-`: somebody without a key.
One line per message, sorted: epoch number (open: 0), time, name, kind, text. Then `cannot read: N` and, if it is so, what is wrong with the sticks: a signature, a fresh key or a nonce used twice, an epoch key given out twice, a text lying open."""
import json, sys, zlib
sys.dont_write_bytecode = True
import hmwire as W
a = sys.argv[1:]; old = '--old' in a; a = [x for x in a if x != '--old']; me = W.Me(open(a[0]).read()) if a[0] != '-' else None
es = {}; bad = []; keys = {}; no = {}; fresh = set(); nonces = set(); shut = 0; out = []; kinds = {}
for p in a[1:]:
    b = open(p, 'rb').read(); l, broken = W.unstick(b)
    if b[:4] != b'HMS1' or broken: bad.append(p + ' is not a whole stick')
    for e in l: es[W.ident(e)] = e
for i, e in es.items():
    if e[:2] != b'HM' or e[2] not in (1, 2) or not W.verify(e[12:44], e[:-64], e[-64:]): bad.append('an envelope is not right'); continue
    kinds[e[2], e[3]] = kinds.get((e[2], e[3]), 0) + 1
    if e[2] == 1 and e[3] == 2:
        for k in range(e[56]):
            f = e[65 + 88 * k:97 + 88 * k]
            if f in fresh: bad.append('a fresh key is used twice')
            fresh.add(f)
        if me:
            k, r = W.open_letter(me, e)
            if k:
                if k in keys.values(): bad.append('an epoch key is given out twice')
                keys[bytes.fromhex(i[:16])] = k; no[bytes.fromhex(i[:16])] = r['no']
            elif r == 'bad': bad.append('a key letter does not open')
for i, e in es.items():
    if e[3] == 2 or e[2] not in (1, 2) or (old and e[2] != 1): shut += old and e[2] == 2; continue
    if e[3] == 1:
        if (e[4:12], e[44:56]) in nonces: bad.append('a nonce is used twice')
        nonces.add((e[4:12], e[44:56]))
        b = None
        for k in [keys[e[4:12]]] if e[4:12] in keys else keys.values(): b = b or W.unseal(k, e[44:56], e[56:-64], e[:56])      # tries what it has
        if b is None: shut += 1; continue
        if e[2] == 2: b = zlib.decompress(b, -15)
    else: b = e[56:-64]
    o = json.loads(b)
    if o['k'] in ('say', 'help', 'calm'): out.append(f'{no.get(e[4:12], 0)}  {o["t"]}  {o["n"]}  {o["k"]}  {o["x"]}')
print('\n'.join(sorted(out) + [f'cannot read: {shut}'] + sorted(set(bad)) + (['version 2: ' + str(kinds.get((2, 1), 0))] if (2, 1) in kinds else [])))
