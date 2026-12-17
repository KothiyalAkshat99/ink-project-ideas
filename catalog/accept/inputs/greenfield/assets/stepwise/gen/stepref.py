"""Reference model of stepwise: python3 stepref.py COMMAND ...   (env REF_STAGE, REF_BUG)"""
import sys, os, re, collections
STAGE = int(os.environ.get('REF_STAGE') or 10); BUG = os.environ.get('REF_BUG') or ''; ONE = 10 ** 6; BIG = 10 ** 21
KW = 'set to say ask into if otherwise end repeat times while add for each in length of remainder is not and or yes no give back dice'.split(); START = 'set say ask if otherwise end repeat while add for to give'.split(); OPEN = {'if', 'repeat', 'while', 'for', 'to'}
class Bad(Exception):
    def __init__(s, line, col, msg, hint=None, n=1): s.line, s.col, s.msg, s.hint, s.n = line, col, msg, hint, n
class Fail(Exception): pass
# ---------- words
class Words:
    def __init__(w, f=None):
        w.out = {k: k for k in KW}
        if f:
            try: L = open(f, encoding='utf-8').read().split('\n')
            except OSError: raise Fail(f'cannot read {f}')
            seen = {}
            for i, l in enumerate(L):
                t = l.split('#')[0]
                if not t.strip(): continue
                m = re.fullmatch(r'\s*(\w+)\s*=\s*(\S+)\s*', t)
                if not m or m[1] not in KW: raise Fail(f'{f}:{i + 1}:{len(t) - len(t.lstrip()) + 1}: there is no such word in the language')
                if not re.fullmatch(r'[^\W\d_]\w*', m[2]) or m[2] in seen: raise Fail(f'{f}:{i + 1}:{m.start(2) + 1}: `{m[2]}` cannot be used here')
                seen[m[2]] = (i, m.start(2)); w.out[m[1]] = m[2]
            for t, (i, c) in seen.items():
                if t in KW and w.out[t] == t and [k for k in KW if w.out[k] == t] != [t]: raise Fail(f'{f}:{i + 1}:{c + 1}: `{t}` is another word of the language')
        w.back = {v: k for k, v in w.out.items()}
W = Words()
def near(x, L):
    def d(a, b):
        D = [[max(i, j) if not i or not j else 0 for j in range(len(b) + 1)] for i in range(len(a) + 1)]
        for i in range(1, len(a) + 1):
            for j in range(1, len(b) + 1):
                D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
                if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]: D[i][j] = min(D[i][j], D[i - 2][j - 2] + 1)
        return D[-1][-1]
    b = min(((d(x.lower(), y.lower()), i, y) for i, y in enumerate(L)), default=None); return b[2] if b and b[0] <= (1 if len(x) <= 3 else 2) else None
# ---------- reading
class Tok:
    def __init__(t, k, v, c, s): t.k, t.v, t.c, t.s = k, v, c, s
def lex(l, ln):
    o = []; i = 0
    while i < len(l):
        c = l[i]
        if c.isspace(): i += 1; continue
        if c == '#': break
        if c == '"':
            j = l.find('"', i + 1)
            if j < 0: raise Bad(ln, i + 1, 'This text has a beginning and no end.', '"')
            o.append(Tok('t', l[i + 1:j], i + 1, l[i:j + 1])); i = j + 1; continue
        if c in '“”„«»‘’': raise Bad(ln, i + 1, 'This quote comes from a phone. Use the straight one.', '"')
        m = re.compile(r'\d+(\.\d+)?').match(l, i)
        if m:
            a, _, b = m[0].partition('.')
            if len(b) > 6 or len(a.lstrip('0')) > 15: raise Bad(ln, i + 1, 'This number is too long for me.', None, len(m[0]))
            o.append(Tok('n', int(a) * ONE + int((b + '000000')[:6]), i + 1, m[0])); i = m.end(); continue
        m = re.compile(r'[^\W\d]\w*').match(l, i)
        if m: o.append(Tok('k', W.back[m[0]], i + 1, m[0]) if m[0] in W.back else Tok('w', m[0], i + 1, m[0])); i = m.end(); continue
        m = re.compile(r'<=|>=|[-+*/()\[\],<>=]').match(l, i)
        if not m: raise Bad(ln, i + 1, f'I do not know the sign `{c}`.')
        o.append(Tok('s', m[0], i + 1, m[0])); i = m.end()
    return o
class Line:
    """one instruction; code is a list of operations"""
    def __init__(p, ln, T, P): p.ln, p.T, p.i, p.P = ln, T, 0, P
    def end(p): t = p.T[p.i - 1]; return t.c + len(t.s)
    def is_(p, *v): return p.i < len(p.T) and p.T[p.i].k in 'ks' and p.T[p.i].v in v
    def bad(p, t, msg, hint=None): raise Bad(p.ln, t.c, msg, hint, len(t.s))
    def need(p, v, msg=None, hint=True):
        if p.is_(v): p.i += 1; return p.T[p.i - 1]
        h = W.out.get(v, v); h = h if hint else None
        if p.i >= len(p.T): raise Bad(p.ln, p.end(), msg or f'Here `{W.out.get(v, v)}` is missing.', h)
        p.bad(p.T[p.i], msg or f'Here I expect `{W.out.get(v, v)}`.', h)
    def name(p):
        if p.i >= len(p.T): raise Bad(p.ln, p.end(), 'Here a name is missing.')
        t = p.T[p.i]; p.i += 1
        if t.k == 'k': p.bad(t, f'`{t.s}` is a word of the language. Take another name.')
        if t.k != 'w': p.bad(t, 'Here I expect a name.')
        return t
    def bind(p, l, r, op):
        pass
    def expr(p):
        p.and_(); 
        while p.is_('or'): t = p.T[p.i]; p.i += 1; p.lj(t, True, p.and_)
    def and_(p):
        p.not_()
        while p.is_('and'): t = p.T[p.i]; p.i += 1; p.lj(t, False, p.not_)
    def lj(p, t, v, f):
        C = p.C; C.append(['BOOL', p.ln, p.s0]); j = len(C); C.append(None); f(); C.append(['BOOL', p.ln, p.s0]); C[j] = ['SC', v, len(C)]
    def not_(p):
        if p.is_('not'): a = p.T[p.i].c; p.i += 1; p.not_(); p.C.append(['NOT', p.ln, p.s0]); p.s0 = a
        else: p.cmp()
    def cmp(p):
        p.sum()
        if p.is_('is', '<', '>', '<=', '>='):
            a = p.s0; t = p.T[p.i]; p.i += 1; v = t.v
            if v == 'is' and p.is_('not'): p.i += 1; v = 'isnt'
            p.sum(); p.C.append(['CMP', v, (p.ln, t)]); p.s0 = a
            if p.is_('is', '<', '>', '<=', '>='): p.bad(p.T[p.i], 'One comparison at a time.')
    def sum(p, ops=('+', '-'), sub=None):
        sub = sub or (lambda: p.sum(('*', '/', 'remainder'), p.unary)); sub()
        while p.is_(*ops): a = p.s0; t = p.T[p.i]; p.i += 1; sub(); p.C.append([t.v, p.ln, t]); p.s0 = a
    def unary(p):
        if p.is_('-'): t = p.T[p.i]; p.i += 1; p.unary(); p.C.append(['NEG', p.ln, t]); p.s0 = t.c
        else: p.atom()
    def atom(p):
        if p.i >= len(p.T): raise Bad(p.ln, p.end(), 'Here something is missing.')
        t = p.T[p.i]; p.i += 1; C = p.C; s0 = t.c
        if t.k in 'nt': C.append(['K', t.v])
        elif t.k == 'k' and t.v in ('yes', 'no'): C.append(['K', t.v == 'yes'])
        elif t.k == 'k' and t.v == 'length': p.need('of'); n = p.name(); p.P.use(p, n); C.append(['LEN', n.v, (p.ln, n)])
        elif t.k == 'w' and p.is_('('): p.call(t)
        elif t.k == 'k' and t.v == 'dice':
            p.need('('); p.expr(); p.need(')'); C.append(['DICE', p.ln, t])
        elif t.k == 'w':
            p.P.use(p, t)
            if p.is_('['): b = p.T[p.i]; p.i += 1; p.expr(); p.close(b, ']'); C.append(['IDX', t.v, (p.ln, b, t)])
            else: C.append(['N', t.v, (p.ln, t)])
        elif t.v == '(': p.expr(); p.close(t, ')')
        elif t.v == '[':
            n = 0
            while not p.is_(']'):
                p.expr(); n += 1
                if p.is_(','): p.i += 1
                else: break
            p.close(t, ']'); C.append(['LIST', n])
        else: p.bad(t, f'I do not understand `{t.s}` here.')
        p.s0 = s0
    def close(p, o, c):
        if p.is_(c): p.i += 1; return
        if p.i >= len(p.T): p.bad(o, 'This bracket is never closed.', c)
        p.bad(p.T[p.i], f'I do not understand `{p.T[p.i].s}` here.')
    def call(p, t):
        p.C.append(['ARGS']); b = p.T[p.i]; p.i += 1; n = 0
        while not p.is_(')'):
            p.expr(); n += 1
            if p.is_(','): p.i += 1
            else: break
        p.close(b, ')'); p.P.calls.append((p, t, n)); p.C.append(['CALL', t.v, n, p.ln, t])
    def rest(p):
        if p.i < len(p.T):
            t = p.T[p.i]; q = p.T[p.i - 1]
            if t.v == ',' and q.k == 'n' and p.i + 1 < len(p.T) and p.T[p.i + 1].k == 'n' and len(p.T[p.i + 1].s) == 3:
                s = q.s; j = p.i
                while j + 1 < len(p.T) and p.T[j].v == ',' and p.T[j].k == 's' and p.T[j + 1].k == 'n' and len(p.T[j + 1].s) == 3: s += p.T[j + 1].s; j += 2
                p.bad(t, 'Numbers have no commas.', s)
            if t.v == '=' : p.bad(t, 'To compare, write', W.out['is'])
            p.bad(t, f'I do not understand `{t.s}` here.')
    def parse(p):
        """-> (kind, data)"""
        p.C = []; p.s0 = 0; t = p.T[0]; p.i = 1; k = t.v if t.k == 'k' else None
        if t.k == 'w' and p.is_('('): p.call(t); p.rest(); return 'use', t
        if k not in START:
            h = near(t.s, [W.out[x] for x in START] + (['words'] if 0 else [])); p.bad(t, f'I do not know how to `{t.s}`.', h)
        if k == 'set':
            n = p.name(); idx = None
            if p.is_('['): b = p.T[p.i]; p.i += 1; p.expr(); p.close(b, ']'); idx = b; p.P.use(p, n)
            if p.i < len(p.T) and not p.is_('to'):
                u = p.T[p.i]
                if u.k == 'w' and near(u.s, [W.out['to']]): p.bad(u, 'Did you mean', W.out['to'])
                if u.k == 'w' and idx is None:
                    s = n.s; j = p.i
                    while j < len(p.T) and p.T[j].k == 'w': s += '_' + p.T[j].s; j += 1
                    p.bad(u, 'A name has no blanks.', s)
            p.need('to'); p.expr(); p.rest()
            if not idx: p.P.give(n)
            return 'set', (n, idx)
        if k == 'say':
            p.expr(); n = 1
            while p.is_(','): p.i += 1; p.expr(); n += 1
            p.rest(); return 'say', n
        if k == 'ask': p.expr(); p.need('into'); n = p.name(); p.rest(); p.P.give(n); return 'ask', n
        if k in ('if', 'while'): p.expr(); p.rest(); return k, p.s0
        if k == 'otherwise':
            if p.is_('if'): p.i += 1; p.expr(); p.rest(); return 'elif', p.s0
            p.rest(); return 'else', None
        if k == 'end': p.rest(); return 'end', None
        if k == 'repeat': p.expr(); s = p.s0; p.need('times'); p.rest(); return 'repeat', s
        if k == 'for': p.need('each'); n = p.name(); p.need('in'); p.expr(); s = p.s0; p.rest(); p.P.give(n); return 'for', (n, s)
        if k == 'add': p.expr(); p.need('to'); n = p.name(); p.P.use(p, n); p.rest(); return 'add', n
        if k == 'give': p.need('back'); p.expr(); p.rest(); return 'give', None
        if k == 'to':
            n = p.name(); b = p.need('('); A = []
            while not p.is_(')'):
                A.append(p.name())
                if p.is_(','): p.i += 1
                else: break
            p.close(b, ')'); p.rest(); return 'to', (n, A)
class Prog:
    def __init__(P, f, lines=None, words=None):
        global W
        P.f = f
        try: P.L = open(f, encoding='utf-8').read().split('\n') if lines is None else lines
        except OSError: raise Fail(f'cannot read {f}')
        if P.L and P.L[-1] == '': P.L.pop()
        W = words or Words(); m = re.fullmatch(r'\s*words\s+(\S+)\s*(#.*)?', P.L[0]) if P.L and STAGE >= 10 and BUG != 'nowords' else None; P.wl = bool(m)
        if m: W = Words(os.path.join(os.path.dirname(f), m[1]))
        bad = []; P.calls = []; P.stm = {}; P.scope = {}; P.gives = {}; P.uses = []; P.raw = []; P.cur = None; inword = None; par = {}
        for i, l in enumerate(P.L):
            ln = i + 1
            if i == 0 and P.wl: continue
            try:
                T = []; T = lex(l, ln)
                if not T: continue
                p = Line(ln, T, P); p.give = None; P.now = p; p.gv = []; p.us = []; k, d = p.parse(); P.raw.append([ln, k, d, p, len(l) - len(l.lstrip())])
            except Bad as e:
                bad.append(e); k = 'bad'; w = re.match(r'\s*(\w+)', l)
                if w:
                    g = W.back.get(w[1]) or W.back.get(near(w[1], [W.out[x] for x in START]) or ''); k = {'set': 'bad', 'say': 'bad', 'ask': 'bad', 'add': 'bad', 'give': 'bad', None: 'bad'}.get(g, g)
                    if k == 'otherwise': k = 'else'
                if 'p' in dir() and T and p.ln == ln: P.raw.append([ln, k, None, p, len(l) - len(l.lstrip())])
                else: q = Line(ln, T, P); q.gv = []; q.us = []; P.raw.append([ln, k, None, q, len(l) - len(l.lstrip())])
                if k in ('set', 'bad') and g == 'set' and len(T) > 1 and T[1].k == 'w': P.raw[-1][3].gv.append(T[1])
        # blocks
        st = []; stray = None
        for r in P.raw:
            ln, k, d, p, ind = r; r.append(st[-1][0] if st else None)
            if k in OPEN:
                if k == 'to' and st and d: bad.append(Bad(ln, p.T[0].c, 'An own word cannot begin inside another block.', None, len(p.T[0].s)))
                st.append([ln, k, False])
            elif k in ('else', 'elif'):
                if not st or st[-1][1] != 'if' or st[-1][2]: stray = stray or Bad(ln, p.T[0].c, f'This `{p.T[0].s}` belongs to no `{W.out["if"]}`.', None, len(p.T[0].s))
                elif k == 'else': st[-1][2] = True
            elif k == 'end':
                if not st: stray = stray or Bad(ln, p.T[0].c, f'This `{p.T[0].s}` belongs to nothing.', None, len(p.T[0].s))
                else: st.pop()
        if stray: bad.append(stray)
        elif st:
            who = st[-1][0]; s2 = []
            if any(r[4] for r in P.raw) and BUG != 'lastopen':
                for ln, k, d, p, ind, _ in P.raw:
                    if s2 and (ind <= s2[-1][1] if k not in ('end', 'else', 'elif') else ind < s2[-1][1]): who = s2[-1][0]; break
                    if k in OPEN: s2.append((ln, ind))
                    elif k == 'end' and s2: s2.pop()
            t = [r[3] for r in P.raw if r[0] == who][0].T[0]; bad.append(Bad(who, t.c, f'This `{t.s}` has no `{W.out["end"]}`.', W.out['end'], len(t.s)))
        # names
        word = None; scopes = collections.defaultdict(list); P.words = {}
        for r in P.raw:
            ln, k, d, p, ind, _ = r
            if k == 'to' and d:
                word = d[0].v
                if word in P.words: bad.append(Bad(ln, d[0].c, f'`{word}` is there already.', None, len(word)))
                P.words.setdefault(word, (ln, [a.v for a in d[1]])); scopes[word] += [(a.v, ln) for a in d[1]]; r.append(word); r.append(True); continue
            if word and not st and False: pass
            r.append(word); r.append(False); scopes[word] += [(t.v, ln) for t in p.gv]
            if k == 'end' and r[5] and [q for q in P.raw if q[0] == r[5]][0][1] == 'to': word = None
        P.sc = scopes
        for r in P.raw:
            ln, k, d, p = r[:4]; wd = r[6]
            for t in p.us:
                if t.v not in [a for a, _ in scopes[wd]]:
                    c = []; [c.append(a) for a, _ in scopes[wd] if a not in c]; bad.append(Bad(ln, t.c, f'I do not know the name `{t.v}`.', near(t.v, c), len(t.s)))
            if k == 'give' and not wd: bad.append(Bad(ln, p.T[0].c, 'There is nobody to give it to: this is not in an own word.', None, len(p.T[0].s)))
        for p, t, n in P.calls:
            if t.v not in P.words: bad.append(Bad(p.ln, t.c, f'I do not know the word `{t.v}`.', near(t.v, list(P.words)), len(t.s)))
            elif len(P.words[t.v][1]) != n: m = len(P.words[t.v][1]); bad.append(Bad(p.ln, t.c, f'`{t.v}` needs something else in its brackets: `{m}`.', None, len(t.s)))
        if bad and BUG == 'late': raise max(bad, key=lambda e: (e.line, e.col))
        if bad: raise min(bad, key=lambda e: (e.line, e.col))
        P.compile()
    def use(P, p, t): p.us.append(t)
    def give(P, t): P.now.gv.append(t)
    def compile(P):
        C = P.C = []; st = []; P.block = {}; P.at = {}; P.branch = {}; P.kind = {}; chain = {}
        def ex(p):
            b = len(C)
            for o in p.C: C.append(['SC', o[1], o[2] + b] if o[0] == 'SC' else o)
        for ln, k, d, p, ind, par, wd, _ in P.raw:
            P.kind[ln] = k; blk = st[-1]['ln'] if st else None
            if k in ('elif', 'else', 'end'): blk = st[-2]['ln'] if len(st) > 1 else None
            if k == 'to' or (st and st[-1]['k'] == 'to' and k == 'end'): pass
            if blk and P.kind.get(blk) == 'to': blk = None
            P.block[ln] = blk; P.branch[ln] = st[-1].get('br') if st else None
            if k == 'set': ex(p); C.append(['SET', d[0].v, ln] if not d[1] else ['SETI', d[0].v, ln, d[1], d[0]])
            elif k == 'say': ex(p); C.append(['SAY', d, ln])
            elif k == 'ask': ex(p); C.append(['ASK', d.v, ln])
            elif k == 'add': ex(p); C.append(['ADD', d.v, ln, d])
            elif k == 'give': ex(p); C.append(['GIVE', 0, ln])
            elif k == 'use': ex(p); C[-1] = C[-1] + [True]; C.append(['DONE', d.v, ln])
            elif k == 'if': ex(p); C.append(['COND', None, ln, ln, d]); st.append({'k': 'if', 'ln': ln, 'f': len(C) - 1, 'e': [], 'br': ln})
            elif k == 'elif': s = st[-1]; s['e'].append(len(C)); C.append(['J', None]); C[s['f']][1] = len(C); ex(p); C.append(['COND', None, ln, s['ln'], d]); s['f'] = len(C) - 1; s['br'] = ln
            elif k == 'else': s = st[-1]; s['e'].append(len(C)); C.append(['J', None]); C[s['f']][1] = len(C); s['f'] = None; s['br'] = -1
            elif k == 'while': b = len(C); ex(p); C.append(['WH', None, ln, ln, d]); st.append({'k': k, 'ln': ln, 'f': len(C) - 1, 'b': b, 'br': ln})
            elif k == 'repeat': ex(p); C.append(['REP', ln, d]); C.append(['REPL', None, ln]); st.append({'k': k, 'ln': ln, 'f': len(C) - 1, 'b': len(C) - 1, 'br': ln})
            elif k == 'for': ex(p); C.append(['FOR', ln, d[1], p.C[0][1] if len(p.C) == 1 and p.C[0][0] == 'N' else None]); C.append(['FORL', None, ln, d[0].v]); st.append({'k': k, 'ln': ln, 'f': len(C) - 1, 'b': len(C) - 1, 'br': ln})
            elif k == 'to': C.append(['J', None]); P.at[d[0].v] = (len(C), [a.v for a in d[1]], ln); st.append({'k': k, 'ln': ln, 'j': len(C) - 1, 'br': None})
            elif k == 'end':
                s = st.pop()
                if s['k'] == 'to': C.append(['ENDW', 0, ln]); C[s['j']][1] = len(C); continue
                if 'b' in s: C.append(['J', s['b']])
                if s['f'] is not None: C[s['f']][1] = len(C)
                for e in s.get('e', []): C[e][1] = len(C)
        C.append(['END'])
        for o in C:
            if o[0] == 'CALL': o[1:2] = [o[1]]
    def text(P, ln): return re.sub(r'\s+$', '', P.L[ln - 1][:notes(P.L[ln - 1])]).strip()
def notes(l):
    q = False
    for i, c in enumerate(l):
        if c == '"': q = not q
        elif c == '#' and not q: return i
    return len(l)
# ---------- values
def num(n):
    s = '-' if n < 0 else ''; n = abs(n); a, b = divmod(n, ONE); return s + str(a) + ('.' + f'{b:06}'.rstrip('0') if b else '')
def show(v, inl=True):
    if v is True: return W.out['yes']
    if v is False: return W.out['no']
    if isinstance(v, int): return num(v)
    if isinstance(v, str): return f'"{v}"' if inl else v
    return '[' + ', '.join(show(x) for x in v) + ']'
def cut(s): return s if len(s) <= 60 else s[:57] + '...'
def same(a, b): return type(a) is type(b) and (a == b if not isinstance(a, list) else len(a) == len(b) and all(same(x, y) for x, y in zip(a, b)))
def half(a, b): q, r = divmod(abs(a), abs(b)); q += 2 * r >= abs(b); return -q if (a < 0) != (b < 0) else q
def cp(v): return [cp(x) for x in v] if isinstance(v, list) else v
def fz(v): return ('L',) + tuple(fz(x) for x in v) if isinstance(v, list) else (type(v) is bool, v)
class Frame:
    def __init__(f, word, ret, base, entry=None, line=None, quiet=False): f.word, f.ret, f.base, f.entry, f.line, f.quiet = word, ret, base, entry, line, quiet; f.names = {}; f.loops = []; f.reads = []; f.last = {}; f.org = {}; f.whole = {}; f.item = {}; f.ln = {}; f.marks = []
    def copy(f):
        g = Frame(f.word, f.ret, f.base, f.entry, f.line, f.quiet); g.names = {k: cp(v) for k, v in f.names.items()}; g.loops = [list(x) for x in f.loops]; g.marks = list(f.marks); g.reads = list(f.reads)
        if f.org: g.last, g.org, g.whole, g.item, g.ln = dict(f.last), dict(f.org), dict(f.whole), dict(f.item), dict(f.ln)
        return g
class Machine:
    def __init__(m, P, inp=(), dice=1, trace=False): m.P, m.inp, m.trace = P, inp, trace; m.F = [Frame(None, None, 0)]; m.V = []; m.pc = 0; m.n = 0; m.ip = 0; m.x = dice; m.said = 0; m.lastsaid = ''; m.why = None; m.rec = []; m.h = 0; m.ring = {}; m.out = None; m.find = None; m.serial = 0; m.lastline = 0; m.looks = {}
    def snap(m): return (m.pc, m.n, m.ip, m.x, m.said, m.lastsaid, list(m.V), [f.copy() for f in m.F], m.lastline)
    def load(m, s): m.pc, m.n, m.ip, m.x, m.said, m.lastsaid = s[:6]; m.V = list(s[6]); m.F = [f.copy() for f in s[7]]; m.lastline = s[8]
    def log(m, ln, what, kind, f, name=None, val=None, reads=None, ctl=0):
        """one record per step, only when somebody looks"""
        if m.find is not None:
            if name in m.find[0]: m.find[1] = m.n
            if not m.trace and not m.on: return
        if ctl == 0: b = m.P.block[ln]; ctl = f.last.get(b) if b else f.entry
        r = dict(n=m.n, line=ln, what=what(), kind=kind, name=name, val=cp(val), reads=f.reads if reads is None else reads, ctl=ctl, depth=len(m.F) - 1, frame=id(f), word=f.word)
        if m.trace: m.rec.append(r)
        if m.on: m.on(r)
        if reads is None: f.reads = []
    def mist(m, ln, t, msg, hint=None, n=None): raise Bad(ln, t if isinstance(t, int) else t.c, msg, hint, n or (1 if isinstance(t, int) else len(t.s)))
    def run(m, target=None, most=None, on=None, detect=False):
        try: m.go(target, most, on, detect)
        except Bad as e: m.why = ('mistake', e)
    def go(m, target, most, on, detect):
        C = m.P.C; V = m.V; F = m.F; f = F[-1]; N = f.names; pc = m.pc; tr = m.trace; m.on = on; look = bool(tr or on or m.find); n = m.n; stop = min(x for x in (target, most, 10 ** 18) if x is not None); H = detect; h = m.h; LIM = most if most is not None else 10 ** 18
        # the state is written back by sync()
        def sync(): m.pc, m.n, m.h = pc, n, h
        if n >= stop: return
        while True:
            o = C[pc]; pc += 1; c = o[0]
            if c == 'K': V.append(o[1])
            elif c == 'N':
                v = N.get(o[1])
                if v is None: v = m.nov(o[1], o[2][0], o[2][1], f)
                if tr: f.reads.append((o[1], show(v), f.org.get(o[1])))
                V.append(v)
            elif c in '+-*/':
                b = V.pop(); a = V[-1]
                if type(a) is not int or type(b) is not int:
                    if c == '+' and isinstance(a, str) and isinstance(b, str): V[-1] = a + b; continue
                    kd = lambda v: 'a yes or no' if isinstance(v, bool) else 'a number' if isinstance(v, int) else 'a text' if isinstance(v, str) else 'a list'
                    m.mist(o[1], o[2], f'I cannot do this with `{show(a)}` ({kd(a)}) and `{show(b)}` ({kd(b)}).')
                if c == '+': r = a + b
                elif c == '-': r = a - b
                elif c == '*': r = half(a * b, ONE)
                elif b == 0: m.mist(o[1], o[2], 'Nobody can divide by 0.')
                else: r = half(a * ONE, b)
                if not -BIG < r < BIG: m.mist(o[1], o[2], 'This number gets too big for me.')
                V[-1] = r
            elif c == 'CMP':
                b = V.pop(); a = V[-1]; k = o[1]
                if k == 'is': V[-1] = same(a, b)
                elif k == 'isnt': V[-1] = not same(a, b)
                elif type(a) is not int or type(b) is not int: m.mist(o[2][0], o[2][1], f'I can compare numbers only, not `{show(a)}` and `{show(b)}`.')
                else: V[-1] = a < b if k == '<' else a > b if k == '>' else a <= b if k == '<=' else a >= b
            elif c == 'IDX':
                ln, b, t = o[2]; i = V.pop(); v = N.get(o[1])
                if v is None: v = m.nov(o[1], ln, t, f)
                i = m.index(v, i, ln, b, t)
                if tr: f.reads.append((f'{o[1]}[{i + 1}]', show(v[i]), f.item.get((o[1], i), f.whole.get(o[1]))))
                V.append(v[i])
            elif c == 'SET':
                n += 1; v = V.pop(); k = o[1]; v = cp(v) if isinstance(v, list) else v
                if H: h ^= m.hv(len(F), k, N.get(k)) ^ m.hv(len(F), k, v)
                N[k] = v
                if look:
                    m.n = n
                    m.log(o[2], lambda: f'{k} = {show(v)}', 'set', f, k, v)
                    if tr: f.org[k] = f.whole[k] = f.ln[k] = n; f.item = {x: y for x, y in f.item.items() if x[0] != k} if isinstance(v, list) or f.item else f.item
            elif c == 'SETI':
                ln, b, t = o[2], o[3], o[4]; v = V.pop(); i = V.pop(); k = o[1]; l = N.get(k)
                if l is None: l = m.nov(k, ln, t, f)
                i = m.index(l, i, ln, b, t, True); n += 1; v = cp(v)
                if H: d = len(F); h ^= hash((d, k, i, fz(l[i]))) ^ hash((d, k, i, fz(v)))
                l[i] = v
                if look:
                    m.n = n; m.log(ln, lambda: f'{k}[{i + 1}] = {show(v)}', 'set', f, k, l)
                    if tr: f.org[k] = n; f.item[k, i] = n
            elif c == 'COND' or c == 'WH':
                v = V.pop(); ln = o[2]
                if type(v) is not bool: m.mist(ln, o[4], f'This must be yes or no, and it is `{show(v)}`.')
                n += 1
                if look: m.n = n; m.log(ln, lambda: show(v), 'ask?', f); f.last[o[3]] = n
                if c == 'WH' and not tr: m.looks[ln, len(F)] = (m.looks.get((ln, len(F)), (None, None))[1], n)
                if c == 'WH' and H:
                    q = m.ring.get(ln)
                    if q is None: q = m.ring[ln] = collections.OrderedDict()
                    s = (h, m.ip, m.x, len(F))
                    if BUG == 'noloops': s = s[1:] + (repr([x.names for x in F]),)
                    if s in q: sync(); m.lastline = ln; m.why = ('never', ln, n, q[s]); return
                    q[s] = n
                    if len(q) > 100: q.popitem(last=False)
                if not v: pc = o[1]
            elif c == 'J': pc = o[1]; continue
            elif c == 'REPL':
                L = f.loops[-1]; n += 1; ln = o[2]
                if H: h ^= hash((len(F), len(f.loops), ln, L[0], L[1]))
                L[0] += 1; d = L[0] > L[1]
                if look: m.n = n; m.log(ln, lambda: 'done' if d else f'round {L[0]} of {L[1]}', 'rep', f, None, None if d else f'{L[0]} of {L[1]}'); f.last[ln] = n
                if not tr: m.looks[ln, len(F)] = (m.looks.get((ln, len(F)), (None, None))[1], n)
                if d: f.loops.pop(); pc = o[1]
                elif H: h ^= hash((len(F), len(f.loops), ln, L[0], L[1]))
            elif c == 'SC':
                if V[-1] is o[1]: pc = o[2]
                else: V.pop()
                continue
            elif c == 'BOOL':
                if type(V[-1]) is not bool: m.mist(o[1], o[2], f'This must be yes or no, and it is `{show(V[-1])}`.')
                continue
            elif c == 'LEN':
                v = N.get(o[1])
                if v is None: v = m.nov(o[1], o[2][0], o[2][1], f)
                if isinstance(v, (bool, int)): m.mist(o[2][0], o[2][1], f'`{show(v)}` has no length.')
                if tr: f.reads.append((f'length of {o[1]}', str(len(v)), f.ln.get(o[1])))
                V.append(len(v) * ONE)
            elif c == 'ADD':
                v = V.pop(); k = o[1]; l = N.get(k)
                if l is None: l = m.nov(k, o[2], o[3], f)
                if not isinstance(l, list): m.mist(o[2], o[3], f'`{show(l)}` is no list.')
                n += 1; v = cp(v); l.append(v)
                if H: h ^= hash((len(F), k, len(l) - 1, fz(v)))
                if look:
                    m.n = n; m.log(o[2], lambda: f'{k} has {len(l)}', 'set', f, k, l)
                    if tr: f.org[k] = f.ln[k] = n; f.item[k, len(l) - 1] = n
            elif c == 'SAY':
                vs = V[-o[1]:]; del V[-o[1]:]; s = ' '.join(show(v, False) for v in vs); n += 1; m.said += 1; m.lastsaid = s
                if m.out: m.out(s)
                if look: m.n = n; m.log(o[2], lambda: 'says: ' + s, 'say', f, None, s)
            elif c == 'ASK':
                q = show(V.pop(), False); a = m.inp[m.ip].strip() if m.ip < len(m.inp) else ''; m.ip += 1; n += 1; k = o[1]; g = re.fullmatch(r'(-?)(\d{1,15})(?:\.(\d{1,6}))?', a.strip()); v = a if not g else (-1 if g[1] else 1) * (int(g[2]) * ONE + int(((g[3] or '') + '000000')[:6])); s = q + ' ' + a if a else q; m.said += 1; m.lastsaid = s
                if m.out: m.out(s)
                if H: h ^= m.hv(len(F), k, N.get(k)) ^ m.hv(len(F), k, v)
                N[k] = v
                if look:
                    m.n = n; m.log(o[2], lambda: f'hears: {a}, {k} = {show(v)}', 'ask', f, k, v); m.rec and m.rec[-1].__setitem__('says', s)
                    if tr: f.org[k] = f.whole[k] = f.ln[k] = n
            elif c == 'REP':
                v = V.pop()
                if type(v) is not int or v < 0 or v % ONE: m.mist(o[1], o[2], f'How often must be a whole number, and it is `{show(v)}`.')
                f.loops.append([0, v // ONE, o[1]])
                if H: h ^= hash((len(F), len(f.loops), o[1], 0, v // ONE))
                continue
            elif c == 'FOR':
                v = V.pop()
                if not isinstance(v, list): m.mist(o[1], o[2], f'This must be a list, and it is `{show(v)}`.')
                z = None
                if tr:
                    f.reads = []
                    if o[3]: z = [f.ln.get(o[3])] + [f.item.get((o[3], i), f.whole.get(o[3])) for i in range(len(v))]
                f.loops.append([0, hash(fz(v)) if H else 0, o[1], cp(v), z, o[3]])
                if H: h ^= hash((len(F), len(f.loops), o[1], 0, f.loops[-1][1]))
                continue
            elif c == 'FORL':
                L = f.loops[-1]; n += 1; ln = o[2]; k = o[3]
                if H: h ^= hash((len(F), len(f.loops), ln, L[0], L[1]))
                d = L[0] >= len(L[3]); L[0] += 1
                if tr and L[4]: f.reads = [(f'length of {L[5]}', str(len(L[3])), L[4][0])] if d else [(f'{L[5]}[{L[0]}]', show(L[3][L[0] - 1]), L[4][L[0]])]
                if not d:
                    v = cp(L[3][L[0] - 1])
                    if H: h ^= hash((len(F), len(f.loops), ln, L[0], L[1])) ^ m.hv(len(F), k, N.get(k)) ^ m.hv(len(F), k, v)
                    N[k] = v
                if look:
                    m.n = n; m.log(ln, lambda: 'done' if d else f'{k} = {show(v)}', 'for', f, None if d else k, None if d else v); f.last[ln] = n
                    if tr and not d: f.org[k] = f.whole[k] = f.ln[k] = n
                if not tr: m.looks[ln, len(F)] = (m.looks.get((ln, len(F)), (None, None))[1], n)
                if d: f.loops.pop(); pc = o[1]
            elif c == 'ARGS':
                if tr: f.marks.append(len(f.reads))
                continue
            elif c == 'CALL':
                k, cnt, ln, t = o[1:5]; quiet = len(o) > 5; a, ps, wl = m.P.at[k]
                if STAGE >= 9 and len(F) > 1000: sync(); m.why = ('deep', ln, [x.word for x in F[-3:]]); return
                if STAGE < 9 and len(F) > 100000: raise Fail('too deep')
                args = V[len(V) - cnt:] if cnt else []; 
                if cnt: del V[len(V) - cnt:]
                n += 1; g = Frame(k, pc, len(V), n, ln, quiet); g.t = t
                for p, v in zip(ps, args): g.names[p] = cp(v)
                if H:
                    h ^= hash((len(F), 'ret', pc, tuple(fz(x) for x in V[f.base:])))
                    for p, v in g.names.items(): h ^= m.hv(len(F) + 1, p, v)
                if look:
                    m.n = n; F.append(g); rd = []
                    if tr: mk = f.marks.pop(); rd = f.reads[mk:]; del f.reads[mk:]
                    b = m.P.block[ln]; m.log(wl, lambda: f'{k} begins' + (': ' + ', '.join(f'{p} = {show(v)}' for p, v in g.names.items()) if ps else ''), 'begin', g, k if 0 else None, None, rd, f.last.get(b) if b else f.entry)
                    if m.find is not None and any(p in m.find[0] for p in ps): m.find[1] = n
                    for p in ps: g.org[p] = g.whole[p] = g.ln[p] = n
                else: F.append(g)
                f = g; N = f.names; pc = a
            elif c == 'GIVE' or c == 'ENDW':
                g = f; v = V.pop() if c == 'GIVE' else None
                if H:
                    for p, x in g.names.items(): h ^= m.hv(len(F), p, x)
                    for j, L in enumerate(g.loops): h ^= hash((len(F), j + 1, L[2], L[0], L[1]))
                if c == 'GIVE':
                    n += 1
                    if look: m.n = n; m.log(o[2], lambda: 'gives back ' + show(v), 'give', f)
                for key in [x for x in m.looks if x[1] == len(F)]: del m.looks[key]
                F.pop(); f = F[-1]; N = f.names; pc = g.ret; del V[g.base:]
                if H: h ^= hash((len(F), 'ret', pc, tuple(fz(x) for x in V[f.base:])))
                if c == 'GIVE':
                    if not g.quiet:
                        V.append(v)
                        if tr: f.reads.append((g.word + ' gave back', show(v), n))
                elif not g.quiet: m.F = F; m.n = n; m.mist(g.line, g.t, f'`{g.word}` gave nothing back.')
                if c == 'ENDW': continue
            elif c == 'DONE':
                n += 1
                if look: m.n = n; m.log(o[2], lambda: o[1] + ' is done', 'done', f)
            elif c == 'LIST': k = o[1]; a = V[len(V) - k:] if k else []; del V[len(V) - k:]; V.append([cp(x) for x in a]); continue
            elif c == 'NOT':
                if type(V[-1]) is not bool: m.mist(o[1], o[2], f'This must be yes or no, and it is `{show(V[-1])}`.')
                V[-1] = not V[-1]
            elif c == 'NEG':
                if type(V[-1]) is not int: m.mist(o[1], o[2], f'I need a number here, and it is `{show(V[-1])}`.')
                V[-1] = -V[-1]
            elif c == 'remainder':
                b = V.pop(); a = V[-1]
                if type(a) is not int or type(b) is not int or a % ONE or b % ONE: m.mist(o[1], o[2], f'`{W.out["remainder"]}` needs whole numbers, not `{show(a)}` and `{show(b)}`.')
                if b == 0: m.mist(o[1], o[2], 'Nobody can divide by 0.')
                r = abs(a) % abs(b); V[-1] = -r if a < 0 else r
            elif c == 'DICE':
                v = V[-1]
                if type(v) is not int or v % ONE or v < ONE: m.mist(o[1], o[2], 'The dice needs a whole number, 1 or more.')
                m.x = m.x * 48271 % 2147483647; V[-1] = (m.x % (v // ONE) + 1) * ONE
                if tr: f.reads.append(('dice', show(V[-1]), None))
            elif c == 'END': pc -= 1; sync(); m.why = ('end',); return
            if n >= stop:
                sync(); m.lastline = m.P.at[o[1]][2] if c == 'CALL' else o[2]
                if n >= LIM: m.why = ('most', n)
                return
    def hv(m, d, k, v):
        if v is None: return 0
        if isinstance(v, list):
            h = hash((d, k, 'L'))
            for i, x in enumerate(v): h ^= hash((d, k, i, fz(x)))
            return h
        return hash((d, k, fz(v)))
    def nov(m, k, ln, t, f):
        if STAGE < 6 or BUG == 'zero': return 0
        L = [l for a, l in m.P.sc[f.word] if a == k and l != ln]; m.mist(ln, t, f'`{k}` has no value yet.' + (f' It gets one in line `{L[0]}`.' if L else ''))
    def index(m, v, i, ln, b, t, put=False):
        if not isinstance(v, list): m.mist(ln, t, f'`{show(v)}` is no list.')
        if type(i) is not int or i % ONE or not ONE <= i <= len(v) * ONE: m.mist(ln, b, f'There is no such thing in `{t.v}`: it has `{len(v)}` things, and this is number `{show(i)}`.')
        return i // ONE - 1
    # ---------- walking
class Run:
    """the whole run once, with pictures (checkpoints) on the way"""
    def __init__(R, P, inp, dice, most, out=None):
        R.P, R.inp, R.dice, R.most = P, inp, dice, most; m = R.m = Machine(P, inp, dice); m.out = out; R.pics = [m.snap()]; R.gap = 1000; R.mist = None
        while m.why is None:
            try: m.run(m.n - m.n % R.gap + R.gap, most, None, STAGE >= 9)
            except RecursionError: raise
            if m.why is None:
                R.pics.append(m.snap())
                if len(R.pics) > 128: R.pics = R.pics[::2]; R.gap *= 2
        R.n = m.n; R.why = m.why; R.looks = dict(m.looks); R.end = (m.pc, [g.ret for g in m.F[1:]]); R.at = Machine(P, inp, dice); R.again = 0
        if R.why[0] == 'mistake' : R.n = R.steps_before()
    def steps_before(R):
        # a mistake stops in the middle of a step: count the whole steps before it
        m = Machine(R.P, R.inp, R.dice); m.load(R.pics[-1]); k = [m.n]; m.run(None, R.most, lambda r: k.__setitem__(0, r['n'])); return k[0]
    def to(R, t, count=True):
        best = max((p for p in R.pics if p[1] <= t), key=lambda p: p[1]) if BUG != 'scratch' else R.pics[0]; m = R.at
        if not m.n <= t or best[1] > m.n: m.load(best)
        a = m.n; m.why = None; m.run(t) if t > m.n else None
        if t == 0: m.lastline = 0
        return m.n - a
    def lastset(R, name, before):
        """the last step < before that gave name a value"""
        for p in reversed([p for p in R.pics if p[1] < before]):
            m = Machine(R.P, R.inp, R.dice); m.load(p); m.find = [{name}, 0]; m.run(min(before - 1, p[1] + R.gap)) if before - 1 > p[1] else None
            if m.find[1]: return m.find[1]
def ending(R, f):
    """what is printed when it was stopped"""
    w = R.why; P = R.P
    if w[0] == 'mistake': return None
    if w[0] == 'end': return []
    tx = lambda ln: f'  line {ln}: {P.text(ln)}'
    if w[0] == 'never': return ['This never ends.', tx(w[1]), f'  after step {w[2]} everything is as it was after step {w[3]}']
    if w[0] == 'deep': return ['I stopped: 1000 words are open, and none has come back.', tx(w[1]), '  open: ... ' + ', '.join(w[2])]
    o = [f'I stopped after {w[1]} steps.']; pcs = [*[r for r in R.end[1]], R.end[0]]
    for d in range(len(pcs), 0, -1):
        L = [x for x in P.ranges if x[0] <= pcs[d - 1] < x[1]]
        if L:
            ln = max(L)[2]; o.append(tx(ln)); a, b = R.looks.get((ln, d), (None, None))
            if a:
                R.to(a); A = {k: show(v) for k, v in R.at.F[d - 1].names.items()}; R.to(b); B = R.at.F[d - 1].names; ch = [f'{k} {A.get(k, "nothing")} to {show(v)}' for k, v in B.items() if A.get(k) != show(v)]; o.append(cut('  the last round: ' + (', '.join(ch) or 'nothing changed')))
            break
    return o
def message(P, e, cols=True):
    if STAGE < 3: return f'{P.f}:{e.line}: {e.msg}'
    l = P.L[e.line - 1] if hasattr(P, 'L') else ''; t = l.lstrip(); sh = len(l) - len(t); c = e.col if BUG != 'col0' else e.col - 1
    return f'{P.f}:{e.line}:{c}: {e.msg}\n    {t}\n    {" " * (e.col - 1 - sh)}{"^" * e.n}' + (f'\n    Did you mean `{e.hint}`?' if e.hint and BUG != 'nohint' else '')
def state(R, t, total):
    P, m = R.P, R.at
    if t == 0: return [f'step 0 of {total}', '']
    o = [f'step {t} of {total}, line {m.lastline}: {P.text(m.lastline)}']; own = m.F[1:]
    for k, v in m.F[0].names.items(): o.append(f'  {k} = {cut(show(v))}')
    for i, g in enumerate(own):
        if len(own) > 4 and 2 <= i < len(own) - 2:
            if i == 2: o.append(f'  ... {len(own) - 4} more')
            continue
        o.append(f'  in {g.word}:'); o += [f'    {k} = {cut(show(v))}' for k, v in g.names.items()]
    if m.said: o.append(f'  said {m.said} line{"s" if m.said > 1 else ""}, the last: {cut(m.lastsaid)}')
    if t == total and R.why[0] != 'end': o.append(f'  here it stopped, line {R.why[1].line if R.why[0] == "mistake" else m.lastline}')
    return o + ['']
def tour(R, go, stats):
    at = 0; most = 0; o = []
    for l in open(go, encoding='utf-8').read().split('\n'):
        w = l.split()
        if not w: continue
        if w[0] == 'first': t = 0
        elif w[0] == 'last': t = R.n
        elif w[:2] == ['back', 'to'] and len(w) == 3:
            t = R.lastset(w[2], at) if at else None
            if t is None: o.append(f'{w[2]} had no value before step {at}'); t = at
        elif len(w) == 2 and w[0] in ('to', 'forward', 'back') and w[1].isdigit(): k = int(w[1]); t = k if w[0] == 'to' else at + k if w[0] == 'forward' else at - k
        else: raise Fail(f'{go}: I do not understand {l.strip()}')
        at = max(0, min(R.n, t)); most = max(most, R.to(at)); o += state(R, at, R.n)
    if stats: o.append(f'most steps run again: {most}')
    return o
def ref(x): return f'{x[0]} {x[1]}' if x[0].endswith(' gave back') else f'{x[0]} = {x[1]}'
def whytail(P, rec, r, ind, frm=True, because=True):
    o = []
    if frm and r['reads']:
        seen = []
        for x in r['reads']:
            if x not in seen: seen.append(x)
        o.append(ind + '  from ' + ', '.join(ref(x) + (f' (step {x[2]}, line {rec[x[2] - 1]["line"]})' if x[2] else '') for x in seen))
    if because and r['ctl']: c = rec[r['ctl'] - 1]; o.append(f'{ind}  because of step {c["n"]}, line {c["line"]}: {c["what"]}')
    return o
def why(P, inp, dice, most, name, at, deeper):
    m = Machine(P, inp, dice, True); m.run(at, most, None, STAGE >= 9); rec = m.rec; f = m.F[-1]; g = re.fullmatch(r'(\w+)\[(\d+)\]', name); n = m.n if at is None else at; n = min(n, len(rec)); base = g[1] if g else name; v = f.names.get(base)
    if g and (not isinstance(v, list) or not 1 <= int(g[2]) <= len(v)): v = None
    if v is None: raise Fail(f'{name} has no value after step {n}')
    if g: i = int(g[2]) - 1; org = f.item.get((base, i), f.whole.get(base)); v = v[i]
    else: org = f.org[base]
    o = []; done = set()
    def block(label, org, n, ind, d):
        r = rec[org - 1]; o.append(f'{ind}{label} after step {n}'); o.append(f'{ind}  step {org}, line {r["line"]}: {P.text(r["line"])}'); o.extend(whytail(P, rec, r, ind)); done.add((label.split(' ')[0] if ' gave back ' not in label and not label.startswith('length of') else label.split(' = ')[0].split(' gave')[0], org))
        if d:
            seen = []
            for x in r['reads']:
                k = (x[0].replace(' gave back', ''), x[2])
                if x[2] and k not in done: block(ref(x), x[2], org if not x[0].endswith(' gave back') else x[2], ind + '  ', d - 1)
    block(f'{name} = {show(v)}', org, n, '', deeper); return o
def whyline(P, inp, dice, most, ln, at):
    m = Machine(P, inp, dice, True); m.run(at, most, None, STAGE >= 9); rec = m.rec; k = P.kind.get(ln); L = [r for r in rec if r['line'] == ln]
    if k in (None, 'else', 'end'): raise Fail(f'line {ln} is no instruction')
    if L: r = L[-1]; s = 'once, in' if len(L) == 1 else f'{len(L)} times, the last time in'; return [f'line {ln} was done {s} step {r["n"]}', f'  step {r["n"]}, line {ln}: {P.text(ln)}'] + whytail(P, rec, r, '')
    o = [f'line {ln} was never done']; b = ln; own = P.own[ln]; w = [t for t in P.at if P.at[t][2] == own]
    if k == 'to': return o + [f'  nobody used {w[0]}']
    start = None; chain = P.chain; child = ln
    while True:
        b = P.up[child]
        if b is None: break
        R = [r for r in rec if r['line'] in chain.get(b, [b])]
        if R:
            r = R[-1]; want = P.branch[child]; took = r['line'] == want and r['what'] != show(False) and r['what'] != 'done' if want != -1 else r['what'] == show(False) and r['line'] == chain[b][-1]
            if not took: c = r; return o + [f'  because of step {c["n"]}, line {c["line"]}: {c["what"]}'] + whytail(P, rec, c, '', True, False)
            start = r; break
        child = b
    if start is None and own:
        E = [r for r in rec if r['line'] == own]
        if not E: return o + [f'  nobody used {w[0]}']
        start = E[-1]
    G = [r for r in rec[start['n'] - 1:] if r['kind'] == 'give' and r['frame'] == start['frame']] if start else []
    return o + ([f'  because of step {G[0]["n"]}, line {G[0]["line"]}: {G[0]["what"]}'] if G and BUG != 'yes' else [f'  because of step {start["n"]}, line {start["line"]}: {start["what"]}'] if BUG == 'yes' and start else ['  the program stopped before'])
def sheet(P, f, inp, dice, most, ans):
    m = Machine(P, inp, dice, True); m.run(None, most, None, STAGE >= 9); rows = [r for r in m.rec if r['depth'] == 0]; names = list(m.F[0].names)
    if len(rows) > 40: raise Fail('more than 40 lines in the table')
    if len(P.L) > 99: raise Fail('more than 99 lines of program')
    asks = any(r['kind'] in ('ask?', 'rep', 'for') for r in rows); says = any(r['kind'] in ('say', 'ask') for r in rows); head = ['step', 'line'] + names + ['asks'] * asks + ['says'] * says; T = []
    for r in rows:
        c = [str(r['n']), str(r['line'])] + [''] * (len(head) - 2)
        if r['name']: c[2 + names.index(r['name'])] = show(r['val'])
        if r['kind'] in ('ask?', 'rep', 'for'): c[2 + len(names)] = r['what'] if r['kind'] == 'ask?' else r['val'] or 'done' if r['kind'] == 'rep' else 'done' if r['what'] == 'done' else 'next'
        if r['kind'] in ('say', 'ask'): c[-1] = r['val'] if r['kind'] == 'say' else r['says']
        T.append(c)
    w = [max([4, len(head[i])] + [len(c[i]) for c in T]) for i in range(len(head))]
    if sum(w) + 2 * len(w) - 2 > 80 or any(len(f'{i:2}  {l}') > 80 for i, l in enumerate(P.L)): raise Fail('wider than 80')
    if not ans: T = [c if i < 3 else c[:2] + ['____' if x else '' for x in c[2:]] for i, c in enumerate(T)]
    o = [f'{os.path.basename(f):<40}Name: {"_" * 20}', ''] + [f'{i + 1:2}  {l}'.rstrip() for i, l in enumerate(P.L)] + ['']
    return o + ['  '.join(x.rjust(w[i]) if i < 2 else x.ljust(w[i]) for i, x in enumerate(c)).rstrip() for c in [head] + T]
def zeros(P):
    """names that can be read before they have a value, by scope, in the order in which they are read in the file"""
    need = collections.defaultdict(list)
    def line(r, have):
        ln, k, d, p = r[:4]
        for t in p.us:
            if t.v not in have: 
                if t.v not in need[r[6]]: need[r[6]].append(t.v)
        return set(have) | {t.v for t in p.gv}
    raw = P.raw
    def block(i, have, scope):
        """statements until else/elif/end; returns index and names that have a value (None: never gets here)"""
        while i < len(raw):
            r = raw[i]; k = r[1]
            if k in ('else', 'elif', 'end'): return i, have
            h = have if have is not None else set(ALL[scope])
            if k == 'if':
                ends = []; cur = line(r, h); j, e = block(i + 1, cur, scope); ends.append(e); els = False
                while raw[j][1] in ('else', 'elif'):
                    if raw[j][1] == 'elif': cur = line(raw[j], cur)
                    else: els = True
                    j, e = block(j + 1, cur, scope); ends.append(e)
                if not els: ends.append(cur)
                ends = [e for e in ends if e is not None]; have = set.intersection(*ends) if ends else None; i = j + 1
            elif k in ('while', 'repeat', 'for'):
                gv = {t.v for t in r[3].gv}; h2 = line(r, h); j, e = block(i + 1, h2, scope); have = h2 - (gv - h) if have is not None else None; i = j + 1
            elif k == 'to': a = {a.v for a in r[2][1]}; j, e = block(i + 1, a, r[6]); i = j + 1
            else:
                n = line(r, h); have = n if have is not None else None; i += 1
                if k == 'give': have = None
        return i, have
    ALL = {s: [a for a, _ in v] for s, v in P.sc.items()}; ALL = collections.defaultdict(list, ALL); block(0, set(), None); return need
# ---------- commands
def main(a):
    if not a or a[0] in ('--help', 'help'): print('step run|steps|tour|why|sheet|zeros|translate FILE [--input FILE] [--dice N]'); return 0
    cmd = a[0]; op = {}; pos = []; i = 1
    while i < len(a):
        if a[i] in ('--answers', '--stats'): op[a[i]] = True
        elif a[i].startswith('--') and i + 1 < len(a): op[a[i]] = a[i + 1]; i += 1
        else: pos.append(a[i])
        i += 1
    need = {'run': 1, 'steps': 2, 'tour': 5, 'zeros': 6, 'why': 7, 'sheet': 8, 'translate': 10}
    if cmd not in need or STAGE < need[cmd] or not pos: raise Fail(f'I do not know {cmd}')
    f = pos[0]; P = Prog.__new__(Prog); P.f = f
    try: P.__init__(f)
    except Bad as e: print(message(P, e), file=sys.stderr); return 1
    inp = open(op['--input'], encoding='utf-8').read().split('\n') if '--input' in op else []
    if inp and inp[-1] == '': inp.pop()
    dice = int(op.get('--dice', 1)); most = int(op.get('--most', 5000000)) if STAGE >= 9 else None; P.prep()
    if cmd == 'zeros':
        nd = zeros(P); L = list(P.L); ins = {}
        for s, v in nd.items():
            if not v: continue
            if s is None: ins[1 if P.wl else 0] = [f'{W.out["set"]} {x} {W.out["to"]} 0' for x in v]
            else: ln = P.words[s][0]; l = P.L[ln - 1]; ins[ln] = [l[:len(l) - len(l.lstrip())] + f'  {W.out["set"]} {x} {W.out["to"]} 0' for x in v]
        o = list(ins.get(0, []))
        for i, l in enumerate(L): o.append(l); o += ins.get(i + 1, [])
        open(op['--out'], 'w', encoding='utf-8').write('\n'.join(o) + '\n'); k = sum(map(len, nd.values())); print(f'{k} zero{"" if k == 1 else "s"}'); return 0
    if cmd == 'translate': return translate(P, op)
    if cmd in ('run', 'steps'):
        if cmd == 'run': R = Run(P, inp, dice, most, print); w = R.why
        else:
            m = Machine(P, inp, dice); m.run(None, most, lambda r: print(f"{r['n']}\t{r['line']}\t{cut(r['what'])}"), STAGE >= 9); w = m.why
            if w[0] not in ('end', 'mistake'): R = Run(P, inp, dice, most)
        sys.stdout.flush()
        if w[0] == 'mistake': print(message(P, w[1]), file=sys.stderr); return 1
        if w[0] == 'end': return 0
        print('\n'.join(ending(R, f))); return 1
    if cmd == 'tour': print('\n'.join(tour(Run(P, inp, dice, most), op['--go'], '--stats' in op))); return 0
    if cmd == 'why':
        at = int(op['--at']) if '--at' in op else None; m = re.fullmatch(r'line (\d+)', ' '.join(pos[1:]))
        print('\n'.join(whyline(P, inp, dice, most, int(m[1]), at) if m else why(P, inp, dice, most, pos[1], at, int(op.get('--deeper', 0))))); return 0
    if cmd == 'sheet':
        o = sheet(P, f, inp, dice, most, '--answers' in op); open(op['--out'], 'w', encoding='utf-8').write('\n'.join(o) + '\n'); return 0
def translate(P, op):
    w = op['--words']; new = Words(None if w == 'english' else w); bk = new.back; o = []; first = None
    for i, l in enumerate(P.L):
        if i == 0 and P.wl: continue
        T = lex(l, i + 1); s = ''; e = 0
        for t in T:
            if t.k == 'w' and t.s in bk and first is None: first = Bad(i + 1, t.c, f'The name `{t.s}` is one of the new words.', None, len(t.s))
            s += l[e:t.c - 1] + (new.out[t.v] if t.k == 'k' else t.s); e = t.c - 1 + len(t.s)
        o.append(s + l[e:])
    if first: print(message(P, first), file=sys.stderr); return 1
    n = op['--out']
    if w != 'english': o.insert(0, 'words ' + os.path.relpath(w, os.path.dirname(n) or '.').replace(os.sep, '/'))
    open(n, 'w', encoding='utf-8').write('\n'.join(o) + '\n'); return 0
def prep(P):
    """tables for why and for endless loops"""
    st = []; P.up = {}; P.own = {}; P.chain = {}; P.branch = {}; own = None
    for ln, k, d, p, ind, par, wd, _ in P.raw:
        if k == 'to': own = ln; P.own[ln] = ln; P.up[ln] = None; P.branch[ln] = None; st.append([ln, None]); continue
        P.own[ln] = own
        if k == 'end':
            s = st.pop(); P.up[ln] = None
            if s[0] == own: own = None
            continue
        if k in ('elif', 'else'): st[-1][1] = ln if k == 'elif' else -1; P.up[ln] = P.up[st[-1][0]]; P.branch[ln] = P.branch[st[-1][0]]; P.chain[st[-1][0]] = P.chain[st[-1][0]] + ([ln] if k == 'elif' else []); P.up[ln] = P.up[st[-1][0]]; continue
        o = st[-1] if st and st[-1][0] != own else None; P.up[ln] = o[0] if o else None; P.branch[ln] = o[1] if o else None
        if k in ('if', 'while', 'repeat', 'for'): st.append([ln, ln]); P.chain[ln] = [ln]
    P.ranges = [(o[1], i + 1, None) for i, o in enumerate(P.C) if o[0] == 'J' and o[1] is not None and o[1] <= i]
    P.ranges = [(a, b, next(x[2] for x in P.C[a:] if x[0] in ('WH', 'REPL', 'FORL'))) for a, b, _ in P.ranges]
Prog.prep = prep
if __name__ == '__main__':
    sys.setrecursionlimit(20000); sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
    try: sys.exit(main(sys.argv[1:]))
    except Fail as e: print(e, file=sys.stderr); sys.exit(1)
