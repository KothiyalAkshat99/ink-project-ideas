"""Runs a Pip program from its text, without the console (a second opinion for the truth files). walk(text, steps) -> list of (line, text, vars) before each line that does something, then the end."""
import re, sys
sys.setrecursionlimit(100000)
P = [['||'], ['&&'], ['|'], ['^'], ['&'], ['==', '!='], ['<', '<=', '>', '>='], ['<<', '>>'], ['+', '-'], ['*', '/', '%']]
class Fault(Exception): pass
class Halt(Exception): pass
class Enough(Exception): pass
class Brk(Exception): pass
class Con(Exception): pass
class Ret(Exception): pass
def toks(l): return re.findall(r'0[xX][0-9a-fA-F]+|\d+|\w+|<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%<>&|^~!()\[\]=,]', l.split('#')[0])
class W:
    def __init__(s, text, steps=10 ** 9, keys=lambda f: 0): s.L = text.split('\n'); s.T = [toks(l) for l in s.L]; s.keys = keys; s.out = []; s.steps = steps; s.g = {}; s.order = []; s.c = {}; s.fn = {}; s.rng = 1; s.fr = 0; s.mem = {}; s.t = []; s.i = 0; s.E = {}; s.load()
    def load(s):
        i = 0
        while i < len(s.T):
            t = s.T[i]
            if t[:1] == ['const']: s.c[t[1]] = s.ev(t[3:], {})
            elif t[:1] == ['var']: s.order.append(t[1]); s.g[t[1]] = [0] * s.ev(t[3:-1], {}) if t[2:3] == ['['] else s.ev(t[3:], {}) if len(t) > 2 else 0
            elif t[:1] == ['fn']: b, j = s.block(i + 1); s.fn[t[1]] = ([x for x in t[3:-1] if x != ','], b); i = j
            i += 1
    def block(s, i):
        B = []
        while s.T[i][:1] not in (['end'], ['else']):
            t = s.T[i]
            if not t: i += 1; continue
            if t[0] == 'while': b, j = s.block(i + 1); B.append(('w', i, t[1:], b)); i = j + 1
            elif t[0] == 'if':
                A = []; h = i; c = t[1:]
                while True:
                    b, j = s.block(i + 1); A.append((i, c, b))
                    if s.T[j][0] == 'end': break
                    i = j; c = s.T[j][2:] if s.T[j][1:2] == ['if'] else None
                B.append(('f', h, A)); i = j + 1
            else: B.append(('s', i, t)); i += 1
        return B, i
    def ev(s, t, E): s.t = t; s.i = 0; s.E = E; st = (s.t, s.i, s.E); return s.ex(0)
    def pk(s): return s.t[s.i] if s.i < len(s.t) else None
    def ex(s, l, live=True):
        if l == len(P): return s.un(live)
        a = s.ex(l + 1, live)
        while s.pk() in P[l]:
            o = s.pk(); s.i += 1
            if o in ('||', '&&'): go = live and bool(a) == (o == '&&'); b = s.ex(l + 1, go); a = int(bool(b)) if go else int(o == '||') if live else 0; continue
            b = s.ex(l + 1, live)
            if live: a = s.op(o, a, b)
        return a
    def op(s, o, a, b):
        if o in '/%' and not b: raise Fault
        return {'+': lambda: a + b, '-': lambda: a - b, '*': lambda: a * b, '/': lambda: a // b, '%': lambda: a % b, '<<': lambda: a << b if b < 16 else 0, '>>': lambda: a >> b, '&': lambda: a & b, '|': lambda: a | b, '^': lambda: a ^ b, '==': lambda: a == b, '!=': lambda: a != b, '<': lambda: a < b, '<=': lambda: a <= b, '>': lambda: a > b, '>=': lambda: a >= b}[o]() & 65535
    def find(s, n):
        for d in reversed(s.E.get('s', [])):
            if n in d: return d
        return s.g
    def un(s, live):
        x = s.pk(); s.i += 1
        if x == '(': v = s.ex(0, live); s.i += 1; return v
        if x in ('-', '~', '!'): v = s.un(live); return {'-': -v, '~': ~v, '!': int(not v)}[x] & 65535
        if x[0].isdigit(): return int(x, 0)
        if s.pk() == '(':
            s.i += 1; A = []
            while s.pk() != ')':
                A.append(s.ex(0, live))
                if s.pk() == ',': s.i += 1
            s.i += 1; return s.call(x, A) if live else 0
        if s.pk() == '[': s.i += 1; k = s.ex(0, live); s.i += 1; return s.g[x][k] if live else 0
        return s.c[x] if x in s.c else s.find(x)[x] if live else 0
    def call(s, n, A):
        if n == 'wait': s.fr += 1; return 0
        if n == 'halt': raise Halt
        if n == 'key': return s.keys(s.fr)
        if n == 'frame': return s.fr
        if n == 'rnd': r = s.rng; r ^= r << 7 & 65535; r ^= r >> 9; r ^= r << 8 & 65535; s.rng = r; return r
        if n in ('dot', 'clear', 'poke'):
            if n == 'poke': s.mem[A[0]] = A[1] & 255
            elif n == 'clear': s.mem.update((0xE000 + i, A[0] & 255) for i in range(3072))
            elif A[0] < 64 and A[1] < 48: s.mem[0xE000 + A[1] * 64 + A[0]] = A[2] & 255
            return 0
        if n == 'peek': return s.mem.get(A[0], 0)
        sv = s.t, s.i, s.E; p, b = s.fn[n]; s.E = {'s': [dict(zip(p, A))]}; v = 0
        try: s.run(b, s.E)
        except Ret as r: v = r.args[0]
        s.t, s.i, s.E = sv; return v
    def stop(s, i, E):
        if len(s.out) >= s.steps: raise Enough
        v = [(n, list(s.g[n]) if isinstance(s.g[n], list) else s.g[n]) for n in s.order]; d = {}
        for x in E['s']:
            for k in x: d.pop(k, None); d[k] = x[k]
        s.out.append((i + 1, s.L[i].split('#')[0].strip(), v + list(d.items()))); s.line = i + 1
    def run(s, B, E):
        E['s'].append({})
        try:
            for x in B:
                if x[0] == 'f':
                    for i, c, b in x[2]:
                        if c is not None: s.stop(i, E)
                        if c is None or s.ev(c, E): s.run(b, E); break
                elif x[0] == 'w':
                    while True:
                        s.stop(x[1], E)
                        if not s.ev(x[2], E): break
                        try: s.run(x[3], E)
                        except Brk: break
                        except Con: pass
                else:
                    t = x[2]; s.stop(x[1], E)
                    if t[0] == 'break': raise Brk
                    if t[0] == 'continue': raise Con
                    if t[0] == 'return': raise Ret(s.ev(t[1:], E) if t[1:] else 0)
                    if t[0] == 'var': v = s.ev(t[3:], E) if t[2:] else 0; E['s'][-1][t[1]] = v; continue
                    if t[1] == '(': s.ev(t, E); continue
                    if t[1] == '=': v = s.ev(t[2:], E); s.E = E; s.find(t[0])[t[0]] = v; continue
                    s.t = t; s.i = 2; s.E = E; k = s.ex(0); s.i += 2; v = s.ex(0); s.g[t[0]][k] = v
        finally: E['s'].pop()
    def go(s):
        try: s.call('main', []); s.end = 'halt'
        except Halt: s.end = 'halt'
        except Fault: s.end = f'fault: division by zero at line {s.line}'
        except Enough: s.end = None
        return s
    def vars(s): return ''.join(n + ''.join(f' {v}' for v in (s.g[n] if isinstance(s.g[n], list) else [s.g[n]])) + '\n' for n in s.order)
