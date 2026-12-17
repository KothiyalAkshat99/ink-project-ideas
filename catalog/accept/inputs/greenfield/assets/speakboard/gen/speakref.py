"""Reference model of speakboard: python3 speakref.py COMMAND ...   (env REF_STAGE, REF_BUG, SPEAKBOARD_PLUG)"""
import sys, os, re, json, wave, struct, datetime, collections
STAGE = int(os.environ.get('REF_STAGE') or 10); BUG = os.environ.get('REF_BUG') or ''
PLUG = int(os.environ.get('SPEAKBOARD_PLUG') or 0); nwrite = 0
class Fail(Exception):
    def __init__(s, m, rc=1): s.m, s.rc = m, rc
def step():
    global nwrite; nwrite += 1; return nwrite == PLUG
def die(): sys.stdout.flush(); os._exit(9)
def write(p, b, mode='wb'):
    cut = step()
    with open(p, mode) as f: f.write(b[:len(b) // 2] if cut else b)
    if cut: die()
def rename(a, b):
    if step(): die()
    os.replace(a, b)
def remove(p, d=False):
    if step(): die()
    (os.rmdir if d else os.remove)(p)
def safe(p, t):
    if BUG == 'torn': write(p, t.encode()); return
    write(p + '.new', t.encode()); rename(p + '.new', p)
# ---- boards
class Board:
    def __init__(b, name, dwell=900, rows=()): b.name, b.dwell, b.rows = name, dwell, [list(r) for r in rows]   # row: [rowname, [(shown, says)]]
def cells(t, err):
    c = [x.strip() for x in t.split('|')]; out = []
    for x in c:
        if not x: raise err('an empty cell')
        a, _, z = x.partition(' = '); out.append((a.strip(), z.strip() or a.strip()))
    if len(out) > 8: raise err('more than 8 cells in a row')
    return out
def load(path, chain=()):
    """-> (ordered dict of boards, name of the first own board)"""
    if not os.path.exists(path): raise Fail(f'cannot read {path}', 2)
    B = collections.OrderedDict(); own = None; first = None; cur = None; gos = []
    for n, l in enumerate(open(path, encoding='utf-8').read().split('\n'), 1):
        t = l.strip(); err = lambda m, n=n: Fail(f'{path}:{n}: {m}')
        if not t or t[0] == '#': continue
        m = re.fullmatch(r'use (.+)', t)
        if m and STAGE >= 6 and cur is None:
            p = os.path.normpath(os.path.join(os.path.dirname(path), m[1]))
            if p in chain + (os.path.normpath(path),): raise err('a circle')
            if not os.path.exists(p): raise err(f'cannot read {m[1]}')
            C, f = load(p, chain + (os.path.normpath(path),)); first = first or f
            for k, b in C.items(): B[k] = b
            continue
        m = re.fullmatch(r'board (.+?)(?: from (.+))?', t)
        if m:
            nm = m[1]; src = m[2] if STAGE >= 6 else None
            if src and src not in B: raise err(f'there is no board {src}')
            if nm in B and (STAGE < 6 or getattr(B[nm], 'path', None) == path): raise err(f'{nm} is there twice')
            cur = Board(nm, B[src].dwell, B[src].rows) if src else Board(nm); cur.path = path; cur.line = n; B[nm] = cur; own = own or nm; continue
        if cur is None: raise err('no board begins here')
        m = re.fullmatch(r'dwell (\d+)', t)
        if m: cur.dwell = int(m[1]); continue
        m = re.fullmatch(r'row ([^:|]+?)(?: after ([^:|]+?))?\s*: *(.+)', t) if STAGE >= 6 else None
        if m:
            ix = [i for i, r in enumerate(cur.rows) if r[0] == m[1]]; z = m[3].strip()
            if m[2]:
                q = [i for i, r in enumerate(cur.rows) if r[0] == m[2]]
                if not q: raise err(f'there is no row {m[2]}')
                cur.rows.insert(q[0] + 1, [m[1], cells(z, err)])
            elif z == '-':
                if not ix: raise err(f'there is no row {m[1]}')
                del cur.rows[ix[0]]
            elif ix: cur.rows[ix[0]] = [m[1], cells(z, err)]
            else: cur.rows.append([m[1], cells(z, err)])
        else: cur.rows.append([None, cells(t, err)])
        for s, y in cur.rows[-1][1] if not m else cells(m[3], err) if m[3].strip() != '-' else []:
            g = re.fullmatch(r'\{go (.+)\}', y)
            if g: gos.append((n, g[1]))
            elif y[0] == '{' and y not in ('{space}', '{undo}', '{clear}', '{speak}'): raise err(f'what is {y}')
        if len(cur.rows) > 8 and STAGE < 6: raise err('more than 8 rows')
    for b in B.values():
        if len(b.rows) > 8 and getattr(b, 'path', 0) == path: raise Fail(f'{path}:{b.line}: more than 8 rows')
    for n, g in gos:
        if g not in B: raise Fail(f'{path}:{n}: there is no board {g}')
    if not B: raise Fail(f'{path}:1: no board')
    return B, own or first
# ---- playing
class Play:
    def __init__(p, B, first, line='', hist=(), clr=False): p.B, p.first, p.line, p.hist, p.clr = B, first, line, list(hist), clr; p.b = B[first]; p.t0 = 0; p.row = None; p.last = None; p.ev = []
    def lit(p, t):
        """-> (row index, cell index or None) at t; falls back to rows by itself"""
        if p.row is not None:
            n = len(p.b.rows[p.row][1]); end = p.t0 + 2 * n * p.b.dwell
            if t < end: return p.row, (t - p.t0) // p.b.dwell % n
            p.row = None; p.t0 = end
        return (t - p.t0) // p.b.dwell % len(p.b.rows), None
    def hit(p, t):
        if p.last is not None and t - p.last < 250 and BUG != 'bounce': return None
        p.last = t; r, c = p.lit(t)
        if c is None: p.row = r; p.t0 = t; return [f'{t}\trow\t{r + 1}']
        shown, says = p.b.rows[r][1][c]; p.row = None; p.t0 = t; out = [f'{t}\tcell\t{shown}']; home = True; old = p.line; p.said = None
        if p.clr and says != '{undo}': p.hist = []
        p.clr = False; g = re.fullmatch(r'\{go (.+)\}', says)
        if g: p.b = p.B[g[1]]; return out
        if says == '{undo}':
            if p.hist: p.line = p.hist.pop()
        elif says == '{clear}': p.hist = [p.line] if p.line else []; p.line = ''; p.clr = True
        elif says == '{speak}':
            if p.line.strip(): p.said = p.line.strip(); out.append(f'{t}\tsaid\t{p.said}')
            p.line = ''; p.hist = []
        else:
            if says == '{space}': new = p.line + ' ' if p.line and p.line[-1] != ' ' else p.line
            elif says in '.?!,' : new = p.line.rstrip(' ') + says + ' '
            elif len(says) == 1: new = p.line + says
            else: new = p.line + (' ' if p.line and p.line[-1] != ' ' else '') + says + ' '
            if new != old: p.hist.append(old); p.line = new
        p.b = p.B[p.first]; return out
def hits(f): return [int(x) for x in open(f).read().split()]
def show(p, at):
    r, c = p.lit(at); b = p.b; w = max(len(s) for x in b.rows for s, _ in x[1]); t = f'{at // 1000}.{at % 1000 // 100} s'; o = [b.name + t.rjust(60 - len(b.name)), '', f' {p.line}|', '']
    for i, x in enumerate(b.rows):
        l = []
        for j, (s, _) in enumerate(x[1]):
            on = i == r and (c is None or c == j); k = (w - len(s)) // 2; l.append(('[' if on else ' ') + ' ' * k + s + ' ' * (w - len(s) - k) + (']' if on else ' '))
        o.append(' '.join(l).rstrip())
    return '\n'.join(o)
def state(d):
    f = os.path.join(d, 'state'); return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {'line': '', 'hist': [], 'pend': None}
def mend(st):
    if st['pend'] and BUG != 'nopend':
        f, off, t = st['pend']; b = t.encode()
        if BUG == 'twice': write(f, b, 'ab'); return
        cur = open(f, 'rb').read() if os.path.exists(f) else b''
        if cur[off:off + len(b)] != b: safe(f, (cur[:off] + b).decode())
def run(file, hf, op):
    B, first = load(file); keep, log = op.get('--keep'), op.get('--log'); st = {'line': '', 'hist': [], 'pend': None}
    if keep: os.makedirs(keep, exist_ok=True); st = state(keep); mend(st)
    if log: os.makedirs(log, exist_ok=True)
    p = Play(B, first, st['line'], st['hist'], st.get('clr', False))
    for t in hits(hf):
        out = p.hit(t)
        if out is None: continue
        if '\tcell\t' in out[0]:
            pend = None; said = getattr(p, 'said', None)
            if said and log:
                h, m = map(int, op['--from'].split(':')); d = datetime.datetime.fromisoformat(op['--day']) + datetime.timedelta(minutes=h * 60 + m, milliseconds=t); f = os.path.join(log, d.strftime('%Y-%m-%d') + '.txt'); s = d.strftime('%H:%M') + ' ' + said + '\n'; pend = [f, os.path.getsize(f) if os.path.exists(f) else 0, s]
            p.said = None
            if keep and BUG == 'after': print('\n'.join(out), flush=True); out = []
            if keep: safe(os.path.join(keep, 'state'), json.dumps({'line': p.line, 'hist': p.hist, 'clr': p.clr, 'pend': pend}))
            if pend: write(pend[0], pend[2].encode(), 'ab')
        if out: print('\n'.join(out), flush=True)
    print('end\t' + p.line.rstrip(' '))
# ---- arranging
def allcells(B, first):
    """cheapest way to every thing that can be said: says -> (hits, lights); letters, words, {space}"""
    d = {first: (0, 0)}; todo = [first]
    while todo:
        n = todo.pop(0)
        for i, r in enumerate(B[n].rows):
            for j, (_, y) in enumerate(r[1]):
                g = re.fullmatch(r'\{go (.+)\}', y); c = (d[n][0] + 2, d[n][1] + i + j)
                if g and (g[1] not in d or c < d[g[1]]): d[g[1]] = c; todo.append(g[1])
    o = {}
    for n in d:
        for i, r in enumerate(B[n].rows):
            for j, (_, y) in enumerate(r[1]):
                c = (d[n][0] + 2, d[n][1] + i + j)
                if y not in o or c < o[y]: o[y] = c
    return o
def cost(words, C, use=None):
    """best way for one sentence: (hits, lights)"""
    K = len(words); best = [[None, None] for _ in range(K + 1)]; best[0][0] = (0, 0, ()); INF = (10 ** 9, 0)
    for i in range(K):
        for sp in (0, 1):
            b = best[i][sp]
            if b is None: continue
            for k in range(1, 8):
                w = ' '.join(words[i:i + k])
                if i + k > K: break
                if len(w) > 1 and w in C: c = (b[0] + C[w][0], b[1] + C[w][1], b[2] + (w,)); best[i + k][0] = min(best[i + k][0] or (*INF, ()), c)
            h = [C.get(x, INF) for x in words[i]] + ([C.get('{space}', INF)] if sp else []); c = (b[0] + sum(x[0] for x in h), b[1] + sum(x[1] for x in h), b[2] + tuple(words[i]) + (('{space}',) if sp else ())); best[i + 1][1] = min(best[i + 1][1] or (*INF, ()), c)
    return min(x for x in best[K] if x)
def arrange(talk):
    S = collections.Counter(l.strip() for l in open(talk, encoding='utf-8') if l.strip()); L = [(s.split(), n) for s, n in S.items()]; LET = list("etaoinshrdlucmfwygpbvkxqjz'"); words = collections.Counter(w for s, n in L for w in s for _ in range(n)); chosen = {w for w, n in words.items() if len(w) > 1 and n > 1}
    cand = collections.Counter()
    for s, n in L:
        for i in range(len(s)):
            for k in range(2, 8):
                w = ' '.join(s[i:i + k])
                if i + k <= len(s) and len(w) <= 24: cand[w] += n
    cand = {w: n for w, n in cand.items() if n > 2}; room = 4 * 64 - 6 - 1 - 3 - len(LET) - 1
    flat = lambda ch: {**{c: (2, 1) for c in ch}, **{c: (2, 1) for c in LET + ['{space}']}}
    out = set()
    while True:
        use = collections.Counter()
        C = flat(chosen)
        for s, n in L:
            for c in cost(s, C)[2]: use[c] += n
        for c in sorted(chosen, key=lambda c: (use[c], c)):
            if use[c] < 2 or len(chosen) > room: chosen.discard(c); out.add(c)
        gain = collections.Counter()
        for s, n in L:
            p = cost(s, C)[2]
            for i in range(len(p)):
                for k in range(2, 5):
                    if i + k <= len(p) and all(len(x) > 1 or x in 'ia' for x in p[i:i + k]): gain[' '.join(p[i:i + k])] += n * (k - 1)
        new = [w for w, g in sorted(gain.items(), key=lambda x: (-x[1], x[0])) if w in cand and w not in chosen and w not in out][:12 if len(chosen) < room + 8 else 4]
        if not new or BUG == 'words' or len(out) > 150: break
        chosen |= set(new)
    use = collections.Counter(); C = flat(chosen)
    for s, n in L:
        for c in cost(s, C)[2]: use[c] += n
    chosen = set(sorted(chosen, key=lambda c: (-use[c], c))[:room])
    items = sorted(chosen | set(LET) | {'{space}'}, key=lambda c: (-use[c], c)); slot = sorted(((i, j) for i in range(8) for j in range(8)), key=lambda s: (s[0] + s[1], s)); P = [[[None] * 8 for _ in range(8)] for _ in range(4)]; names = ['Home', 'Two', 'Three', 'Four']
    home = items[:61 - 3 - 0]; rest = items[58:]; np = -(-len(rest) // 62)
    fix = [f'{{go {names[1 + k]}}}' for k in range(np)] + ['{undo}', '{clear}', '{speak}']; seq = home[:5] + fix[:np] + home[5:] + fix[np:]
    for s, c in zip(slot, seq): P[0][s[0]][s[1]] = c
    for k in range(np):
        for s, c in zip(slot, rest[k * 62:(k + 1) * 62]): P[1 + k][s[0]][s[1]] = c
    o = []
    for k in range(1 + np):
        rows = [' | '.join(c if c else '{space}' for c in r[:max([j + 1 for j, c in enumerate(r) if c] + [0])]) for r in P[k]]; o.append(f'board {names[k]}\ndwell 900\n' + '\n'.join(r for r in rows if r) + '\n')
    return '\n'.join(o)
# ---- the week
DAY = re.compile(r'\d{4}-\d\d-\d\d\.txt'); WD = 'Mon Tue Wed Thu Fri Sat Sun'.split()
def toks(s): return re.findall(r"[^\W_']*(?:'?[^\W_]+)+'*|[\w']+", s.lower()) if False else re.findall(r"[a-z0-9']+", s.lower())
def day(f): return [(l[:5], l[6:]) for l in open(f, encoding='utf-8').read().split('\n') if l]
def week(d, mon):
    m = datetime.date.fromisoformat(mon); days = [(m + datetime.timedelta(i)).isoformat() for i in range(7)]; fs = sorted(x for x in os.listdir(d) if DAY.fullmatch(x)); before = {w for f in fs if f[:10] < mon for _, s in day(os.path.join(d, f)) for w in toks(s)}; o = [f'Week of {mon}', '']; said = 0; W = collections.Counter(); best = None
    for i, x in enumerate(days):
        p = os.path.join(d, x + '.txt'); L = day(p) if os.path.exists(p) else []; n = sum(len(toks(s)) for _, s in L); said += len(L)
        for t, s in L:
            W.update(toks(s))
            if best is None or len(toks(s)) > best[0]: best = (len(toks(s)), s, WD[i], t)
        o.append(f'{WD[i]} {len(L):3} said' + (f' {n:4} words   first {L[0][0]}  last {L[-1][0]}' if L else ''))
    tot = sum(W.values()); avg = (tot * 20 + said) // (2 * said) if said else 0; new = sorted(set(W) - before)
    o += ['', f'Said {said} times, {tot} words, {len(W)} different, {avg // 10}.{avg % 10} words at a time.'] + ([f'Longest: {best[1]} ({best[0]} words, {best[2]} {best[3]})'] if best else []) + ['New words: ' + (' '.join(new) or 'none'), 'Most: ' + ', '.join(f'{w} {n}' for w, n in sorted(W.items(), key=lambda x: (-x[1], x[0]))[:5])]
    return '\n'.join(l.rstrip() for l in o)
# ---- guessing
def talk(f):
    D = []
    for l in open(f, encoding='utf-8').read().split('\n'):
        if re.fullmatch(r'\d{4}-\d\d-\d\d', l): D.append([])
        elif l.strip(): D[-1].append(toks(l))
    return D
def count(D, least):
    N = {}; days = collections.defaultdict(set)
    for di, d in enumerate(D):
        for s in d:
            x = ['^', '^'] + s + ['$']
            for i in range(2, len(x)):
                for k in (1, 2, 3):
                    g = ' '.join(x[i - k + 1:i + 1]); N[g] = N.get(g, 0) + 1; days[g].add(di)
    return {g: [n, len(days[g])] for g, n in N.items() if len(days[g]) >= least}
def learn(D, old=None):
    M = count(D, 3 if STAGE >= 9 and BUG != 'tells' else 1)
    for g, (n, d) in (old or {}).items(): a = M.get(g, [0, 0]); M[g] = [a[0] + n, a[1] + d]
    return json.dumps(dict(sorted(M.items())), ensure_ascii=False, indent=0) + '\n'
class Guess:
    def __init__(g, M):
        g.M = M; g.V = {w: n[0] for w, n in M.items() if ' ' not in w and w != '$'}; g.nx = {}; g.tot = sum(g.V.values())
        for k, (n, _) in M.items():
            c, _, w = k.rpartition(' ')
            if c: g.nx.setdefault(c, {})[w] = n
    def ask(g, today, words, pre):
        a, b = (['^', '^'] + words)[-2:]; t3, t2 = g.nx.get(a + ' ' + b, {}), g.nx.get(b, {}); t3 = {} if BUG == 'twowords' else t3; s3, s2 = sum(t3.values()), sum(t2.values()); rec = {}; c2 = collections.Counter()
        for s in today + [words]:
            for x, w in zip(['^'] + s, s): rec[w] = rec.get(w, 0) + 1; c2[x, w] += 1
        sc = {}
        for w in set(g.V) | set(rec):
            if not w.startswith(pre) : continue
            p = .68 * t3.get(w, 0) / (s3 + 1) + .25 * t2.get(w, 0) / (s2 + 2) + .07 * g.V.get(w, 0) / max(1, g.tot)
            if w in rec and BUG != 'norecent': p *= 1 + 12 * rec[w] / (1 + 40 * g.V.get(w, 0) / max(1, g.tot) * 25); p += .0008 + .3 * c2[b, w] / (c2[b, w] + 2)
            sc[w] = p
        return sorted(sc, key=lambda w: (-sc[w], w))[:6]
def guess(f, q):
    G = Guess(json.load(open(f, encoding='utf-8')))
    for l in open(q, encoding='utf-8').read().split('\n')[:-1]:
        a, b, c = [x.strip() for x in l.split('|')]; print('\t'.join(G.ask([toks(s) for s in a.split(' / ') if s], toks(b), c)))
def forget(d, f):
    mark = os.path.join(d, '.forget'); new = f + '.new'
    if os.path.exists(mark): ds = open(mark).read().split(); os.path.exists(new) and rename(new, f)
    else:
        ds = sorted(x for x in os.listdir(d) if DAY.fullmatch(x)); old = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else None
        write(new, learn([[toks(s) for _, s in day(os.path.join(d, x))] for x in ds], old).encode())
        if BUG == 'half': rename(new, f)
        else: write(mark + '.new', '\n'.join(ds).encode()); rename(mark + '.new', mark); rename(new, f)
    for x in ds: p = os.path.join(d, x); os.path.exists(p) and remove(p)
    if os.path.exists(mark): remove(mark)
    for x in ('.forget.new',): os.path.exists(os.path.join(d, x)) and remove(os.path.join(d, x))
    if not os.listdir(d): remove(d, True)
    print(f'{len(ds)} days learnt and gone')
# ---- voice, paper
def say(text, d, out):
    R = {}; silent = []
    def rec(n):
        p = os.path.join(d, n + '.wav')
        if n not in R:
            if not os.path.exists(p): R[n] = None
            else:
                with wave.open(p) as w: v = struct.unpack(f'<{w.getnframes()}h', w.readframes(w.getnframes()))
                i = [k for k, x in enumerate(v) if abs(x) > 500]; R[n] = list(v[i[0]:i[-1] + 1]) if i and BUG != 'notrim' else list(v) if i else []
        return R[n]
    o = []; gap = 0; t = text.lower()
    for part in re.split(r"[^a-z0-9' ]+", t):
        ws = part.split(); i = 0
        while i < len(ws):
            for k in range(len(ws) - i, 0, -1):
                r = rec('_'.join(ws[i:i + k]))
                if r is not None: o += [0] * gap + r; gap = 480; i += k; break
            else:
                L = [rec('letters/' + c) for c in ws[i]]
                if all(x is not None for x in L):
                    for x in L: o += [0] * gap + x; gap = 160
                    gap = 480
                elif ws[i] not in silent: silent.append(ws[i]); print('no voice for: ' + ws[i])
                i += 1
        if ws and o: gap = 2800
    m = max(map(abs, o), default=1) or 1; o = [(abs(x) * 29000 * 2 + m) // (2 * m) * (1 if x > 0 else -1) for x in o]
    with wave.open(out, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(struct.pack(f'<{len(o)}h', *o))
def box(s):
    g = re.fullmatch(r'\{go (.+)\}', s); s = '> ' + g[1] if g else {'{undo}': 'undo', '{clear}': 'clear', '{speak}': 'say it', '{space}': 'space'}.get(s, s); L = []; q = s.split()
    while q:
        w = q.pop(0)
        if L and len(L[-1]) + 1 + len(w) <= 7 and not L[-1].endswith('-\0'): L[-1] += ' ' + w
        elif len(w) <= 7: L.append(w)
        else: L.append(w[:6] + '-\0'); q.insert(0, w[6:])
    L = [x.rstrip('\0') for x in L]
    if len(L) > 3: L = L[:3]; L[2] = L[2][:6].ljust(6) + '~' if len(L[2]) < 7 else L[2][:6] + '~'
    if len(L) == 1: L = ['', L[0]]
    L += [''] * (3 - len(L)); return [' ' * ((7 - len(x)) // 2) + x + ' ' * (7 - len(x) - (7 - len(x)) // 2) for x in L]
def paper(B, first):
    o = ''; names = [first] + [n for n in B if n != first]
    for i, n in enumerate(names):
        ls = [n + f'page {i + 1} of {len(names)}'.rjust(80 - len(n)), '']; R = B[n].rows
        for k, r in enumerate(R):
            ls.append('   ' + '+-------' * max(len(r[1]), len(R[k - 1][1]) if k else 0) + '+'); X = [box(s if s[0] != '{' else y) for s, y in r[1]]
            for q in range(3): ls.append((f'{k + 1}  ' if q == 0 else '   ') + '|' + '|'.join(x[q] for x in X) + '|')
        ls.append('   ' + '+-------' * len(R[-1][1]) + '+'); o += '\n'.join(x.rstrip() for x in ls + [''] * (66 - len(ls))) + '\n\f'
    return o
def main(a):
    need = {'show': 2, 'arrange': 3, 'week': 4, 'learn': 5, 'guess': 5, 'flat': 6, 'line': 7, 'say': 8, 'forget': 9, 'paper': 10}
    if not a or a[0] in ('-h', '--help'): print('speakboard run|show|arrange|learn|guess|flat|line|say|forget|paper'); return 0
    cmd, a = a[0], a[1:]; op = {}; pos = []
    while a:
        x = a.pop(0)
        if x.startswith('--'): op[x] = a.pop(0)
        else: pos.append(x)
    if cmd not in ('run', *need) or STAGE < need.get(cmd, 0): raise Fail(f'{cmd}: I do not know that', 2)
    if STAGE >= 9 and BUG != 'logstays' and (cmd == 'week' or '--log' in op): raise Fail('nobody reads what she says any more, see docs/FORGET.md', 2)
    if '--keep' in op and STAGE < 7 or '--log' in op and STAGE < 2: raise Fail('I do not know that', 2)
    if cmd == 'run': run(pos[0], pos[1], op)
    elif cmd == 'show':
        B, f = load(pos[0]); p = Play(B, f); at = int(op['--at'])
        for t in hits(pos[1]):
            if t <= at: p.hit(t)
        print(show(p, at))
    elif cmd == 'arrange': open(op['--out'], 'w', encoding='utf-8').write(arrange(pos[0]))
    elif cmd == 'week': print(week(pos[0], op['--monday']))
    elif cmd == 'learn': t = learn(talk(pos[0])); open(op['--model'], 'w', encoding='utf-8').write(t)
    elif cmd == 'guess': guess(pos[0], op['--ask'])
    elif cmd == 'flat':
        B, f = load(pos[0]); print('\n'.join(f'board {n}\ndwell {B[n].dwell}\n' + '\n'.join(' | '.join(s if s == y else f'{s} = {y}' for s, y in r[1]) for r in B[n].rows) + '\n' for n in [f] + [n for n in B if n != f]), end='')
    elif cmd == 'line': print(state(pos[0])['line'].rstrip(' '))
    elif cmd == 'say': say(pos[0], op['--voice'], op['--out'])
    elif cmd == 'forget': forget(pos[0], op['--model'])
    elif cmd == 'paper': B, f = load(pos[0]); open(op['--out'], 'w', encoding='utf-8').write(paper(B, f))
    return 0
if __name__ == '__main__':
    try: sys.exit(main(sys.argv[1:]))
    except Fail as e: print(('' if re.match(r'\S+:\d+: ', e.m) else 'speakboard: ') + e.m, file=sys.stderr); sys.exit(e.rc)
