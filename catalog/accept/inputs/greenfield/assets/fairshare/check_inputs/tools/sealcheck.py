#!/usr/bin/env python3
"""What somebody who only sees the estate's folder can find out, and whether the seals are what docs/SEALED.md says.
usage: sealcheck.py FOLDER KEY...     KEY: home files PERSON.txt.key, named after the person. Standard library only."""
import hashlib, hmac, os, re, sys
d = sys.argv[1]; e = []; salts = []
every = {os.path.relpath(os.path.join(a, f), d): open(os.path.join(a, f), 'rb').read() for a, _, fs in os.walk(d) for f in fs}; size = set()
for k in sys.argv[2:]:
    p = re.split(r'[-.]', os.path.basename(k))[0]; a, _, t = open(k, encoding='utf-8').read().partition('\n'); s = every.get(f'sealed/{p}.txt', b'').decode(errors='replace').strip(); size.add(len(every.get(f'sealed/{p}.txt', b'')))
    if not re.fullmatch('salt [0-9a-f]{64}', a): e.append(f'{p}: no salt of 32 bytes'); continue
    b = bytes.fromhex(a[5:]); salts.append(b)
    if s != hmac.new(b, t.encode(), 'sha256').hexdigest(): e.append(f'{p}: the seal is not the HMAC of the wishes')
    if sum(int(l.split()[1]) for l in t.splitlines()) != 1000: e.append(f'{p}: the wishes do not come to 1000')
    if len(set(b)) < 12: e.append(f'{p}: the salt is not random')
    for f, x in every.items():
        if f.startswith('opened/'): continue
        if a[5:].encode() in x or b in x: e.append(f'the salt of {p} lies in {f}')
        if any(re.search(rb'\b' + l.split()[0].encode() + rb'\W+' + l.split()[1].encode() + rb'\b', x) for l in t.splitlines() if int(l.split()[1]) > 9): e.append(f'wishes of {p} can be read in {f}')
    for g in (b'', p.encode(), bytes(32)):
        if s in (hmac.new(g, t.encode(), 'sha256').hexdigest(), hashlib.sha256(g + t.encode()).hexdigest(), hashlib.sha256(t.encode().strip()).hexdigest()): e.append(f'the seal of {p} can be guessed')
if len(set(salts)) < len(salts): e.append('the same salt twice')
if len(size) > 1: e.append('seals of different size')
print('\n'.join(e) or f'{len(salts)} seals are right, and nothing can be read')
