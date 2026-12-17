"""draw_judge.py DRAWING FILE.brf : are the lines there, without holes and without stray dots, and can the labels be read?"""
import sys, math
T = " a1b'k2l@cif/msp\"e3h9o6r^djg>ntq,*5<-u8v.%[$+x!&;:4\\0z7(_?w]#y)="
W = H = 0; shapes = []; labels = []
for l in open(sys.argv[1], encoding='utf-8'):
    f = l.split()
    if not f or f[0][0] == '#': continue
    if f[0] == 'size': W, H = int(f[1]), int(f[2])
    elif f[0] == 'label': labels.append((int(f[1]), int(f[2]), ' '.join(f[3:])))
    else:
        v = [int(x) for x in f[1:]]
        if f[0] == 'line': shapes.append(('seg', *v))
        elif f[0] == 'circle': shapes.append(('circle', *v))
        else: x, y, w, h = v; shapes += [('seg', x, y, x + w, y), ('seg', x, y + h, x + w, y + h), ('seg', x, y, x, y + h), ('seg', x + w, y, x + w, y + h)]
t = open(sys.argv[2], encoding='utf-8').read(); bad = []
rows = t.split('\n')
if rows[-1] != '\f' or len(rows) - 1 != H: bad.append(f'{len(rows) - 1} lines, {H} wanted, then a form feed')
rows = [r.ljust(W) for r in rows[:-1]][:H]
if any(len(r) > W for r in rows): bad.append('a line is too long')
dots = set(); hidden = set()
for c, r, s in labels:
    cells = ''.join(',' + x.lower() if x.isupper() else x for x in s) if not any(x.isdigit() for x in s) else None
    if cells is None:
        cells = ''; num = False
        for x in s:
            if x.isdigit(): cells += ('' if num else '#') + 'jabcdefghi'[int(x)]; num = True
            else: cells += (',' + x.lower()) if x.isupper() else x; num = False
    got = rows[r][max(0, c - 1):c + len(cells) + 1] if r < len(rows) else ''
    want = (' ' if c else '') + cells + ' '
    if got.rstrip() != want[:W - max(0, c - 1)].rstrip(): bad.append(f'the label "{s}" cannot be read, there is "{got}"')
    for k in range(-1, len(cells) + 1):
        for x in (0, 1):
            for y in (0, 1, 2): hidden.add(((c + k) * 2 + x, r * 3 + y))
for r, row in enumerate(rows):
    for c, ch in enumerate(row[:W]):
        if ch not in T: bad.append(f'line {r + 1}: not braille'); continue
        b = T.index(ch)
        for k in range(6):
            if b >> k & 1 and (c * 2 + k // 3, r * 3 + k % 3) not in hidden: dots.add((c * 2 + k // 3, r * 3 + k % 3))
def dist(s, x, y):
    if s[0] == 'circle': return abs(math.hypot(x - s[1], y - s[2]) - s[3])
    _, x1, y1, x2, y2 = s; d = (x2 - x1) ** 2 + (y2 - y1) ** 2
    u = 0 if d == 0 else max(0, min(1, ((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)) / d)); return math.hypot(x - x1 - u * (x2 - x1), y - y1 - u * (y2 - y1))
stray = [p for p in sorted(dots) if min(dist(s, *p) for s in shapes) > 1.001]
if stray: bad.append(f'{len(stray)} dots that belong to no line, such as {stray[0]}')
for s in shapes:
    n = 2000; last = None
    for k in range(n + 1):
        x, y = (s[1] + s[3] * math.cos(2 * math.pi * k / n), s[2] + s[3] * math.sin(2 * math.pi * k / n)) if s[0] == 'circle' else (s[1] + (s[3] - s[1]) * k / n, s[2] + (s[4] - s[2]) * k / n)
        if not (1 <= x <= 2 * W - 2 and 1 <= y <= 3 * H - 2): continue
        near = [(a, b) for a in range(int(x) - 1, int(x) + 3) for b in range(int(y) - 1, int(y) + 3) if math.hypot(a - x, b - y) <= 1.001]
        if any(p in hidden for p in near): continue
        if not any(p in dots for p in near): bad.append(f'a hole in {s[0]} {s[1:]} near {x:.0f} {y:.0f}'); break
print('\n'.join(bad[:8]) if bad else 'good to touch')
