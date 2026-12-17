#!/usr/bin/env python3
"""Reference guesswork in Python (standard library). Makes truth/ and shows that the checks can be met. Never shown to anyone who builds the product.
BAD=<name> switches on one deliberate mistake; REF_S4=1: incomplete tables are refused (the rule from session 4 on)."""
import csv, math, os, random, re, sys
from fractions import Fraction
from decimal import Decimal, getcontext
BAD = os.environ.get("BAD", ""); sys.setrecursionlimit(100000)
try: sys.set_int_max_str_digits(0)
except AttributeError: pass
KW = {"if", "then", "else", "and", "or", "not", "for", "in", "observe", "ask", "flip", "pick", "roll", "count", "table", "how_many", "any", "all", "yes", "no", "data", "from", "cost"}
class Wrong(Exception):
    def __init__(s, tok, msg): s.tok = tok; s.msg = msg
class Stop(Exception): pass
class Tok:
    __slots__ = ("k", "v", "l", "c", "n")
    def __init__(s, k, v, l, c, n): s.k, s.v, s.l, s.c, s.n = k, v, l, c, n
    def __repr__(s): return f"{s.k}:{s.v}"
TR = re.compile(r'\s+|(?P<num>\d+(?:\.\d+)?)|(?P<name>[^\W\d]\w*)|(?P<str>"[^"]*")|(?P<op>\.\.|==|!=|<=|>=|[~=<>+\-*/(){}\[\],:.])|(?P<bad>.)')
def lex(src):
    lines = src.split("\n"); out = []
    for i, l in enumerate(lines, 1):
        code = re.sub(r'#.*$', "", l) if '"' not in l else re.sub(r'#(?=[^"]*$).*$', "", l); row = []
        for m in TR.finditer(code):
            if m.lastgroup: row.append(Tok(m.lastgroup if m.group() not in KW else "kw", m.group(), i, m.start() + 1, len(m.group())))
        if not row: continue
        if out and row[0].v in ("then", "else", "and", "or"): out.pop()
        elif out and out[-1].k != "nl": pass
        out += row; e = row[-1]; out.append(Tok("nl", "", i, e.c + e.n, 1))
    out.append(Tok("eof", "", len(lines) + 1, 1, 1)); return out, lines
class N:   # a piece of the model, with the tokens it spans
    def __init__(s, t, a, b, **kw): s.t = t; s.a = a; s.b = b; s.__dict__.update(kw)
class Parser:
    def __init__(s, src): s.T, s.lines = lex(src); s.i = 0; s.errs = []; s.depth = 0
    def pk(s, k=0):
        if s.depth:
            while s.T[s.i].k == "nl": s.i += 1
        return s.T[min(s.i + k, len(s.T) - 1)]
    def nx(s): t = s.pk(); s.i += 1; s.last = t; return t
    def isv(s, v): t = s.pk(); return t.v == v and t.k in ("op", "kw")
    def ac(s, v):
        if s.isv(v): return s.nx()
    def need(s, v, msg=None):
        if s.isv(v): return s.nx()
        raise Wrong(s.pk(), msg or f"here I expected `{v}`")
    def opened(s, o, f, c):   # o already read: parse inside, then the closing one
        s.depth += 1; d = s.depth
        r = f()
        if s.pk().k == "eof" or (s.pk().k in ("name", "kw") and s.pk().l > o.l and s.pk().v in ("ask", "observe", "for")): s.depth = 0; raise Wrong(o, f"this `{o.v}` is never closed")
        if s.pk().v != c and s.pk().l > o.l: s.depth = 0; raise Wrong(o, f"this `{o.v}` is never closed")
        e = s.need(c); s.depth = d - 1; return r, e
    def comma_number(s, a):
        t = s.T[s.i] if s.i < len(s.T) else None; u = s.T[s.i + 1] if s.i + 1 < len(s.T) else None
        if a.k == "num" and "." not in a.v and t and u and t.v == "," and u.k == "num" and t.l == a.l and t.c == a.c + a.n and u.c == t.c + 1:
            raise Wrong(Tok("num", "", a.l, a.c, a.n + 1 + u.n), f"a dot, not a comma: {a.v}.{u.v}")
    # expressions
    def expr(s): return s.orx()
    def orx(s):
        x = s.andx()
        while s.ac("or"): y = s.andx(); x = N("or", x.a, y.b, x=x, y=y)
        return x
    def andx(s):
        x = s.notx()
        while s.ac("and"): y = s.notx(); x = N("and", x.a, y.b, x=x, y=y)
        return x
    def notx(s):
        t = s.ac("not")
        if t: x = s.notx(); return N("not", t, x.b, x=x)
        return s.cmp()
    def cmp(s):
        x = s.add()
        if s.pk().k == "op" and s.pk().v in ("==", "!=", "<", "<=", ">", ">="): o = s.nx(); y = s.add(); return N("cmp", x.a, y.b, op=o.v, x=x, y=y)
        return x
    def add(s):
        x = s.mul()
        while s.pk().k == "op" and s.pk().v in "+-": o = s.nx(); y = s.mul(); x = N("ar", x.a, y.b, op=o.v, x=x, y=y)
        return x
    def mul(s):
        x = s.un()
        while s.pk().k == "op" and s.pk().v in "*/": o = s.nx(); y = s.un(); x = N("ar", x.a, y.b, op=o.v, x=x, y=y)
        return x
    def un(s):
        t = s.ac("-")
        if t: x = s.un(); return N("neg", t, x.b, x=x)
        return s.atom()
    def atom(s):
        t = s.pk()
        if t.k == "num": s.nx(); s.comma_number(t); return N("num", t, t, v=Fraction(t.v))
        if t.v in ("yes", "no") and t.k == "kw": s.nx(); return N("yn", t, t, v=t.v == "yes")
        if s.ac("("): x, e = s.opened(t, s.expr, ")"); r = N("par", t, e, x=x); return r
        if s.ac("if"):
            c = s.expr(); s.need("then"); x = s.expr(); s.need("else"); y = s.expr(); return N("if", t, y.b, c=c, x=x, y=y)
        if t.k == "kw" and t.v in ("how_many", "any", "all"):
            s.nx(); o = s.need("(")
            def f(): v, r = s.rng(); s.need(":"); return v, r, s.expr()
            (v, r, x), e = s.opened(o, f, ")"); return N("group", t, e, op=t.v, var=v, rng=r, x=x)
        if t.k == "name":
            s.nx(); ix = []; e = t; o = s.T[s.i]
            if s.isv("["): s.nx(); ix, e = s.opened(o, s.exprs, "]")
            elif s.isv("."): s.nx(); c = s.nx(); return N("cell", t, c, row=t, col=c)
            return N("name", t, e, tok=t, ix=ix)
        raise Wrong(t, "the line stops here" if t.k in ("nl", "eof") else f"I do not understand `{t.v}` here")
    def exprs(s):
        r = [s.expr()]
        while s.ac(","): r.append(s.expr())
        return r
    def rng(s):
        v = s.nx()
        if v.k != "name": raise Wrong(v, "a name belongs here")
        s.need("in"); x = s.add()
        if s.ac(".."): y = s.add(); return v, N("range", x.a, y.b, x=x, y=y)
        L = [x]
        while s.ac(","): L.append(s.add())
        return v, (N("rows", x.a, x.b, tok=x.tok) if len(L) == 1 and x.t == "name" and not x.ix else N("list", x.a, L[-1].b, L=L))
    def dist(s):
        t = s.pk()
        if s.ac("if"): c = s.expr(); s.need("then"); x = s.dist(); s.need("else"); y = s.dist(); return N("dif", t, y.b, c=c, x=x, y=y)
        if t.k == "kw" and t.v in ("flip", "pick", "roll", "count"):
            s.nx(); o = s.need("(")
            def f():
                if t.v == "flip": return [s.expr()]
                if t.v == "count": a = s.expr(); s.need(","); return [a, s.expr()]
                if t.v == "roll": a = s.expr(); s.need(".."); return [a, s.expr()]
                r = []
                while True:
                    u = s.pk()
                    v = s.add()
                    if v.t == "name" and not v.ix: v = N("word", u, u, v=u.v)
                    s.need(":"); r.append((v, s.expr()))
                    if not s.ac(","): return r
            a, e = s.opened(o, f, ")"); return N(t.v, t, e, args=a)
        if s.ac("table"):
            o = s.need("("); cols, _ = s.opened(o, s.exprs, ")"); b = s.need("{"); rows = []
            while True:
                while s.pk().k == "nl": s.i += 1
                if s.pk().k == "eof": raise Wrong(b, "this `{` is never closed")
                if s.isv("}"): e = s.nx(); break
                r = []
                while True:
                    u = s.pk()
                    if s.ac("*"): r.append(None)
                    elif u.k == "name": s.nx(); r.append(N("word", u, u, v=u.v))
                    else: r.append(s.un())
                    if not s.ac(","): break
                if len(r) != len(cols): raise Wrong(s.pk(), f"{len(cols)} columns, but {len(r)} in this row")
                s.need(":"); d = s.dist(); rows.append((r, d))
                if s.pk().k != "nl" and not s.isv("}"): raise Wrong(s.pk(), "this does not belong here")
            return N("table", t, e, cols=cols, rows=rows)
        raise Wrong(t, "the line stops here" if t.k in ("nl", "eof") else f"a distribution belongs here, not `{t.v}`")
    def program(s, inner=False):
        out = []
        while True:
            while s.T[s.i].k == "nl": s.i += 1
            t = s.T[s.i]
            if t.k == "eof": 
                if inner: raise Wrong(inner, "this `{` is never closed")
                return out
            if inner and t.v == "}": s.i += 1; return out
            j = s.i; s.depth = 0
            try:
                st = s.stmt(); out.append(st)
                if s.T[s.i].k not in ("nl", "eof") and not (inner and s.T[s.i].v == "}"): raise Wrong(s.T[s.i], f"I do not understand `{s.T[s.i].v}` here")
            except Wrong as e:
                if e.tok.v == "{" and t.v == "for" and e.tok is inner: raise
                s.errs.append(e); s.depth = 0; 
                if out and out[-1].a is t: out.pop()
                if t.k == "name" and not (out and out[-1].a is t): out.append(N("broken", t, t, tok=t))
                s.i = max(s.i, j); l = max(e.tok.l, t.l)
                if "never closed" in e.msg: l = t.l
                s.i = j
                while s.T[s.i].k != "eof" and not (s.T[s.i].k == "nl" and s.T[s.i].l >= l): s.i += 1
                if "never closed" in e.msg and e.tok.v == "{": s.i = len(s.T) - 1
    def stmt(s):
        t = s.nx()
        if t.v in ("observe", "ask") and t.k == "kw": x = s.expr(); return N(t.v, t, x.b, x=x, line=t.l)
        if t.v == "for":
            v, r = s.rng(); b = s.need("{"); body = s.program(b); return N("for", t, b, var=v, rng=r, body=body)
        if t.v == "data":
            n = s.nx(); s.need("from"); f = s.nx()
            if f.k != "str": raise Wrong(f, "a file name in quotes belongs here")
            return N("data", t, f, tok=n, file=f.v[1:-1])
        if t.v == "cost":
            x = s.atom(); y = s.expr(); return N("cost", t, y.b, x=x, y=y)
        if t.k == "name":
            ix = []
            if s.isv("["): o = s.nx(); ix, _ = s.opened(o, s.exprs, "]")
            if s.ac("~"): d = s.dist(); return N("let", t, d.b, tok=t, ix=ix, d=d)
            if s.ac("="): d = s.expr(); return N("let", t, d.b, tok=t, ix=ix, d=d)
            raise Wrong(s.pk(), "`~` or `=` belongs here" if s.pk().k != "nl" else "the line stops here")
        raise Wrong(t, f"no statement begins with `{t.v}`")
# ---- errors that need the meaning
def near(a, b):
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1): q.append(min(p[j] + 1, q[-1] + 1, p[j - 1] + (x != y)))
        p = q
    return p[-1]
YN, NUM, ANY = "yesno", "number", "?"   # or a list of words
def word(k): return isinstance(k, list)
class Check:
    def __init__(s, prog, errs): s.errs = errs; s.k = {}; s.line = {}; s.later = {}; s.words = []; s.ixd = set(); s.order(prog); s.loc = {}; s.walk(prog)
    def order(s, P):
        for q in P:
            if q.t in ("let", "broken", "data"): s.later.setdefault(q.tok.v, q.tok.l)
            if q.t == "for": s.order(q.body)
            if q.t == "let" and isinstance(q.d, N): s.findwords(q.d)
    def findwords(s, d):
        if d.t == "pick": s.words += [v.v for v, _ in d.args if v.t == "word" and v.v not in s.words]
        for x in ("x", "y"): 
            if isinstance(getattr(d, x, None), N) and d.t == "dif": s.findwords(getattr(d, x))
        if d.t == "table": [s.findwords(r) for _, r in d.rows]
    def err(s, a, b, m): s.errs.append(Wrong(Tok("", "", a.l, a.c, (b.c + b.n - a.c) if b.l == a.l else a.n), m)); return ANY
    def define(s, t, k):
        if t.v in s.line: s.err(t, t, f"`{t.v}` is defined twice, first in line {s.line[t.v]}")
        else: s.line[t.v] = t.l; s.k[t.v] = k
    def walk(s, P):
        for q in P:
            if q.t == "broken": 
                if q.tok.v not in s.line: s.line[q.tok.v] = q.tok.l; s.k[q.tok.v] = ANY
            elif q.t == "data": s.define(q.tok, "rows")
            elif q.t == "for":
                k = s.rk(q.rng); old = s.loc.get(q.var.v); s.loc[q.var.v] = k; s.walk(q.body); s.loc.pop(q.var.v)
            elif q.t == "let":
                for i in q.ix: s.e(i)
                if q.ix:
                    s.ixd.add(q.tok.v)
                    if q.tok.v not in s.line: s.k[q.tok.v] = ANY
                k = s.d(q.d) if q.d.t in ("flip", "pick", "roll", "count", "dif", "table") else s.e(q.d)
                if not (q.ix and q.tok.v in s.line and q.tok.v in s.ixd): s.define(q.tok, k)
            elif q.t == "observe": s.want(q.x, YN)
            elif q.t == "ask": s.e(q.x)
            elif q.t == "cost": s.e(q.x); s.want(q.y, NUM)
    def rk(s, r):
        if r.t == "range":
            s.want(r.x, NUM); s.want(r.y, NUM); return NUM
        if r.t == "rows": 
            return "row" if s.k.get(r.tok.v) == "rows" else [r.tok.v]
        return [x.tok.v for x in r.L if x.t == "name"] or NUM
    def want(s, x, k):
        g = s.e(x)
        if g == ANY or g == k or (k == NUM and g == "row"): return
        s.err(x.a, x.b, {YN: "this has to be yes or no", NUM: "this has to be a number"}[k] + f", it is {'a word' if word(g) else 'yes or no' if g == YN else 'a number'}")
    def prob(s, x, top=True):
        v = x.v if x.t == "num" else -x.x.v if x.t == "neg" and x.x.t == "num" else None
        if v is not None and (v < 0 or (top and v > 1)): s.err(x.a, x.b, "a probability lies between 0 and 1" if top else "a weight cannot be negative"); return
        s.want(x, NUM)
    def join(s, a, b, y=None):
        if a == ANY: return b
        if word(a) and word(b): return a + [w for w in b if w not in a]
        return a
    def d(s, d):
        if d.t == "flip": s.prob(d.args[0]); return YN
        if d.t == "count": s.want(d.args[0], NUM); s.prob(d.args[1]); return NUM
        if d.t == "roll":
            a, b = d.args; s.want(a, NUM); s.want(b, NUM)
            if a.t == b.t == "num" and a.v > b.v: s.err(a.a, b.b, "the first number is larger than the second")
            return NUM
        if d.t == "pick":
            for _, w in d.args: s.prob(w, False)
            K = [s.e(x) for x, _ in d.args if x.t != "word"]; return [x.v for x, _ in d.args if x.t == "word"] or K[0]
        if d.t == "dif": s.want(d.c, YN); a = s.d(d.x); return s.join(a, s.d(d.y))
        K = [s.e(c) for c in d.cols]; r = ANY
        for row, q in d.rows:
            for k, v in zip(K, row):
                if v is not None: s.fit(k, v)
            r = s.join(r, s.d(q))
        if os.environ.get("REF_S4") and not any(e.tok.l >= d.a.l and e.tok.l <= d.b.l for e in s.errs):
            m = missing(d, s.dom)
            if m: s.err(d.a, d.a, "rows are missing: " + "; ".join(", ".join(show(v) for v in r) for r in m))
        return r
    dom = None
    def fit(s, k, v):
        if word(k) and v.t in ("word", "name") and (v.v if v.t == "word" else v.tok.v) not in k: s.err(v.a, v.b, f"it can only be {', '.join(k)}")
        elif word(k) and v.t in ("num", "yn"): s.err(v.a, v.b, f"it can only be {', '.join(k)}")
        elif k in (YN, NUM) and v.t == "word": s.err(v.a, v.b, "it is yes or no" if k == YN else "it is a number")
        elif (k == YN and v.t == "num") or (k == NUM and v.t == "yn"): s.err(v.a, v.b, "it is yes or no" if k == YN else "it is a number")
    def e(s, x):
        if x.t == "num": return NUM
        if x.t == "yn": return YN
        if x.t == "par": return s.e(x.x)
        if x.t in ("and", "or"): s.want(x.x, YN); s.want(x.y, YN); return YN
        if x.t == "not": s.want(x.x, YN); return YN
        if x.t == "ar": s.want(x.x, NUM); s.want(x.y, NUM); return NUM
        if x.t == "neg": s.want(x.x, NUM); return NUM
        if x.t == "if": s.want(x.c, YN); a = s.e(x.x); return s.join(a, s.e(x.y))
        if x.t == "cell": return ANY
        if x.t == "group": 
            k = s.rk(x.rng); s.loc[x.var.v] = k; s.want(x.x, YN); s.loc.pop(x.var.v); return NUM if x.op == "how_many" else YN
        if x.t == "cmp":
            def bare(q): return q.t == "name" and not q.ix and q.tok.v not in s.k and q.tok.v not in s.loc
            if bare(x.y) and x.x.t == "cell": return YN
            if bare(x.y) and not bare(x.x):
                k = s.e(x.x)
                if word(k):
                    if x.y.tok.v not in k: s.err(x.y.a, x.y.b, f"`{x.x.a.v}` can only be {', '.join(k)}")
                    return YN
                if k == ANY and x.y.tok.v in s.words: return YN
                b = s.e(x.y)
                if k in (YN, NUM) and word(b): s.err(x.y.a, x.y.b, f"`{x.x.a.v}` is {'yes or no' if k == YN else 'a number'}")
                return YN
            a, b = s.e(x.x), s.e(x.y)
            if ANY not in (a, b) and "row" not in (a, b) and (word(a) != word(b) or (not word(a) and a != b)): s.err(x.y.a, x.y.b, "these two can never be the same kind of thing")
            elif x.op not in ("==", "!=") and a != ANY and a != NUM and a != "row": s.want(x.x, NUM)
            return YN
        if x.t == "name":
            n = x.tok.v
            for i in x.ix:
                if not (i.t == "name" and not i.ix and i.tok.v not in s.k and i.tok.v not in s.loc and any(word(k) and i.tok.v in k for k in [s.allidx()])): s.e(i)
            if n in s.loc: return s.loc[n]
            if n in s.k: return s.k[n]
            if n in s.words: return [w for w in s.words]
            if n in s.later and s.later[n] >= x.tok.l and n not in s.line: return s.err(x.tok, x.tok, f"`{n}` is only defined in line {s.later[n]}, below")
            c = [(near(n, m), i, m) for i, m in enumerate(list(s.loc) + list(s.line)) if near(n, m) <= 2 and near(n, m) < max(len(n), 1)]
            return s.err(x.tok, x.tok, f"I do not know `{n}`" + (f", did you mean `{min(c)[2]}`?" if c else ""))
        raise AssertionError(x.t)
    def allidx(s): return s.idx
    idx = []
def indexwords(P, out):
    for q in P:
        if q.t == "for":
            if q.rng.t == "list": out += [x.tok.v for x in q.rng.L if x.t == "name"]
            if q.rng.t == "rows": out.append(q.rng.tok.v)
            indexwords(q.body, out)
    return out
# ---- expansion: everything becomes plain variables
def show(v):
    if v is True: return "yes"
    if v is False: return "no"
    if isinstance(v, str): return v
    if isinstance(v, float): v = Fraction(repr(v))
    if v.denominator == 1: return str(v.numerator)
    d = v.denominator; k = 0
    while d % 10 == 0: d //= 10; k += 1
    while d % 2 == 0: d //= 2; k += 1
    while d % 5 == 0: d //= 5; k += 1
    if d != 1: return f"{v.numerator}/{v.denominator}"
    s = str(abs(v.numerator) * 10 ** k // v.denominator).rjust(k + 1, "0"); return ("-" if v < 0 else "") + (s[:-k] + "." + s[-k:]).rstrip("0")
class Ref:
    __slots__ = ("n",)
    def __init__(s, n): s.n = n
class Op:
    __slots__ = ("o", "a", "r")
    def __init__(s, o, *a): s.o = o; s.a = a; s.r = frozenset().union(*[refs(x) for x in a])
def refs(x): return frozenset([x.n]) if isinstance(x, Ref) else x.r if isinstance(x, Op) else frozenset()
def const(x): return not isinstance(x, (Ref, Op))
def ar(o, a, b):
    if o == "+": return a + b
    if o == "-": return a - b
    if o == "*": return a * b
    if b == 0: raise Stop("division by zero")
    return Fraction(a) / b
CMP = {"==": lambda a, b: a == b and (type(a) is bool) == (type(b) is bool), "!=": lambda a, b: a != b, "<": lambda a, b: a < b, "<=": lambda a, b: a <= b, ">": lambda a, b: a > b, ">=": lambda a, b: a >= b}
def ev(x, e):
    if isinstance(x, Ref): return e[x.n]
    if not isinstance(x, Op): return x
    o, a = x.o, x.a
    if o == "if": return ev(a[1] if ev(a[0], e) else a[2], e)
    if o == "and": return ev(a[0], e) and ev(a[1], e)
    if o == "or": return ev(a[0], e) or ev(a[1], e)
    if o == "not": return not ev(a[0], e)
    if o in CMP: return CMP[o](ev(a[0], e), ev(a[1], e))
    if o == "b2n": return Fraction(1 if ev(a[0], e) else 0)
    return ar(o, ev(a[0], e), ev(a[1], e))
def mk(o, *a):
    if all(const(x) for x in a): return ev(Op(o, *a), {})
    return Op(o, *a)
class Model:
    def __init__(s, src, path="", extra=()):
        s.path = path; p = Parser(src); s.lines = p.lines; s.prog = p.program(); s.errs = p.errs; s.kinds = None
        Check.idx = indexwords(s.prog, []); s.V = {}; s.ord = []; s.obs = []; s.asks = []; s.costs = {}; s.data = {}; s.words = []; s.naux = 0; s.vals = {}
        if True:
            q = Parser(src); plain = q.program(); Check.dom = lambda c, col: s.static(plain, col); s.ck = Check(s.prog, s.errs)
        s.words = s.ck.words + [w for w in Check.idx if w not in s.ck.words]
        if s.errs: return
        s.expand(s.prog, {}, "")
    def static(s, prog, col):   # the values a column can have on its own
        m = Model.__new__(Model); m.path = s.path; m.V = {}; m.ord = []; m.obs = []; m.asks = []; m.costs = {}; m.data = {}; m.vals = {}; m.naux = 0; m.errs = []; m.lines = s.lines; m.found = set(); m.col = col; w = []
        c = Check.__new__(Check); c.words = []; c.later = {}; c.order(prog); m.words = c.words + [x for x in Check.idx if x not in c.words]; m.target = (col.a.l, col.a.c); m.expand(prog, {}, ""); return sorted(m.found, key=m.key)
    def key(s, v): return (0, not v) if isinstance(v, bool) else (2, s.words.index(v) if v in s.words else 0) if isinstance(v, str) else (1, v)
    def rng(s, r, env):
        if r.t == "range": a, b = s.f(r.x, env), s.f(r.y, env); return [Fraction(i) for i in range(int(a), int(b) + 1)]
        if r.t == "rows" and r.tok.v in s.data: return [Fraction(i + 1) for i in range(len(s.data[r.tok.v]))]
        if r.t == "rows": return [r.tok.v]
        return [s.f(x, env) if not (x.t == "name") else x.tok.v for x in r.L]
    def expand(s, P, env, tag):
        for q in P:
            if q.t == "data":
                with open(os.path.join(os.path.dirname(s.path), q.file), encoding="utf-8", newline="") as fh:
                    s.data[q.tok.v] = [{k: cell(v) for k, v in r.items()} for r in csv.DictReader(fh)]
            elif q.t == "for":
                for v in s.rng(q.rng, env):
                    e2 = dict(env); e2[q.var.v] = v
                    if q.rng.t == "rows" and q.rng.tok.v in s.data: e2["." + q.var.v] = s.data[q.rng.tok.v][int(v) - 1]
                    s.expand(q.body, e2, tag + f", {q.var.v}={show(v)}")
            elif q.t == "let":
                n = s.nm(q.tok.v, [s.f(i, env) for i in q.ix]); d = q.d
                if n in s.V: raise Stop(f"{n} is defined twice")
                s.var(n, s.fd(d, env) if d.t in ("flip", "pick", "roll", "count", "dif", "table") else ("det", s.f(d, env)))
            elif q.t == "observe": s.obs.append((s.f(q.x, env), q.line, tag, s.text(q)))
            elif q.t == "ask": s.asks.append((s.f(q.x, env), s.text(q)))
            elif q.t == "cost": s.costs[s.f(q.x, env).n] = s.f(q.y, env)
    def text(s, q):
        l = s.lines[q.a.l - 1]; return re.sub(r"#.*$", "", l).strip()
    def nm(s, n, ix): return n + ("[" + ", ".join(show(i) for i in ix) + "]" if ix else "")
    def var(s, n, d):
        s.V[n] = d; s.ord.append(n); ps = sorted(drefs(d)); s.vals[n] = None
        vs = set()
        for e in s.combos(ps): vs.update(v for v, p in dv(d, e).items() if p)
        s.vals[n] = sorted(vs, key=s.key)
    def combos(s, ps, i=0, e=None):
        e = {} if e is None else e
        if i == len(ps): yield e; return
        for v in s.vals[ps[i]]: e[ps[i]] = v; yield from s.combos(ps, i + 1, e)
    def f(s, x, env):
        t = x.t
        if t in ("num", "yn"): return x.v
        if t == "word": return x.v
        if t == "par": return s.f(x.x, env)
        if t == "name":
            n = x.tok.v
            if n in env: return env[n]
            m = s.nm(n, [s.f(i, env) for i in x.ix])
            if m in s.V: return s.V[m][1] if s.V[m][0] == "det" and const(s.V[m][1]) else Ref(m)
            if not x.ix and n in s.words: return n
            raise Stop(f"{s.path}:{x.tok.l}:{x.tok.c}: there is no `{m}`")
        if t == "cell":
            r = env["." + x.row.v]
            if x.col.v not in r: raise Stop(f"{s.path}:{x.col.l}:{x.col.c}: no column `{x.col.v}`")
            return r[x.col.v]
        if t in ("and", "or"):
            a = s.f(x.x, env)
            if const(a): return (a if a else False) and s.f(x.y, env) if t == "and" else True if a else s.f(x.y, env)
            b = s.f(x.y, env)
            if const(b): return (a if b else False) if t == "and" else (True if b else a)
            return Op(t, a, b)
        if t == "not": return mk("not", s.f(x.x, env))
        if t == "neg": return mk("-", Fraction(0), s.f(x.x, env))
        if t == "ar": return mk(x.op, s.f(x.x, env), s.f(x.y, env))
        if t == "cmp" and x.x.t == "cell" and x.y.t == "name" and not x.y.ix and x.y.tok.v not in env and x.y.tok.v not in s.V: return mk(x.op, s.f(x.x, env), x.y.tok.v)
        if t == "cmp": return mk(x.op, s.f(x.x, env), s.f(x.y, env))
        if t == "if":
            c = s.f(x.c, env)
            if const(c): return s.f(x.x if c else x.y, env)
            return Op("if", c, s.f(x.x, env), s.f(x.y, env))
        if t == "group":
            L = []
            for v in s.rng(x.rng, env): e2 = dict(env); e2[x.var.v] = v; L.append(s.f(x.x, e2))
            o = {"how_many": "+", "any": "or", "all": "and"}[x.op]; L = [mk("b2n", i) if o == "+" else i for i in L]; c = [i for i in L if const(i)]; L = [i for i in L if not const(i)]
            z = sum(c, Fraction(0)) if o == "+" else any(c) if o == "or" else all(c)
            if o != "+" and z == (o == "or"): return z
            acc = z
            for k, i in enumerate(L):
                acc = Op(o, acc, i) if (not const(acc) or o == "+") else i
                if len(acc.r if isinstance(acc, Op) else ()) > 2 and k < len(L) - 1 and BAD != "bigsum": s.naux += 1; n = f"#{s.naux}"; s.var(n, ("det", acc)); acc = Ref(n)
            return acc
        raise AssertionError(t)
    def fd(s, d, env):
        if d.t == "dif":
            c = s.f(d.c, env)
            return s.fd(d.x if c else d.y, env) if const(c) else ("if", c, s.fd(d.x, env), s.fd(d.y, env))
        if d.t == "table":
            C = [s.f(c, env) for c in d.cols]
            if hasattr(s, "col"):
                for c, cc in zip(C, d.cols):
                    if (cc.a.l, cc.a.c) == s.target: s.found.update([c] if const(c) else {ev(c, e) for e in s.combos(sorted(refs(c)))})
            return ("table", C, [([None if v is None else s.f(v, env) for v in r], s.fd(q, env)) for r, q in d.rows])
        if d.t == "pick": return ("pick", [(s.f(v, env), s.f(w, env)) for v, w in d.args])
        return (d.t, [s.f(a, env) for a in d.args])
def cell(v):
    v = v.strip()
    if v in ("yes", "no"): return v == "yes"
    return Fraction(v) if re.fullmatch(r"-?\d+(\.\d+)?", v) else v
def drefs(d):
    if d[0] == "det": return refs(d[1])
    if d[0] == "if": return refs(d[1]) | drefs(d[2]) | drefs(d[3])
    if d[0] == "table": return frozenset().union(*[refs(c) for c in d[1]], *[drefs(q) for _, q in d[2]], *[refs(v) for r, _ in d[2] for v in r])
    if d[0] == "pick": return frozenset().union(*[refs(x) for r in d[1] for x in r])
    return frozenset().union(*[refs(a) for a in d[1]])
def pr(p):
    if p < 0 or p > 1: raise Stop(f"{show(p)} is not a probability")
    return p
def dv(d, e):
    k = d[0]
    if k == "det": return {ev(d[1], e): Fraction(1)}
    if k == "if": return dv(d[2] if ev(d[1], e) else d[3], e)
    if k == "flip": p = pr(Fraction(ev(d[1][0], e))); return {True: p, False: 1 - p}
    if k == "roll": a, b = int(ev(d[1][0], e)), int(ev(d[1][1], e)); return {Fraction(i): Fraction(1, b - a + 1) for i in range(a, b + 1)}
    if k == "count": n, p = int(ev(d[1][0], e)), pr(Fraction(ev(d[1][1], e))); return {Fraction(i): math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(n + 1)}
    if k == "pick": w = [(ev(v, e), Fraction(ev(x, e))) for v, x in d[1]]; t = sum(x for _, x in w); r = {}; [r.__setitem__(v, r.get(v, 0) + x / t) for v, x in w]; return r
    c = [ev(x, e) for x in d[1]]
    for r, q in d[2]:
        if all(v is None or v == x and (type(v) is bool) == (type(x) is bool) for v, x in zip(r, c)): return dv(q, e)
    return {True: Fraction(1, 2), False: Fraction(1, 2)}
def missing(d, dom):
    D = [dom(c) for c in d.cols]; out = []
    def rec(i, r):
        if i == len(D): 
            for row, _ in d.rows:
                if all(v is None or (v.v if v.t != "neg" else -v.x.v) == x for v, x in zip(row, r)): return
            out.append(tuple(r)); return
        for v in D[i]: rec(i + 1, r + [v])
    rec(0, []); return out
# ---- answers: eliminate one variable after the other
class Engine:
    def __init__(s, m, exact=True): s.m = m; s.exact = exact; s.mult = 0; s.big = 0; s.cache = {}
    def num(s, p): return p if s.exact else float(p)
    def table(s, n):
        if n in s.cache: return s.cache[n]
        d = s.m.V[n]; ps = sorted(drefs(d)); t = {}
        for e in s.m.combos(ps):
            k = tuple(e[p] for p in ps)
            for v, p in dv(d, e).items():
                if p: t[k + (v,)] = s.num(p)
        s.cache[n] = (tuple(ps) + (n,), t); s.big = max(s.big, len(t)); return s.cache[n]
    def joint(s, q, obs):   # unnormalised {value of q: p}, as Fraction or float with a scale 2**k
        m = s.m; F = []; need = set(refs(q)); cond = []
        for o in obs: need |= refs(o)
        todo = list(need); seen = set()
        while todo:
            n = todo.pop()
            if n in seen: continue
            seen.add(n); todo += drefs(m.V[n])
        if BAD == "nobarren": seen = set(m.V)
        F = [s.table(n) for n in m.ord if n in seen]; scale = 0
        for o in obs:
            if const(o):
                if not o: return {}, 0
                continue
            ps = sorted(refs(o)); t = {}
            for e in m.combos(ps):
                if ev(o, e): t[tuple(e[p] for p in ps)] = s.num(Fraction(1))
            F.append((tuple(ps), t))
        if const(q): keep = ("#q",); F.append((keep, {(q,): s.num(Fraction(1))}))
        else:
            ps = sorted(refs(q)); keep = ("#q",) if not isinstance(q, Ref) else (q.n,)
            if not isinstance(q, Ref): F.append((tuple(ps) + keep, {tuple(e[p] for p in ps) + (ev(q, e),): s.num(Fraction(1)) for e in m.combos(ps)}))
        # sharpen: observed plain values first
        changed = True
        while changed:
            changed = False; dom = {}
            for vs, t in F:
                for i, v in enumerate(vs):
                    a = {k[i] for k in t}; dom[v] = dom[v] & a if v in dom else a
            G = []
            for vs, t in F:
                u = {k: p for k, p in t.items() if all(k[i] in dom[v] for i, v in enumerate(vs))}
                if len(u) != len(t): changed = True
                G.append((vs, u))
            F = G
        one = {v for v in dom if len(dom[v]) == 1 and v not in keep}; H = []
        for vs, t in F:
            ix = [i for i, v in enumerate(vs) if v not in one]; H.append((tuple(vs[i] for i in ix), {tuple(k[i] for i in ix): p for k, p in t.items()}))
        F = {i: f for i, f in enumerate(H)}; nid = len(F); uses = {}
        for i, (vs, _) in F.items():
            for v in vs: uses.setdefault(v, set()).add(i)
        sz = {v: len(dom[v]) for v in dom}; left = [v for v in uses if v not in keep]; cost = {}
        def price(v):
            if BAD == "givenorder": return (0, m.ord.index(v) if v in m.ord else 0)
            u = set()
            for i in uses[v]: u |= set(F[i][0])
            r = 1
            for w in u: r *= sz[w]
            return (r, v)
        import heapq; heap = [(price(v), v) for v in left]; heapq.heapify(heap); gone = set()
        while heap:
            c, v = heapq.heappop(heap)
            if v in gone: continue
            c2 = price(v)
            if c2 != c: heapq.heappush(heap, (c2, v)); continue
            gone.add(v); L = sorted(uses.pop(v), key=lambda i: len(F[i][1])); fs = [F.pop(i) for i in L]
            for i, f in zip(L, fs):
                for w in f[0]:
                    if w != v: uses[w].discard(i)
            while len(fs) > 1: fs = [s.mul(fs[0], fs[1])] + fs[2:]
            vs, t = fs[0]; j = vs.index(v); u = {}
            for k, p in t.items(): kk = k[:j] + k[j + 1:]; u[kk] = u.get(kk, 0) + p
            u, x = s.scale(u); scale += x
            F[nid] = (vs[:j] + vs[j + 1:], u)
            for w in F[nid][0]: uses[w].add(nid)
            nid += 1
        fs = list(F.values()); acc = fs[0]
        for f in fs[1:]: v, t = s.mul(acc, f); t, x = s.scale(t); scale += x; acc = v, t
        fs = [acc]
        return {k[0]: p for k, p in fs[0][1].items() if p}, scale
    def scale(s, u):
        if s.exact or not u or BAD == "underflow": return u, 0
        _, x = math.frexp(max(u.values())); return {k: math.ldexp(p, -x) for k, p in u.items()}, x
    def mul(s, a, b):
        av, at = a; bv, bt = b; com = [v for v in av if v in bv]; ai = [av.index(v) for v in com]; bi = [bv.index(v) for v in com]; rest = [i for i, v in enumerate(bv) if v not in com]; H = {}; t = {}
        for k, p in bt.items(): H.setdefault(tuple(k[i] for i in bi), []).append((tuple(k[i] for i in rest), p))
        for k, p in at.items():
            for r, q in H.get(tuple(k[i] for i in ai), ()): t[k + r] = p * q; s.mult += 1
        s.big = max(s.big, len(t)); return av + tuple(bv[i] for i in rest), t
    def answer(s, q, obs):
        j, sc = s.joint(q, obs); t = sum(j.values(), s.num(Fraction(0)))
        if not t: raise Stop("these observations cannot all happen")
        return {k: j[k] / t for k in sorted(j, key=s.m.key)}, (t if s.exact else (t, sc))
def six(p):
    p = Fraction(p); n = (p * 10 ** 6 * 2 + 1) // 2; return f"{n // 10 ** 6}.{n % 10 ** 6:06d}"
def sci(t):
    if isinstance(t, tuple):
        t, sc = t; t = Fraction(t) * Fraction(2) ** sc
    e = len(str(t.numerator)) - len(str(t.denominator)); e -= t < Fraction(10) ** e; m = t / Fraction(10) ** e; n = int((m * 2 * 10 ** 6 + 1) // 2)
    if n == 10 ** 7: n //= 10; e += 1
    return f"{n // 10 ** 6}.{n % 10 ** 6:06d}e{e}"
NEAR = [1]
def closeness(p): x = Fraction(p) * 10 ** 6 * 2; r = x - int(x); NEAR[0] = min(NEAR[0], float(min(r, 1 - r)) if int(x) % 2 == 0 and r > .5 or int(x) % 2 == 1 and r < .5 else 1)
def lines(m, e, q, text, obs, exact):
    a, t = e.answer(q, obs)
    if exact and BAD == "floatexact": a = {v: Fraction(float(p)).limit_denominator(10 ** 9) for v, p in a.items()}
    [closeness(p) for p in a.values()]
    return [text] + [f"  {show(v)} {(str(p) if p.denominator != 1 else str(p.numerator)) if exact else six(p)}" for v, p in a.items()], a, t
def report(src, path):
    m = Model(src, path)
    if m.errs:
        seen = set()
        for e in sorted(m.errs, key=lambda e: (e.tok.l, e.tok.c)):
            t = e.tok
            if (t.l, t.c) in seen: continue
            seen.add((t.l, t.c)); c = t.c if BAD != "bytes" else len(m.lines[t.l - 1][:t.c - 1].encode()) + 1; sys.stderr.write(f"{path}:{t.l}:{c}: {e.msg}\n    {m.lines[t.l - 1]}\n    {' ' * (c - 1)}{'^' * t.n}\n")
        sys.exit(2)
    return m
def bits(p): return -sum(float(x) * math.log2(float(x)) for x in p if x)
def main(a):
    o = {}; pos = []; i = 0
    while i < len(a):
        if a[i] in ("--exact", "--stats", "--per-cost"): o[a[i]] = True
        elif a[i].startswith("--"): o[a[i]] = a[i + 1]; i += 1
        else: pos.append(a[i])
        i += 1
    if len(pos) < 2: print("guesswork run|fill|sample|next|why|talk MODEL.gw"); return 0
    cmd, path = pos[:2]; src = open(path, encoding="utf-8").read(); exact = "--exact" in o
    if cmd == "fill":
        p = Parser(src); prog = p.program(); L = src.split("\n"); m0 = Model.__new__(Model); m0.path = path; m0.lines = L; ins = []; Check.idx = indexwords(prog, [])
        def each(d):
            if d.t == "dif": each(d.x); each(d.y)
            if d.t == "table":
                [each(q) for _, q in d.rows]; ms = missing(d, lambda c: Model.static(m0, prog, c))
                if ms: ins.append((d.b.l - 1, d.b.c - 1, [f"{', '.join(show(v) for v in r)}: flip(0.5)  # was not written" for r in ms]))
        def walk(P): [walk(q.body) if q.t == "for" else each(q.d) if q.t == "let" else None for q in P]
        walk(prog)
        for l, c, r in sorted(ins, reverse=True): pad = re.match(r" *", L[l])[0] + "  "; L[l:l] = [pad + x for x in r]
        sys.stdout.write("\n".join(L)); return 0
    m = report(src, path); e = Engine(m, exact or os.environ.get("REF_FRACTIONS") == "1" or (cmd == "why" and BAD != "floatwhy")); obs = [x[0] for x in m.obs]; out = []
    if cmd == "run":
        for q, t in m.asks: L, _, tot = lines(m, e, q, t, obs, exact); out += L
        if m.obs: out.append("seen " + (f"{tot}" if exact else sci(tot)))
        print("\n".join(out))
        if "--stats" in o: sys.stderr.write(f"stats: largest_table={e.big} multiplications={e.mult}\n")
    elif cmd == "sample":
        n = int(o["--runs"]); r = random.Random(int(o["--seed"])); kept = 0; C = [{} for _ in m.asks]
        for _ in range(n):
            x = {}
            for v in m.ord:
                u = r.random(); c = 0; d = dv(m.V[v], x)
                for val, p in d.items():
                    c += float(p); x[v] = val
                    if u < c: break
            if BAD == "ignoreobs" or all(ev(q, x) for q in obs):
                kept += 1
                for k, (q, _) in zip(C, m.asks): v = ev(q, x); k[v] = k.get(v, 0) + 1
        if not kept: raise Stop("no run agrees with the observations, use more runs")
        for k, (_, t) in zip(C, m.asks): out += [t] + [f"  {show(v)} {six(Fraction(k[v], kept))}" for v in sorted(k, key=m.key)]
        print("\n".join(out + [f"kept {kept} of {n}"]))
    elif cmd == "next":
        Q, *X = [m.f(Parser(p + "\n").expr(), {}) for p in pos[2:]]; h0 = bits(e.answer(Q, obs)[0].values()); R = []
        for i, (x, nme) in enumerate(zip(X, pos[3:])):
            A, _ = e.answer(x, obs); w = h0 - sum(float(p) * bits(e.answer(Q, obs + [mk("==", x, v)])[0].values()) for v, p in A.items()); R.append((w, i, nme, m.costs.get(getattr(x, "n", ""), 0)))
        key = (lambda r: (-r[0], r[1])) if "--per-cost" not in o else (lambda r: (r[3] > 0, -r[0] / float(r[3] or 1), r[1]))
        for w, i, nme, c in sorted(R, key=key): print(f"{nme} {w + 1e-13:.4f}" + (f" {show(Fraction(c))}" if "--per-cost" in o else ""))
    elif cmd == "why":
        for q, t in m.asks:
            L, A, _ = lines(m, e, q, t, obs, exact); out += L; R = []; so = []
            for i, (x, l, tag, tx) in enumerate(m.obs):
                if BAD == "arrival": B, _ = e.answer(q, obs[:i]); A2, _ = e.answer(q, obs[:i + 1])
                else: B, _ = e.answer(q, obs[:i] + obs[i + 1:]); A2 = A
                z = e.num(Fraction(0)); mv = sum(abs(A2.get(v, z) - B.get(v, z)) for v in set(A2) | set(B)) / 2; R.append((-mv, l, i, tag, tx, B))
            for mv, l, i, tag, tx, B in sorted(R, key=lambda r: r[:3]): closeness(-mv); [closeness(p) for p in B.values()]; out.append(f"  without line {l}{tag} `{tx}`: {six(-mv)} -> " + ", ".join(f"{show(v)} {six(p)}" for v, p in B.items()))
        print("\n".join(out))
    elif cmd == "talk":
        script = "--script" in o; fh = open(o["--script"], encoding="utf-8") if script else sys.stdin; S = [[i, x[0], re.sub(r"^observe\s+", "", x[3]), True] for i, x in enumerate(m.obs, 1)]; nxt = len(S) + 1
        def ok(L):
            try: e.answer(True, L); return True
            except Stop: return False
        def answers(): return [l for q, t in m.asks for l in lines(m, e, q, t, [x[1] for x in S if x[3]], False)[0]]
        for l in fh:
            l = l.rstrip("\n")
            if not l.strip(): continue
            if script: print(l)
            w = l.split(None, 1); c = w[0]; arg = w[1].strip() if len(w) > 1 else ""
            if c == "quit": break
            elif c == "list": [print(f"{i}: {t}") for i, _, t, on in S if on]
            elif c == "seen":
                try:
                    p = Parser(arg + "\n"); x = p.expr()
                    if p.T[p.i].k != "nl": raise Wrong(p.T[p.i], "I do not understand this")
                    k = len(m.ck.errs); m.ck.loc = {}; m.ck.want(x, YN)
                    if len(m.ck.errs) > k: w2 = m.ck.errs[-1]; del m.ck.errs[k:]; raise w2
                    q = m.f(x, {})
                except (Wrong, Stop) as z: print("? " + (z.msg if isinstance(z, Wrong) else str(z))); continue
                on = [x for x in S if x[3]]
                if not ok([x[1] for x in on] + [q]):
                    keep = on[:]
                    for x in on:
                        r = [y for y in keep if y is not x]
                        if not ok([y[1] for y in r] + [q]): keep = r
                    print("? that cannot be, after " + ", ".join(str(x[0]) for x in keep)) if keep else print("? that cannot be"); continue
                S.append([nxt, q, arg, True]); print(f"{nxt}: {arg}"); nxt += 1; print("\n".join(answers()))
            elif c == "forget":
                x = [x for x in S if str(x[0]) == arg and x[3]]
                if not x: print(f"? there is no observation {arg}"); continue
                x[0][3] = False; print(f"forgot {x[0][0]}: {x[0][2]}"); print("\n".join(answers()))
            else: print("? seen, forget, list or quit")
    else: raise Stop("unknown command")
    return 0
if __name__ == "__main__":
    try: sys.exit(main(sys.argv[1:]))
    except Stop as e: sys.stderr.write(f"{e}\n"); sys.exit(1)
