"""figure_judge.py WANTED.txt FILE.svg : the same lines and circles, in any order and direction, within one and a half units?"""
import sys, re, math
want = [(l.split()[0], list(map(float, l.split()[1:]))) for l in open(sys.argv[1]) if l.strip()]
t = open(sys.argv[2], encoding='utf-8').read(); got = []
for tag, names in (('line', ('x1', 'y1', 'x2', 'y2')), ('circle', ('cx', 'cy', 'r'))):
    for m in re.finditer(r'<' + tag + r'\b([^>]*)>', t):
        a = dict(re.findall(r'([\w-]+)\s*=\s*["\']([^"\']*)["\']', m[1]))
        try: got.append((tag, [float(a[n]) for n in names]))
        except (KeyError, ValueError): print(f'a {tag} without its numbers: {m[0][:80]}'); sys.exit()
def off(a, b):
    if a[0] != b[0]: return 99
    p, q = a[1], b[1]
    if a[0] == 'circle': return max(abs(x - y) for x, y in zip(p, q))
    d = lambda u: max(math.hypot(u[0] - q[0], u[1] - q[1]), math.hypot(u[2] - q[2], u[3] - q[3])); return min(d(p), d(p[2:] + p[:2]))
bad = []; left = list(got)
for w in want:
    b = min(left, key=lambda g: off(w, g), default=None)
    if b is None or off(w, b) > 1.5: bad.append(f'missing: {w[0]} ' + ' '.join(f'{x:g}' for x in w[1]))
    else: left.remove(b)
bad += [f'too much: {g[0]} ' + ' '.join(f'{x:g}' for x in g[1]) for g in left]
if 'width="300"' not in t.replace("'", '"') or 'height="260"' not in t.replace("'", '"'): bad.append('the picture is not 300 by 260')
print('\n'.join(bad[:6]) if bad else 'the same person')
