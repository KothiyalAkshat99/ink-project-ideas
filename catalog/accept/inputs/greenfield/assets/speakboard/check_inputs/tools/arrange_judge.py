"""arrange_judge.py TALK BOARDS [HITS LIGHTS] : can everything be said with these boards, and how much work is it on average?"""
import sys, re, collections
talk, boards = sys.argv[1:3]; maxh, maxl = (float(x) for x in sys.argv[3:5]) if len(sys.argv) > 3 else (9, 24)
B = collections.OrderedDict(); cur = None; bad = []
for l in open(boards, encoding='utf-8').read().split('\n'):
    t = l.strip()
    if not t or t[0] == '#' or re.fullmatch(r'dwell \d+', t): continue
    if t.startswith('board '): cur = t[6:].strip(); B[cur] = []; continue
    if cur is None: bad.append('cells before the first board'); break
    B[cur].append([(c.partition(' = ')[2] or c).strip() for c in t.split('|')])
if not B or len(B) > 4: bad.append(f'{len(B)} boards')
for n, r in B.items():
    if len(r) > 8 or any(len(x) > 8 for x in r): bad.append(f'{n} has more than 8 rows or cells')
    if any(len(c) > 24 for x in r for c in x): bad.append(f'{n} has a cell longer than 24')
if bad: print('\n'.join(bad)); sys.exit()
first = next(iter(B)); D = {first: (0, 0)}; todo = [first]; C = {}
while todo:
    n = todo.pop(0)
    for i, r in enumerate(B[n]):
        for j, c in enumerate(r):
            w = (D[n][0] + 2, D[n][1] + i + j); g = re.fullmatch(r'\{go (.+)\}', c)
            if g and g[1] in B and (g[1] not in D or w < D[g[1]]): D[g[1]] = w; todo.append(g[1])
for n in D:
    for i, r in enumerate(B[n]):
        for j, c in enumerate(r):
            w = (D[n][0] + 2, D[n][1] + i + j); C[c] = min(C.get(c, w), w)
miss = [c for c in list("abcdefghijklmnopqrstuvwxyz'") + ['{space}', '{undo}', '{clear}', '{speak}'] if c not in C]
if miss: print('cannot be reached: ' + ' '.join(miss)); sys.exit()
INF = (10 ** 9, 0); cache = {}
def cost(s):
    if s in cache: return cache[s]
    W = s.split(); K = len(W); b = [[INF, INF] for _ in range(K + 1)]; b[0][0] = (0, 0)
    for i in range(K):
        for sp in (0, 1):
            h, l = b[i][sp]
            if h >= INF[0]: continue
            for k in range(1, K - i + 1):
                c = C.get(' '.join(W[i:i + k])) if k > 1 or len(W[i]) > 1 else None
                if c: b[i + k][0] = min(b[i + k][0], (h + c[0], l + c[1]))
            L = [C[x] for x in W[i]] + ([C['{space}']] if sp else []); b[i + 1][1] = min(b[i + 1][1], (h + sum(x[0] for x in L), l + sum(x[1] for x in L)))
    cache[s] = min(b[K]); return cache[s]
S = [l.strip() for l in open(talk, encoding='utf-8') if l.strip()]; h = sum(cost(s)[0] for s in S) / len(S); l = sum(cost(s)[1] for s in S) / len(S)
print(f"{'good' if h <= maxh and l <= maxl else 'too much work'}: {h:.2f} hits and {l:.2f} lights for a sentence")
