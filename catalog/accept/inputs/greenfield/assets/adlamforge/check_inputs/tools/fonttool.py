"""Reads SVG paths and TrueType fonts on its own (standard library), tests fonts for mistakes, shapes Adlam text with the font's own tables and asks points for ink.
 svg FILE POINTS ink|single            points of the list that are wrong; single: also every inked point must be covered exactly once, clockwise
 sheet FILE POINTS                     the same for all paths of a sheet
 font FILE valid                       ok | the first mistakes
 font FILE words POINTS ink|single     the points of each text in the list, shaped with cmap, GSUB, GPOS; single: no glyph covers a point twice or the wrong way round
 font FILE cmap HEX,HEX..              which of the characters have a drawn glyph: HEX=yes|no
 font FILE points                      the most points in one glyph
 font FILE names                       family / style / weight
 font FILE advance HEX,HEX..           advance widths"""
import sys, re, struct
from collections import Counter

ADLAM = range(0x1e900, 0x1e944)


def svgcontours(d):
    t = re.findall(r'[A-Za-z]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?', d); i = 0; C = []; x = y = sx = sy = 0.0; c = ''; px = py = None
    def n():
        nonlocal i; i += 1; return float(t[i - 1])
    while i < len(t):
        if t[i].isalpha(): c = t[i]; i += 1
        r = c.islower(); k = c.upper(); ox, oy = (x, y) if r else (0.0, 0.0)
        if k == 'Z': x, y = sx, sy; c = 'z?'; continue
        if k == 'M': x, y = ox + n(), oy + n(); sx, sy = x, y; C.append([(x, y)]); c = 'l' if r else 'L'
        elif k == 'L': x, y = ox + n(), oy + n(); C[-1].append((x, y))
        elif k == 'H': x = ox + n(); C[-1].append((x, y))
        elif k == 'V': y = oy + n(); C[-1].append((x, y))
        elif k == 'Q': a = (ox + n(), oy + n()); b = (ox + n(), oy + n()); C[-1] += [((1 - s) ** 2 * x + 2 * s * (1 - s) * a[0] + s * s * b[0], (1 - s) ** 2 * y + 2 * s * (1 - s) * a[1] + s * s * b[1]) for s in (j / 16 for j in range(1, 17))]; x, y = b
        elif k == 'C':
            a, e, b = [(ox + n(), oy + n()) for _ in range(3)]; C[-1] += [tuple((1 - s) ** 3 * p + 3 * s * (1 - s) ** 2 * q + 3 * s * s * (1 - s) * u + s ** 3 * v for p, q, u, v in zip((x, y), a, e, b)) for s in (j / 24 for j in range(1, 25))]; x, y = b
        else: raise ValueError(f'path command {c}')
    return C


def wind(C, x, y):
    """how often the contours go round the point, clockwise (y up) counted positive"""
    w = 0
    for p in C:
        ax, ay = p[-1]
        for bx, by in p:
            if (ay <= y) != (by <= y):
                if ax + (y - ay) * (bx - ax) / (by - ay) > x: w += 1 if ay > by else -1
            ax, ay = bx, by
    return w


def boxes(C): return [(min(q[0] for q in p), min(q[1] for q in p), max(q[0] for q in p), max(q[1] for q in p), p) for p in C if len(p) > 2]


def judge(C, pts, single, flip=1):
    bad = 0; B = boxes(C)
    for x, y, ink in pts:
        w = wind([b[4] for b in B if b[0] <= x + 1e-9 and b[2] >= x - 1e-9 or b[2] > x], x, y) * flip
        if (w != ink) if single else ((w != 0) != bool(ink)): bad += 1
    return bad


class Font:
    def __init__(s, path):
        s.d = d = open(path, 'rb').read(); s.bad = []; s.T = {}; v, n = struct.unpack('>IH', d[:6]); p = s.bad.append
        if v != 0x10000: p('not a TrueType font')
        tags = []
        for i in range(n):
            t, c, o, l = struct.unpack('>4sIII', d[12 + 16 * i:28 + 16 * i]); t = t.decode('latin1'); tags.append(t); s.T[t] = d[o:o + l]
            if o % 4: p(f'{t} not on a multiple of four')
            if o + l > len(d): p(f'{t} ends behind the file')
            b = bytearray(d[o:o + l] + b'\0' * (-l % 4))
            if t == 'head': b[8:12] = b'\0\0\0\0'
            if sum(struct.unpack(f'>{len(b) // 4}I', b)) & 0xffffffff != c: p(f'checksum of {t}')
        if tags != sorted(tags): p('tables not sorted')
        for t in ('OS/2', 'cmap', 'glyf', 'head', 'hhea', 'hmtx', 'loca', 'maxp', 'name', 'post'):
            if t not in s.T: raise ValueError(f'no table {t}')
        b = bytearray(d + b'\0' * (-len(d) % 4)); o = next(struct.unpack('>I', d[20 + 16 * i:24 + 16 * i])[0] for i in range(n) if d[12 + 16 * i:16 + 16 * i] == b'head'); adj = struct.unpack('>I', b[o + 8:o + 12])[0]; b[o + 8:o + 12] = b'\0' * 4
        if (0xB1B0AFBA - sum(struct.unpack(f'>{len(b) // 4}I', b))) & 0xffffffff != adj: p('checksum of the whole file')
        h = struct.unpack('>IIIIHHqqhhhhHHhhh', s.T['head'][:54]); s.upem = h[5]; s.bbox = h[8:12]; s.locf = h[15]
        if h[3] != 0x5F0F3CF5: p('magic number')
        if not 16 <= s.upem <= 16384: p('units per em')
        m = struct.unpack('>IHHHHH', s.T['maxp'][:14]); s.n = m[1]; s.maxp = m
        k = s.n + 1; L = s.T['loca']
        if len(L) != k * (4 if s.locf else 2): raise ValueError('loca has the wrong length')
        s.loca = [x * (1 if s.locf else 2) for x in struct.unpack(f'>{k}{"I" if s.locf else "H"}', L)]
        if any(a > b for a, b in zip(s.loca, s.loca[1:])) or s.loca[-1] > len(s.T['glyf']): raise ValueError('loca goes backwards or behind glyf')
        nh = struct.unpack('>H', s.T['hhea'][34:36])[0]
        if not 1 <= nh <= s.n or len(s.T['hmtx']) != nh * 4 + (s.n - nh) * 2: raise ValueError('hmtx and hhea do not agree')
        H = struct.unpack('>' + 'Hh' * nh + 'h' * (s.n - nh), s.T['hmtx']); s.adv = [H[2 * min(i, nh - 1)] for i in range(s.n)]; s.lsb = [H[2 * i + 1] if i < nh else H[2 * nh + i - nh] for i in range(s.n)]
        s.g = {}; s.cmap = s.readcmap()
    def glyph(s, i, deep=0):
        """contours of (x, y, on)"""
        if i in s.g: return s.g[i]
        d = s.T['glyf'][s.loca[i]:s.loca[i + 1]]
        if not d: s.g[i] = []; return []
        nc, *bb = struct.unpack('>hhhhh', d[:10]); o = 10
        if nc >= 0:
            ends = struct.unpack(f'>{nc}H', d[o:o + 2 * nc]); o += 2 * nc; o += 2 + struct.unpack('>H', d[o:o + 2])[0]; n = ends[-1] + 1 if nc else 0; F = []
            if list(ends) != sorted(set(ends)): raise ValueError(f'glyph {i}: ends of contours not rising')
            while len(F) < n:
                f = d[o]; o += 1; r = 1
                if f & 8: r += d[o]; o += 1
                F += [f] * r
            if len(F) != n: raise ValueError(f'glyph {i}: too many flags')
            co = []
            for sh, sm in ((2, 16), (4, 32)):
                v = 0; a = []
                for f in F:
                    if f & sh: v += d[o] if f & sm else -d[o]; o += 1
                    elif not f & sm: v += struct.unpack('>h', d[o:o + 2])[0]; o += 2
                    a.append(v)
                co.append(a)
            if len(d) - o > 3: s.bad.append(f'glyph {i}: {len(d) - o} bytes too many')
            P = [(x, y, f & 1) for x, y, f in zip(*co, F)]; C = []; a = 0
            for e in ends: C.append(P[a:e + 1]); a = e + 1
        else:
            if deep > 5: raise ValueError(f'glyph {i}: parts in parts in parts')
            C = []; more = True
            while more:
                f, g = struct.unpack('>HH', d[o:o + 4]); o += 4
                if g >= s.n: raise ValueError(f'glyph {i}: part {g} is not there')
                dx, dy = struct.unpack('>hh' if f & 1 else '>bb', d[o:o + (4 if f & 1 else 2)]); o += 4 if f & 1 else 2; a, b, c, e = 1.0, 0.0, 0.0, 1.0; q = lambda k: [x / 16384 for x in struct.unpack(f'>{k}h', d[o:o + 2 * k])]
                if not f & 2: raise ValueError(f'glyph {i}: parts placed by point numbers')
                if f & 8: a = e = q(1)[0]; o += 2
                elif f & 0x40: a, e = q(2); o += 4
                elif f & 0x80: a, b, c, e = q(4); o += 8
                C += [[(a * x + c * y + dx, b * x + e * y + dy, on) for x, y, on in k] for k in s.glyph(g, deep + 1)]; more = f & 0x20
        s.g[i] = C; P = [q for c in C for q in c]
        if P:
            w = (min(q[0] for q in P), min(q[1] for q in P), max(q[0] for q in P), max(q[1] for q in P))
            if any(abs(a - b) > 1.01 for a, b in zip(w, bb)): s.bad.append(f'glyph {i}: box {tuple(bb)} and not {w}')
        return C
    def poly(s, i):
        o = []
        for c in s.glyph(i):
            if len(c) < 3: continue
            e = []
            for k, a in enumerate(c):
                b = c[(k + 1) % len(c)]; e.append(a)
                if not a[2] and not b[2]: e.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 1))
            k = next((k for k, x in enumerate(e) if x[2]), 0); e = e[k:] + e[:k]; q = []; k = 0
            while k < len(e):
                a, b = e[k], e[(k + 1) % len(e)]
                if b[2]: q.append(a[:2]); k += 1
                else: z = e[(k + 2) % len(e)]; q += [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * z[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * z[1]) for t in (j / 16 for j in range(16))]; k += 2
            o.append(q)
        return o
    def readcmap(s):
        d = s.T['cmap']; n = struct.unpack('>H', d[2:4])[0]; best = {}; rank = -1; prev = None
        for i in range(n):
            p, e, o = struct.unpack('>HHI', d[4 + 8 * i:12 + 8 * i]); f = struct.unpack('>H', d[o:o + 2])[0]; m = {}
            if prev and (p, e) < prev: s.bad.append('cmap records not sorted')
            prev = (p, e)
            if f == 12:
                ln, _, k = struct.unpack('>III', d[o + 4:o + 16]); last = -1
                if ln != 16 + 12 * k: s.bad.append('cmap 12: length')
                for j in range(k):
                    a, b, g = struct.unpack('>III', d[o + 16 + 12 * j:o + 28 + 12 * j])
                    if a <= last or b < a: s.bad.append('cmap 12: groups not rising')
                    last = b
                    for c in range(a, min(b, a + 70000) + 1): m[c] = g + c - a
            elif f == 4:
                x2 = struct.unpack('>H', d[o + 6:o + 8])[0]; k = x2 // 2; A = lambda q, t='H': struct.unpack(f'>{k}{t}', d[q:q + x2]); en, st, dl, ro = A(o + 14), A(o + 16 + x2), A(o + 16 + 2 * x2), A(o + 16 + 3 * x2)
                if en[-1] != 0xffff or list(en) != sorted(en): s.bad.append('cmap 4: segments')
                for j in range(k):
                    for c in range(st[j], en[j] + 1):
                        if ro[j]: q = o + 16 + 3 * x2 + 2 * j + ro[j] + 2 * (c - st[j]); g = struct.unpack('>H', d[q:q + 2])[0]; g = (g + dl[j]) & 0xffff if g else 0
                        else: g = (c + dl[j]) & 0xffff
                        if g and c != 0xffff: m[c] = g
            else: continue
            if any(g >= s.n for g in m.values()): s.bad.append('cmap points to glyphs that are not there')
            r = {(3, 10): 9, (0, 6): 8, (0, 4): 7, (3, 1): 5}.get((p, e), 4 if p == 0 else 0)
            if r > rank: best, rank = m, r
        return best
    # --- layout
    def cov(s, t, o):
        f, n = struct.unpack('>HH', t[o:o + 4])
        if f == 1: g = list(struct.unpack(f'>{n}H', t[o + 4:o + 4 + 2 * n]))
        else:
            g = []
            for j in range(n): a, b, c = struct.unpack('>HHH', t[o + 4 + 6 * j:o + 10 + 6 * j]); s.bad += ['coverage index'] if c != len(g) else []; g += range(a, b + 1)
        if g != sorted(set(g)) or g and g[-1] >= s.n: s.bad.append('coverage not sorted or glyphs that are not there')
        return g
    def layout(s, tag):
        """{feature: [lookup indices]}, [(type, flag, [subtable offset])] for adlm, else DFLT"""
        t = s.T.get(tag)
        if not t: return {}, []
        so, fo, lo = struct.unpack('>HHH', t[4:10]); H = lambda o, n=1: struct.unpack(f'>{n}H', t[o:o + 2 * n]); ns = H(so)[0]; S = {t[so + 2 + 6 * i:so + 6 + 6 * i]: so + H(so + 6 + 6 * i)[0] for i in range(ns)}; q = S.get(b'adlm', S.get(b'DFLT'))
        if list(S) != sorted(S): s.bad.append(f'{tag}: scripts not sorted')
        if q is None: return {}, []
        d = H(q)[0]
        if not d: s.bad.append(f'{tag}: no default language'); return {}, []
        d += q; req, n = H(d + 2, 2); idx = list(H(d + 6, n)) if n else []; nf = H(fo)[0]; F = {}; tg = [t[fo + 2 + 6 * i:fo + 6 + 6 * i] for i in range(nf)]
        if tg != sorted(tg): s.bad.append(f'{tag}: features not sorted')
        for i in idx: o = fo + H(fo + 6 + 6 * i)[0]; k = H(o + 2)[0]; F.setdefault(tg[i].decode('latin1'), []).extend(H(o + 4, k) if k else [])
        nl = H(lo)[0]; L = []
        for o in H(lo + 2, nl) if nl else []:
            o += lo; ty, fl, k = H(o, 3); L.append((ty, fl, [o + x for x in H(o + 6, k)]))
        if any(x >= nl for v in F.values() for x in v): raise ValueError(f'{tag}: a feature asks for a lookup that is not there')
        return F, L
    def subs(s, t, ty, o):
        H = lambda o, n=1: struct.unpack(f'>{n}H', t[o:o + 2 * n])
        if ty in (7, 9): ty = H(o + 2)[0]; o += struct.unpack('>I', t[o + 4:o + 8])[0]
        return ty, o, H
    def apply(s, tag, li, L, glyphs, masks):
        """GSUB single and ligature lookups; glyphs: [[glyph, isbase, count]]"""
        t = s.T[tag]; ty, fl, subs = L[li]; i = 0
        while i < len(glyphs):
            if masks and not masks(glyphs[i]): i += 1; continue
            for o in subs:
                k, o, H = s.subs(t, ty, o); f = H(o)[0]; g = glyphs[i]['g']
                if k not in (1, 4): raise ValueError(f'lookup type {k}: the reader knows single and ligature substitution')
                c = s.cov(t, o + H(o + 2)[0])
                if g not in c: continue
                j = c.index(g)
                if k == 1: r = (g + H(o + 4)[0]) & 0xffff if f == 1 else H(o + 6 + 2 * j)[0]; glyphs[i]['g'] = r; break
                ls = o + H(o + 6 + 2 * j)[0]; n = H(ls)[0]; hit = False
                for q in H(ls + 2, n):
                    q += ls; r, m = H(q, 2); rest = list(H(q + 4, m - 1)) if m > 1 else []; at = i + 1; take = []
                    for x in rest:
                        while at < len(glyphs) and fl & 8 and glyphs[at]['mark']: at += 1
                        if at < len(glyphs) and glyphs[at]['g'] == x: take.append(at); at += 1
                        else: break
                    if len(take) == len(rest):
                        glyphs[i]['g'] = r; glyphs[i]['n'] += len(take)
                        for x in reversed(take): del glyphs[x]
                        hit = True; break
                if hit: break
            i += 1
    def shape(s, text):
        """[(glyph, x, y)]; the line begins at x = 0 and runs to the left"""
        mark = lambda c: 0x1e944 <= c <= 0x1e94a; G = [dict(g=s.cmap.get(c, 0), c=c, mark=mark(c), n=1, form='isol') for c in text if c not in (0x200c, 0x200d)]; b = [x for x in G if not x['mark']]; J = lambda x: x['c'] in ADLAM
        for k, x in enumerate(b):
            r = k > 0 and J(x) and J(b[k - 1]); l = k + 1 < len(b) and J(x) and J(b[k + 1]); x['form'] = ('medi' if r else 'init') if l else ('fina' if r else 'isol')
        F, L = s.layout('GSUB')
        for st in (('ccmp', 'locl'), ('isol',), ('fina',), ('medi',), ('init',), ('rlig', 'calt', 'liga', 'clig')):
            for li in sorted({x for f in st for x in F.get(f, [])}): s.apply('GSUB', li, L, G, (lambda q, f=st[0]: q['form'] == f) if len(st) == 1 else None)
        F, L = s.layout('GPOS'); o = []; x = 0; last = None
        for q in G:
            if q['mark']:
                w = None
                if last:
                    for li in F.get('mark', []):
                        w = w or s.attach(L[li], last[0], q['g'])
                o.append((q['g'], last[1] + w[0], w[1]) if w else (q['g'], x, 0)); s.lost = s.lost if w else s.lost + 1; continue
            x -= s.adv[q['g']]; o.append((q['g'], x, 0)); last = (q['g'], x)
        return o
    lost = 0
    def attach(s, lk, base, mk):
        t = s.T['GPOS']; ty, fl, subs = lk
        for o in subs:
            k, o, H = s.subs(t, ty, o)
            if k != 4: continue
            mc, bc = s.cov(t, o + H(o + 2)[0]), s.cov(t, o + H(o + 4)[0])
            if mk not in mc or base not in bc: continue
            n = H(o + 6)[0]; ma = o + H(o + 8)[0]; ba = o + H(o + 10)[0]; c, a = H(ma + 2 + 4 * mc.index(mk), 2); e = H(ba + 2 + 2 * (bc.index(base) * n + c))[0]
            if not e: continue
            an = lambda p: struct.unpack('>hh', t[p + 2:p + 6]); m, b = an(ma + a), an(ba + e); return b[0] - m[0], b[1] - m[1]
        return None
    def valid(s):
        p = s.bad.append; mp = mc = 0; W = []
        for i in range(s.n):
            c = s.glyph(i); d = s.T['glyf'][s.loca[i]:s.loca[i + 1]]
            if d and struct.unpack('>h', d[:2])[0] >= 0: mp = max(mp, sum(map(len, c))); mc = max(mc, len(c))
            if c:
                P = [q for k in c for q in k]; b = struct.unpack('>hhhh', d[2:10]); W.append(b)
                if s.lsb[i] != b[0]: p(f'glyph {i}: left bearing {s.lsb[i]} and not {b[0]}')
                if any(len(k) < 3 for k in c): p(f'glyph {i}: a contour with fewer than three points')
        if s.maxp[0] == 0x10000 and (s.maxp[2] < mp or s.maxp[3] < mc): p(f'maxp says {s.maxp[2]} points, {s.maxp[3]} contours; there are {mp}, {mc}')
        if W and (min(b[0] for b in W), min(b[1] for b in W), max(b[2] for b in W), max(b[3] for b in W)) != tuple(s.bbox): p('the box in head is not the box of all glyphs')
        if max(s.adv) != struct.unpack('>H', s.T['hhea'][10:12])[0]: p('largest advance in hhea')
        if 0 in s.cmap.values(): p('cmap maps a character to glyph 0')
        if len(s.T['OS/2']) < 78: p('OS/2 too short')
        N = s.names()
        for k in (1, 2, 4, 6):
            if not N.get(k): p(f'name {k} is missing')
        if not re.fullmatch(r'[!-~]{1,63}', N.get(6, '')): p('PostScript name')
        for tag in ('GSUB', 'GPOS'):
            F, L = s.layout(tag); t = s.T.get(tag)
            for ty, fl, subs in L:
                for o in subs:
                    k, o, H = s.subs(t, ty, o); f = H(o)[0]
                    if (tag, k) in (('GSUB', 1), ('GSUB', 4), ('GPOS', 4)):
                        c = s.cov(t, o + H(o + 2)[0])
                        if tag == 'GSUB' and k == 1 and f == 2:
                            n = H(o + 4)[0]
                            if n != len(c) or any(g >= s.n for g in H(o + 6, n)): p('GSUB: substitutes do not fit the coverage')
        return s.bad
    def names(s):
        t = s.T['name']; n, so = struct.unpack('>HH', t[2:6]); o = {}
        for i in range(n):
            p, e, l, k, ln, of = struct.unpack('>6H', t[6 + 12 * i:18 + 12 * i]); b = t[so + of:so + of + ln]
            if len(b) != ln: s.bad.append('name behind its table')
            if p == 3: o[k] = b.decode('utf-16-be')
            elif p == 1: o.setdefault(k, b.decode('latin1'))
        return o


def lists(path):
    """POINTS: `text HEX HEX ...` lines, each followed by its `x y 0|1` lines"""
    o = []
    for l in open(path).read().splitlines():
        w = l.split()
        if not w: continue
        if w[0] == 'text': o.append(([int(x, 16) for x in w[1:]], []))
        else:
            if not o: o.append(([], []))
            o[-1][1].append((float(w[0]), float(w[1]), int(w[2])))
    return o


def main(a):
    if a[0] in ('svg', 'sheet'):
        t = open(a[1], encoding='utf-8').read(); P = [x for x in re.findall(r'<path\b[^>]*?\sd\s*=\s*["\']([^"\']*)["\']', t)]; pts = lists(a[2])[0][1]
        if re.search(r'\btransform\s*=', t): print('a transform'); return
        C = [c for d in P for c in svgcontours(d)]; bad = judge(C, pts, len(a) > 3 and a[3] == 'single', flip=-1); print(f'wrong={bad} of {len(pts)}'); return
    f = Font(a[1]); k = a[2]
    if k == 'valid': b = f.valid(); print('ok' if not b else '; '.join(dict.fromkeys(b[:200]))[:300])
    elif k == 'words':
        o = []
        for text, pts in lists(a[3]):
            Gs = [boxes([[(px + x, py + y) for px, py in c] for c in f.poly(g)]) for g, x, y in f.shape(text)]; b = 0
            for x, y, ink in pts:
                w = [wind([q[4] for q in B if q[0] <= x <= q[2] or q[2] > x], x, y) for B in Gs]; b += (any(w) != bool(ink)) or (a[4] == 'single' and any(v not in (0, 1) for v in w))
            if b: o.append(f'{" ".join("%X" % c for c in text)}: {b} of {len(pts)} points wrong')
        print('\n'.join(o) if o else 'all right')
    elif k == 'cmap': print(' '.join(f'{h}={"yes" if f.cmap.get(int(h, 16)) and (f.glyph(f.cmap[int(h, 16)]) or h == "20") else "no"}' for h in a[3].split(',')))
    elif k == 'advance': print(' '.join(str(round(f.adv[f.cmap.get(int(h, 16), 0)] * 1000 / f.upem)) for h in a[3].split(',')))
    elif k == 'points': print('ok' if max(sum(map(len, f.glyph(i))) for i in range(f.n)) <= int(a[3]) else max(sum(map(len, f.glyph(i))) for i in range(f.n)))
    elif k == 'names': N = f.names(); print(N.get(16, N.get(1)), '/', N.get(17, N.get(2)), '/', struct.unpack('>H', f.T['OS/2'][4:6])[0])


if __name__ == '__main__':
    try: main(sys.argv[1:])
    except (ValueError, OSError, struct.error, IndexError, KeyError, StopIteration, RecursionError, OverflowError) as e: print('cannot read:', type(e).__name__, e)
