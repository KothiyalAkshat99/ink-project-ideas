"""desk_judge.py PROGRAM WORKDIR SEED WHAT : a long deck at the desk. WHAT: walk (forwards, backwards, jumps) | paper (a listing with one wrong total, then back through the group). States are compared with a second tabulator; cards passed are counted"""
import sys, os, random, re, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tabsim as T
def main(prog, work, seed, what):
    os.makedirs(work); r = random.Random('desk' + seed); N = 6000; D = T.deck(r, N); p = T.plan(r); out, st, last, fin = p.run(D); f = lambda n: f'{work}/{n}'; K = []; want = []; pos = 0
    open(f('d.deck'), 'w').write('\n'.join(D) + '\n'); open(f('d.board'), 'w').write(p.board(r)); P = [x[0] for x in out]; H = []
    def place(k):
        if k > N: want.extend([f'after the end of {N}'] + [f'counter {n} {w}' for n, w in fin.items()] + [f'paper: {P[-1]}'.rstrip()])
        else: want.extend([f'after card {k} of {N}'] + [f'counter {n} {w}' for n, w in st[k].items()] + [('paper: ' + (P[last[k] - 1] if k else '')).rstrip()])
    def key(l, k): nonlocal pos; K.append(l); pos = k; place(k)
    if what == 'walk':
        key('end', N + 1); key('back', N)
        for i in range(250): key('back', pos - 1)
        key('to 3000', 3000)
        for i in range(120): n = r.randrange(1, 4); key(f'back {n}', pos - n)
        for i in range(40): key('on', pos + 1)
        for i in range(40): k = r.randrange(0, N + 1); key(f'to {k}', k)
        key('on 7000', N + 1); key('back 3', N - 2); key('to 0', 0); key('back', 0); key('on 2', 2)
    else:
        tot = [i for i, x in enumerate(out) if x[1]]; w = tot[len(tot) * 2 // 3]; L = P[:]; j = max(i for i, c in enumerate(L[w]) if c.isdigit()); L[w] = L[w][:j] + str((int(L[w][j]) + 3) % 10) + L[w][j + 1:]; c = next(i for i, x in enumerate(out) if not x[1] and i > 50); L[c] = 'COFFEE HERE'; open(f('paper.txt'), 'w').write('\n'.join(L) + '\n')
        k = out[w][2]; K.append('wrong'); want.extend([f'total {tot.index(w) + 1}, line {w + 1}', f'  paper   {L[w]}'.rstrip(), f'  machine {P[w]}'.rstrip()]); pos = k; place(k)
        for i in range(60): key('back', pos - 1)
        K.append('wrong'); want.extend(want[:3]); pos = k; place(k); key('on', k + 1)
    open(f('keys'), 'w').write('\n'.join(K) + '\n'); q = subprocess.run([*prog.split(), 'desk', f('d.deck'), '--board', f('d.board'), '--keys', f('keys'), '--stats'] + (['--paper', f('paper.txt')] if what == 'paper' else []), capture_output=True, text=True, timeout=500)
    if q.returncode: return f'exit code {q.returncode}: {(q.stdout + q.stderr)[:300]}'
    G = [x.rstrip() for x in q.stdout.split('\n')[:-1]]
    for i, (a, b) in enumerate(zip(G, want), 1):
        if a != b: return f'line {i} is {a!r}, it should be {b!r}'
    if len(G) != len(want): return f'{len(G)} lines, it should be {len(want)}'
    m = re.search(r'passed (\d+) cards', q.stderr); top = 10 * N + 200 * len(K)
    if not m: return 'nothing about cards passed'
    if not N // 3 < int(m[1]) <= top: return f'passed {m[1]} cards, at most {top}'
    return 'the desk is right'
print(main(*sys.argv[1:]))
