"""Questions about drawings for the checks (standard library).  Strokes are read from an SVG (path M/L absolute, inside <g id="pen-N">),
from HP-GL (40 units a mm, y upwards), or from a truth list (`pen x,y x,y ...` in mm).
 same A B TOL           strokes of A and B are the same set, whatever the order and the direction (TOL in mm)
 ink A B TOL            the same ink: straight pieces joined where they go on, then compared as a set; crumbs = strokes shorter than 0.05 mm
 count A                strokes, pens, size of the sheet
 travel A               pen-up way in metres, from 0,0 through the strokes as they stand in the file, pen after pen
 pens A                 the pens in the order they are used
 circle A X Y R TOL     every stroke is closed and every place on it is TOL or nearer to the circle
 out A W H              strokes that leave the sheet
 lines F N              the longest line of a file against N, and bytes that are not plain ASCII
 port F B               what the plotter drew from the bytes it received, against the strokes of B: each line segment once"""
import sys, re, math


def sheet(b):
    m = re.search(r'viewBox="\s*([-\d.]+)[ ,]+([-\d.]+)[ ,]+([\d.]+)[ ,]+([\d.]+)', b); return (float(m[3]), float(m[4])) if m else (0, 0)


def hpgl(text, H):
    out, cur, pen, at, down = [], None, 0, (0, 0), False
    for c in re.findall(r'([A-Za-z]{2})([^;A-Za-z]*);?', text):
        op, a = c[0].upper(), [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?', c[1])]
        if op == 'SP': pen = int(a[0]) if a else 0; cur = None
        if op == 'PU': cur = None; down = False
        if op == 'PD': down = True
        if op in ('PU', 'PD', 'PA'):
            for x, y in zip(a[::2], a[1::2]):
                q = (x / 40, H - y / 40)
                if down:
                    if cur is None: cur = [at]; out.append((pen, cur))
                    cur.append(q)
                at = q
    return out


def read(p, H=None):
    t = open(p, encoding='utf-8', errors='replace').read()
    if '<svg' in t:
        out = []
        for g in re.split(r'(?=<g\b)', t):
            m = re.match(r'<g[^>]*id="pen-(\d+)"', g); pen = int(m[1]) if m else 1
            for d in re.findall(r'<path\b[^>]*\bd="([^"]*)"', g):
                cur = None
                for k, rest in re.findall(r'([A-Za-z])([^A-Za-z]*)', d):
                    n = [float(x) for x in re.findall(r'-?\d*\.?\d+(?:e-?\d+)?', rest)]
                    if k not in 'MLZz': raise ValueError(f'path command {k}')
                    if k in 'Zz': cur.append(cur[0]); continue
                    for i, xy in enumerate(zip(n[::2], n[1::2])):
                        if k == 'M' and i == 0: cur = [xy]; out.append((pen, cur))
                        else: cur.append(xy)
        return [q for q in out if len(q[1]) > 1], sheet(t)
    if re.match(r'\s*\d+ [-\d.]+,', t): 
        return [(int(l.split()[0]), [tuple(map(float, x.split(','))) for x in l.split()[1:]]) for l in t.splitlines() if l.strip() and l[0] != '!'], None
    return hpgl(t, H or 0), None


def match(A, B, tol):
    """sets of strokes -> (missing from A, extra in A)"""
    g = {}; c = max(tol * 4, .05)
    for i, (pen, p) in enumerate(B):
        for e in (p[0], p[-1]): g.setdefault((pen, round(e[0] / c), round(e[1] / c)), set()).add(i)
    used = set(); extra = 0; near = lambda p, q: len(p) == len(q) and all(abs(a[0] - b[0]) <= tol and abs(a[1] - b[1]) <= tol for a, b in zip(p, q))
    for pen, p in A:
        k = (round(p[0][0] / c), round(p[0][1] / c)); hit = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for i in g.get((pen, k[0] + dx, k[1] + dy), ()):
                    if i not in used and (near(p, B[i][1]) or near(p[::-1], B[i][1])): hit = i
        if hit is None: extra += 1
        else: used.add(hit)
    return len(B) - len(used), extra


def pieces(S, eps=.004):
    """all straight pieces, joined with the next one where the stroke goes straight on"""
    out = []
    for pen, p in S:
        cur = None
        for a, b in zip(p, p[1:]):
            if a == b: continue
            if cur:
                (x0, y0), (x1, y1) = cur; L = math.hypot(b[0] - x0, b[1] - y0) or 1
                if abs((b[0] - x0) * (y1 - y0) - (b[1] - y0) * (x1 - x0)) / L <= eps and (b[0] - x1) * (x1 - x0) + (b[1] - y1) * (y1 - y0) >= 0: cur = (cur[0], b); continue
                out.append((pen, [*cur]))
            cur = (a, b)
        if cur: out.append((pen, [*cur]))
    return out


def join(P, eps=.004):
    """join pieces of one pen that lie on one line and touch end to end"""
    ends = {}; P = [list(x) for x in P]; alive = [True] * len(P); k = lambda p: (round(p[0] / .02), round(p[1] / .02))
    for i, (pen, s) in enumerate(P):
        for e in s: ends.setdefault((pen,) + k(e), set()).add(i)
    todo = list(range(len(P)))
    while todo:
        i = todo.pop()
        if not alive[i]: continue
        pen, (a, b) = P[i]
        for p, q in ((a, b), (b, a)):
            kk = k(q); hit = None
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for j in ends.get((pen, kk[0] + dx, kk[1] + dy), ()):
                        if j == i or not alive[j]: continue
                        for r, t in (P[j][1], P[j][1][::-1]):
                            if math.hypot(r[0] - q[0], r[1] - q[1]) <= eps:
                                L = math.hypot(t[0] - p[0], t[1] - p[1]) or 1
                                if abs((t[0] - p[0]) * (q[1] - p[1]) - (t[1] - p[1]) * (q[0] - p[0])) / L <= eps and (t[0] - q[0]) * (q[0] - p[0]) + (t[1] - q[1]) * (q[1] - p[1]) > 0: hit = (j, t)
            if hit:
                j, t = hit; alive[i] = alive[j] = False; P.append([pen, [p, t]]); alive.append(True); n = len(P) - 1
                for e in (p, t): ends.setdefault((pen,) + k(e), set()).add(n)
                todo.append(n); break
    return [tuple(x) for x, ok in zip(P, alive) if ok]


def length(p): return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(p, p[1:]))


def main(a):
    c = a[0]
    if c in ('same', 'ink'):
        B, sb = read(a[2]); H = float(a[4]) if len(a) > 4 else None; A, _ = read(a[1], H); tol = float(a[3])
        if c == 'same': m, e = match(A, B, tol); print(f'strokes={len(A)} wanted={len(B)} missing={m} extra={e}')
        else:
            crumbs = sum(length(p) < .049 for _, p in A); m, e = match(join(pieces(A)), join(pieces(B)), tol); print(f'missing={m} extra={e} crumbs={crumbs}')
    elif c == 'count': A, s = read(a[1]); print(f'strokes={len(A)} pens={",".join(map(str, sorted({p for p, _ in A})))} sheet={s[0]:g}x{s[1]:g}')
    elif c == 'travel':
        A, _ = read(a[1], float(a[3]) if len(a) > 3 else None); t, at = 0, (0, 0)
        for _, p in A: t += math.hypot(p[0][0] - at[0], p[0][1] - at[1]); at = p[-1]
        lim = float(a[2]); print(f'travel={"ok" if t / 1000 <= lim else f"{t / 1000:.2f} m, more than {lim}"}')
    elif c == 'pens':
        o = []
        for p, _ in read(a[1])[0]:
            if not o or o[-1] != p: o.append(p)
        print(' '.join(map(str, o)))
    elif c == 'circle':
        x, y, r, tol = map(float, a[2:6]); A, _ = read(a[1]); bad = 0
        for _, p in A:
            if math.hypot(p[0][0] - p[-1][0], p[0][1] - p[-1][1]) > .002: bad += 1
            for q, s in zip(p, p[1:]):
                for z in (q, ((q[0] + s[0]) / 2, (q[1] + s[1]) / 2)):
                    if abs(math.hypot(z[0] - x, z[1] - y) - r) > tol: bad += 1
        print(f'strokes={len(A)} off={bad}')
    elif c == 'out':
        W, H = float(a[2]), float(a[3]); A, _ = read(a[1], H); print('outside=%d' % sum(any(not (-.03 <= x <= W + .03 and -.03 <= y <= H + .03) for x, y in p) for _, p in A))
    elif c == 'lines':
        b = open(a[1], 'rb').read(); L = b.split(b'\n'); print(f'longest={"ok" if max(map(len, L)) <= int(a[2]) else max(map(len, L))} odd_bytes={sum(x > 126 or (x < 32 and x not in (10, 13)) for x in b)}')
    elif c == 'port':
        B, _ = read(a[2]); H = float(a[3]); L = [[]]; nopen = junk = 0; U = lambda v: math.floor(v * 40 + .5)
        for x in open(a[1], 'rb').read():
            if x == 24: L[-1] = []; L.append('reset'); L.append([])
            elif x == 10: L.append([])
            else: L[-1].append(x)
        if L and isinstance(L[-1], list): L.pop()      # a line that never ended was never carried out
        at, pen, down, segs, ready = (0, 0), 0, False, [], True
        for l in L:
            if l == 'reset': at, pen, down, ready = (0, 0), 0, False, False; continue
            t = bytes(l).decode('latin-1').strip()
            if not t: continue
            if not re.fullmatch(r'(?:(?:IN|PU|PD|SP|PA|VS)(?:-?\d+(?:,-?\d+)*)?;)+', t): junk += 1; continue
            for op, n in re.findall(r'([A-Z]{2})([-\d,]*);', t):
                n = [int(v) for v in n.split(',')] if n else []
                if op == 'IN': at, pen, down, ready = (0, 0), 0, False, True
                elif op == 'SP': pen = n[0] if n else 0
                elif op in ('PU', 'PD', 'PA'):
                    if op != 'PA': down = op == 'PD'
                    if len(n) % 2: junk += 1; continue
                    for q in zip(n[::2], n[1::2]):
                        if down and q != at:
                            if not pen or not ready: nopen += 1
                            segs.append((pen, at, q))
                        at = q
        want = []
        for pn, p in B:
            p = [(U(x), U(H - y)) for x, y in p]; want += [(pn, r, s) for r, s in zip(p, p[1:]) if r != s]
        left = list(want); extra = []
        idx = {}
        near = lambda r, s: abs(r[0] - s[0]) <= 1 and abs(r[1] - s[1]) <= 1
        for w in want: idx.setdefault(w[0], []).append(w)
        for s in segs:
            hit = next((w for w in idx.get(s[0], ()) if near(w[1], s[1]) and near(w[2], s[2]) or near(w[1], s[2]) and near(w[2], s[1])), None)
            if hit: idx[s[0]].remove(hit)
            else: extra.append(s)
        print(f'missing={sum(map(len, idx.values()))} again={len(extra)} without_pen={nopen} junk={junk}')


try: main(sys.argv[1:])
except (OSError, ValueError, IndexError, TypeError) as e: print('cannot read:', type(e).__name__, e)
