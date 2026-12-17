"""Reference model of recallrun: python3 recallref.py COMMAND ...   (env REF_STAGE, REF_BUG)"""
import sys, os, re, json, math, hashlib, time, fcntl
from datetime import datetime, timedelta, timezone
STAGE = int(os.environ.get('REF_STAGE') or 10); BUG = os.environ.get('REF_BUG') or ''
class Fail(Exception): pass
H = 3600; DAY = 86400; EP = datetime(1970, 1, 1); ANS = ('again', 'hard', 'good', 'easy')
# ---------- time: (moment, offset or None for Z)
def off(s): return (1 if s[0] == '+' else -1) * (int(s[1:3]) * H + int(s[4:6]) * 60)
def ptime(s):
    m = re.fullmatch(r'(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(Z|[+-]\d\d:\d\d)', s)
    if not m: raise Fail(f'{s} is not a time')
    try: t = datetime.strptime(m[1], '%Y-%m-%dT%H:%M:%S')
    except ValueError: raise Fail(f'{s} is not a time')
    o = None if m[2] == 'Z' else off(m[2]); return int((t - EP).total_seconds()) - (o or 0), o
def ftime(t, o): a = abs(o); return (EP + timedelta(seconds=t + o)).strftime('%Y-%m-%dT%H:%M:%S') + ('-' if o < 0 else '+') + f'{a // H:02}:{a % H // 60:02}'
def fday(d): return (EP + timedelta(days=d)).strftime('%Y-%m-%d')
def pday(s):
    try: return (datetime.strptime(s, '%Y-%m-%d') - EP).days
    except ValueError: raise Fail(f'{s} is not a day')
class Me:
    read = 0
    def __init__(m, d): m.d = d; m.where = []; m.load()
    def text(m, n):
        try: b = open(os.path.join(m.d, n), 'rb').read()
        except OSError: return None
        Me.read += len(b); return b.decode('utf-8', 'replace')
    def load(m):
        m.wtext = m.text('where.txt') or '' if STAGE >= 3 else ''
        for l in m.wtext.split('\n'):
            w = l.split()
            if len(w) >= 2: m.where.append((ptime(w[0])[0], off(w[1])))
        m.where.sort(); m.dev = (m.text('device.txt') or 'laptop').strip() or 'laptop'
    def off(m, t):
        o = 23400
        for a, b in m.where:
            if a <= t: o = b
        return o
    def day(m, t, o):
        if BUG == 'utc': o = 0
        if BUG == 'home': o = 23400
        return (t + (m.off(t) if o is None else o) - (0 if BUG == 'midnight' else 4 * H)) // DAY
# ---------- decks
class Card:
    def __init__(c, n, f, l): c.n, c.f, c.l, c.ask, c.say, c.needs, c.nl = n, f, l, None, None, [], l
def decks(d):
    C = {}; h = hashlib.sha1()
    for f in sorted(x for x in os.listdir(d) if x.endswith('.cards')):
        p = os.path.join(d, f); b = open(p, encoding='utf-8').read(); h.update((f + b).encode()); c = None; n = 0
        for n, l in enumerate(b.split('\n'), 1):
            l = l.strip(); k, _, r = l.partition(' '); r = r.strip()
            def bad(w, n=n): raise Fail(f'{p}:{n}: {w}')
            if not l or l[0] == '#': continue
            if k == 'card':
                if c and (c.ask is None or c.say is None): bad(f'{c.n} has no ask or no say', c.l)
                if not re.fullmatch(r'[a-z0-9-]+', r): bad('this is not a name')
                if r in C: bad(f'{r} is there already')
                c = C[r] = Card(r, p, n)
            elif not c or k not in ('ask', 'say', 'needs') or not r: bad('I do not understand this')
            elif k == 'needs': c.needs = [x.strip() for x in r.split(',')]; c.nl = n
            elif getattr(c, k) is not None: bad(f'{k} is there already')
            else: setattr(c, k, r)
        if c and (c.ask is None or c.say is None): raise Fail(f'{p}:{c.l}: {c.n} has no ask or no say')
    for c in C.values():
        for x in c.needs:
            if x not in C: raise Fail(f'{c.f}:{c.nl}: there is no card {x}')
    if STAGE >= 9:
        for c in C.values():
            S, Q = set(), list(c.needs)
            while Q:
                x = Q.pop()
                if x == c.n: raise Fail(f'{c.f}:{c.nl}: {c.n} is built on itself')
                if x not in S: S.add(x); Q += C[x].needs
    return C, h.hexdigest()
def above(C):
    """card -> [(card built on it, distance)]"""
    U = {n: [] for n in C}
    for c in C.values():
        for x in c.needs: U[x].append(c.n)
    o = {}
    for n in C:
        D = {n: 0}; Q = [n]
        while Q:
            x = Q.pop(0)
            for y in U[x]:
                if y not in D: D[y] = D[x] + 1; Q.append(y)
        o[n] = [(y, k) for y, k in D.items() if k]
    return o
# ---------- the log
LINE = re.compile(r'(\S+) ([a-z0-9_]+)-(\d+) ([a-z0-9-]+) (again|hard|good|easy) (\d+)'); UNDO = re.compile(r'(\S+) ([a-z0-9_]+)-(\d+) undo ([a-z0-9_]+-\d+)')
def pline(l):
    """(moment, offset, device, number, card, answer) or (.., 'undo', name) or None"""
    m = LINE.fullmatch(l) or (UNDO.fullmatch(l) if STAGE >= 5 else None)
    if not m: return None
    try: t, o = ptime(m[1])
    except Fail: return None
    return (t, o, m[2], int(m[3]), 'undo', m[4], l) if m.re is UNDO else (t, o, m[2], int(m[3]), m[4], m[5], l)
def plines(b, path, first=1):
    o = []; L = b.split('\n'); half = L.pop()
    for i, l in enumerate(L + ([half] if half else [])):
        r = pline(l) if not (half and i == len(L)) else None
        if r is None:
            if l.strip() or i < len(L): print(f'{path}:{first + i}: not a review', file=sys.stderr)
        else: o.append(r)
    return o
KEY = lambda r: (r[0], r[2], r[3], r[6])
def undone(R):
    """reviews without the undone ones"""
    if BUG == 'noundo': return [r for r in R if r[4] != 'undo']
    U = [r for r in R if r[4] == 'undo']; dead = set(); by = {}
    for r in R:
        if r[4] != 'undo': by.setdefault(f'{r[2]}-{r[3]}', []).append(r)
    for u in sorted(U, key=KEY):
        c = [r for r in by.get(u[5], []) if r[0] <= u[0] and r[6] not in dead]
        if c: dead.add(max(c, key=KEY)[6])
    return [r for r in R if r[4] != 'undo' and r[6] not in dead]
def grow(iv, a): return 0 if a == 'again' else min(365, max(1, iv * 6 // 5) if a == 'hard' else (1 if iv == 0 else 3 if iv == 1 else iv * 5 // 2) if a == 'good' else (4 if iv == 0 else iv * 7 // 2))
# ---------- the model: logistic, weights on what is known of a card
BUCK = (0, 1, 3, 7, 15, 31)
def bucket(d): return sum(d > b for b in BUCK)
def feats(h, e, av):
    """h = (reviews, known, in a row, longest gap known, last known?) ; e = days since the last"""
    if BUG == 'nocard': h = (1, 1, 1, 1, 1)
    n, k, row, gap, last = h; q = math.log(av / (1 - av)); s = (k + 3 * av) / (n + 3); s = min(.995, max(.005, s)); return [1, math.log1p(e), math.log1p(gap), math.log(s / (1 - s)) - q, math.log1p(row), math.log1p(n), last]
def hist(h, ok, e):
    n, k, row, gap, last = h; return (n + 1, k + ok, row + 1 if ok else 0, max(gap, e) if ok else gap // 3, ok)
class Model:
    def __init__(m, w, av, first): m.w, m.av, m.first = w, av, first
    def p(m, h, e):
        if not h or not h[0]: return m.first
        x = feats(h, e, m.av); z = sum(a * b for a, b in zip(m.w, x)); return min(.99, max(.01, 1 / (1 + math.exp(-z))))
    def days(m, h, want):
        b = 1
        for d in range(1, 366):
            if round(m.p(h, d), 4) < want: break
            b = d
        return b
def fit(R, me):
    X, Y = [], []; H_ = {}; F = []; R = sorted(R, key=KEY); av = min(.98, max(.02, sum(r[5] != 'again' for r in R) / max(1, len(R))))
    for r in R:
        d = me.day(r[0], r[1]); ok = int(r[5] != 'again'); h = H_.get(r[4])
        if not h: F.append(ok); h = ((0, 0, 0, 0, 0), d)
        else: X.append(feats(h[0], max(0, d - h[1]), av)); Y.append(ok)
        H_[r[4]] = (hist(h[0], ok, max(0, d - h[1])), d)
    n = 7; w = [0.] * n; free = list(range(n)); w[0] = math.log(av / (1 - av))
    for it in range(12):
        G = [0.] * n; A = [[0.] * n for _ in range(n)]
        for x, y in zip(X, Y):
            z = sum(a * b for a, b in zip(w, x)); p = 1 / (1 + math.exp(-max(-30, min(30, z)))); g = y - p; v = p * (1 - p)
            for i in free:
                G[i] += g * x[i]; vi = v * x[i]; Ai = A[i]
                for j in free: Ai[j] += vi * x[j]
        for i in free: G[i] -= .5 * w[i]; A[i][i] += .5
        M = [[A[i][j] for j in free] + [G[i]] for i in free]; k = len(free)
        for i in range(k):
            q = M[i][i]; M[i] = [a / q for a in M[i]]
            for j in range(k):
                if j != i: f = M[j][i]; M[j] = [a - f * b for a, b in zip(M[j], M[i])]
        s = 0
        for a, i in enumerate(free): w[i] += M[a][k]; s += abs(M[a][k])
        if s < 1e-9: break
    if w[1] > 0 or BUG == 'noelapsed': w[1] = 0.
    return Model([round(a, 9) for a in w], av, min(.99, max(.01, (sum(F) + 1) / (len(F) + 2))))
def mload(me):
    t = me.text('model.txt')
    if not t: raise Fail('fit first')
    v = [float(x) for x in t.split()]; return Model(v[2:], v[0], v[1])
# ---------- the plan
def new(): return dict(iv=0, dd=None, dt=None, n=0, ag=0, ok=None, h=(0, 0, 0, 0, 0), ld=None, last=None, ld0=None, mv=None)
class Plan:
    def __init__(p, C, me, rule): p.C, p.me, p.rule, p.S = C, me, rule, {}; p.up = above(C) if STAGE >= 9 and BUG != 'nomoves' else {}; p.last = -10 ** 15; p.moved = []
    def step(p, r):
        t, o, _, _, c, a, _ = r; p.last = t; p.moved = []
        if c not in p.C: return
        s = p.S.setdefault(c, new()); d = p.me.day(t, o); ok = a != 'again'
        if STAGE >= 5 and ok and s['ok'] == d and BUG != 'twice': return
        e = max(0, d - s['ld']) if s['ld'] is not None else 0; was = s['iv']; s['h'] = hist(s['h'], int(ok), e); s['n'] += 1; s['ag'] += not ok; s['ok'] = d if ok else None; s['ld'] = d; s['last'] = a; s['mv'] = None
        s['iv'] = grow(was, a) if not ok or p.rule[0] == 'boxes' else p.rule[1].days(s['h'], p.rule[2])
        if not ok: s['dt'], s['dd'] = t + 600, None
        elif STAGE < 3: s['dt'], s['dd'] = t + s['iv'] * DAY, None
        else: s['dd'], s['dt'] = d + s['iv'], None
        if not ok and was >= 1 and p.up:
            for y, k in p.up[c]:
                q = p.S.get(y)
                if BUG == 'direct' and k > 1: continue
                if q and q['dt'] is None and q['dd'] > d + 2 * k:
                    if not q['mv']: q['was'] = q['dd']
                    p.moved.append((y, d + 2 * k, q['dd'])); q['dd'] = d + 2 * k; q['mv'] = [c, d]
                    if BUG == 'halve': q['iv'] = max(1, q['iv'] // 2)
        if BUG == 'neighbours' and not ok and was >= 1:
            for x in p.C[c].needs:
                q = p.S.get(x)
                if q and q['dt'] is None: q['dd'] = min(q['dd'], d + 2)
class Run:
    def __init__(R, op):
        R.op = op; R.me = Me(op.get('--me', 'me')); R.C, R.dh = decks(op.get('--decks', 'decks')); R.log = os.path.join(R.me.d, 'log.txt')
        t = op.get('--now') or op.get('--at') or datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'); R.t, o = ptime(t); R.oraw = o; R.o = R.me.off(R.t) if o is None else o; R.today = R.me.day(R.t, o); R.ptext = (R.me.text('plan.txt') or 'boxes') if STAGE >= 8 else 'boxes'; R.rule = R.mkrule(R.ptext, os.path.join(R.me.d, 'plan.txt') + ':1: ')
    def mkrule(R, s, pre=''):
        w = s.split()
        if w == ['boxes']: return ('boxes',)
        if len(w) == 2 and w[0] == 'model' and w[1].isdigit() and 50 <= int(w[1]) <= 97: return ('model', mload(R.me), int(w[1]) / 100)
        raise Fail(pre + f'I do not know {s.strip()}')
    def reviews(R):
        b = R.me.text('log.txt') or ''; L = plines(b, R.log); R.all = L; return sorted(undone(L), key=KEY) if BUG != 'fileorder' else undone(L)
    def replay(R, L=None, rule=None):
        p = Plan(R.C, R.me, rule or R.rule)
        for r in (R.reviews() if L is None else L): p.step(r)
        return p
    def plan(R):
        """with what is kept"""
        if STAGE < 4: R.p = R.replay(); return R.p
        kp = os.path.join(R.me.d, 'keep/state.json'); st = os.stat(R.log) if os.path.exists(R.log) else None; key = [R.dh, R.me.wtext, R.ptext, (R.me.text('model.txt') or '') if R.rule[0] == 'model' else '', STAGE, BUG]; k = None
        try: k = json.loads(R.me.text('keep/state.json')) if BUG != 'nokeep' else None
        except (TypeError, ValueError): pass
        if BUG == 'stale' and k: key = k['key']
        if k and k['key'] == key and st:
            p = Plan(R.C, R.me, R.rule); p.S = k['S']; p.last = k['last']; R.nums = k['nums']
            for s in p.S.values(): s['h'] = tuple(s['h'])
            if st.st_size == k['size'] and st.st_mtime_ns == k['mtime']: R.p = p; return p
            if st.st_size > k['size']:
                with open(R.log, 'rb') as f: f.seek(k['size'] - len(k['tail'])); a = f.read(); Me.read += len(a)
                a = a.decode('utf-8', 'replace')
                if a.startswith(k['tail']):
                    L = [pline(l) for l in a[len(k['tail']):].split('\n')[:-1]]
                    if a.endswith('\n') and all(L) and all(r[4] != 'undo' for r in L) and (not L or min(r[0] for r in L) > p.last):
                        for r in sorted(L, key=KEY): p.step(r); R.nums[r[2]] = max(R.nums.get(r[2], 0), r[3])
                        R.p = p; R.save(k['tail'] + a[len(k['tail']):]); return p
        p = R.p = R.replay(); R.nums = {}
        for r in R.all: R.nums[r[2]] = max(R.nums.get(r[2], 0), r[3])
        if st:
            with open(R.log, 'rb') as f: f.seek(max(0, st.st_size - 60)); R.save(f.read().decode('utf-8', 'replace'))
        return p
    def save(R, tail):
        st = os.stat(R.log); d = os.path.join(R.me.d, 'keep'); os.makedirs(d, exist_ok=True); tail = tail[-60:]
        if not tail.isascii() or not tail.endswith('\n') and tail: return
        key = [R.dh, R.me.wtext, R.ptext, (R.me.text('model.txt') or '') if R.rule[0] == 'model' else '', STAGE, BUG]
        t = os.path.join(d, f'state.{os.getpid()}'); open(t, 'w').write(json.dumps(dict(key=key, size=st.st_size, mtime=st.st_mtime_ns, tail=tail, S=R.p.S, last=R.p.last, nums=R.nums))); os.replace(t, os.path.join(d, 'state.json'))
    def lock(R): os.makedirs(R.me.d, exist_ok=True); R.lk = open(os.path.join(R.me.d, 'lock'), 'w'); fcntl.flock(R.lk, fcntl.LOCK_EX)
    def number(R):
        if STAGE >= 4: return R.nums.get(R.me.dev, 0) + 1 if hasattr(R, 'nums') else 1
        return max([r[3] for r in R.all if r[2] == R.me.dev] or [0]) + 1
    def add(R, lines):
        half = False
        if os.path.exists(R.log) and os.path.getsize(R.log):
            with open(R.log, 'rb') as f: f.seek(-1, 2); half = f.read(1) != b'\n'
        with open(R.log, 'a', encoding='utf-8', newline='') as f: f.write(('\n' if half else '') + ''.join(l + '\n' for l in lines))
    def review(R, c, a, t, o, took):
        """lock held, R.p current"""
        s = ftime(t, o) if o is not None else (EP + timedelta(seconds=t)).strftime('%Y-%m-%dT%H:%M:%SZ'); l = f'{s} {R.me.dev}-{R.number()} {c} {a} {took}'; late = t <= R.p.last; R.add([l])
        if late or STAGE < 4: R.plan()
        else:
            R.p.step(pline(l)); 
            if STAGE >= 4: R.nums[R.me.dev] = R.number()
            if STAGE >= 4:
                with open(R.log, 'rb') as f: f.seek(max(0, os.path.getsize(R.log) - 60)); R.save(f.read().decode())
            return
        if R.p.last != t: R.p.moved = []
    def when(R, s, o=None): return ftime(s['dt'], R.o if o is None else o) if s['dt'] is not None else fday(s['dd'])
    def isdue(R, s): return s['dt'] <= R.t if s['dt'] is not None else s['dd'] <= R.today
    def due(R):
        I = {n: i for i, n in enumerate(R.C)}; S = R.p.S; a = sorted([n for n in S if R.isdue(S[n])], key=lambda n: ((1, S[n]['dt']) if S[n]['dt'] is not None else (0, S[n]['dd']), I[n]) if BUG != 'mixed' else I[n]); return a
    def fresh(R): return [c.n for c in R.C.values() if c.n not in R.p.S and all(x in R.p.S and R.p.S[x]['n'] > R.p.S[x]['ag'] for x in c.needs)]
    def todo(R): return R.due(), R.fresh()[:int(R.op.get('--new', 5))]
def wait(s): return -(-s // 60)
def study(R):
    if R.op.get('--keys') is None: raise Fail('a terminal is needed')
    K = [l.split() for l in open(R.op['--keys'], encoding='utf-8') if l.strip()]; R.lock(); R.plan(); a, b = R.todo(); t0 = t = R.t; Q = a + b; total = len(Q); done = set(); ag = 0; i = 0; first = {n: f'due since {R.when(R.p.S[n])}' for n in a}
    if not Q: print('nothing to do'); return
    stop = False
    while i < len(Q) and not stop:
        c = R.C[Q[i]]; i += 1; print(f'-- {i} of {len(Q)}: {c.n}\n{c.ask}'); asked = t; turned = None
        while True:
            if not K: stop = True; break
            s, k = K.pop(0); t += int(s)
            if k == 'q': stop = True; break
            if k == 'space' and turned is None: turned = t - asked; print('> ' + c.say)
            elif turned is not None and k in ('1', '2', '3', '4')[:3 if STAGE >= 6 and BUG != 'easy' else 4]:
                x = ANS[int(k) - 1]; R.review(c.n, x, t, R.oraw, turned); done.add(c.n); s = R.p.S[c.n]; print(f'{x}, next {R.when(s)}'); tell(R)
                if k == '1': Q.append(c.n); ag += 1
                break
        print()
    s = t - t0; print(f'{len(done)} cards, {s // 60} min {s % 60} s, {ag} again')
def tell(R):
    if STAGE >= 9:
        I = {n: i for i, n in enumerate(R.C)}
        for n, d, w in sorted(R.p.moved, key=lambda x: I[x[0]]): print(f'{n}  {fday(d)}, it was {fday(w)}')
def sync(R):
    other = R.op['--with']; a, b = R.log, os.path.join(other, 'log.txt'); T = []
    for p, d in ((a, R.me.d), (b, other)): T.append(plines(open(p, encoding='utf-8', errors='replace').read() if os.path.exists(p) else '', p))
    A, B = ({r[6] for r in x} for x in T); al = {r[6]: r for x in T for r in x}; out = ''.join(r[6] + '\n' for r in sorted(al.values(), key=KEY if BUG != 'textorder' else lambda r: r[6]))
    if BUG == 'byname':
        seen = {}; 
        for r in T[0] + T[1]: seen.setdefault((r[2], r[3]), r)
        out = ''.join(r[6] + '\n' for r in sorted(seen.values(), key=KEY))
    for p in (a, b):
        if not os.path.exists(p) or open(p, encoding='utf-8', errors='replace').read() != out: open(p + '.new', 'w', encoding='utf-8', newline='').write(out); os.replace(p + '.new', p)
    W = set()
    for d in (R.me.d, other):
        p = os.path.join(d, 'where.txt')
        if os.path.exists(p): W |= {l.strip() for l in open(p, encoding='utf-8') if l.strip()}
    if W and BUG != 'nowhere':
        for d in (R.me.d, other): open(os.path.join(d, 'where.txt'), 'w', encoding='utf-8').write(''.join(l + '\n' for l in sorted(W, key=lambda l: (ptime(l.split()[0])[0], l))))
    print(f'{len(B - A)} new here, {len(A - B)} new there')
def paper(R):
    n = int(R.op['--nights']); p = R.plan(); S = p.S; I = {x: i for i, x in enumerate(R.C)}; N = {}
    for c, s in S.items():
        d = R.today if s['dt'] is not None else max(R.today, s['dd'])
        if d < R.today + n: N.setdefault(d, []).append(c)
    if not N: print('nothing to do'); return
    q, a, m = [], [], []; k = 0
    for d in sorted(N):
        q += [f'night {fday(d)}, began __:__', '']; a += [f'night {fday(d)}', '']; m.append(f'night {fday(d)}')
        for c in sorted(N[d], key=lambda c: ((1, S[c]['dt']) if S[c]['dt'] is not None else (0, S[c]['dd']), I[c])): k += 1; q.append(f'{k:3}. [ ]  {R.C[c].ask}'); a.append(f'{k:3}.  {R.C[c].say}'); m.append(f'{k} {c}')
        q.append(''); a.append('')
    for f, L in ((R.op['--out'], q), (R.op['--key'], a), (os.path.join(R.me.d, 'paper.txt'), m)): open(f, 'w', encoding='utf-8').write('\n'.join(L) + ('\n' if L[-1] else ''))
def enter(R, f):
    sh = {}; night = None
    for l in (R.me.text('paper.txt') or '').split('\n'):
        if l.startswith('night '): night = l[6:]
        elif l: sh[int(l.split()[0])] = (l.split()[1], night)
    nights = {v[1] for v in sh.values()}; cur = None; new_ = []; seen = set()
    for i, l in enumerate(open(f, encoding='utf-8').read().split('\n'), 1):
        w = l.split()
        def bad(x): raise Fail(f'{f}:{i}: {x}')
        if not w: continue
        if w[0] == 'night':
            if len(w) != 3 or w[1] not in nights or not re.fullmatch(r'([01]\d|2[0-3]):[0-5]\d', w[2]): bad('this night is not on the sheet')
            d = pday(w[1]); s = int(w[2][:2]) * 60 + int(w[2][3:]); loc = (d + (s < 240 and BUG != 'papernight')) * DAY + s * 60; o = R.me.off(loc - 23400); cur = (loc - o, o, w[1])
        elif len(w) != 2 or not w[0].isdigit() or w[1] not in ('a', 'h', 'g') or cur is None: bad('I do not understand this')
        elif int(w[0]) not in sh or sh[int(w[0])][1] != cur[2]: bad(f'there is no number {w[0]} in this night')
        elif w[0] in seen: bad(f'number {w[0]} twice')
        else: seen.add(w[0]); new_.append((sh[int(w[0])][0], {'a': 'again', 'h': 'hard', 'g': 'good'}[w[1]], cur[0], cur[1])); cur = (cur[0] + 10, *cur[1:])
    R.lock(); R.plan(); R.reviews(); have = {(r[0], r[4]) for r in R.all}; new_ = [x for x in new_ if (x[2], x[0]) not in have]; k = R.number(); R.add([f'{ftime(t, o)} {R.me.dev}-{k + i} {c} {a} 0' for i, (c, a, t, o) in enumerate(new_)]); print(f'{len(new_)} reviews, {sum(x[1] == "again" for x in new_)} again')
def compare(R):
    P = [x.strip() for x in R.op['--plans'].split(',')]; n = int(R.op['--days']); w = max(map(len, P)); L = R.reviews()
    for x in P:
        rule = R.mkrule(x); p = R.replay(L, rule); c = [0] * n
        for s in p.S.values():
            d = R.today if s['dt'] is not None else max(R.today, s['dd']); iv, h, ld = s['iv'], s['h'], s['ld']
            while d < R.today + n:
                c[d - R.today] += 1; h = hist(h, 1, max(0, d - ld)); ld = d; iv = grow(iv, 'good') if rule[0] == 'boxes' else rule[1].days(h, rule[2]); d += iv
        print(f'{x:{w}}  today {c[0]}  {n} days {sum(c)}  most on one day {max(c)}')
def why(R, c):
    if c not in R.C: raise Fail(f'there is no card {c}')
    R.p = R.replay()
    if c not in R.p.S: print(f'{c}  new'); return
    s = R.p.S[c]; print(f'{c}  due {R.when(s)}'); d = fday(s['ld'])
    if s['last'] == 'again': print(f'again on {d}'); return
    print(f'{s["last"]} on {d}, interval {s["iv"]}' + (f', that would be {fday(s["was"])}' if s['mv'] else ''))
    if s['mv']:
        b, dd = s['mv']; Q = [[c]]
        while Q[0][-1] != b:
            q = Q.pop(0); Q += [q + [x] for x in R.C[q[-1]].needs]
        print(f'again on {fday(dd)}: {b}\n' + ' needs '.join(Q[0]))
def main(a):
    if not a or a[0] in ('help', '--help'): print('recallrun answer|due|plan|study|day|sync|undo|fit|guess|compare|why|paper|enter ...'); return 0
    cmd = a[0]; op = {}; pos = []; i = 1
    while i < len(a):
        if a[i] == '--stats': op[a[i]] = 1
        elif a[i].startswith('--') and i + 1 < len(a): op[a[i]] = a[i + 1]; i += 1
        else: pos.append(a[i])
        i += 1
    need = dict(answer=1, due=1, plan=1, study=2, day=3, sync=5, undo=5, fit=7, guess=7, compare=8, why=9, paper=10, enter=10)
    if need.get(cmd, 99) > STAGE: raise Fail(f'I do not know {cmd}')
    R = Run(op); rc = 0
    if cmd == 'answer':
        c, x = pos
        if c not in R.C: raise Fail(f'there is no card {c}')
        if x not in ANS: raise Fail(f'there is no answer {x}')
        if x == 'easy' and STAGE >= 6 and BUG != 'easy': raise Fail('there is no easy any more')
        R.lock(); R.plan(); R.review(c, x, R.t, R.oraw, int(op.get('--took', 0))); print(f'{c}: {x}, next {R.when(R.p.S[c])}'); tell(R)
    elif cmd == 'due':
        R.plan(); a, b = R.todo(); print('\n'.join([f'{n}  due since {R.when(R.p.S[n])}' for n in a] + [f'{n}  new' for n in b]) or 'nothing to do')
    elif cmd == 'plan':
        R.plan()
        for n in R.C:
            if n in R.p.S: s = R.p.S[n]; print(f'{n}  interval {s["iv"]}  due {R.when(s)}  answers {s["n"]}  again {s["ag"]}')
    elif cmd == 'study': study(R)
    elif cmd == 'day':
        R.plan(); L = [r for r in R.reviews() if R.me.day(r[0], r[1]) == R.today]; left = wait(DAY - (R.t + R.o - 4 * H) % DAY); print(f'study day {fday(R.today)}, ends in {left // 60} h {left % 60} min\n{len(L)} answers, {sum(r[5] == "again" for r in L)} again\n{len(R.due())} due, {len(R.fresh())} new')
    elif cmd == 'sync': sync(R)
    elif cmd == 'undo':
        R.lock(); R.plan(); L = [r for r in R.reviews() if r[2] == R.me.dev and r[0] <= R.t]
        if not L: print('nothing to undo'); rc = 1
        else: r = max(L, key=KEY); s = ftime(R.t, R.o) if R.oraw is not None else (EP + timedelta(seconds=R.t)).strftime('%Y-%m-%dT%H:%M:%SZ'); R.add([f'{s} {R.me.dev}-{R.number()} undo {r[2]}-{r[3]}']); print(f'undone: {r[4]} {r[5]}')
    elif cmd == 'fit': m = fit(R.reviews(), R.me); open(os.path.join(R.me.d, 'model.txt'), 'w').write(' '.join(map(repr, [m.av, m.first, *m.w])) + '\n')
    elif cmd == 'guess':
        m = mload(R.me); L = {}
        for r in R.reviews(): L.setdefault(r[4], []).append((R.me.day(r[0], r[1]), int(r[5] != 'again')))
        for l in open(op['--ask'], encoding='utf-8'):
            if not l.strip(): continue
            ds, c = l.split(); D = pday(ds); h = (0, 0, 0, 0, 0); ld = None
            for d, ok in L.get(c, []):
                if d >= D and BUG != 'future': break
                h = hist(h, ok, max(0, d - ld) if ld is not None else 0); ld = d
            print(f'{ds} {c} {m.p(h, max(0, D - ld) if ld is not None else 0):.4f}')
    elif cmd == 'compare': compare(R)
    elif cmd == 'why': why(R, pos[0])
    elif cmd == 'paper': paper(R)
    elif cmd == 'enter': enter(R, pos[0])
    if '--stats' in op and STAGE >= 4: print(f'read {Me.read} bytes', file=sys.stderr)
    return rc
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    try: sys.exit(main(sys.argv[1:]))
    except Fail as e: print(e, file=sys.stderr); sys.exit(1)
