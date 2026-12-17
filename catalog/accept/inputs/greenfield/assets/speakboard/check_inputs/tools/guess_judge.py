"""guess_judge.py make TALK QUESTIONS            : all questions that come up when this talk is typed
guess_judge.py score LEARNT TALK ANSWERS PERCENT [first|MODEL] : letters still to hit with these answers against the two simple ways, which learn from LEARNT; first: against the first way only.
  MODEL: if no word from a single day can be read in the model (since talk is kept private, docs/FORGET.md), 60 of 100 of the first way are enough"""
import sys, re, collections
def talk(f):
    D = []
    for l in open(f, encoding='utf-8').read().split('\n'):
        if re.fullmatch(r'\d{4}-\d\d-\d\d', l): D.append([])
        elif l.strip(): D[-1].append(re.findall(r"[a-z0-9']+", l.lower()))
    return D
def ways(D):
    for d in D:
        for i, s in enumerate(d):
            for j, w in enumerate(s): yield d[:i], s[:j], w
if sys.argv[1] == 'make':
    with open(sys.argv[3], 'w', encoding='utf-8') as o:
        for today, words, w in ways(talk(sys.argv[2])):
            for k in range(len(w)): o.write(' / '.join(' '.join(s) for s in today) + ' | ' + ' '.join(words) + ' | ' + w[:k] + '\n')
    sys.exit()
L, H = talk(sys.argv[2]), talk(sys.argv[3]); A = open(sys.argv[4], encoding='utf-8').read().split('\n'); uni = collections.Counter(w for d in L for s in d for w in s); bi = collections.defaultdict(collections.Counter)
for d in L:
    for s in d:
        for a, b in zip(['^'] + s, s): bi[a][b] += 1
U = sorted(uni, key=lambda w: (-uni[w], w)); bad = []; n = 0; tot = [0, 0, 0]; memo = {}
def simple(words, pre, two):
    p = (words[-1] if words else '^') if two else ''
    if (p, pre, two) not in memo:
        o = [w for w in sorted(bi[p], key=lambda w: (-bi[p][w], w)) if w.startswith(pre)][:6] if two else []
        for w in U:
            if len(o) == 6: break
            if w.startswith(pre) and w not in o: o.append(w)
        memo[p, pre, two] = o
    return memo[p, pre, two]
for today, words, w in ways(H):
    got = [None] * 3
    for k in range(len(w)):
        if n >= len(A): print('answers are missing'); sys.exit()
        a = A[n].split('\t') if A[n] else []; n += 1
        if (len(a) > 6 or len(set(a)) < len(a) or any(not x.startswith(w[:k]) or not x for x in a)) and len(bad) < 3: bad.append(f'line {n}: {A[n - 1]!r} is no answer to {w[:k]!r}')
        for i, o in enumerate((a, simple(words, w[:k], 0), simple(words, w[:k], 1))):
            if got[i] is None and w in o: got[i] = k
    for i in range(3): tot[i] += len(w) if got[i] is None else got[i]
if len([x for x in A[n:] if x]): bad.append('more answers than questions')
x = sys.argv[6] if len(sys.argv) > 6 else ''; most = float(sys.argv[5]); first = x == 'first'
if x and not first:
    days = collections.defaultdict(set); have = set(re.findall(r"[a-z0-9']+", open(x, 'rb').read().decode('utf-8', 'replace').lower()))
    for i, d in enumerate(L):
        for s in d:
            for w in s: days[w].add(i)
    if not any(w in have for w, d in days.items() if len(d) == 1 and len(w) > 4): first = True; most = 60
p = 100 * tot[0] / (tot[1] if first else min(tot[1:]))
print('\n'.join(bad) if bad else f"{'clearly better' if p <= most else 'not better enough'}: {tot[0]} letters, the simple ways {tot[1]} and {tot[2]}, {p:.1f} of 100")
