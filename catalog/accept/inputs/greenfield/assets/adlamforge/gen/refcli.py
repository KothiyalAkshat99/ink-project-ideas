"""Command line over penmodel.py, to run the hidden checks against the reference (never shipped)."""
import sys, os, re, json, hashlib
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import penmodel as K
a = sys.argv[1:]


def opt(n, d=None):
    if n in a: i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return v
    return d
def flag(n):
    if n in a: a.remove(n); return True
    return False


class Cache:
    def __init__(s, d): s.d = d; s.now = None; os.makedirs(d, exist_ok=True)
    def key(s, segs): return os.path.join(s.d, hashlib.sha256(repr(segs if K.BUG != 'stale' else s.now).encode()).hexdigest()[:32])
    def get(s, segs):
        try:
            h, t = open(s.key(segs)).read().split('\n', 1)
            if K.BUG != 'trust' and hashlib.sha256(t.encode()).hexdigest() != h: return None
            return [[tuple(q) for q in c] for c in json.loads(t)]
        except (OSError, ValueError): return [] if K.BUG == 'trust' and os.path.exists(s.key(segs)) else None
    def put(s, segs, c): t = json.dumps(c); open(s.key(segs), 'w').write(hashlib.sha256(t.encode()).hexdigest() + '\n' + t)


def load(folder, style=None):
    f, G, e = K.load_font(folder, style)
    if e and K.AS_OF < 9: raise e[0]
    return f, G, e


def say(e):
    for x in e: print(x, file=sys.stderr)


def sheet(F, text, size, wrap):
    o = []; y = 150 + size; L = []
    for l in text.replace('\r', '').rstrip('\n').split('\n'):
        if wrap:
            while F.shape(l)[1] * size / 1000 > 1800:
                c = [i for i, ch in enumerate(l) if ch == ' ' and F.shape(l[:i])[1] * size / 1000 <= 1800]
                if not c: c = [i for i, ch in enumerate(l) if ch == ' '][:1]
                if not c: break
                L.append(l[:c[-1]]); l = l[c[-1] + 1:]
        L.append(l)
    for l in L:
        if y > 2820: return None
        o += [K.svgpath(F.con[g], 1950 + x * size / 1000, y - dy * size / 1000, size / 1000) for g, x, dy in F.shape(l)[0] if F.con[g]]; y += 1.5 * size
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2100 2970" width="210mm" height="297mm">\n' + ''.join(f'<path d="{d}"/>\n' for d in o) + '</svg>\n'


def main():
    cmd = a.pop(0); out, style, form, cache, keys = opt('--out'), opt('--style'), opt('--form', 'isol'), opt('--cache'), opt('--keys'); size = float(opt('--size', 100)); wrap = flag('--wrap')
    if cmd == 'outline' and flag('--all'):
        d = opt('--out-dir'); f, G, e = K.load_font(a[0], style)
        if e: raise e[0]
        os.makedirs(d, exist_ok=True)
        for nm, g in G.items(): open(os.path.join(d, nm + '.svg'), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {g.advance or 1} 1000"><path d="{K.svgpath(K.outlined(g.segs("isol", f)), 0, 800)}"/></svg>\n')
        print(f'{len(G)} drawings'); return 0
    if cmd == 'outline':
        f, G, e = K.load_font(a[0], style); nm = a[1]; bad = [x for x in e if os.path.basename(x.path)[:-4] == nm]
        if bad or nm not in G: print(bad[0] if bad else f'no drawing {nm}', file=sys.stderr); return 2
        C = K.outlined(G[nm].segs(form, f)); w = G[nm].advance or 1
        open(out, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 1000"><path d="{K.svgpath(C, 0, 800)}"/></svg>\n'); return 0
    if cmd == 'build':
        if keys and K.AS_OF >= 4: print('--keys is gone: a text typed with it is nonsense in every other font. forge untype turns such a text into real Adlam', file=sys.stderr); return 2
        f, G, e = load(a[0], style); say(e); km = dict(l.split() for l in open(keys).read().splitlines() if l.strip()) if keys else None; F = K.Font(f, G, km, Cache(cache) if cache else None); b = F.bytes()
        open(out, 'wb').write(b); print('outlined: ' + ' '.join(sorted(set(F.done)))); return 3 if e else 0
    if cmd == 'family':
        ss = opt('--styles'); d = opt('--out-dir'); os.makedirs(d, exist_ok=True)
        for st in [None] + [os.path.join(ss, x) for x in sorted(os.listdir(ss)) if x.endswith('.txt')]:
            f, G, e = load(a[0], st); F = K.Font(f, G); n = re.sub(' ', '', f['family']) + '-' + re.sub(' ', '', f['style']) + '.ttf'; open(os.path.join(d, n), 'wb').write(F.bytes()); print(n)
        return 0
    if cmd == 'sheet':
        f, G, e = load(a[0], style); say(e); t = sheet(K.Font(f, G), open(a[1], encoding='utf-8-sig').read(), size, wrap)
        if t is None: print('more lines than fit on the page', file=sys.stderr); return 2
        open(out, 'w').write(t); return 0
    if cmd == 'list':
        f, G, e = load(a[0])
        for nm in sorted(G, key=lambda n: (G[n].char or 1 << 30, n)):
            g = G[nm]
            if g.pair: continue
            if g.mark: print(f'{nm} {g.char:X} mark {g.mark}'); continue
            fm = [x for x in K.FORMS if x == 'isol' or repr(g.segs(x, f)) != repr(g.segs('isol', f))]; print(f'{nm} {g.char:X} ' + ' '.join(fm + ['top'] * bool(g.top) + ['bottom'] * bool(g.bottom)))
        return 0
    if cmd == 'check':
        f, G, e = K.load_font(a[0]); n = sum(x.endswith('.pen') for d, _, fs in os.walk(a[0]) if os.path.basename(d) != 'parts' for x in fs)
        for x in sorted(e, key=lambda x: x.path): print(x)
        print(f'{n} drawings, {len(e)} broken'); return 3 if e else 0
    if cmd == 'missing':
        f, G, e = K.load_font(a[0]); h = {g.char for g in G.values()}; c = Counter(ord(x) for x in open(a[1], encoding='utf-8-sig').read() if not x.isspace()); print(''.join(f'{k:X} {v}\n' for k, v in sorted(c.items()) if k not in h), end=''); return 0
    if cmd == 'untype':
        f, G, e = K.load_font(opt('--drawings')); km = {k: G[v].char for k, v in (l.split() for l in open(keys).read().splitlines() if l.strip())}; t = open(a[0], encoding='utf-8-sig').read(); o = ''
        for l in t.split('\n'): o += (l if l.startswith('#') else ''.join(chr(km[c]) if c in km else c for c in l)) + '\n'
        open(out, 'w', encoding='utf-8').write(o[:-1]); return 0
    print('commands: outline build family sheet list check missing untype', file=sys.stderr); return 2


if __name__ == '__main__':
    try: sys.exit(main())
    except K.PenError as e: print(e, file=sys.stderr); sys.exit(2)
