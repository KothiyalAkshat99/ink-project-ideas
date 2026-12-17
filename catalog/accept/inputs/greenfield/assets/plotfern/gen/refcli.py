"""Command line over fernmodel.py, to run the hidden checks against the reference (never shipped)."""
import sys, os, math, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fernmodel as M
a = sys.argv[1:]


def opt(n, d=None):
    if n in a: i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return v
    return d


def flag(n):
    if n in a: a.remove(n); return True
    return False


def build(sk, do_plan=False, do_hide=True, only=None, do_once=False):
    st = M.finish(sk.st)
    if only: st = [q for q in st if q['part'] in only]
    if any(q['solid'] for q in st): st = M.hide(st)
    if do_once: st = M.once(st)
    return M.plan(st) if do_plan else sorted(st, key=lambda q: q['pen'])


class Port:
    n = 0
    def __init__(s): s.k = int(os.environ.get('FERN_STOP_AT', '0') or 0)
    def write(s, path, b):
        s.n += 1
        with open(path, 'ab') as f:
            if s.n == s.k: f.write(b[:len(b) // 2]); f.flush(); sys.stderr.write('power gone\n'); sys.exit(75)
            f.write(b)


def drawn(b):
    """(segments on paper, position reached) from what arrived at the port"""
    lines, cur = [], b''
    for x in b:
        if x == 24: cur = b''; lines.append(None)
        elif x == 10: lines.append(cur); cur = b''
        else: cur += bytes([x])
    return lines


def plot():
    job, port, back = opt('--job'), opt('--port'), int(opt('--back', '0')); P = Port(); sk = M.Sketch(a[0]); L = M.hpgl(build(sk, True), sk.paper); os.makedirs(job, exist_ok=True)
    plan = os.path.join(job, 'plan.hpgl')
    if os.path.exists(plan): L = open(plan).read().split('\n')[:-1]
    else:
        if os.path.exists(plan + '.new'): os.remove(plan + '.new')
        P.write(plan + '.new', ('\n'.join(L) + '\n').encode()); os.replace(plan + '.new', plan)
    got = open(port, 'rb').read() if os.path.exists(port) else b''
    # whole plan lines that arrived, in order, whatever was sent around them
    arrived = [x for x in drawn(got) if x is not None]; i = 0; pen = None; last = None
    want = [x.encode() for x in L]
    if M.BUG == 'journal': i = int(open(os.path.join(job, 'done')).read() or 0) if os.path.exists(os.path.join(job, 'done')) else 0
    else:
        for x in arrived:
            if i < len(want) and x == want[i]: i += 1
            elif x.startswith(b'back '): i = int(x[5:])
    if i >= len(L) and not back: print('plot finished'); return 0
    if back:
        k = 0; j = i
        while j > 0 and k < back:
            j -= 1
            if L[j].startswith('PU') and not L[j].startswith('PU;'): k += 1
        i = j
    if got:
        if M.BUG != 'nocancel': P.write(port, b'\x18')
        pn = next((L[j].split('SP')[1] for j in range(i - 1, -1, -1) if L[j].startswith('PU;SP')), None); pre = 'IN;' + (f'SP{pn}' if pn else '')
        if L[i].startswith('PD'): j = i - 1; xy = L[j].rstrip(';').split('PD')[1].split(',')[-2:]; pre += f'PU{xy[0]},{xy[1]};'
        P.write(port, (pre + '\n').encode())
    for j in range(i, len(L)):
        P.write(port, (L[j] + '\n').encode())
        if M.BUG == 'journal': open(os.path.join(job, 'done'), 'w').write(str(j + 1) if P.n % 4 == 0 else str(max(0, j - 1)))
    if '--stats' in sys.argv: print(f'stats: writes={P.n}', file=sys.stderr)
    print('plot finished'); return 0


class Studio:
    def __init__(s, path):
        s.path = path; sk = M.Sketch(path); s.paper = sk.paper; s.parts = []; s.undo, s.redo = [], []
        for n in list(dict.fromkeys(q['part'] for q in sk.st)): s.parts.append(dict(name=n or 'rest', src=n, st=[q for q in sk.st if q['part'] == n], ops=[], pen=None, seed=None))
    def get(s, n):
        for p in s.parts:
            if p['name'] == n: return p
        raise M.FernError(f'no part {n}')
    def tf(s, p, op):
        k, v = op
        if k == 'move': f = lambda x, y: (x + v[0], y + v[1])
        else: C, S = math.cos(v[0] * M.DEG), math.sin(v[0] * M.DEG); f = lambda x, y: (v[1] + C * (x - v[1]) - S * (y - v[2]), v[2] + S * (x - v[1]) + C * (y - v[2]))
        p['st'] = [dict(q, pts=[f(*xy) for xy in q['pts']]) for q in p['st']]
    def do(s, w):
        c = w[0]; s0 = copy.deepcopy(s.parts)
        if c in ('undo', 'redo'):
            A, B = (s.undo, s.redo) if c == 'undo' else (s.redo, s.undo)
            if not A: raise M.FernError(f'nothing to {c}')
            B.append(s.parts); s.parts = A.pop(); return
        if c == 'move': p = s.get(w[1]); o = ('move', (float(w[2]), float(w[3]))); p['ops'].append(o); s.tf(p, o)
        elif c == 'turn': p = s.get(w[1]); o = ('turn', tuple(map(float, w[2:5]))); p['ops'].append(o); s.tf(p, o)
        elif c == 'pen': p = s.get(w[1]); p['pen'] = int(w[2]); p['st'] = [dict(q, pen=p['pen']) for q in p['st']]
        elif c == 'reseed':
            p = s.get(w[1]); sk = M.Sketch(s.path, seeds={p['src']: int(w[2])}); p['st'] = [q for q in sk.st if q['part'] == p['src']]
            if p['pen'] is not None: p['st'] = [dict(q, pen=p['pen']) for q in p['st']]
            for o in p['ops']: s.tf(p, o)
        elif c == 'drop':
            p = s.get(w[1]); k = int(w[2])
            if not 1 <= k <= len(p['st']): raise M.FernError(f'{w[1]} has {len(p["st"])} strokes')
            del p['st'][k - 1]
        elif c == 'delete': s.parts.remove(s.get(w[1]))
        elif c == 'front': p = s.get(w[1]); s.parts.remove(p); s.parts.append(p)
        elif c == 'copy':
            p = s.get(w[1])
            if any(q['name'] == w[2] for q in s.parts): raise M.FernError(f'there is a {w[2]} already')
            s.parts.append(dict(copy.deepcopy(p), name=w[2]))
        else: raise M.FernError(f'{c}: no such command')
        if M.BUG != 'nosnap' or c not in ('reseed', 'front'): s.undo.append(s0)
        if M.BUG != 'keepredo': s.redo = []
    def save(s, f):
        class K: pass
        k = K(); k.st = [q for p in s.parts for q in p['st']]; open(f, 'w').write(M.svg(build(k), s.paper))


def main():
    cmd = a.pop(0)
    if cmd in ('draw', 'hpgl', 'parts', 'unfit', 'edition'):
        out, seed, only = opt('--out'), opt('--seed'), opt('--only'); pl, stats, on = flag('--plan'), flag('--stats'), flag('--once'); n = opt('--count'); seed = int(seed) if seed else None
        if cmd == 'unfit':
            M.AS_OF = 4; sk = M.Sketch(a[0]); dx, dy, k = sk.fitted; L = open(a[0], encoding='utf-8').read().splitlines(); fl = sk.fit[1]; head, body = [], []
            for i, l in enumerate(L, 1):
                if i == fl: continue
                (head if l.split()[:1] and l.split()[0] in ('paper', 'seed', 'shape') and not body else body).append(l)
            open(out, 'w').write('\n'.join(head + [f'at {dx!r}, {dy!r} {{ size {k!r} {{'] + ['  ' + l for l in body] + ['} }']) + '\n'); return 0
        if cmd == 'edition':
            os.makedirs(out, exist_ok=True); sk0 = M.Sketch(a[0], seed)
            for i in range(int(n)): sk = M.Sketch(a[0], sk0.seed + i); open(f'{out}/{i + 1:02d}.svg', 'w').write(M.svg(build(sk), sk.paper))
            return 0
        sk = M.Sketch(a[0], seed)
        if cmd == 'parts':
            st = M.finish(sk.st)
            for p in dict.fromkeys(q['part'] for q in st):
                S = [q for q in st if q['part'] == p]; L = sum(math.hypot(x1 - x0, y1 - y0) for q in S for (x0, y0), (x1, y1) in zip(q['pts'], q['pts'][1:])); print(f'{p or "rest"} pens={",".join(map(str, sorted({q["pen"] for q in S})))} strokes={len(S)} length={math.floor(L / 100 + .5) / 10:.1f}')
            return 0
        st = build(sk, pl, only=only and only.split(','), do_once=on)
        if stats: print(f'stats: strokes={len(st)} travel={M.travel(st):.2f} looked={M.LOOK[0]}', file=sys.stderr)
        open(out, 'w').write(M.svg(st, sk.paper) if cmd == 'draw' else '\n'.join(M.hpgl(M.clip(st, sk.paper), sk.paper)) + '\n'); return 0
    if cmd == 'plot': flag('--stats'); return plot()
    if cmd == 'studio':
        sc = opt('--script'); s = Studio(a[0]); rc = 0; D = opt('--out-dir', '.')
        for i, l in enumerate(open(sc, encoding='utf-8').read().splitlines(), 1):
            w = l.split('#')[0].split()
            if not w: continue
            try:
                if w[0] == 'save': s.save(os.path.join(D, w[1])); print(f'{i} saved {w[1]}')
                elif w[0] == 'list':
                    print(f'{i} ' + ' '.join(f'{p["name"]}:{len(p["st"])}' for p in s.parts))
                else: s.do(w); print(f'{i} ok')
            except M.FernError as e: print(f'{i} refused: {e}')
        return 0
    print('commands: draw hpgl parts unfit plot studio edition', file=sys.stderr); return 2


if __name__ == '__main__':
    try: sys.exit(main())
    except M.FernError as e: print(e, file=sys.stderr); sys.exit(2)
