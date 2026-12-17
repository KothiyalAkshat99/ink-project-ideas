"""Reference model of marblebox: python3 marbleref.py COMMAND ...   (env REF_STAGE, REF_BUG)"""
import sys, os, re, json, random, itertools, math
from fractions import Fraction as Fr
STAGE = int(os.environ.get('REF_STAGE') or 10); BUG = os.environ.get('REF_BUG') or ''
class Fail(Exception): pass
class No(Exception): pass          # these numbers do not work
# ---------- numbers
def places(s): return len(s.partition('.')[2])
def sig(s): return max(1, len(s.replace('.', '').replace('-', '').lstrip('0')))
def hround(x, k):
    """to k places after the point (k may be below 0), half up"""
    p = Fr(10) ** k; a = abs(x) * p; n = (2 * a.numerator + a.denominator) // (2 * a.denominator) if BUG != 'even' else round(a); return (-1 if x < 0 else 1) * Fr(n) / p
def plain(x, k): n = abs(x) * 10 ** k; assert n.denominator == 1; s = str(n.numerator).zfill(k + 1); return ('-' if x < 0 and n else '') + (s[:-k] + '.' + s[-k:] if k else s)
def expo(x):
    x = abs(x); e = len(str(x.numerator)) - len(str(x.denominator)) - 1
    while x >= Fr(10) ** (e + 1): e += 1
    return e
def rsig(x, n): return hround(x, n - 1 - expo(x)) if x else x
def short(x): s = plain(hround(x, 3), 3); return s.rstrip('0').rstrip('.')
def write(x, n):
    if n is None or STAGE < 4: return short(x)
    if not x: return '0'
    y = rsig(x, n); e = expo(y)
    if e > n - 1 or abs(y) < Fr(1, 1000): return plain(hround(y / Fr(10) ** e, n - 1), n - 1) + f' x 10^{e}'
    return plain(y, n - 1 - e)
def root(x):
    if x < 0: raise No('does not fit')
    a, b = math.isqrt(x.numerator), math.isqrt(x.denominator)
    if a * a == x.numerator and b * b == x.denominator: return Fr(a, b), True
    return Fr(math.isqrt(x.numerator * x.denominator * 10 ** 80), x.denominator * 10 ** 40), False
# ---------- units
BASE = {'m': (1, 0, 0, 0), 'g': (0, 1, 0, 0), 's': (0, 0, 1, 0), 't': (0, 1, 0, 0), 'min': (0, 0, 1, 0), 'h': (0, 0, 1, 0), 'N': (1, 1, -2, 0), 'J': (2, 1, -2, 0), 'W': (2, 1, -3, 0), 'Pa': (-1, 1, -2, 0), 'L': (3, 0, 0, 0), 'K': (0, 0, 0, 1)}
FAC = {'g': Fr(1, 1000), 't': Fr(1000), 'min': Fr(60), 'h': Fr(3600), 'L': Fr(1, 1000)}; PRE = {'k': Fr(1000), 'c': Fr(1, 100), 'm': Fr(1, 1000)}
UN = {u: (FAC.get(u, Fr(1)), d) for u, d in BASE.items()}
for u in ('m', 'g', 'N', 'J', 'W', 'Pa'):
    for p, f in PRE.items(): UN.setdefault(p + u, (f * UN[u][0], UN[u][1]))
UN['mL'] = (Fr(1, 10 ** 6), BASE['L'])
def unit(s):
    """-> (factor, dimension) or None"""
    if STAGE < 4: return Fr(1), None
    f = Fr(1); d = [0] * 4
    if s == '1': return f, tuple(d)
    for sg, w in re.findall(r'([*/]?)([^*/]+)', s):
        m = re.fullmatch(r'([A-Za-z]+)(\d?)', w)
        if not m or m[1] not in UN: return None
        k = int(m[2] or 1) * (-1 if sg == '/' else 1); f *= UN[m[1]][0] ** k; d = [a + k * b for a, b in zip(d, UN[m[1]][1])]
    return f, tuple(d)
ZERO = (0, 0, 0, 0)
# ---------- formulas
class Node:
    def __init__(n, k, v=None, a=None, b=None, pos=0, s=0, e=0): n.k, n.v, n.a, n.b, n.pos, n.s, n.e = k, v, a, b, pos, s, e
def formula(t, names):
    T = [(m[0], m.start()) for m in re.finditer(r'\d+(?:\.\d+)?|[A-Za-z_]\w*|\S', t)]; i = 0
    def peek(): return T[i][0] if i < len(T) else None
    def take(x=None):
        nonlocal i
        if i >= len(T) or x and T[i][0] != x: raise Fail('the formula stops in the middle' if i >= len(T) else f'I do not understand {T[i][0]} in the formula')
        i += 1; return T[i - 1]
    def atom():
        x, p = take()
        if x == '(':
            n = add(); q = take(')'); n.s, n.e = p, q[1] + 1; return n
        if x == 'sqrt': take('('); n = add(); q = take(')'); return Node('sqrt', None, n, None, p, p, q[1] + 1)
        if x[0].isdigit(): return Node('num', x, None, None, p, p, p + len(x))
        if re.match(r'[A-Za-z_]', x):
            if x not in names: raise Fail(f'there is no {x}')
            return Node('name', x, None, None, p, p, p + len(x))
        raise Fail(f'I do not understand {x} in the formula')
    def pw():
        n = atom()
        while peek() == '^':
            p = take()[1]; x, q = take()
            if x not in ('2', '3'): raise Fail('only ^2 and ^3')
            n = Node('^', int(x), n, None, p, n.s, q + 1)
        return n
    def mul():
        n = pw()
        while peek() in ('*', '/'): o, p = take(); r = pw(); n = Node(o, None, n, r, p, n.s, r.e)
        return n
    def add():
        n = mul()
        while peek() in ('+', '-'): o, p = take(); r = mul(); n = Node(o, None, n, r, p, n.s, r.e)
        return n
    n = add()
    if i < len(T): raise Fail(f'I do not understand {T[i][0]} in the formula')
    n.t = t; return n
def used(n, o=None):
    o = [] if o is None else o
    if n.k == 'name' and n.v not in o: o.append(n.v)
    for x in (n.a, n.b): x and used(x, o)
    return o
def nodes(n): return [n] + [y for x in (n.a, n.b) if x for y in nodes(x)]
def src(n, t): return re.sub(r'\s', '', t[n.s:n.e])
def dim(n, D):
    if n.k == 'num': return ZERO
    if n.k == 'name': return D[n.v]
    a = dim(n.a, D)
    if n.k == '^': return tuple(x * n.v for x in a)
    if n.k == 'sqrt':
        if any(x % 2 for x in a): raise Fail('there is no root of this unit')
        return tuple(x // 2 for x in a)
    b = dim(n.b, D)
    if n.k in '+-':
        if a != b: raise Fail('these units cannot be added or taken away')
        return a
    return tuple(x + (y if n.k == '*' else -y) for x, y in zip(a, b))
def ev(n, env, ch=None):
    """ch: what was done wrong, node -> what"""
    c = ch.get(n) if ch else None
    if n.k == 'num': return Fr(n.v)
    if n.k == 'name': return env[n.v]
    a = ev(n.a, env, ch)
    if n.k == 'sqrt':
        if c: return a
        r, ok = root(a); env['?'] = env.get('?', True) and ok; return r
    if n.k == '^': return a if c == 'one' else 2 * a if c == 'two' else a ** n.v
    b = ev(n.b, env, ch)
    if c == 'swap': a, b = b, a
    if c == 'left': return a
    if c == 'right': return b
    k = {'+': '-', '-': '+'}[n.k] if c == 'sign' else n.k
    if k == '+': return a + b
    if k == '-': return a - b
    if k == '*': return a * b
    if b == 0: raise No('does not fit')
    return a / b
def poly(n, env, u):
    """as a polynomial in u: list of coefficients"""
    if n.k == 'num': return [Fr(n.v)]
    if n.k == 'name': return [Fr(0), Fr(1)] if n.v == u else [env[n.v]]
    if n.k == 'sqrt': return [ev(n, env)]
    a = poly(n.a, env, u)
    def mul(a, b):
        o = [Fr(0)] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b): o[i + j] += x * y
        return o
    if n.k == '^':
        o = a
        for _ in range(n.v - 1): o = mul(o, a)
        return o
    b = poly(n.b, env, u)
    if n.k == '*': return mul(a, b)
    if n.k == '/':
        if not b[0]: raise No('does not fit')
        return [x / b[0] for x in a]
    m = max(len(a), len(b)); a += [Fr(0)] * (m - len(a)); b += [Fr(0)] * (m - len(b)); return [x + y if n.k == '+' else x - y for x, y in zip(a, b)]
def solve(P, lo, hi):
    while P and not P[-1]: P.pop()
    if len(P) <= 1: raise No('two answers' if not P else 'no answer')
    if len(P) == 2: R = [(-P[0] / P[1], True)]
    else:
        c, b, a = P; d = b * b - 4 * a * c
        if d < 0: raise No('no answer')
        r, ok = root(d); R = [((-b + r) / (2 * a), ok)] + ([((-b - r) / (2 * a), ok)] if d else [])
    R = [x for x in R if lo <= x[0] <= hi] if BUG != 'norange' else R[:1]
    if not R: raise No('no answer')
    if len(R) > 1 and BUG != 'tworoots': raise No('two answers')
    return R[0]
# ---------- kinds
class Shared:
    def __init__(s, d):
        s.facts = {}; s.words = {}; s.d = d
        if not d or STAGE < 8: return
        for f, w in (('facts.txt', 'fact'), ('words.txt', 'word')):
            p = os.path.join(d, f)
            if not os.path.exists(p): continue
            for i, l in enumerate(open(p, encoding='utf-8').read().split('\n')):
                t = l.strip()
                if not t or t[0] == '#': continue
                m = re.fullmatch(r'fact (\w+) (\d+(?:\.\d+)?) (\S+)( exact)?', t) if w == 'fact' else re.fullmatch(r'word (\w+) en (.+?) so (.+)', t)
                if not m or w == 'fact' and not unit(m[3]): raise Fail(f'{p}:{i + 1}: I do not understand this line')
                if w == 'fact': s.facts[m[1]] = t
                else: s.words[m[1]] = (m[2], m[3])
class Kind:
    def __init__(K, f, sh=None):
        K.f = f; K.name = os.path.basename(f)[:-5] if f.endswith('.kind') else os.path.basename(f); K.vars = {}; K.need = []; K.byhead = False; K.wrong = []; K.txt = {}; K.find = None; K.uses = []; K.words = []
        try: L = open(f, encoding='utf-8').read().split('\n')
        except OSError: raise Fail(f'{os.path.basename(f)} is missing')
        for i, l in enumerate(L):
            t = l.strip()
            if not t or t[0] == '#': continue
            try: K.line(t, sh)
            except Fail as e: raise Fail(f'{f}:{i + 1}: {e}')
        if not K.find or len(K.txt) < 2: raise Fail(f'{f}:{len(L)}: find, en and so have to be there')
    def line(K, t, sh):
        w = t.split()[0]
        if w == 'use' and STAGE >= 8:
            n = t[3:].strip()
            if not sh or n not in sh.facts: raise Fail(f'there is no fact {n}')
            K.uses.append(n); t = sh.facts[n]; w = 'fact'
        N = r'(\d+(?:\.\d+)?)'
        if w in ('pick', 'fact'):
            m = re.fullmatch(rf'pick (\w+) {N} \.\. {N} step {N} (\S+)( exact)?' if w == 'pick' else rf'fact (\w+) {N} (\S+)( exact)?', t)
            if not m: raise Fail('I do not understand this line')
            g = m.groups(); u = unit(g[-2])
            if g[0] in K.vars: raise Fail(f'{g[0]} is there already')
            if not u: raise Fail(f'I do not know the unit {g[-2]}')
            v = dict(n=g[0], u=g[-2], f=u[0], d=u[1], exact=bool(g[-1]), pick=w == 'pick')
            if w == 'pick':
                if Fr(g[3]) == 0 or Fr(g[2]) < Fr(g[1]): raise Fail('there is nothing to pick')
                v.update(lo=Fr(g[1]), hi=Fr(g[2]), st=Fr(g[3]), pl=max(places(g[1]), places(g[3]))); v['n_'] = int((v['hi'] - v['lo']) / v['st']) + 1
            else: v['s'] = g[1]
            K.vars[g[0]] = v
        elif w == 'find':
            m = re.fullmatch(r'find (\w+) = (.+) in (\S+)', t); q = re.fullmatch(rf'find (\w+) in (\S+) from (-?\d+(?:\.\d+)?) \.\. {N} where (.+?) = (.+)', t) if STAGE >= 3 else None
            if K.find: raise Fail('find is there already')
            if not m and not q: raise Fail('I do not understand this line')
            n, us = (m[1], m[3]) if m else (q[1], q[2]); u = unit(us)
            if not u: raise Fail(f'I do not know the unit {us}')
            if n in K.vars: raise Fail(f'{n} is there already')
            K.find = n; K.u = us; K.uf, K.ud = u; D = {x: v['d'] for x, v in K.vars.items()}
            if m:
                K.F = formula(m[2], K.vars); K.eq = None; K.in_ = used(K.F)
                if STAGE >= 4 and dim(K.F, D) != K.ud: raise Fail(f'the formula does not give {us}')
            else:
                nm = {**K.vars, n: None}; a, b = formula(q[5], nm), formula(q[6], nm); K.eq = (a, b, Fr(q[3]), Fr(q[4])); K.F = None; K.in_ = [x for x in dict.fromkeys(used(a) + used(b)) if x != n]; D[n] = K.ud
                if n not in used(a) + used(b): raise Fail(f'{n} is not in it')
                if any(x.k in ('/', 'sqrt') and n in used(x.b or x.a) for s in (a, b) for x in nodes(s)): raise Fail(f'{n} cannot be there')
                if STAGE >= 4 and dim(a, D) != dim(b, D): raise Fail('the two sides are not the same unit')
        elif w == 'need' and STAGE >= 3:
            for c in t[4:].split(' and '):
                m = re.fullmatch(r'([^<>=]+)(<=|>=|<|>)([^<>=]+)', c)
                if not m or not K.find: raise Fail('I do not understand this line')
                nm = {**K.vars, K.find: None}; a, b = formula(m[1].strip(), nm), formula(m[3].strip(), nm); sa = sb = Fr(1); D = {**{x: v['d'] for x, v in K.vars.items()}, K.find: K.ud}; U = {**{x: v['f'] for x, v in K.vars.items()}, K.find: K.uf}
                if a.k == 'name' and not used(b): sb = U[a.v]
                elif b.k == 'name' and not used(a): sa = U[b.v]
                elif STAGE >= 4 and dim(a, D) != dim(b, D): raise Fail('these units cannot be compared')
                K.need.append((a, m[2], b, sa, sb))
        elif t == 'by-head' and STAGE >= 3: K.byhead = True
        elif w == 'wrong' and STAGE >= 5:
            m = re.fullmatch(r'wrong "([^"]+)" (.+)', t)
            if not m: raise Fail('I do not understand this line')
            K.wrong.append((m[1], formula(m[2], K.vars)))
        elif w in ('en', 'so'):
            s = t[2:].strip()
            for x in re.findall(r'\{(\w+)\}', s):
                if x not in K.vars and x != 'name': raise Fail(f'there is no {x}')
            if STAGE >= 8:
                for x in re.findall(r'\[(\w+)\]', s):
                    y = x if sh and x in sh.words else x[:1].lower() + x[1:]
                    if not sh or y not in sh.words: raise Fail(f'there is no word {x}')
                    if y not in K.words: K.words.append(y)
                def rep(m):
                    x = m[1]; up = x not in sh.words; r = sh.words[x if not up else x[:1].lower() + x[1:]][w == 'so']; return r[:1].upper() + r[1:] if up else r
                s = re.sub(r'\[(\w+)\]', rep, s)
            K.txt[w] = s
        else: raise Fail('I do not understand this line')
    # ----- numbers
    def picks(K): return [v for v in K.vars.values() if v['pick']]
    def total(K): return math.prod(v['n_'] for v in K.picks())
    def nth(K, i):
        o = {}
        for v in reversed(K.picks()): i, r = divmod(i, v['n_']); o[v['n']] = v['lo'] + r * v['st']
        return {v['n']: o[v['n']] for v in K.picks()}
    def wr(K, n, P): v = K.vars[n]; return plain(P[n], v['pl']) if v['pick'] else v['s']
    def env(K, P, raw=(), one=()): return {n: Fr(1) if n in one else (P[n] if v['pick'] else Fr(v['s'])) * (v['f'] if n not in raw and BUG != 'noconv' else 1) for n, v in K.vars.items()}
    def answer(K, P):
        """in m, kg, s; or No"""
        e = K.env(P)
        if K.eq:
            a, b, lo, hi = K.eq; x = [p for p in (poly(a, e, K.find), poly(b, e, K.find))]; m = max(map(len, x)); x = [y + [Fr(0)] * (m - len(y)) for y in x]; v, ok = solve([p - q for p, q in zip(*x)], lo * K.uf, hi * K.uf)
        else: v = ev(K.F, e); ok = e.get('?', True)
        return v, ok
    def digits(K, P):
        d = [sig(K.wr(n, P)) for n in K.in_ if not K.vars[n]['exact']]; return min(d) if d else None
    def full(K, P, choices=False, judge=True):
        """-> value in the unit asked, written, choices"""
        v, ok = K.answer(P); x = v / K.uf; e = {**K.env(P), K.find: v}
        if judge and BUG != 'noneed':
            for a, o, b, sa, sb in K.need:
                p, q = ev(a, e) * sa, ev(b, e) * sb
                if not (p < q if o == '<' else p > q if o == '>' else p <= q if o == '<=' else p >= q): raise No('does not fit')
            if K.byhead:
                if not ok: raise No('does not fit')
                n, d = abs(x.numerator), x.denominator
                for k in (2, 5):
                    while d % k == 0: d //= k; n *= 10 // k
                if d != 1 or len(str(n).rstrip('0')) > 2: raise No('does not fit')
        n = K.digits(P); w = write(x, n); ch = None
        if choices:
            C = [(x, w)]
            for c in [lambda f=f: ev(f, K.env(P)) / K.uf for _, f in K.wrong] + [lambda: x * 10, lambda: x / 10]:
                if len(C) == 4: break
                try: y = c()
                except No: continue
                if x > 0 and y <= 0 or any(abs(y - z) < Fr(1, 20) * max(abs(y), abs(z)) or write(y, n) == s for z, s in C): continue
                C.append((y, write(y, n)))
            if len(C) < 4 and BUG != 'few': raise No('does not fit')
            ch = [(a, s, a is x) for a, s in sorted(C, key=lambda c: c[0])]
        return x, w, ch
    def good(K, P, choices=False):
        try: return K.full(P, choices)
        except No: return None
    def stream(K, seed, choices=False):
        n = K.total(); r = random.Random(f'{seed}')
        if n > 400000: raise Fail('too many')
        o = list(range(n)); r.shuffle(o)
        for i in o[:200] if BUG == 'giveup' else o:
            P = K.nth(i)
            if K.good(P, choices): yield P
    def text(K, P, lang, name=None):
        s = K.txt[lang]; un = lambda u: '' if u == '1' else ' ' + u
        def r(m):
            if m[1] == 'name': return '\0'
            return K.wr(m[1], P) + un(K.vars[m[1]]['u'])
        s = re.sub(r'\{(\w+)\}', r, s); nm = name or ('a pupil' if lang == 'en' else 'arday')
        while '\0' in s:
            i = s.index('\0'); c = nm if name or not (STAGE >= 6 and (i == 0 or s[i - 2:i] in ('. ', '? ', '! '))) else nm[0].upper() + nm[1:]; s = s[:i] + c + s[i + 1:]
        return s
    def unit_(K): return '' if K.u == '1' else ' ' + K.u
    def show(K, w, ch):
        if not ch: return f'{K.find} = {w}{K.unit_()}'
        i = [c[2] for c in ch].index(True); return f'{"ABCD"[i]}  {w}{K.unit_()}'
    def lines(K, ch): return [f'{"ABCD"[i]}  {c[1]}{K.unit_()}' for i, c in enumerate(ch or [])]
# ---------- papers
class Paper:
    def __init__(p, f):
        p.title = ''; p.lang = 'en'; p.seed = None; p.items = []; p.choices = False; p.names = None; p.f = f
        try: L = open(f, encoding='utf-8').read().split('\n')
        except OSError: raise Fail(f'cannot read {f}')
        for i, l in enumerate(L):
            t = l.strip(); w, _, r = t.partition(' ')
            if not t or t[0] == '#': continue
            if w == 'title': p.title = r
            elif w == 'lang' and r in ('en', 'so'): p.lang = r
            elif w == 'seed': p.seed = r
            elif w == 'names': p.names = r
            elif t == 'choices' and STAGE >= 5: p.choices = True
            elif w.isdigit() and r: p.items.append((int(w), r))
            else: raise Fail(f'{f}:{i + 1}: I do not understand this line')
def wrap(t, n):
    o = []; cur = ''
    for w in t.split():
        if cur and len(cur) + 1 + len(w) > n: o.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    return o + [cur]
def block(i, t, ch): return '\n'.join(f'{i:2}. {x}' if not k else '    ' + x for k, x in enumerate(wrap(t, 68) + ch))
def compose(p, K, probs, names=None):
    """probs: [(kind, P)] -> texts, answers"""
    T, A = [], []
    for i, (k, P) in enumerate(probs):
        x, w, ch = K[k].full(P, p['choices']); T.append(block(i + 1, K[k].text(P, p['lang'], names[i] if names else None), K[k].lines(ch))); A.append(f'{i + 1:2}. {K[k].show(w, ch)}')
    return T, A
def files(title, T, A): return title + '\n\n' + '\n\n'.join(T) + '\n', title + ' - answers\n\n' + '\n'.join(A) + '\n'
def put(p, s): open(p, 'w', encoding='utf-8', newline='').write(s)
def choose(K, seed, ch, taken):
    for P in K.stream(seed, ch):
        if P not in taken: return P
    raise Fail(f'{K.name}: no numbers fit')
def paper(f, op, sh):
    p = Paper(f); seed = p.seed or op.get('--seed') or '1'; K = {}; probs = []; taken = {}
    for n, k in p.items:
        K[k] = K.get(k) or Kind(os.path.join(op['--kinds'], k + '.kind'), sh)
        for _ in range(n): P = choose(K[k], f'{seed}/{len(probs)}/{k}', p.choices, taken.setdefault(k, [])); taken[k].append(P); probs.append((k, P))
    names = None
    if p.names:
        if STAGE >= 6 and BUG != 'names': print('names are not used any more', file=sys.stderr)
        else:
            N = [x.strip() for x in open(os.path.join(os.path.dirname(f), p.names), encoding='utf-8') if x.strip()]; r = random.Random(str(seed) + 'names'); r.shuffle(N); names = []; i = 0
            for k, _ in probs:
                if '{name}' in K[k].txt[p.lang]: names.append(N[i % len(N)]); i += 1
                else: names.append(None)
    q = dict(title=p.title, lang=p.lang, choices=p.choices, seed=seed); T, A = compose(q, K, probs, names); a, b = files(p.title, T, A); put(op['--out'], a); put(op['--answers'], b)
    if '--box' in op:
        os.makedirs(op['--box'], exist_ok=True); keep(op['--box'], os.path.basename(f).rsplit('.paper', 1)[0], q, K, probs, T, A)
def keep(box, name, q, K, probs, T, A): put(os.path.join(box, name + '.json'), json.dumps({**q, 'T': T, 'A': A, 'P': [[k, {n: [str(v), K[k].vars[n]['u']] for n, v in P.items()}] for k, P in probs]}, ensure_ascii=False, indent=1) + '\n')
def reprint(op, sh):
    box = op['--box']; out = op['--out']; os.makedirs(out, exist_ok=True); bad = 0
    for f in sorted(os.listdir(box)):
        n = f[:-5]; q = json.load(open(os.path.join(box, f), encoding='utf-8')); K = {}; new = []; probs = []
        try:
            for k, _ in q['P']: K[k] = K.get(k) or Kind(os.path.join(op['--kinds'], k + '.kind'), sh)
        except Fail as e: print(f'{n}: {e}'); bad = 1; continue
        ok = []
        for k, P in q['P']:
            V = {v['n']: v for v in K[k].picks()}; R = {a: Fr(b[0]) for a, b in P.items()}; g = {a: b[1] for a, b in P.items()} == {a: v['u'] for a, v in V.items()} and all(V[a]['lo'] <= b <= V[a]['hi'] and (b - V[a]['lo']) % V[a]['st'] == 0 for a, b in R.items())
            ok.append(R if g and K[k].good({a: R[a] for a in V}, q['choices']) else None)
        try:
            for i, (k, P) in enumerate(q['P']):
                R = ok[i]
                if R is None or BUG == 'anew': R = choose(K[k], f'{q["seed"]}/{i}/{k}/again', q['choices'], [x for j, x in enumerate(ok) if x and q['P'][j][0] == k] + [x for kk, x in probs if kk == k]); new.append(i + 1) if ok[i] is None else 0
                probs.append((k, R))
        except Fail as e: print(f'{n}: {e}'); bad = 1; continue
        T, A = compose(q, K, probs); a, b = files(q['title'], T, A); put(os.path.join(out, n + '.txt'), a); put(os.path.join(out, n + '-answers.txt'), b)
        c = [i + 1 for i in range(len(T)) if T[i] != q['T'][i]]; d = [i + 1 for i in range(len(T)) if A[i] != q['A'][i]]; s = lambda w, L: [w + ' ' + ' '.join(map(str, L))] if L else []
        print(f'{n}: ' + (', '.join(s('changed', c) + s('answers', d) + s('new numbers', new)) or 'the same')); keep(box, n, q, K, probs, T, A)
    return bad
# ---------- a wrong answer
def parse_said(s):
    m = re.fullmatch(r'\s*(-?\d+(?:\.\d+)?)(?:\s*x\s*10\^(-?\d+))?\s*(\S*)\s*', s)
    if not m: return None
    n = sig(m[1]); D = [n]
    if '.' not in m[1]:
        z = len(m[1]) - len(m[1].rstrip('0')); D += [k for k in range(n - 1, 1, -1) if k >= n - z]
    return Fr(m[1]) * Fr(10) ** int(m[2] or 0), D, m[3]
def same(said, D, y, one=None):
    if said == y: return True
    return bool(y) and any((n > 1 or one == 1) and rsig(y, n) == said for n in D)
def mistakes(K, P):
    """[(kind number, place, label, what)] in order"""
    M = [(1, i, t, ('own', f)) for i, (t, f) in enumerate(K.wrong)]; F = K.F; inn = K.in_ if F else []
    M += [(2, n, f'did not convert {n}', ('raw', n)) for n in K.vars if n in inn and K.vars[n]['f'] != 1]
    if K.uf != 1: M.append((3, 0, 'did not convert the answer', ('ans',)))
    if F:
        for x in sorted([x for x in nodes(F) if x.k not in ('num', 'name')], key=lambda x: x.pos):
            c = lambda l, w: M.append((4, x.pos, l, ('node', x, w))); a = src(x.a, F.t); nu = lambda y: y and y.k == 'num'
            if x.k == '^': c(f'did not {"square" if x.v == 2 else "cube"} {a}', 'one'); x.v == 2 and c(f'doubled {a} instead of squaring it', 'two')
            elif x.k == '/':
                if nu(x.b): c(f'forgot the {src(x.b, F.t)}', 'left')
                elif not nu(x.a): c(f'divided the wrong way round: {src(x, F.t)}', 'swap')
            elif x.k == '*':
                if nu(x.a): c(f'forgot the {a}', 'right')
                elif nu(x.b): c(f'forgot the {src(x.b, F.t)}', 'left')
            elif x.k == 'sqrt': c('forgot the root', 'x')
            else: c('- instead of +' if x.k == '+' else '+ instead of -', 'sign')
        M += [(5, n, f'left out {n}', ('one', n)) for n, v in K.vars.items() if not v['pick'] and n in inn]
    return M + [(6, 0, 'the point is in the wrong place', ('slip', Fr(10))), (6, 0, 'the point is in the wrong place', ('slip', Fr(1, 10)))]
def result(K, P, W):
    """the number in the asked unit that these mistakes give"""
    raw = [w[1] for w in W if w[0] == 'raw']; one = [w[1] for w in W if w[0] == 'one']; ch = {w[1]: w[2] for w in W if w[0] == 'node'}; own = [w[1] for w in W if w[0] == 'own']; F = own[0] if own else K.F
    v = ev(F, K.env(P, raw, one), ch) if F else K.answer(P)[0]
    if ('ans',) not in W: v /= K.uf
    for w in W:
        if w[0] == 'slip': v *= w[1]
    return v
def allowed(a, b):
    if a[0] == b[0] == 1 or a[0] == 4 == b[0] and a[1] == b[1] or a[0] == b[0] in (3, 6): return False
    if a[0] == 1: return b[0] in (3, 6) or b[0] == 2 and b[1] in used(a[3][1])
    return not (a[0] == 2 and b[0] == 5 and a[1] == b[1])
def trace(K, P, said):
    r = parse_said(said)
    if not r: raise Fail(f'I do not understand {said}')
    s, D, us = r; x, w, _ = K.full(P, judge=False); n = K.digits(P); u = unit(us) if us else None; fits = bool(u) and (u[1] == K.ud); k = K.uf / u[0] if fits else Fr(1)
    if same(s, D, x * k, n):
        if not fits and not (K.u == '1' and not us): return [f'right, but {us} is not the unit' if us else 'right, but the unit is missing'], True
        if n is not None and n not in D: return [f'right, but with {D[0]} digit{"s" if D[0] > 1 else ""}, it should be {n}'], True
        return [f'{said} is right'], True
    M = mistakes(K, P)
    def hits(L):
        o = []
        for W in L:
            try: y = result(K, P, [m[3] for m in W])
            except No: continue
            t = ', '.join(m[2] for m in W)
            if same(s, D, y * k) and t not in o: o.append(t)
        return o
    H = hits([[m] for m in M]) or ([] if BUG == 'single' else hits([[a, b] for i, a in enumerate(M) for b in M[i + 1:] if allowed(a, b)]))
    return ([f'{said} can come from:'] + ['  ' + h for h in H] if H else [f'I do not know how to get {said}']), False
# ---------- the game
def play(f, op, sh):
    lang = 'en'; B = []
    for i, l in enumerate(open(f, encoding='utf-8').read().split('\n')):
        w = l.split()
        if not w or w[0][0] == '#': continue
        if w[0] == 'lang' and w[1:] in (['en'], ['so']): lang = w[1]
        elif len(w) == 3 and w[2].isdigit(): B.append([w[0], w[1], int(w[2])])
        else: raise Fail(f'{f}:{i + 1}: I do not understand this line')
    K = {b[1]: Kind(os.path.join(op['--kinds'], b[1] + '.kind'), sh) for b in B}; seed = op.get('--seed', '1'); rnd = random.Random(f'{seed}/draw'); G = {}; keys = open(op['--keys'], encoding='utf-8').read().split('\n') if '--keys' in op else sys.stdin.read().split('\n')
    if keys and keys[-1] == '': keys.pop()
    drawn = right = 0; first = True
    while True:
        left = sum(b[2] for b in B)
        if not left: print(f'The box is empty. {drawn} drawn, {right} right.'); return
        print('In the box: ' + ', '.join(f'{b[0]} {b[2]}' for b in B if b[2])); x = rnd.randrange(left); b = B[0]
        for b in B:
            if x < b[2]: break
            x -= b[2]
        k = K[b[1]]; P = next(G.setdefault(b[1], k.stream(f'{seed}/{b[1]}')), None)
        if P is None:
            G[b[1]] = k.stream(f'{seed}/{b[1]}'); P = next(G[b[1]], None)
            if P is None: raise Fail(f'{k.name}: no numbers fit')
        print(f'You draw {b[0]}.\n{k.text(P, lang)}'); a = keys.pop(0) if keys else None
        if a is None or a.strip() == 'q': print((f'> {a.strip()}\n' if a is not None else '') + f'{left} left in the box. {drawn} drawn, {right} right.'); return
        a = a.strip(); drawn += 1; print('> ' + a); v, w, _ = k.full(P); r = parse_said(a); hit = False; why = ''
        if r:
            L, ok = trace(k, P, a); u = unit(r[2]) if r[2] else None; hit = ok and bool(r[2] and u and u[1] == k.ud or k.u == '1' and not r[2])
            if ok and not hit: why = ' ' + L[0].replace('right, but ', '')
            elif len(L) > 1: why = ' ' + L[1].strip()
        if hit: right += 1; b[2] -= 1; print('Right. The marble is yours.')
        else:
            print('No' + (':' + why if why else '.')); m = b[2] < 5; print(f'It is {w}{k.unit_()}. The marble goes back' + (f', and another {b[0]} one with it.' if m else '.')); b[2] += m
        print()
# ---------- commands
def main(a):
    if not a or a[0] in ('--help', 'help'): print('marblebox problem|problems|paper|trace|uses|reprint|play ...'); return 0
    cmd = a[0]; op = {}; pos = []; i = 1
    while i < len(a):
        if a[i] in ('--answer', '--choices'): op[a[i]] = True
        elif a[i].startswith('--') and i + 1 < len(a): op[a[i]] = a[i + 1]; i += 1
        else: pos.append(a[i])
        i += 1
    need = {'problem': 1, 'paper': 2, 'problems': 3, 'trace': 7, 'uses': 8, 'reprint': 9, 'play': 10}
    if STAGE < need.get(cmd, 99): raise Fail(f'I do not know {cmd}')
    sh = Shared(op.get('--shared'))
    if cmd == 'reprint': return reprint(op, sh)
    if cmd == 'uses':
        K = [Kind(os.path.join(op['--kinds'], f), sh) for f in sorted(os.listdir(op['--kinds'])) if f.endswith('.kind')]
        for w, L, g in (('fact', sh.facts, lambda k: k.uses), ('word', sh.words, lambda k: k.words)):
            for n in L: print(f'{w} {n}: ' + (', '.join(sorted(k.name for k in K if n in g(k))) or 'nobody'))
        return 0
    if cmd == 'paper': paper(pos[0], op, sh); return 0
    if cmd == 'play': play(pos[0], op, sh); return 0
    K = Kind(pos[0], sh); ch = '--choices' in op; lang = op.get('--lang', 'en')
    def given():
        g = dict(x.split('=') for x in op['--with'].split(','))
        if set(g) != {v['n'] for v in K.picks()}: raise Fail('every pick needs its number')
        return {v['n']: hround(Fr(g[v['n']]), v['pl']) for v in K.picks()}
    if cmd == 'trace': print('\n'.join(trace(K, given(), op['--said'])[0])); return 0
    if cmd == 'problem':
        rc = 0
        if '--with' in op: P = given()
        else: P = next(K.stream(op.get('--seed', '1'), ch), None)
        if P is None: raise Fail('no numbers fit')
        print(K.text(P, lang))
        try: x, w, c = K.full(P, ch)
        except No as e: print(e if STAGE >= 3 else 'does not fit'); return 1
        for l in K.lines(c): print(l)
        if '--answer' in op: print(K.show(w, c))
        return 0
    allp = op['--count'] == 'all'; n = None if allp else int(op['--count']); G = (K.nth(i) for i in range(K.total()) if K.good(K.nth(i), ch)) if allp else K.stream(op.get('--seed', '1'), ch); o = []
    for P in G:
        if n is not None and len(o) == n: break
        x, w, c = K.full(P, ch); o.append(' '.join([K.text(P, lang)] + K.lines(c)) + ('\t' + K.show(w, c) if '--answer' in op else ''))
    if n is not None and len(o) < n: print(f'there are {len(o)}'); return 1
    print('\n'.join(o)); return 0
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
    try: sys.exit(main(sys.argv[1:]))
    except Fail as e: print(e, file=sys.stderr); sys.exit(1)
