"""reads songs as `write` writes them, and knows the rules of docs/HARMONY.md and docs/SIGHT.md; made for the judges, not from the reference"""
import re, itertools
from fractions import Fraction as Fr
V = ('fasi', 'kanokano', 'tenoa', 'laulalo'); ST = {3: 0, 4: 2, 5: 4, 6: 5, 7: 7, 8: 9, 9: 11}; KEY = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def doh(k): return 60 + KEY[k[0]] + k.count('#') - k[1:].count('b')
def step(t): return int(t[0]) - 3 + 7 * (t.count("'") - t.count(','))
def half(t): return ST[int(t[0])] + ('x' in t) + 12 * (t.count("'") - t.count(','))
def read(path):
    """-> dict: head, voices {name: [(start, length, number or None)]}, chords, bars"""
    s = dict(title=None, key='C', time='4/4', speed='80', v={}, chords=None); bars = {}
    for l in open(path, encoding='utf-8').read().split('\n'):
        w = l.split(None, 1)
        if not w or l[0] == '#': continue
        if w[0] in V: bars.setdefault(w[0], []).extend(re.split(r'\|\|?', w[1].strip())[1:-1])
        elif w[0] == 'chords': s['chords'] = w[1].split()
        elif w[0] != 'lea': s[w[0]] = w[1] if len(w) > 1 else ''
    for n, B in bars.items():
        E = []; t = Fr(0)
        for b in B:
            for c in re.split('[:/]', b):
                it = re.findall(r"[3-9]x?(?:'+|,+)?|[-0]", c)
                if ''.join(it) != c or not it: raise ValueError(f'{n}: a beat {c!r}')
                for x in it:
                    u = Fr(1, len(it))
                    if x == '-': E[-1][1] += u
                    else: E.append([t, u, None if x == '0' else x])
                    t += u
        s['v'][n] = [tuple(e) for e in E]; s['bars'] = len(B); s['beats'] = t
    s['cells'] = {n: B for n, B in bars.items()}; return s
def sight(E, level, per):
    """what is wrong with a line for first sight, or None"""
    T = [e[2] for e in E]; L = [e[1] for e in E]
    if None in T: return 'silence'
    H = [step(t) for t in T]; X = [i for i, t in enumerate(T) if 'x' in t]; D = [b - a for a, b in zip(H, H[1:])]
    if T[0] not in ('3', '5', '7'): return f'begins on {T[0]}'
    if T[-2:] not in (['4', '3'],) + (() if level == 1 else (['9', "3'"], ['9,', '3'])): return f'ends with {T[-2:]}'
    if L[-1] != per or E[-1][0] % per: return 'the last tone does not fill the last bar'
    if H.count(max(H)) > 1: return 'the highest tone comes twice'
    if any(a == b == c for a, b, c in zip(T, T[1:], T[2:])): return 'three times the same'
    lo, hi, big = {1: (0, 5, 1), 2: (-1, 7, 2)}.get(level, (-3, 9, 4))
    if min(H) < lo or max(H) > hi: return 'too high or too low'
    if max(map(abs, D)) > big: return f'a leap of {max(map(abs, D))} steps'
    for a, b in zip(D, D[1:] + [0]):
        if abs(a) > 2 and b != (-1 if a > 0 else 1): return 'after a leap no step back'
    if level > 1 and max(map(abs, D)) < (2 if level == 2 else 3): return 'no leap'
    if level == 4 and not (len(X) == 1 and T[X[0]].startswith('6x') and 0 < X[0] < len(T) - 1 and T[X[0] - 1] == T[X[0] + 1] == T[X[0]].replace('6x', '7')) or level < 4 and X: return 'the struck one'
    pairs = 0
    for t, u, _ in E[:-1]:
        if u == 2 and t % per % 2: return 'two beats on an even beat'
        if u == Fr(1, 2): pairs += 1
        elif u not in (1, 2): return f'a length of {u}'
        if u == 1 and t.denominator > 1: return 'not on the beat'
    if level < 3 and pairs or level >= 3 and not pairs: return 'two tones in a beat'
C3 = {'1': (0, 4, 7), '2': (2, 5, 9), '4': (5, 9, 0), '5': (7, 11, 2), '57': (7, 11, 2, 5), '6': (9, 0, 4)}
NEXT = {'1': '1 1b 2 2b 4 4b 5 5b 57 6', '2': '5 5b 57', '4': '1 1b 2 2b 5 5b 57', '5': '1 1b 6 57 5 5b', '57': '1 6', '6': '2 2b 4 4b 5 5b'}
RANGE = ((60, 79), (55, 74), (48, 67), (40, 62))
def stands(c, m, k, last):
    """one chord alone; m from fasi to laulalo"""
    tri = C3[c.rstrip('b')]; pc = [(x - k) % 12 for x in m]
    if any(not a <= x <= b for x, (a, b) in zip(m, RANGE)): return 'range'
    if not m[0] >= m[1] >= m[2] >= m[3]: return 'crossing'
    if m[0] - m[1] > 12 or m[1] - m[2] > 12: return 'far'
    if pc[3] != tri[1 if c.endswith('b') else 0] or not set(pc) <= set(tri) or set(tri) - set(pc) - ({2} if c == '57' else {7} if c == '1' and last else set()): return 'missing'
    if pc.count(11) > 1 or c == '57' and pc.count(5) > 1 or c not in ('2', '6') and pc.count(tri[1]) > 1: return 'double'
def goes(c, a, d, b, k):
    """from chord c with tones a to chord d with tones b"""
    m = [y - x for x, y in zip(a, b)]
    for i, j in itertools.combinations(range(4), 2):
        if m[i] and m[j] and (a[i] - a[j]) % 12 == (b[i] - b[j]) % 12 and (a[i] - a[j]) % 12 in (0, 7): return f'parallel {V[i]} {V[j]}'
    if m[0] * m[3] > 0 and abs(m[0]) > 2 and (b[0] - b[3]) % 12 in (0, 7): return 'hidden'
    for i in range(4):
        p = (a[i] - k) % 12
        if c[0] == '5' and p == 11 and d in ('1', '1b', '6') and m[i] != 1: return f'leading {V[i]}'
        if c == '57' and p == 5 and d != '57' and m[i] != -1: return f'seventh {V[i]}'
        if abs(m[i]) in (6, 10, 11) or abs(m[i]) > (7 if i in (1, 2) else 12): return f'leap {V[i]}'
        if i and (b[i] > a[i - 1] or b[i - 1] < a[i]): return f'overlap {V[i]}'
    if c != d and d not in NEXT[c.rstrip('b')].split(): return 'order'
def four(s):
    """what is wrong with a song in four voices with chords, or None"""
    if set(s['v']) != set(V) or not s['chords']: return 'not four voices with chords'
    if len({tuple((t, u) for t, u, _ in E) for E in s['v'].values()}) > 1: return 'the voices do not move together'
    k = doh(s['key']); n = len(s['chords']); C = s['chords']
    if any(len(E) != n or any(y is None for _, _, y in E) for E in s['v'].values()): return 'chords and tones are not as many'
    T = [tuple(k - o + half(s['v'][v][i][2]) for v, o in zip(V, (0, 0, 12, 24))) for i in range(n)]
    if any(c not in NEXT and c not in ('1b', '2b', '4b', '5b') for c in C): return 'a chord that is none'
    for i in range(n):
        w = stands(C[i], T[i], k, i == n - 1) or i and goes(C[i - 1], T[i - 1], C[i], T[i], k)
        if w: return f'chord {i + 1}: {w}'
    if C[0] != '1' or C[-1] != '1' or C[-2] not in ('5', '57'): return 'begin or end'
def possible(M, k):
    """is there any way to four voices under these tones: every chord, every row"""
    S = None
    for i, m in enumerate(M):
        A = [(c, (m, a, t, b)) for c in [*NEXT, '1b', '2b', '4b', '5b'] if (m - k) % 12 in C3[c.rstrip('b')] for a in range(55, min(m, 74) + 1) if (a - k) % 12 in C3[c.rstrip('b')] for t in range(48, min(a, 67) + 1) if (t - k) % 12 in C3[c.rstrip('b')] for b in range(40, min(t, 62) + 1) if (b - k) % 12 in C3[c.rstrip('b')]]; A = [x for x in A if not stands(x[0], x[1], k, i == len(M) - 1)]
        if i in (0, len(M) - 1): A = [x for x in A if x[0] == '1']
        if i == len(M) - 2: A = [x for x in A if x[0] in ('5', '57')]
        S = A if S is None else [x for x in A if any(not goes(p[0], p[1], x[0], x[1], k) for p in S)]
        if not S: return False
    return True
