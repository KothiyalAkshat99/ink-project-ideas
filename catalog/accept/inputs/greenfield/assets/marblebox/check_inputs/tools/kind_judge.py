"""kind_judge.py lines KIND LANG FILE [DIFFERENT] : every line of FILE (text, tab, answer) is a problem of this kind: numbers that can be picked, one answer, all conditions, and that answer
kind_judge.py paper PAPER KINDS P A [SHARED]       : the same for a paper and its answers"""
import sys, re, os
from fractions import Fraction as Fr
U = {'m': (1, 'm'), 'cm': (.01, 'm'), 'km': (1000, 'm'), 's': (1, 's'), 'min': (60, 's'), 'h': (3600, 's'), 'kg': (1, 'kg'), 'g': (.001, 'kg'), 't': (1000, 'kg'), 'kN': (1000, 'N'), 'kJ': (1000, 'J'), 'kPa': (1000, 'Pa'), 'kW': (1000, 'W'), 'L': (.001, 'm3'), 'mL': (.000001, 'm3'), 'K': (1, 'K')}
def fac(u):
    f = Fr(1)
    for s, w, k in re.findall(r'([*/]?)([A-Za-z]+)(\d?)', u): f *= Fr(str(U.get(w, (1,))[0])) ** (int(k or 1) * (-1 if s == '/' else 1))
    return f
def root(x):
    x = Fr(x)
    if x < 0: raise ValueError
    import math
    a, b = math.isqrt(x.numerator), math.isqrt(x.denominator); return Fr(a, b) if a * a == x.numerator and b * b == x.denominator else Fr(math.isqrt(x.numerator * x.denominator * 10 ** 60), x.denominator * 10 ** 30)
def calc(f, e): return eval(re.sub(r'\d+(\.\d+)?(?![\w.])', lambda m: f'Fr("{m[0]}")' if f[max(0, m.start() - 2):m.start()] != '**' else m[0], f), {'Fr': Fr, 'sqrt': root, **e})
class Kind:
    def __init__(k, path, shared=None):
        W = {}; F = {}; k.v = {}; k.need = []; k.head = False; k.txt = {}; k.eq = None; k.bad = []
        if shared:
            for l in open(shared + '/facts.txt', encoding='utf-8'):
                if l.startswith('fact '): F[l.split()[1]] = l.strip()
            for l in open(shared + '/words.txt', encoding='utf-8'):
                m = re.match(r'word (\w+) en (.+?) so (.+)', l.strip())
                if m: W[m[1]] = (m[2], m[3])
        for l in open(path, encoding='utf-8').read().split('\n'):
            l = l.strip()
            if l.startswith('use '): l = F[l[4:].strip()]
            w = l.split()
            if not w or w[0][0] == '#': continue
            if w[0] == 'pick': k.v[w[1]] = ('pick', w[2], w[4], w[6], w[7])
            elif w[0] == 'fact': k.v[w[1]] = ('fact', w[2], w[3])
            elif w[0] == 'find':
                m = re.match(r'find (\w+) = (.+) in (\S+)$', l) or re.match(r'find (\w+) in (\S+) from (\S+) \.\. (\S+) where (.+?) = (.+)', l); k.find = m[1]
                if len(m.groups()) == 3: k.f, k.u = m[2].replace('^', '**'), m[3]
                else: k.u = m[2]; k.eq = (Fr(m[3]), Fr(m[4]), f'({m[5]})-({m[6]})'.replace('^', '**'))
            elif w[0] == 'need': k.need += [c.replace('^', '**') for c in l[5:].split(' and ')]
            elif l == 'by-head': k.head = True
            elif w[0] == 'wrong': k.bad.append(l.rsplit('"', 1)[1].strip().replace('^', '**'))
            elif w[0] in ('en', 'so'): k.txt[w[0]] = re.sub(r'\[(\w+)\]', lambda m: W[m[1]][w[0] == 'so'] if m[1] in W else (lambda s: s[0].upper() + s[1:])(W[m[1][0].lower() + m[1][1:]][w[0] == 'so']), l[3:].strip())
    def read(k, text, lang):
        """the numbers in the text, or None"""
        o = ''; N = []
        for i, p in enumerate(re.split(r'\{(\w+)\}', k.txt[lang])):
            if i % 2 == 0: o += re.escape(p)
            elif p == 'name': o += r"[^\d{}]+?"
            else: u = k.v[p][-1]; o += r'(\d+(?:\.\d+)?)' + ('' if u == '1' else ' ' + re.escape(u)); N.append(p)
        m = re.fullmatch(o, text); V = {}
        if not m: return None
        for n, s in zip(N, m.groups()):
            if V.setdefault(n, s) != s: return None
        return V
    def wrong(k, V, ans):
        """what is wrong with this problem, or None"""
        e = {}
        for n, d in k.v.items():
            if d[0] == 'fact': e[n] = Fr(d[1]) * fac(d[2]); continue
            if n not in V: return f'{n} is not in the text'
            x = Fr(V[n]); pl = max(len(a.partition('.')[2]) for a in (d[1], d[3]))
            if len(V[n].partition('.')[2]) != pl: return f'{n} is written {V[n]}'
            if not Fr(d[1]) <= x <= Fr(d[2]) or (x - Fr(d[1])) % Fr(d[3]): return f'{n} = {V[n]} cannot be picked'
            e[n] = x * fac(d[4])
        try:
            if k.eq:
                lo, hi, f = k.eq; q = fac(k.u); c, y1, y2 = (calc(f, {**e, k.find: Fr(i)}) for i in (0, 1, 2)); a = (y2 - 2 * y1 + c) / 2; b = y1 - c - a
                if a: d = b * b - 4 * a * c; R = {(-b + s * root(d)) / (2 * a) for s in (1, -1)} if d >= 0 else set()
                else: R = {-c / b} if b else set()
                R = [r / q for r in R if lo <= r / q <= hi]
                if len(R) != 1: return f'{len(R)} answers: ' + ' '.join(f'{float(r):.3f}' for r in R)
                x = R[0]
            else: x = calc(k.f, e) / fac(k.u)
        except (ValueError, ZeroDivisionError): return 'it cannot be worked out'
        g = {n: (Fr(V[n]) if n in V else Fr(d[1])) for n, d in k.v.items()}; g[k.find] = x; si = {**e, k.find: x * fac(k.u)}
        for c in k.need:
            m = re.match(r'(.+?)(<=|>=|<|>)(.+)', c); q = g if any(re.fullmatch(r'\w+', y.strip()) and y.strip() in g and not any(re.search(rf'\b{n}\b', z) for n in g) for y, z in ((m[1], m[3]), (m[3], m[1]))) else si; l, r = calc(m[1].strip(), q), calc(m[3].strip(), q)
            if not {'<': l < r, '>': l > r, '<=': l <= r, '>=': l >= r}[m[2]]: return f'needs {c.strip()}'
        if k.head:
            d = x.denominator; n = abs(x.numerator)
            while d % 10 == 0 or d % 2 == 0 or d % 5 == 0:
                if d % 2 == 0: d //= 2; n *= 5
                else: d //= 5; n *= 2
            if d != 1 or len(str(n).rstrip('0')) > 2: return f'{float(x)} is nothing for the head'
        m = re.fullmatch(r'(?:[A-D]  |\w+ = )(-?\d+(?:\.\d+)?)(?: x 10\^(-?\d+))?' + ('' if k.u == '1' else ' ' + re.escape(k.u)), ans)
        if not m: return f'the answer is written {ans!r}'
        p = Fr(10) ** int(m[2] or 0)
        if abs(Fr(m[1]) * p - x) > p / 2 / 10 ** len(m[1].partition('.')[2]): return f'the answer is {float(x):.5g} and not {ans}'
def four(k, V, n):
    """are there three wrong answers for these numbers (docs/CHOICES.md), if answers are written with n digits? Kinds with a formula only"""
    e = {x: Fr(d[1]) * fac(d[2]) if d[0] == 'fact' else Fr(V[x]) * fac(d[4]) for x, d in k.v.items()}; x = calc(k.f, e) / fac(k.u); C = [x]; look = lambda y: f'{float(y):.{n - 1}e}'
    for f in k.bad + [10, Fr(1, 10)]:
        try: y = x * f if not isinstance(f, str) else calc(f, e) / fac(k.u)
        except (ValueError, ZeroDivisionError): continue
        if not (x > 0 and y <= 0) and all(abs(y - z) >= max(abs(y), abs(z)) / 20 and look(y) != look(z) for z in C): C.append(y)
    return len(C) > 3
def lines(kind, lang, f, different=0):
    k = Kind(kind); L = [l for l in open(f, encoding='utf-8').read().split('\n') if l]; S = set()
    for i, l in enumerate(L):
        t, _, a = l.partition('\t'); V = k.read(t, lang)
        if V is None: return f'line {i + 1} is not a problem of this kind: {t[:60]}'
        w = k.wrong(V, a)
        if w: return f'line {i + 1}: {w}'
        S.add(tuple(V.items()))
    return f'{len(L)} good ones' + (f', {len(S)} different' if len(S) < int(different) or not different else ', enough different')
def paper(pf, kinds, p, a, shared=None):
    I = []; lang = 'en'; title = ''; ch = False
    for l in open(pf, encoding='utf-8').read().split('\n'):
        w = l.split()
        if l.startswith('title '): title = l[6:].strip()
        elif l.startswith('lang '): lang = w[1]
        elif l.strip() == 'choices': ch = True
        elif len(w) == 2 and w[0].isdigit(): I += [w[1]] * int(w[0])
    P = open(p, encoding='utf-8').read(); A = open(a, encoding='utf-8').read().rstrip('\n').split('\n'); B = P.rstrip('\n').split('\n\n')
    if B[0] != title or A[:2] != [title + ' - answers', '']: return 'the title'
    if len(B) - 1 != len(I) or len(A) - 2 != len(I): return f'{len(B) - 1} problems and {len(A) - 2} answers, it should be {len(I)}'
    if any(len(l) > 72 or l != l.rstrip() for l in P.split('\n')): return 'a line is too long or has blanks at the end'
    K = {}; S = set()
    for i, n in enumerate(I):
        L = B[i + 1].split('\n'); h = f'{i + 1:2}. '; k = K[n] = K.get(n) or Kind(f'{kinds}/{n}.kind', shared)
        if not L[0].startswith(h) or not A[i + 2].startswith(h) or any(l[:4] != '    ' for l in L[1:]): return f'problem {i + 1}: number or column'
        L = [l[4:] for l in L]; C = L[-4:] if ch else []; T = L[:-4] if ch else L; ans = A[i + 2][4:]
        for x, y in zip(T, T[1:]):
            if len(x) + 1 + len(y.split()[0]) <= 68: return f'problem {i + 1}: there was room for one more word'
        V = k.read(' '.join(T), lang)
        if V is None: return f'problem {i + 1} is not {n}: {" ".join(T)[:60]}'
        w = k.wrong(V, ans)
        if w: return f'problem {i + 1}: {w}'
        if ch and ([c[:3] for c in C] != ['A  ', 'B  ', 'C  ', 'D  '] or ans not in C or len(set(c[3:] for c in C)) < 4): return f'problem {i + 1}: the four answers'
        q = (n, tuple(V.items()))
        if q in S: return f'problem {i + 1} is there twice'
        S.add(q)
    return f'a good paper, {len(I)} problems'
if __name__ == "__main__": print((lines if sys.argv[1] == 'lines' else paper)(*sys.argv[2:]))
