"""card_judge.py PROGRAM WORKDIR NAMES : NAMES has lines `name TAB what is on the card`; the picture of each is read by its holes, in thousandths of an inch"""
import sys, os, re, subprocess, xml.etree.ElementTree as E
ROW = ['12', '11'] + [str(i) for i in range(10)]; H = {' ': [], '&': ['12'], '-': ['11'], '/': ['0', '1'], '.': ['12', '3', '8'], ',': ['0', '3', '8'], '#': ['3', '8'], '$': ['11', '3', '8'], '*': ['11', '4', '8'], '%': ['0', '4', '8'], '@': ['4', '8']}
for z, s, o in (('12', 'ABCDEFGHI', 1), ('11', 'JKLMNOPQR', 1), ('0', 'STUVWXYZ', 2)): H.update({c: [z, str(i + o)] for i, c in enumerate(s)})
H.update({str(i): [str(i)] for i in range(10)})
def main(prog, work, names):
    os.makedirs(work); n = 0
    for l in open(names, encoding='utf-8').read().split('\n')[:-1]:
        name, want = l.split('\t'); f = work + '/c.svg'; q = subprocess.run([*prog.split(), 'souvenir', name, '--out', f], capture_output=True, text=True, timeout=60)
        if q.returncode: return f'{name}: exit code {q.returncode}: {q.stderr[:200]}'
        r = E.parse(f).getroot(); tag = lambda e: e.tag.split('}')[-1]; A = list(r.iter())
        if (r.get('width'), r.get('height'), r.get('viewBox')) != ('7.375in', '3.25in', '0 0 7375 3250'): return f'{name}: the size of the picture'
        if any(e.get('transform') for e in A): return f'{name}: something is moved'
        G = {i: [] for i in range(80)}
        for e in A:
            if tag(e) == 'rect' and e.get('class') == 'hole':
                x, y, w, h = (float(e.get(k)) for k in ('x', 'y', 'width', 'height')); c, k = (x + w / 2 - 251) / 87, (y + h / 2 - 250) / 250
                if (w, h) != (55, 125) or abs(c - round(c)) > .02 or abs(k - round(k)) > .02 or not (0 <= round(c) < 80 and 0 <= round(k) < 12): return f'{name}: a hole at {x}, {y}, {w} by {h}'
                G[round(c)].append(ROW[round(k)])
        for i in range(80):
            if sorted(G[i]) != sorted(H[want[i] if i < len(want) else ' ']): return f'{name}: column {i + 1} has {sorted(G[i])}, it should be {want[i] if i < len(want) else "blank"}'
        T = sorted((float(e.get('x')), ''.join(e.itertext()).strip()) for e in A if tag(e) == 'text' and e.get('class') == 'top' and ''.join(e.itertext()).strip()); W = [(251 + 87 * i, c) for i, c in enumerate(want) if c != ' ']
        if len(T) != len(W) or any(abs(a[0] - b[0]) > 30 or a[1] != b[1] for a, b in zip(T, W)): return f'{name}: along the top: {"".join(t for _, t in T)}'
        d = sum(tag(e) == 'text' and e.get('class') == 'digit' for e in A)
        if d != 800 - sum(k in ROW[2:] for g in G.values() for k in g): return f'{name}: {d} printed digits'
        if not any(tag(e) in ('path', 'polygon') for e in A): return f'{name}: no card'
        P = [tuple(map(float, p)) for e in A if tag(e) in ('path', 'polygon') for p in re.findall(r'(-?[\d.]+)[ ,]+(-?[\d.]+)', e.get('d') or e.get('points') or '')]
        if not {(250, 0), (0, 433)} <= {(round(a), round(b)) for a, b in P}: return f'{name}: the corner'
        n += 1
    return f'all {n} cards'
print(main(*sys.argv[1:]))
