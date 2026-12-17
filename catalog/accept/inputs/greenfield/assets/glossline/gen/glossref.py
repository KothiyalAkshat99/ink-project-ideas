"""Reference model of glossline: python3 glossref.py -n NOTEBOOK COMMAND ...   (env REF_STAGE, REF_BUG)"""
import sys, os, re, json, unicodedata, wave, shutil, datetime
from decimal import Decimal, ROUND_HALF_UP
STAGE = int(os.environ.get('REF_STAGE') or 10); BUG = os.environ.get('REF_BUG') or ''
class Bad(Exception): pass
def vis(s): return len(s) if BUG == 'width' else sum(1 for c in s if not unicodedata.combining(c))
def pad(s, w): return s + ' ' * (w - vis(s))
def rd(p): return open(p, encoding='utf-8', newline='').read()
def records(t):
    out = []
    for block in re.split(r'\n\n+', t.strip('\n')):
        if block: out.append([tuple((l[1:].split(' ', 1) + [''])[:2]) for l in block.split('\n')])
    return out
class Entry:
    def __init__(s, id, lx, ps, senses, nt='', mg=(), dt='', cf=()): s.id, s.lx, s.ps, s.senses, s.nt, s.mg, s.dt, s.cf = id, lx, ps, [list(x) for x in senses], nt, sorted(mg), dt, list(cf)
    def get(s, f): return s.senses[0][0] if f == 'ge' else s.senses[0][1] if f == 'gb' else getattr(s, f)
    def put(s, f, v, sense=0):
        if f in ('ge', 'gb'): s.senses[sense][f == 'gb'] = v
        else: setattr(s, f, v)
class Sent:
    def __init__(s, ref, tx, mb, li, ft='', nt='', au='', go=None, cf=(), ge=None): s.ref, s.tx, s.mb, s.li, s.ft, s.nt, s.au, s.go, s.cf, s.ge = ref, tx, list(mb), list(li), ft, nt, au, go, list(cf), ge
def rkey(ref): m = re.match(r'(.*)\.(\d+)(.*)$', ref); return (m[1], int(m[2]), m[3])
class Book:
    def __init__(b, d):
        b.dir = d; b.name = ''; b.ver = 1; b.E = {}; b.T = {}; b.alpha = None
        if os.path.exists(os.path.join(d, 'notes.txt')) and not os.path.exists(os.path.join(d, 'notebook.txt')):
            if STAGE < 9: raise Bad('this is no notebook: ' + d)
            b.zero(rd(os.path.join(d, 'notes.txt')))
        elif not os.path.exists(os.path.join(d, 'notebook.txt')): raise Bad('this is no notebook: ' + d)
        else:
            f = dict(records(rd(os.path.join(d, 'notebook.txt')))[0]); b.name = f['nb']; b.ver = int(f['v'])
            if b.ver == 2 and STAGE < 9 or b.ver > 2: raise Bad('a newer notebook')
            for r in records(rd(os.path.join(d, 'dictionary.txt'))):
                f = dict(r); s = []
                for k, v in r:
                    if k == 'ge': s.append([v, ''])
                    if k == 'gb': s[-1][1] = v
                b.E[int(f['id'])] = Entry(int(f['id']), f['lx'], f['ps'], s, f.get('nt', ''), [int(x) for x in f.get('mg', '').split()], f.get('dt', ''), f.get('cf', '').split())
            for n in sorted(os.listdir(os.path.join(d, 'texts'))):
                rs = records(rd(os.path.join(d, 'texts', n))); ss = []
                for r in rs[1:]:
                    f = dict(r); ss.append(Sent(f['ref'], f['tx'], f['mb'].split(), [tuple(int(y) for y in (x if '.' in x else x + '.1').split('.')) if x != '0' else (0, 0) for x in f['li'].split()], f.get('ft', ''), f.get('nt', ''), f.get('au', ''), f['go'].split() if 'go' in f else None, f.get('cf', '').split(), f['ge'].split()))
                b.T[n[:-4]] = [dict(rs[0]), ss]
        if STAGE >= 8 and os.path.exists(os.path.join(d, 'alphabet.txt')): b.alpha = Alpha(rd(os.path.join(d, 'alphabet.txt')))
        if STAGE >= 7:
            b.owned = [(s, i) for s in b.sents() if s.go for i, g in enumerate(s.go) if g != '.']
        else: b.owned = []
    def zero(b, t):
        b.ver = 0; ls = [l for l in t.split('\n') if l.strip()]; b.name = ls[0][1:].strip(); by = {}
        for l in ls[1:]:
            if l[0] == '=':
                f = [x.strip() for x in l[1:].split('|')] + ['']; i = len(b.E) + 1; lx = f[0] if BUG == 'v0' else re.sub(r'/\d+$', '', f[0]); by[f[0]] = i; b.E[i] = Entry(i, lx, f[1], [[f[2], f[3]]], dt='2019-12-31')
        for l in ls[1:]:
            if l[0] == '>':
                f = [x.strip() for x in l[1:].split('|')]; n, k = f[0].rsplit('.', 1); mb = f[2].split()
                b.T.setdefault(n, [{'t': n[0].upper() + n[1:]}, []])[1].append(Sent(f'{n}.{int(k):03d}', f[1], [re.sub(r'/\d+$', '', x) for x in mb], [(by[x], 1) if x in by else (0, 0) for x in mb], f[3]))
        for x in b.T.values(): x[1].sort(key=lambda s: rkey(s.ref))
    def sents(b): return [s for n in sorted(b.T) for s in b.T[n][1]]
    def top(b): return max([0] + [x for e in b.E.values() for x in [e.id, *e.mg]])
    def entry(b, x):
        m = re.fullmatch(r'(\d+)(?:\.(\d+))?', str(x))
        if not m or m[2] and STAGE < 9: raise Bad(f'{x} is no entry')
        i = int(m[1])
        if i not in b.E: i = next((e.id for e in b.E.values() if i in e.mg), None)
        if i is None or m[2] and not 1 <= int(m[2]) <= len(b.E[i].senses): raise Bad(f'{x} is no entry')
        return b.E[i], int(m[2] or 1) - 1
    def sent(b, ref):
        for s in b.sents():
            if s.ref == ref: return s
        raise Bad(f'there is no {ref}')
    def same(b, a, c): return b.alpha.key(a) == b.alpha.key(c) if b.alpha else unicodedata.normalize('NFC', a).lower() == unicodedata.normalize('NFC', c).lower() if STAGE >= 8 else a.lower() == c.lower()
    def find(b, w): return [b.E[i] for i in sorted(b.E) if b.same(b.E[i].lx, w)]
    def glosses(b, s):
        out = []
        for i, p in enumerate(s.mb):
            n, k = s.li[i]
            if s.go and s.go[i] != '.' and STAGE < 7: out.append(s.go[i]); continue
            if not n: out.append('?'); continue
            e, _ = b.entry(n); g = e.senses[k - 1][0].replace(' ', '.'); out.append(('-' if p[0] == '-' else '') + g + ('-' if p[-1] == '-' else ''))
        return out
    def own_out(b):
        same = note = 0
        for s in b.sents():
            if s.go:
                go, s.go = s.go, None; d = b.glosses(s); add = []
                for i, g in enumerate(go):
                    if g == '.': continue
                    if g.strip('-') == d[i].strip('-'): same += 1
                    else: note += 1; add.append(f'piece {i + 1} {s.mb[i]}: {g.strip("-").replace(".", " ")}')
                s.nt = '; '.join(([s.nt] if s.nt else []) + add)
        return f'{same + note} own meanings: {same} forgotten, {note} now notes'
    def files(b):
        v2 = STAGE >= 9; o = {'notebook.txt': f'\\nb {b.name}\n\\v {2 if v2 else 1}\n'}
        def rec(r): return ''.join(f'\\{k} {v}\n' for k, v in r if v != '' or k in ('tx', 'mb', 'li', 'ge') )
        def en(e):
            r = [('id', e.id), ('lx', e.lx), ('ps', e.ps)]
            for i, (g, p) in enumerate(e.senses, 1): r += ([('sn', i)] if v2 else []) + [('ge', g)] + ([('gb', p)] if p else [])
            return rec(r + [('nt', e.nt), ('mg', ' '.join(map(str, sorted(e.mg)))), ('dt', e.dt), ('cf', ' '.join(e.cf))])
        o['dictionary.txt'] = '\n'.join(en(b.E[i]) for i in sorted(b.E))
        for n, (h, ss) in b.T.items():
            o[f'texts/{n}.txt'] = '\n'.join([rec([(k, h.get(k, '')) for k in ('t', 'by', 'rec', 'cf')])] + [rec([('ref', s.ref), ('tx', s.tx), ('mb', ' '.join(s.mb)), ('li', ' '.join('0' if not x[0] else f'{x[0]}.{x[1]}' if v2 else str(x[0]) for x in s.li)), ('ge', ' '.join(b.glosses(s))),
                ('go', ' '.join(s.go) if s.go and any(x != '.' for x in s.go) else ''), ('ft', s.ft), ('nt', s.nt), ('au', s.au), ('cf', ' '.join(s.cf))]) for s in ss])
        return o
    def save(b, line, d=None, clean=True):
        if STAGE >= 7 and clean: b.own_out()
        if d:
            for k, v in b.files().items(): os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True); open(os.path.join(d, k), 'w', encoding='utf-8', newline='').write(v)
            return
        new = b.files(); old = snap(b.dir)
        if b.ver == 0 and STAGE >= 9: new = dict(new)
        H = os.path.join(b.dir, 'history'); os.makedirs(H, exist_ok=True); st = json.loads(rd(H + '/log')) if os.path.exists(H + '/log') else {'at': 0, 'log': []}
        st['log'] = st['log'][:st['at']] + [[line, {k: old.get(k) for k in {*old, *new} if old.get(k) != new.get(k)}, {k: new.get(k) for k in {*old, *new} if old.get(k) != new.get(k)}]]; st['at'] += 1
        put(b.dir, st['log'][-1][2]); open(H + '/log', 'w', encoding='utf-8').write(json.dumps(st))
def snap(d):
    o = {}
    for p in ('notebook.txt', 'dictionary.txt', 'notes.txt'):
        if os.path.exists(os.path.join(d, p)): o[p] = rd(os.path.join(d, p))
    if os.path.isdir(os.path.join(d, 'texts')):
        for n in os.listdir(os.path.join(d, 'texts')): o['texts/' + n] = rd(os.path.join(d, 'texts', n))
    return o
def put(d, ch):
    for k, v in ch.items():
        p = os.path.join(d, k)
        if v is None: os.path.exists(p) and os.remove(p)
        else: os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(v)
# ---- alphabet
N = lambda s: unicodedata.normalize('NFD', s)
class Alpha:
    def __init__(a, t):
        a.first = []; a.sp = {}; a.exc = {}
        rows = [l.split() for l in t.split('\n') if l.strip()]
        for r in rows:
            if r[0] != '=':
                for x in r: a.sp[N(x).lower()] = len(a.first)
                a.first.append(r[0])
        for r in rows:
            if r[0] == '=': a.exc[N(r[1]).lower()] = [N(x).lower() for x in r[2:]]
        a.long = max(map(len, a.sp))
    def toks(a, w):
        """-> list of (letter index or None, the characters)"""
        w = N(w); core = w.strip('-').lower(); out = []
        for ls in a.exc.values() if BUG != 'noexc' else ():
            i = len(w) - len(w.lstrip('-')); z = i + len(core); out = [(None, '-')] * i
            for x in ls:
                y = next((y for y in sorted(a.sp, key=len, reverse=True) if a.sp[y] == a.sp[x] and w[i:z].lower().startswith(y)), None)
                if y is None: break
                out.append((a.sp[x], w[i:i + len(y)])); i += len(y)
            else:
                if i == z: return out + [(None, c) for c in w[i:]]
        out = []
        i = 0
        while i < len(w):
            for n in range(a.long, 0, -1):
                if i + n <= len(w) and w[i:i + n].lower() in a.sp: out.append((a.sp[w[i:i + n].lower()], w[i:i + n])); i += n; break
            else: out.append((None, w[i])); i += 1
        return out
    def key(a, w):
        if BUG == 'order': return [(0, c, 0) for c in w.lower()]
        return [(0, t, 0) if t is not None else (1, ord(c.lower()), 0) for t, c in a.toks(w) if t is not None or unicodedata.category(c)[0] in 'LN']
    def spell(a, w, caps):
        o = ''
        for t, c in a.toks(w):
            if t is None: o += c
            else: f = a.first[t]; o += f if not c[0].isupper() else f.upper() if caps else unicodedata.normalize('NFC', N(f)[0].upper() + N(f)[1:]) if N(f) != f else f[0].upper() + f[1:]
        return o
    def word(a, w): L = [c for c in w if c.isalpha()]; return a.spell(w, len(L) > 1 and all(c.isupper() for c in L))
def respell(b):
    a = b.alpha; ne = ns = 0
    for e in b.E.values():
        x = a.word(e.lx); ne += x != e.lx; e.lx = x
    for s in b.sents():
        out = []
        for w, (i, j) in zip(s.tx.split(' '), groups(s)):
            k = next((p for p, c in enumerate(w) if c.isalpha() or unicodedata.combining(c)), 0); z = len(w)
            while z > k and not (w[z - 1].isalnum() or unicodedata.combining(w[z - 1])): z -= 1
            core = w[k:z]; ps = [p.strip('-') for p in s.mb[i:j]]; L = [c for c in core if c.isalpha()]; caps = len(L) > 1 and all(c.isupper() for c in L)
            if ''.join(ps).lower() == core.lower() and BUG != 'border':
                o = ''; q = 0
                for p in ps: o += a.spell(core[q:q + len(p)], caps); q += len(p)
            else: o = a.spell(core, caps)
            out.append(w[:k] + o + w[z:])
        tx = ' '.join(out); mb = [a.word(p) for p in s.mb]; ns += tx != s.tx or mb != s.mb; s.tx, s.mb = tx, mb
    return f'respelled: {ne} entries, {ns} sentences'
# ---- showing
def groups(s):
    g = []; i = 0
    while i < len(s.mb):
        j = i + 1
        while j < len(s.mb) and (s.mb[j - 1].endswith('-') or s.mb[j].startswith('-')): j += 1
        g.append((i, j)); i = j
    return g
def joined(ps): return re.sub('--', '-', '\0'.join(ps)).replace('\0', '')
def show(b, refs):
    ss = []
    for r in refs:
        if r in b.T: ss += [(s, r) for s in b.T[r][1]]
        else: ss.append((b.sent(r), r.rsplit('.', 1)[0]))
    o = []
    for s, t in ss:
        o.append(f"{s.ref}  {b.T[t][0].get('t', '')}"); ge = b.glosses(s); cols = [(w, joined(s.mb[i:j]), joined(ge[i:j])) for w, (i, j) in zip(s.tx.split(' '), groups(s))]; ws = [max(map(vis, c)) for c in cols]; i = 0
        while i < len(cols):
            j = i + 1; n = 2 + ws[i]
            while j < len(cols) and n + 2 + ws[j] <= 78: n += 2 + ws[j]; j += 1
            for k in range(3): o.append(('  ' + '  '.join(pad(cols[q][k], ws[q]) for q in range(i, j))).rstrip())
            i = j
        o += [f'  ‘{s.ft}’', '']
    return '\n'.join(o)
def uses(b, w):
    if re.fullmatch(r'[\d.]+', w): e, k = b.entry(w); L = [(e, [k] if '.' in w else range(len(e.senses)))]
    else: L = [(e, range(len(e.senses))) for e in b.find(w)]
    if not L: raise Bad(f'{w} is in no entry')
    o = []
    for e, ks in L:
        for k in ks:
            rows = []
            for s in b.sents():
                ws = s.tx.split(' ')
                for q, (i, j) in enumerate(groups(s)):
                    for p in range(i, j):
                        if s.li[p][0] and b.entry(s.li[p][0])[0] is e and s.li[p][1] == k + 1: rows.append((s.ref, ' '.join(ws[:q]) + (' ' if q else ''), f'[{ws[q]}]' + ''.join(' ' + x for x in ws[q + 1:])))
            o.append(f"{e.id}{f'.{k + 1}' if len(e.senses) > 1 else ''} {e.lx} ({e.ps}) {e.senses[k][0]}: {len(rows)} uses")
            if rows:
                n = max(len(r[0]) for r in rows); m = max(vis(r[1]) for r in rows); o += [f'{r[0]:<{n}}  ' + ' ' * (m - vis(r[1])) + r[1] + r[2] for r in rows]
            o.append('')
    return '\n'.join(o)
def ask(b):
    c = {}
    for s in b.sents():
        for p, l in zip(s.mb, s.li):
            if not l[0]: c.setdefault(p, []).append(s.ref)
    return '\n'.join(f"{len(v)} {p}: {' '.join(dict.fromkeys(v))}" for p, v in sorted(c.items(), key=lambda x: (-len(x[1]), x[0])))
# ---- sound
def samp(t, rate): return int((Decimal(t) * rate).to_integral_value(ROUND_HALF_UP if BUG != 'round' else 'ROUND_DOWN'))
def piece(b, s):
    if not s.au: raise Bad(f'{s.ref} has no recording')
    r = b.T[s.ref.rsplit('.', 1)[0]][0].get('rec')
    with wave.open(os.path.join(b.dir, 'recordings', r)) as w:
        rate = w.getframerate(); x, y = (samp(t, rate) for t in s.au.split())
        if y > w.getnframes(): raise Bad(f'{s.ref} ends after the recording')
        w.setpos(x); return rate, w.readframes(y - x)
def wout(f, rate, data):
    with wave.open(f, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(data)
# ---- booklet
def plain(s): return ''.join(c for c in N(s).lower() if unicodedata.category(c)[0] in 'LN')
def booklet(b, title, bis):
    if bis:
        g = {}
        for i in sorted(b.E):
            for ge, gb in b.E[i].senses:
                if gb: g.setdefault(gb, []).append(f'{b.E[i].lx} ({ge})')
        L = [(k, f"{k}: {'; '.join(v)}") for k, v in sorted(g.items(), key=lambda x: (plain(x[0]), x[0]))]
    else:
        key = (lambda e: (b.alpha.key(e.lx), e.id)) if b.alpha else (lambda e: (plain(e.lx), e.id)); L = []
        for e in sorted(b.E.values(), key=key):
            m = len(e.senses) > 1; L.append((e.lx, f'{e.lx} ({e.ps}) ' + ' '.join((f'{i} ' if m else '') + g + '.' + (f' Bis. {p}.' if p else '') for i, (g, p) in enumerate(e.senses, 1))))
    cols = [[]]; heads = [[]]
    for h, t in L:
        ls = []; cur = ''
        for w in t.split():
            if cur and vis(cur) + 1 + vis(w) > 35: ls.append(cur); cur = '  ' + w
            else: cur = cur + ' ' + w if cur else w
        ls.append(cur)
        if len(cols[-1]) + len(ls) > 52 and BUG != 'cutentry': cols.append([]); heads.append([])
        for l in ls:
            if len(cols[-1]) == 52: cols.append([]); heads.append([])
            cols[-1].append(l)
        heads[-1].append(h)
    o = ''
    for p in range(0, len(cols), 2):
        a = cols[p] + [''] * (52 - len(cols[p])); c = cols[p + 1] if p + 1 < len(cols) else []; c = c + [''] * (52 - len(c)); hs = heads[p] + (heads[p + 1] if p + 1 < len(cols) else []); r = f'{hs[0]} – {hs[-1]}' if hs else ''
        ls = [title + ' ' * (72 - vis(title) - vis(r)) + r, ''] + [(pad(x, 37) + y).rstrip() for x, y in zip(a, c)] + ['', ' ' * ((72 - len(str(p // 2 + 1))) // 2) + str(p // 2 + 1)]; o += '\n'.join(ls) + '\n\f'
    return o
# ---- join
def join(me, base, oth, out):
    if any(x.ver == 2 for x in (me, base, oth)): raise Bad('notebooks of version 2 cannot be joined yet')
    S = (me, oth); top = base.top(); say = []
    fresh = [(e.dt, e.lx, e.ps, e.get('ge'), e.get('gb'), e.nt, e.id, k) for k, b in enumerate(S) for e in b.E.values() if e.id not in base.E]
    if BUG != 'renum': fresh.sort(key=lambda x: x[:7])
    ren = ({}, {}); new = {}; seen = {}
    for dt, lx, ps, ge, gb, nt, i, k in fresh:
        q = (lx, ps, ge)
        if q not in seen: top += 1; seen[q] = top; new[top] = []
        ren[k][i] = seen[q]; new[seen[q]].append((dt, gb, nt))
    known = {x for e in base.E.values() for x in [e.id, *e.mg]}
    def target(k, i):
        j = S[k].entry(i)[0].id; return ren[k].get(j, j)
    def step(i):
        if i not in base.E: return i
        t = [x for x in (target(0, i), target(1, i)) if x != i]; return min(t) if t else i
    def final(i):
        i = base.entry(i)[0].id if i in known else i; path = [i]
        while True:
            n = step(path[-1])
            if n == path[-1]: return n
            if n in path: return min(path[path.index(n):])
            path.append(n)
    def three(o, a, c, where, f, cf):
        if a == c or c == o: return a
        if a == o: return c
        if BUG == 'mine': return a
        v = ' // '.join(sorted((a, c))); say.append(f'conflict: {where} {f}: {v}'); cf.append(f); return v
    R = Book.__new__(Book); R.dir = out; R.name = me.name; R.ver = 1; R.alpha = None; R.E = {}; R.T = {}; R.owned = []
    for i in sorted(base.E):
        if final(i) != i: continue
        o = base.E[i]; A = [b.E.get(i) for b in S]; A = [x or A[1 - n] for n, x in enumerate(A)]; cf = []; v = {f: three(o.get(f), A[0].get(f), A[1].get(f), f'entry {i}', f, cf) for f in ('lx', 'ps', 'ge', 'gb', 'nt')}
        R.E[i] = Entry(i, v['lx'], v['ps'], [[v['ge'], v['gb']]], v['nt'], [], max(A[0].dt, A[1].dt), cf)
    for (lx, ps, ge), i in seen.items():
        cf = []; w = new[i]; g = [w[0][1], w[0][2]]
        if len(w) > 1:
            for n, f in ((1, 'gb'), (2, 'nt')): g[n - 1] = three(None, w[0][n], w[1][n], f'entry {i}', f, cf) if w[0][n] and w[1][n] else w[0][n] or w[1][n]
        R.E[i] = Entry(i, lx, ps, [[ge, g[0]]], g[1], [], max(x[0] for x in w), cf)
    for i in sorted(known):
        f = final(i)
        if f != i: R.E[f].mg.append(i)
    def li(k, s): return [(final(ren[k].get(x[0], x[0]) if k is not None else x[0]), 1) if x[0] else x for x in s.li]
    ns = 0; sline = []
    for n in sorted({*me.T, *oth.T}):
        h = [b.T.get(n, [None, []]) for b in S]; o = base.T.get(n, [{}, []]); cf = []
        if h[0][0] is None or h[1][0] is None: hd = dict(h[0][0] or h[1][0])
        else: hd = {f: three(o[0].get(f, ''), h[0][0].get(f, ''), h[1][0].get(f, ''), n, f, cf) for f in ('t', 'by', 'rec')}; hd['cf'] = ' '.join(cf)
        d = [{s.ref: s for s in x[1]} for x in (h[0], h[1], o)]; ss = []
        for r in sorted({*d[0], *d[1]}, key=rkey):
            a, c, z = d[0].get(r), d[1].get(r), d[2].get(r)
            tup = lambda k, s: (s.tx, (' '.join(s.mb), tuple(li(k, s)), ' '.join(s.go or [])), s.ft, s.nt, s.au)
            mk = lambda ref, t, cf=(): Sent(ref, t[0], t[1][0].split(), t[1][1], t[2], t[3], t[4], t[1][2].split() or None, cf)
            if z is None:
                L = sorted({tup(k, s) for k, s in ((0, a), (1, c)) if s}); ns += len(L)
                ss += [mk(r, L[0])] if len(L) == 1 else [mk(r + x, t) for x, t in zip('ab', L)]; continue
            ta, tc, tz = tup(0, a), tup(1, c), tup(None, z); cf = []; t = []
            for q, f in enumerate(('tx', 'mb', 'ft', 'nt', 'au')):
                if f != 'mb' or ta[1] == tc[1] or tz[1] in (ta[1], tc[1]): t.append(three(tz[q], ta[q], tc[q], r, f, cf)); continue
                p = sorted((ta[1], tc[1]), key=lambda x: (x[0], ' '.join(str(y[0]) for y in x[1]))); t.append(p[0]); cf.append('mb'); say.append(f'conflict: {r} mb: ' + ' // '.join(f"{x[0]} ({' '.join(str(y[0]) for y in x[1])})" for x in p))
            ss.append(mk(r, t, cf))
        R.T[n] = [hd, ss]
    R.save('', out)
    for b in (oth, me):
        if os.path.isdir(b.dir + '/recordings'): shutil.copytree(b.dir + '/recordings', out + '/recordings', dirs_exist_ok=True)
    return '\n'.join(say + [f'new: {len(seen)} entries, {ns} sentences', f'{len(say)} conflicts'])
def course(b, known):
    K = {e.id for w in known for e in b.find(w)}; left = [s for s in b.sents() if all(x[0] for x in s.li)]; o = []
    while True:
        new = lambda s: list(dict.fromkeys(b.entry(x[0])[0].id for x in s.li if b.entry(x[0])[0].id not in K)); F = [(s, new(s)) for s in left]; F = [x for x in F if len(x[1]) < 2]
        if not F or BUG == 'early' and len(o) > 8: return '\n'.join(o)
        s, n = next((x for x in F if x[1]), F[0]); left.remove(s); K |= {*n}; o.append(f"{s.ref}\t{b.E[n[0]].lx if n else '-'}\t{s.tx}")
def main(a):
    nb = None
    if a[:1] == ['-n']: nb, a = a[1], a[2:]
    if not a or a[0] in ('--help', '-h'): print('glossline -n NOTEBOOK show|word|set|sentence|uses|ask|clip|lesson|split|merge|undo|redo|booklet|join|cleanup|respell|upgrade|sense|course'); return 0
    cmd, a = a[0], a[1:]; op = {}; pos = []
    while a:
        x = a.pop(0)
        if x == '--bislama': op[x] = 1
        elif x.startswith('--'): op[x] = a.pop(0)
        else: pos.append(x)
    date = op.get('--date') or datetime.date.today().isoformat(); need = {'word': 1, 'set': 1, 'own': 1, 'split': 4, 'merge': 4, 'undo': 4, 'redo': 4, 'booklet': 5, 'join': 6, 'cleanup': 7, 'respell': 8, 'upgrade': 9, 'sense': 9, 'course': 10, 'clip': 3, 'lesson': 3, 'uses': 2, 'ask': 2}
    if STAGE < need.get(cmd, 0) or cmd == 'own' and STAGE >= 7 and BUG != 'ownstays': raise Bad(f'{cmd}: ' + ('own meanings are gone, see docs/OWN-OUT.md' if cmd == 'own' else 'no such command'))
    if cmd in ('undo', 'redo'):
        p = nb + '/history/log'; st = json.loads(rd(p)) if os.path.exists(p) else {'at': 0, 'log': []}
        if st['at'] == (0 if cmd == 'undo' else len(st['log'])): raise Bad(f'nothing to {cmd}')
        if cmd == 'undo': st['at'] -= 1
        l, old, new = st['log'][st['at']]
        if cmd == 'redo': st['at'] += 1
        if BUG == 'undo' and cmd == 'undo': old = {k: v for k, v in old.items() if k == 'dictionary.txt'}
        put(nb, old if cmd == 'undo' else new); open(p, 'w', encoding='utf-8').write(json.dumps(st)); print(('undone: ' if cmd == 'undo' else 'redone: ') + l); return 0
    b = Book(nb); line = None
    def places(e):
        P = []
        for x in op['--take'].split(',') if op['--take'] != 'none' else []:
            m = re.fullmatch(r'(.+):(\d+)', x)
            if not m: raise Bad(f'{x} is no place')
            s = b.sent(m[1]); n = int(m[2]) - 1
            if not 0 <= n < len(s.li) or not s.li[n][0] or b.entry(s.li[n][0])[0] is not e: raise Bad(f'{x} is no use of {e.id}')
            P.append((s, n))
        return P
    if cmd == 'show': print(show(b, pos))
    elif cmd == 'uses': print(uses(b, pos[0]))
    elif cmd == 'ask': t = ask(b); print(t) if t else None
    elif cmd == 'clip': rate, d = piece(b, b.sent(pos[0])); wout(op['--out'], rate, d)
    elif cmd == 'lesson':
        out = b''; rates = set()
        for r in pos:
            for s in ([x for x in b.T[r][1] if x.au] if r in b.T else [b.sent(r)]): rate, d = piece(b, s); rates.add(rate); out += d + bytes(len(d) // 2 // 1 * 2 + rate // 2 * 2) + d + bytes(rate * 2)
        if len(rates) != 1: raise Bad('recordings with different rates')
        wout(op['--out'], rate, out)
    elif cmd == 'booklet': open(op['--out'], 'w', encoding='utf-8', newline='').write(booklet(b, op['--title'], '--bislama' in op))
    elif cmd == 'join': print(join(b, Book(op['--base']), Book(op['--other']), op['--out']))
    elif cmd == 'course': print(course(b, rd(op['--known']).split()))
    elif cmd == 'word':
        i = b.top() + 1; b.E[i] = Entry(i, pos[0], pos[1], [[pos[2], pos[3] if len(pos) > 3 else '']], dt=date); line = f'entry {i}: {pos[0]}'
    elif cmd == 'set':
        e, k = b.entry(pos[0]); f, v = pos[1:3]
        if f not in ('lx', 'ps', 'ge', 'gb', 'nt'): raise Bad(f'{f} is no field')
        old = [b.glosses(s) for s in b.sents()]; e.put(f, v, k); e.dt = date; e.cf = [x for x in e.cf if x != f]; n = sum(o != b.glosses(s) for o, s in zip(old, b.sents())); line = f'entry {e.id}: {f} is now {v}; {n} sentences'
    elif cmd == 'sentence':
        t, tx, mb, ft = pos
        if t not in b.T: raise Bad(f'there is no text {t}')
        ps = mb.split(); li = []; more = []
        for i, p in enumerate(ps):
            f = b.find(p)
            if STAGE >= 8 and b.alpha: f = [e for e in f if (e.lx[0] == '-', e.lx[-1] == '-') == (p[0] == '-', p[-1] == '-')]
            li.append((f[0].id, 1) if f else (0, 0))
            if len(f) > 1: more.append(f"piece {i + 1} {p}: {' or '.join(str(e.id) for e in f)}, took {f[0].id}")
        s = Sent(f'{t}.{max([0] + [rkey(x.ref)[1] for x in b.T[t][1]]) + 1:03d}', tx, ps, li, ft)
        if len(tx.split(' ')) != len(groups(s)): raise Bad('words and pieces do not agree')
        b.T[t][1].append(s); line = '\n'.join([f'{s.ref}: {len(ps)} pieces, {sum(not x[0] for x in li)} unknown'] + more)
    elif cmd == 'own':
        s = b.sent(pos[0]); n = int(pos[1])
        if not 1 <= n <= len(s.mb): raise Bad('no such piece')
        s.go = s.go or ['.'] * len(s.mb); s.go[n - 1] = pos[2].replace(' ', '.'); line = f'{s.ref}: piece {n} here: {pos[2]}'
    elif cmd == 'split':
        e, k = b.entry(pos[0]); P = places(e); i = b.top() + 1; b.E[i] = Entry(i, e.lx, op.get('--ps', e.ps), [[pos[1], op.get('--gb', e.senses[k][1])]], dt=date); e.dt = date
        for s, n in P: s.li[n] = (i, 1)
        line = f'split {e.id}: entry {i} {e.lx} ({pos[1]}), {len(P)} places'
    elif cmd == 'merge':
        e, _ = b.entry(pos[0]); t, k = b.entry(op['--into'])
        if e is t: raise Bad('that is the same entry')
        n = 0
        for s in b.sents():
            for i, x in enumerate(s.li):
                if x[0] and b.entry(x[0])[0] is e: n += 1; (s.li.__setitem__(i, (t.id, k + 1)) if BUG != 'norelink' else None)
        del b.E[e.id]; t.mg = sorted([*t.mg, e.id, *e.mg]); t.nt = '; '.join(x for x in (t.nt, e.nt) if x); t.dt = date; line = f'merge {e.id}: into {t.id} {t.lx}, {n} places'
    elif cmd == 'cleanup': line = b.own_out()
    elif cmd == 'respell':
        if not b.alpha: raise Bad('there is no alphabet.txt')
        line = respell(b)
    elif cmd == 'upgrade':
        if b.ver == 2: print('version 2 already'); return 0
        line = f'version {b.ver} -> 2'
    elif cmd == 'sense':
        e, _ = b.entry(pos[0]); P = places(e); e.senses.append([pos[1], op.get('--gb', '')]); e.dt = date
        for s, n in P: s.li[n] = (e.id, len(e.senses))
        line = f'sense {e.id}.{len(e.senses)}: {pos[1]}, {len(P)} places'
    else: raise Bad(f'{cmd}: no such command')
    if line is not None: b.save(line); print(line)
    elif BUG == 'readwrites' and b.ver < 2 and cmd != 'join': put(nb, b.files())
    return 0
if __name__ == '__main__':
    try: sys.exit(main(sys.argv[1:]))
    except Bad as e: print('glossline: ' + str(e), file=sys.stderr); sys.exit(2)
