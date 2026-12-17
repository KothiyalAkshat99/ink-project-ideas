#!/usr/bin/env python3
"""dapurku reference model (all ten sessions). Judges specs, never ships to a project.
REF_ASOF=n: behaviour as of session n (default 10). REF_WRONG=name: one deliberate mistake."""
import os, re, sys, math, shutil
from datetime import date, timedelta
from fractions import Fraction as F
ASOF = int(os.environ.get('REF_ASOF', '10')); WRONG = os.environ.get('REF_WRONG', '')
HARI = ['senin', 'selasa', 'rabu', 'kamis', 'jumat', 'sabtu', 'minggu']
FIX = {'kg': ('g', 1000), 'ons': ('g', 100), 'g': ('g', 1), 'liter': ('ml', 1000), 'gelas': ('ml', 250), 'sdm': ('ml', 15), 'sdt': ('ml', 5), 'ml': ('ml', 1)}


class Stop(Exception): pass


def num(t):
    m = re.fullmatch(r'(?:(\d+) )?(\d+)/(\d+)', t)
    if m and int(m[3]): return int(m[1] or 0) + F(int(m[2]), int(m[3]))
    if re.fullmatch(r'\d+(,\d+)?', t): return F(t.replace(',', '.'))
    raise Stop(f'bukan angka: {t}')


def amt(t):
    m = re.fullmatch(r'(.+) (\S+)', t)
    if not m: raise Stop(f'tidak mengerti: {t}')
    a = num(m[1]); return (F(round(float(a), 2)).limit_denominator(1000) if WRONG == 'float' else a), m[2]


def frac(x):
    w, r = divmod(x, 1); return str(w) if not r else (f'{w} ' if w else '') + str(r)


def rows(p):
    if not os.path.exists(p): return []
    return [(n, l.split('#!')[0].strip()) for n, l in enumerate(open(p, encoding='utf-8').read().split('\n'), 1) if l.strip() and not l.lstrip().startswith('#')]


def where(p, n, f):
    try: return f()
    except Stop as e: raise Stop(f'{os.path.basename(p)} line {n}: {e}')


class Home:
    def __init__(s, d, base=None):
        s.d = d; s.item = {}; s.units = {}; s.rec = {}; s.price = {}; s.stall = {}; s.stalls = []; s.fixed = {}; s.rules = []; s.bad = []
        if not os.path.isdir(d): raise Stop(f'tidak ada folder {d}')
        if ASOF >= 10 and base is None and os.path.exists(d + '/dasar.txt'): base = os.path.normpath(os.path.join(d, rows(d + '/dasar.txt')[0][1]))
        for q in ([base] if base else []) + [d]: s.load(q)
        s.log = s.read_log()

    def load(s, d):
        for n, l in rows(d + '/bahan.txt'):
            p = [x.strip() for x in l.split('|')]
            if ASOF >= 10 and p[0].startswith('hapus '): s.item.pop(p[0][6:], None); continue
            m = re.fullmatch(r'tahan (\d+) hari', p[2]) if len(p) == 3 else None
            if not m: raise Stop(f'bahan.txt line {n}: tidak mengerti: {l}')
            s.item[p[0]] = (p[1], int(m[1]))
        if ASOF >= 3:
            for n, l in rows(d + '/satuan.txt'):
                m = re.fullmatch(r'(\S+): 1 (\S+) = (.+) (\S+)', l)
                if not m: raise Stop(f'satuan.txt line {n}: tidak mengerti: {l}')
                s.units.setdefault(m[1], {}); s.units[m[1]].pop(m[2], None); s.units[m[1]][m[2]] = (num(m[3]), m[4])
        if ASOF >= 4:
            for n, l in rows(d + '/lapak.txt'):
                a, b, c = [x.strip() for x in l.split('|')]; s.stall[a] = (b, amt(c)); b in s.stalls or s.stalls.append(b)
        if ASOF >= 5:
            for n, l in rows(d + '/harga.txt'): a, p, u = l.split(); s.price[a] = (F(int(p.replace('.', ''))), u)
            for n, l in rows(d + '/minggu.txt'): a, b = l.split(); s.fixed[a] = b
        if ASOF >= 9: s.rules += [l for _, l in rows(d + '/aturan.txt')]
        if os.path.isdir(d + '/resep'):
            for f in sorted(os.listdir(d + '/resep')):
                r = rows(f'{d}/resep/{f}'); nm = f[:-4]
                if ASOF >= 10 and r and r[0][1] == 'hapus': s.rec.pop(nm, None); continue
                m = re.fullmatch(r'untuk (\d+)( cepat)?', r[0][1]) if r else None
                if not m: raise Stop(f'{f} line 1: tidak mengerti')
                s.rec[nm] = (int(m[1]), [(l.split(' ', 1)[0], *where(f, n, lambda: amt(l.split(' ', 1)[1]))) for n, l in r[1:]], bool(m[2]))

    # ---- units (docs/UNITS.md)
    def ratio(s, it, u, h):
        """how many h make one u, or None"""
        if u == h: return F(1)
        if ASOF < 3: return None
        e = [(x, k, v) for x, (k, v) in s.units.get(it, {}).items()] + [(x, F(k), v) for x, (v, k) in FIX.items() if x != v]
        seen = {u: F(1)}; todo = [u]
        while todo:
            q = todo.pop(0)
            for x, k, v in e:
                for a, b, f in ((x, v, k), (v, x, 1 / k if k else 0)):
                    if a == q and b not in seen: seen[b] = seen[q] * f; todo.append(b)
        return seen.get(h)

    def home(s, it, a, u):
        if it not in s.item: raise Stop(f'tidak kenal {it}')
        h = s.item[it][0]; k = s.ratio(it, u, h)
        if k is None: raise Stop(f'{it}: {u} bukan {h}')
        v = a * k; return F(round(float(v), 2)).limit_denominator(1000) if WRONG == 'float' else v

    def say(s, it, a):
        h = s.item[it][0]
        if ASOF >= 3 and a.denominator > 4:
            for u in [*s.units.get(it, {}), 'g', 'ml']:
                k = s.ratio(it, h, u)
                if k is not None and (a * k).denominator <= 4: return f'{frac(a * k)} {u}'
        return f'{frac(a)} {h}'

    # ---- log
    def parse(s, l):
        m = re.fullmatch(r'(\d{4}-\d\d-\d\d)(?: (\d\d:\d\d))? (\S+) (.+?)(?: @(\S+)-(\d+))?', l)
        if not m: raise Stop(f'tidak mengerti: {l}')
        try: d = date.fromisoformat(m[1])
        except ValueError: raise Stop(f'tidak mengerti: {l}')
        if (m[2] or m[5]) and ASOF < 7: raise Stop(f'tidak mengerti: {l}')
        if m[2] and not m[2] < '24:00': raise Stop(f'tidak mengerti: {l}')
        v, rest = m[3], m[4]
        if v in ('beli', 'pakai', 'buang') or v == 'sisa' and ASOF >= 3:
            p = rest.split(' ', 1)
            if len(p) < 2: raise Stop(f'tidak mengerti: {l}')
            a = amt(p[1]); x = (p[0], s.home(p[0], *a))
        elif v == 'nilai' and ASOF >= 2:
            q = re.fullmatch(r'(\S+) ([1-5]) oleh (\S+)', rest)
            if not q: raise Stop(f'tidak mengerti: {l}')
            x = (q[1], int(q[2]), q[3])
        elif v in ('tidak-mau', 'mau-lagi') and ASOF >= 6:
            q = rest.split()
            if len(q) != 2: raise Stop(f'tidak mengerti: {l}')
            x = tuple(q)
        elif v == 'geser' and ASOF >= 8:
            q = re.fullmatch(r'(\S+) (\d+) sampai (\d+) (-?\d+) hari', rest)
            if not q: raise Stop(f'tidak mengerti: {l}')
            x = (q[1], int(q[2]), int(q[3]), int(q[4]))
        else: raise Stop(f'tidak mengerti: {l}')
        return [d, m[2] or '00:00', v, x, (m[5], int(m[6])) if m[5] else None, l]

    def read_log(s):
        o = []; old = 0; seen = set(); p = s.d + '/catatan.txt'; raw = open(p, 'rb').read().decode('utf-8', 'replace') if os.path.exists(p) else ''
        for n, l in enumerate(raw.split('\n'), 1):
            l = l.rstrip('\r') if ASOF >= 8 else l
            if not l.strip() or l.startswith('#'): continue
            try: e = s.parse(l.strip())
            except Stop as x:
                if ASOF < 8: raise Stop(f'catatan.txt line {n}: {x}')
                s.bad.append((n, l.strip())); continue
            if not e[4]: old += 1; e[4] = ('', old)
            elif l.strip() in seen and WRONG != 'dup': continue
            seen.add(l.strip()); o.append(e)
        if ASOF >= 8:
            for g in [e for e in o if e[2] == 'geser']:
                for e in o:
                    if e[4][0] == g[3][0] and g[3][1] <= e[4][1] <= g[3][2] and e[2] != 'geser': e[0] += timedelta(g[3][3])
        if ASOF >= 7 and WRONG != 'arrival': o.sort(key=lambda e: (e[0], e[1], e[4][0], e[4][1], e[5]))
        else: o.sort(key=lambda e: e[0]) if WRONG != 'arrival' else None
        return o

    def stock(s, day, upto=None):
        """batches [last good day, bought, seq, item, amount], shortages, thrown"""
        b = []; short = []; thrown = []; k = 0
        for e in s.log:
            if e[0] > day: continue
            k += 1; d, _, v, x = e[:4]
            if v == 'beli' and x[1]: b.append([d + timedelta(s.item[x[0]][1]), d, k, x[0], x[1]])
            elif v in ('pakai', 'buang'):
                need = x[1]; mine = sorted(q for q in b if q[3] == x[0] and (v == 'buang' or q[0] >= d))
                for q in mine:
                    t = min(q[4], need); q[4] -= t; need -= t
                if need: short.append((d, x[0], need))
                if v == 'buang' and x[1] - need: thrown.append((d, x[0], x[1] - need))
            elif v == 'sisa':
                mine = sorted((q for q in b if q[3] == x[0] and q[4]), reverse=True); left = x[1]
                have = sum((q[4] for q in mine), F(0))
                if left > have:
                    if mine: mine[0][4] += left - have
                    else: b.append([d + timedelta(s.item[x[0]][1]), d, k, x[0], left])
                else:
                    for q in mine: t = min(q[4], left); q[4] = t; left -= t
            b = [q for q in b if q[4]]
        return sorted(b, key=lambda q: (q[0], q[3], q[2])), short, thrown

    def good(s, day):
        g = {}
        for q in s.stock(day)[0]:
            if q[0] >= day: g.setdefault(q[3], []).append((q[0], q[4]))
        return g

    def need(s, r, eat=None):
        n, l, _ = s.rec[r]; o = {}
        for it, a, u in l: o[it] = o.get(it, 0) + s.home(it, a, u) * F(eat or n, n)
        return o

    def refuses(s):
        o = {}
        for e in s.log:
            if e[2] == 'nilai' and ASOF >= 6:
                (o.setdefault(e[3][0], set()).add if e[3][1] == 1 else o.setdefault(e[3][0], set()).discard)(e[3][2])
            if e[2] == 'tidak-mau': o.setdefault(e[3][1], set()).add(e[3][0])
            if e[2] == 'mau-lagi': o.setdefault(e[3][1], set()).discard(e[3][0])
        return o

    def append(s, day, lines):
        p = s.d + '/catatan.txt'; t = open(p, encoding='utf-8').read() if os.path.exists(p) else ''; hp = rows(s.d + '/hp.txt') if ASOF >= 7 else []
        if t and not t.endswith('\n'): t += '\n'
        n = max([int(m[1]) for m in re.finditer(rf'@{re.escape(hp[0][1])}-(\d+)\b', t)] or [0]) if hp else 0
        for l in lines:
            n += 1; t += f'{day} {l}' + (f' @{hp[0][1]}-{n}' if hp else '') + '\n'
        open(p, 'w', encoding='utf-8').write(t)


# ---- the week (docs/WEEK.md, docs/RULES.md)
def rupiah(x): return f'{math.floor(x + F(1, 2)):,}'.replace(',', '.')


def contains(h):
    c = {}
    for l in h.rules:
        m = re.fullmatch(r'(\S+) berisi (\S+)', l)
        if m: c.setdefault(m[1], set()).add(m[2])
    def all_(x, seen):
        if x in seen: return seen
        seen.add(x)
        if WRONG != 'shallow' or len(seen) == 1:
            for y in c.get(x, ()): all_(y, seen)
        return seen
    return lambda x: all_(x, set())


def slots(h, start):
    """[(day, meal, allowed dishes)]; meal '' outside the fasting month"""
    o = []; inside = contains(h)
    for k in range(7):
        d = start + timedelta(k); meals = ['']; ban = set()
        for l in h.rules:
            q = l.split()
            if q[0] == 'puasa' and q[1] <= str(d) <= q[3]: meals = ['sahur', 'buka']
            if q[0] == 'alergi': ban.add(q[2])
            if q[0] == 'tamu' and q[1] == str(d) and len(q) > 3: ban |= set(q[4:])
        ok = [r for r in sorted(h.rec) if not any(inside(it) & ban for it, _, _ in h.rec[r][1])]; fx = h.fixed.get(HARI[d.weekday()])
        for m in meals:
            if fx == 'libur' and m != 'sahur': continue
            a = [r for r in ok if m != 'sahur' or h.rec[r][2]]
            o.append((d, m, [r for r in a if r == fx] if fx and fx != 'libur' and m != 'sahur' else a))
    return o


def plan(h, start):
    sl = slots(h, start); g = h.good(start); end = start + timedelta(6); count = 0; pr = {}
    for it in g:
        if it in h.price: p, u = h.price[it]; pr[it] = p / h.home(it, F(1), u)
    items = [it for it in sorted(g) if it in pr and any(q[0] <= end for q in g[it])]
    use = {r: [h.need(r).get(it, F(0)) for it in items] for r in h.rec}; n = len(sl)
    fx = {a[0] for _, _, a in sl if len(a) == 1}
    # lower bound for one ingredient: give it, on every evening left, the dishes that use most of it
    best = [None, None]
    order = {}
    def spoil(st, d0, d1):          # what goes off in the night after d0 .. before d1
        w = F(0); o = []
        for it, l in zip(items, st):
            k = []
            for u, a in l:
                if u < d1 and u <= end: w += a * pr[it]
                else: k.append((u, a))
            o.append(tuple(k))
        return w, tuple(o)
    def eat(st, r):
        o = []
        for j, l in enumerate(st):
            need = use[r][j]
            if not need: o.append(l); continue
            k = []
            for u, a in l:
                t = min(a, need); need -= t
                if a - t: k.append((u, a - t))
            o.append(tuple(k))
        return tuple(o)
    def low(st, i, used):
        w = F(0)
        for j, l in enumerate(st):
            if not l: continue
            tot = F(0); must = F(0)
            for u, a in l:
                if u > end: continue
                must += a; m = [q for q in range(i, n) if sl[q][0] <= u]
                top = sorted((use[r][j] for r in h.rec if r not in used), reverse=True)[:len(m)]
                tot = max(tot, must - sum(top, F(0)))
            w += max(tot, F(0)) * pr[items[j]]
        return w
    seen = {}
    def go(i, st, w, chosen):
        nonlocal count
        if i == n:
            w2, _ = spoil(st, None, end + timedelta(1)); w += w2
            if best[0] is None or w < best[0]: best[0], best[1] = w, list(chosen)
            return
        w2, st = spoil(st, None, sl[i][0]); w += w2; used = set(chosen)
        key = (i, st, frozenset(used) if hard or len(used) < n - 1 else ()); 
        if WRONG != 'brute':
            if key in seen and seen[key] <= w: return
            seen[key] = w
            if best[0] is not None and w + low(st, i, used) >= best[0]: return
        c = [r for r in sl[i][2] if r not in used and not (r in fx and len(sl[i][2]) > 1)]; now = sorted(c, key=lambda r: (-sum((min(sum((a for _, a in l), F(0)), use[r][j]) * pr[items[j]] / (1 + (min(u for u, _ in l) - sl[i][0]).days) for j, l in enumerate(st) if l), F(0)), r))
        if WRONG == 'greedy': now = now[:1]
        zero = False
        for r in now:
            if WRONG == 'brute' and count > 3000000: return
            if not any(use[r][j] and l for j, l in enumerate(st)):      # dishes that use nothing of what is here: a few names are as good as all
                free = r
                if zero and not hard: continue
                zero = True
            count += 1; chosen.append(r); go(i + 1, eat(st, r), w, chosen); chosen.pop()
            if best[0] == 0 and WRONG != 'brute': return
    hard = any(len(a) < len(h.rec) for _, _, a in sl)
    if hard and not match(sl): return sl, None, None, count, g, items, pr
    st0 = tuple(tuple(g[it]) for it in items); go(0, st0, F(0), [])
    if best[1] is None: return sl, None, None, count, g, items, pr
    # what exactly goes off with the best plan
    st = st0; lost = {}
    def drop(st, d1):
        o = []
        for it, l in zip(items, st):
            for u, a in l:
                if u < d1: lost[it] = lost.get(it, 0) + a
            o.append(tuple(x for x in l if x[0] >= d1))
        return tuple(o)
    for (d, _, _), r in zip(sl, best[1]): st = eat(drop(st, d), r)
    drop(st, end + timedelta(1)); return sl, best[1], best[0], count, g, lost, pr


def match(sl):
    own = {}
    def put(i, seen):
        for r in sl[i][2]:
            if r in seen: continue
            seen.add(r)
            if r not in own or put(own[r], seen): own[r] = i; return True
        return False
    return all(put(i, set()) for i in range(len(sl)))


def main(a):
    if not a or a[0] == '--help': return ['dapurku isi|bisa|hampir|masak|beli|pakai|buang|terbuang|ukur|belanja|minggu|gabung|periksa DAPUR ...']
    opt = {}; pos = []; it = iter(a)
    for x in it:
        if x.startswith('--'): opt[x[2:]] = True if x in ('--stats', '--sms') else next(it, '')
        else: pos.append(x)
    c, d, *r = pos; day = date.fromisoformat(opt['hari']) if 'hari' in opt else date(2026, 12, 16); out = []
    if c == 'nilai' and ASOF >= 6: raise Stop('nilai sudah tidak ada; tidak-mau ORANG MASAKAN (docs/EATING.md)')
    h = Home(d); words = ' '.join(r)
    if c == 'isi':
        b, sh, _ = h.stock(day)
        for u, _, _, it, q in b: out.append(f'{it}  {h.say(it, q)}  sampai {u}' + ('  LEWAT' if u < day else ''))
        for u, it, q in sh: out.append(f'kurang  {u}  {it}  {h.say(it, q)}')
        if h.bad: print(f'{len(h.bad)} baris rusak, lihat: dapurku periksa', file=sys.stderr)
        return out or ['kosong']
    if c in ('beli', 'pakai', 'buang', 'sisa'):
        e = h.parse(f'{day} {c} {words}'); it, q = e[3]
        if c in ('pakai', 'buang'):
            have = sum((x[4] for x in h.stock(day)[0] if x[3] == it and (c == 'buang' or x[0] >= day)), F(0))
            if have < q: raise Stop(f'{it}: ada {h.say(it, have)}, kurang {h.say(it, q - have)}')
        h.append(day, [f'{c} {words}']); return [f'{c} {it}  {h.say(it, q)}']
    if c == 'terbuang':
        t = {}
        for d_, it, q in h.stock(date(9999, 1, 1))[2]:
            if str(d_).startswith(r[0]): t[it] = t.get(it, 0) + q
        return [f'{it}  {h.say(it, t[it])}' for it in sorted(t)] or ['tidak ada']
    if c == 'ukur':
        q = re.fullmatch(r'(.+) (\S+) (\S+) (\S+)', words); n, u, it, v = num(q[1]), q[2], q[3], q[4]; x, y = h.home(it, n, u), h.home(it, F(1), v)
        return [f'{q[1]} {u} {it} = {frac(x / y)} {v}']
    if c in ('bisa', 'hampir'):
        g = h.good(day); rf = h.refuses(); eat = [x for x in opt.get('makan', '').split(',') if x]; unit = []
        marks = {}
        for e in h.log:
            if e[2] == 'nilai': marks.setdefault(e[3][0], {})[e[3][2]] = e[3][1]
        for n in h.rec:
            if set(eat) & rf.get(n, set()): continue
            try: need = h.need(n)
            except Stop as x: unit.append(f'satuan?  {n}  {x}'); continue
            miss = {i: q - sum((y for _, y in g.get(i, [])), F(0)) for i, q in need.items()}; miss = {i: q for i, q in miss.items() if q > 0}
            if c == 'bisa' and not miss:
                u, i = min((g[i][0][0], i) for i in need); t = f'{n}  {i} sampai {u}'
                if ASOF < 6 and n in marks: v = F(sum(marks[n].values()), len(marks[n])); t += f'  nilai {math.floor(v * 10 + F(1, 2)) // 10},{math.floor(v * 10 + F(1, 2)) % 10}'
                if rf.get(n): t += f'  ({", ".join(sorted(rf[n]))} tidak mau)'
                out.append((u, n, t))
            if c == 'hampir' and len(miss) == 1: i, q = next(iter(miss.items())); out.append((date(1, 1, 1), n, f'{n}  tinggal {i} {h.say(i, q)}'))
        return [x[2] for x in sorted(out)] + unit or ['tidak ada']
    if c == 'masak':
        n = r[0]
        if n not in h.rec: raise Stop(f'tidak kenal {n}')
        e = int(opt.get('untuk', h.rec[n][0])); need = h.need(n, e); g = h.good(day); miss = []
        for i, q in need.items():
            k = q - sum((y for _, y in g.get(i, [])), F(0))
            if k > 0: miss.append(f'{i} {h.say(i, k)}')
        if miss: raise Stop('kurang ' + ', '.join(miss))
        h.append(day, [f'pakai {i} {h.say(i, q)}' for i, q in need.items()]); return [f'{i}  {h.say(i, q)}' for i, q in need.items()]
    if c == 'nilai':
        h.parse(f'{day} nilai {words}'); h.append(day, ['nilai ' + words]); return ['nilai ' + words]
    if c in ('tidak-mau', 'mau-lagi'):
        h.parse(f'{day} {c} {words}'); h.append(day, [f'{c} {words}']); return [f'{c} {words}']
    if c == 'belanja':
        g = h.good(day); t = {}
        for x in opt['masak'].split(','):
            n, _, e = x.partition(':')
            if n not in h.rec: raise Stop(f'tidak kenal {n}')
            for i, q in h.need(n, int(e) if e else None).items(): t[i] = t.get(i, 0) + q
        buy = {i: q - sum((y for _, y in g.get(i, [])), F(0)) for i, q in t.items()}; buy = {i: q for i, q in buy.items() if q > 0}
        if not h.stall: return [f'{i}  {h.say(i, buy[i])}' for i in sorted(buy)] or ['tidak ada']
        for i in buy:
            if i in h.stall: p = h.home(i, *h.stall[i][1]); buy[i] = math.ceil(buy[i] / p) * p
        gr = [(s, [i for i in sorted(buy) if h.stall.get(i, ('lain',))[0] == s]) for s in h.stalls + ['lain']]
        if opt.get('sms'):
            parts = [f'{i} {h.say(i, buy[i])}' for _, l in gr for i in l]; msg = []
            for p in parts:
                if msg and len(msg[-1]) + 2 + len(p) <= 150: msg[-1] += ', ' + p
                else: msg.append(p)
            return [f'{k}/{len(msg)} {m}' for k, m in enumerate(msg, 1)]
        for s, l in gr:
            if l: out += [s.upper()] + [f'  [ ] {i}  {h.say(i, buy[i])}' for i in l]
        return out or ['tidak ada']
    if c == 'minggu':
        st = date.fromisoformat(opt['dari']); sl, best, w, cnt, g, lost, pr = plan(h, st)
        if opt.get('stats'): print(f'dishes tried: {cnt}', file=sys.stderr)
        if best is None:
            print('\n'.join(['tidak bisa'] + [f'{x} {m}'.strip() + ': tidak ada masakan yang boleh' for x, m, a_ in sl if not a_])); raise SystemExit(1)
        for (x, m, _), b in zip(sl, best): out.append(f'{HARI[x.weekday()]} {x}' + (f' {m}' if m else '') + f'  {b}')
        out.append(f'terbuang: Rp {rupiah(w)}' + (' (' + ', '.join(f'{i} {h.say(i, lost[i])}' for i in sorted(lost)) + ')' if lost else '')); return out
    if c == 'gabung':
        o = Home(r[0]); p = h.d + '/catatan.txt'; mine = open(p, encoding='utf-8').read(); t = mine if mine.endswith('\n') or not mine else mine + '\n'; have = {l.strip() for l in t.split('\n')}; n = 0
        for l in open(o.d + '/catatan.txt', encoding='utf-8').read().split('\n'):
            l = l.strip()
            if re.search(r' @\S+-\d+$', l) and (l not in have or WRONG == 'dup'):
                try: h.parse(l)
                except Stop: continue
                t += l + '\n'; have.add(l); n += 1
        open(p, 'w', encoding='utf-8').write(t); return [f'{n} baris baru']
    if c == 'dobel':
        t = {}
        for e in h.log:
            if e[2] == 'beli' and e[4][0]: t.setdefault((e[0], e[3][0]), {}).setdefault(e[4][0], []).append(e[3][1])
        return [f'{k[0]}  {k[1]}  ' + ', '.join(f'{q} {h.say(k[1], sum(v[q], F(0)))}' for q in sorted(v)) for k, v in sorted(t.items()) if len(v) > 1] or ['tidak ada']
    if c == 'periksa':
        out = [f'baris {n}: {l}' for n, l in h.bad]; ids = {}
        for e in h.log:
            if e[4][0]: ids.setdefault(e[4], []).append(e)
        out += [f'nomor dua kali: {k[0]}-{k[1]}' for k in sorted(ids) if len(ids[k]) > 1]
        out += [f'tanggal aneh: {e[4][0]}-{e[4][1]}  {e[0]}' for e in sorted(h.log, key=lambda e: e[4]) if e[0] < date(2026, 1, 1) and e[2] != 'geser']
        return out or ['beres']
    if c == 'geser':
        h.parse(f'{day} geser {words}'); h.append(day, ['geser ' + words]); return ['geser ' + words]
    if c == 'beda':
        b = os.path.normpath(os.path.join(d, rows(d + '/dasar.txt')[0][1])); B = Home(b)
        for i in sorted(set(B.item) | set(h.item)):
            x, y = B.item.get(i), h.item.get(i)
            if x != y: out.append(f'bahan {i}: ' + (f'{x[0]}, tahan {x[1]} hari' if x else 'tidak ada') + ' -> ' + (f'{y[0]}, tahan {y[1]} hari' if y else 'tidak ada'))
        for i in sorted(set(B.units) | set(h.units)):
            for u in sorted(set(B.units.get(i, {})) | set(h.units.get(i, {}))):
                x, y = B.units.get(i, {}).get(u), h.units.get(i, {}).get(u); f = lambda z: f'{frac(z[0])} {z[1]}' if z else 'tidak ada'
                if x != y: out.append(f'satuan {i} 1 {u}: {f(x)} -> {f(y)}')
        for i in sorted(set(B.rec) | set(h.rec)):
            if B.rec.get(i) != h.rec.get(i): out.append(f'resep {i}: ' + ('baru' if i not in B.rec else 'dihapus' if i not in h.rec else 'lain'))
        return out or ['sama']
    raise Stop(f'tidak mengerti: {c}')


if __name__ == '__main__':
    try: sys.stdout.write('\n'.join(main(sys.argv[1:])) + '\n')
    except Stop as e: print(f'dapurku: {e}', file=sys.stderr); sys.exit(1)
