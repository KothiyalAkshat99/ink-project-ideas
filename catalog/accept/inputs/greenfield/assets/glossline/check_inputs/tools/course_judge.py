"""course_judge.py NOTEBOOK KNOWN COURSE : does the course keep the rules of docs/COURSE.md? (version 1 notebooks)"""
import sys, os
nb, known, out = sys.argv[1:4]
def recs(p): return [dict((l[1:].split(' ', 1) + [''])[:2] for l in b.split('\n')) for b in open(p, encoding='utf-8').read().strip('\n').split('\n\n')]
E = {r['id']: r['lx'] for r in recs(nb + '/dictionary.txt')}; S = {}
for n in sorted(os.listdir(nb + '/texts')):
    for r in recs(nb + '/texts/' + n)[1:]:
        S[r['ref']] = (r['tx'], set(r['li'].split()))
words = {w.lower() for w in open(known, encoding='utf-8').read().split()}; K = {i for i, w in E.items() if w.lower() in words}; left = {r: v for r, v in S.items() if '0' not in v[1]}; bad = []; n = 0
for l in open(out, encoding='utf-8').read().splitlines():
    if not l.strip(): continue
    n += 1; f = l.split('\t')
    if len(f) != 3: bad.append(f'line {n}: not three columns'); break
    if f[0] not in left: bad.append(f'line {n}: {f[0]} comes twice, has an unknown piece or does not exist'); break
    tx, li = left.pop(f[0]); new = li - K
    if f[2] != tx: bad.append(f'line {n}: that is not the sentence')
    if len(new) > 1: bad.append(f'line {n}: {f[0]} brings {len(new)} new words'); break
    if f[1] != (E[next(iter(new))] if new else '-'): bad.append(f'line {n}: the new word is not {f[1]}')
    if not new and any(len(v[1] - K) == 1 for v in left.values()): bad.append(f'line {n}: {f[0]} brings nothing new, though others would')
    K |= new
rest = [r for r, v in left.items() if len(v[1] - K) < 2]
if rest: bad.append(f'it stops after {n} sentences, but {rest[0]} would still fit')
print('\n'.join(bad[:6]) if bad else f'a good course, {n} sentences')
