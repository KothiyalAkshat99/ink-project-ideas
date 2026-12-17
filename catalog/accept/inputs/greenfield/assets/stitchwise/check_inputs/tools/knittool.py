"""Reads leaflets (English or Spanish, by the grammar in docs/leaflet/LEAFLET.md) and charts (docs/chart/CHART.md) back into the list of `sw knit`.
 text LEAFLET WORDS WORKLIST [en|es]   same | the first line that differs
 chart CHART WORDS WORKLIST A B   the chart of rows A to B read back as it is knitted, against the same rows of the list
WORDS: a CSV stitch,uses,makes,symbol,back,en,es"""
import sys, re, csv


def words(d): return d


def load(path): return {r['stitch']: dict(uses=int(r['uses']), makes=int(r['makes']), symbol=r['symbol'], back=r['back'], en=r['en'], es=r['es']) for r in csv.DictReader(open(path, encoding='utf-8'))}


def expand(t, d, en):
    out = []; i = 0; names = {e['en' if en else 'es']: n for n, e in d.items()}
    def seq(i, close):
        o = []
        while True:
            while i < len(t) and t[i] in ' ,': i += 1
            if i >= len(t):
                if close: raise ValueError('a [ is never closed')
                return o, i
            if t[i] == ']': return o, i + 1
            if t[i] == '[':
                b, i = seq(i + 1, True); m = re.compile(r'\s*(\d+) (times|veces)').match(t, i)
                if not m: raise ValueError('no times after ]')
                i = m.end(); o += b * int(m[1]); continue
            j = i
            while j < len(t) and t[j] not in ',]': j += 1
            w = t[i:j].strip(); i = j; m = re.fullmatch(r'(.*?) (\d+)', w) if en else re.fullmatch(r'(\d+) (.*)', w); nm, n = (w, 1) if not m else ((m[1], int(m[2])) if en else (m[2], int(m[1])))
            if nm not in names: raise ValueError(f'unknown stitch {nm!r}')
            o += [names[nm]] * n
    o, i = seq(0, False); return o


def leaflet(text, d):
    L = []
    for l in text.splitlines():
        l = l.strip()
        if not l: continue
        if (m := re.fullmatch(r'(?:Cast on (\d+) stitches|Montar (\d+) puntos)\.', l)): L.append(('cast', int(m[1] or m[2]))); n = int(m[1] or m[2])
        elif l in ('Bind off all stitches.', 'Cerrar todos los puntos.'): L.append(('off', n))
        elif (m := re.fullmatch(r'(Row|Vuelta) (\d+) \((right side|wrong side|derecho|revés)\): (.*)\. (\d+) (?:stitches|puntos)\.', l)):
            o = expand(m[4], d, m[1] == 'Row'); L.append(('row', int(m[2]), 'RS' if m[3] in ('right side', 'derecho') else 'WS', n, int(m[5]), o)); n = int(m[5])
        elif (m := re.fullmatch(r'(Rows|Vueltas) (\d+) (?:to|a) (\d+): (?:the same|igual)\.', l)):
            for k in range(int(m[2]), int(m[3]) + 1):
                q = L[-1]; L.append(('row', k, q[2], n, q[4], q[5]))
        elif (m := re.fullmatch(r'(?:Rows|Vueltas) (\d+) (?:to|a) (\d+): (?:repeat rows|repetir vueltas) (\d+) (?:to|a) (\d+)\.', l)):
            a, b, c, e = map(int, m.groups()); p = e - c + 1
            if e != a - 1 or p < 1 or (b - a + 1) % p: raise ValueError(f'rows {a} to {b} cannot repeat rows {c} to {e}')
            for k in range(a, b + 1): q = L[-p]; L.append(('row', k, q[2], q[3], q[4], q[5]))
            n = L[-1][4]
        else: raise ValueError('cannot read: ' + l[:60])
    return L


def one(n, c): return n if c == 1 else (f'{n}x{c}' if n[-1].isdigit() else f'{n}{c}')


def worklist(L):
    o = []
    for x in L:
        if x[0] == 'cast': o.append(f'cast on {x[1]}')
        elif x[0] == 'off': o.append(f'bind off {x[1]}')
        else:
            r = []
            for s in x[5]:
                if r and r[-1][0] == s: r[-1][1] += 1
                else: r.append([s, 1])
            o.append(f'row {x[1]} {x[2]} {x[3]} -> {x[4]}: ' + ' '.join(one(*q) for q in r))
    return '\n'.join(o) + '\n'


def diff(got, want):
    g, w = got.strip().splitlines(), want.strip().splitlines()
    for i in range(max(len(g), len(w))):
        a, b = (g[i] if i < len(g) else '(nothing)'), (w[i] if i < len(w) else '(nothing)')
        if a != b: return f'differs: {a[:80]} / should be {b[:80]}'
    return 'same'


def main(a):
    d = load(a[2]); want = open(a[3], encoding='utf-8').read(); t = open(a[1], encoding='utf-8').read()
    if a[0] == 'text' and len(a) > 4 and not t.lstrip().startswith('Cast on' if a[4] == 'en' else 'Montar'): print('not in ' + a[4]); return
    if a[0] == 'text': print(diff(worklist(leaflet(t, d)), want)); return
    if a[0] == 'size': print('ok' if len(t) <= int(a[4]) else f'{len(t)} characters'); return
    lo, hi = int(a[4]), int(a[5]); sym = sorted(((e['symbol'], n) for n, e in d.items()), key=lambda x: -len(x[0])); rows = {}
    for l in t.split('\n\n')[0].splitlines():
        m = re.match(r'^ *(\d+) ( *)(\S+)$', l); ws = bool(m) and not re.match(r'^ {5}', l)
        if ws: n, s = int(m[1]), m[3]
        else: m = re.match(r'^ {5} *(\S+) (\d+)$', l); n, s = int(m[2]), m[1]
        o = []; i = 0
        while i < len(s):
            h = next(((y, nm) for y, nm in sym if s.startswith(y, i)), None)
            if not h: raise ValueError(f'unknown symbol {s[i]}')
            o.append(h[1]); i += len(h[0])
        rows[n] = ('WS', [d[x]['back'] for x in o]) if ws else ('RS', o[::-1])
    got = []
    for n in range(lo, hi + 1):
        side, o = rows[n]; a_, b_ = sum(d[x]['uses'] for x in o), sum(d[x]['makes'] for x in o); got.append(('row', n, side, a_, b_, o))
    print(diff(worklist(got), '\n'.join(l for l in want.splitlines() if l.startswith('row') and lo <= int(l.split()[1]) <= hi)))


if __name__ == '__main__':
    try: main(sys.argv[1:])
    except (ValueError, OSError, KeyError, IndexError, AttributeError, TypeError) as e: print('cannot read:', e)
