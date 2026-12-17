"""box_judge.py PROGRAM BEFORE AFTER WORKDIR [GONE] : BEFORE and AFTER have kinds/ and shared/, BEFORE also papers/. Prints all papers into a box, corrects, prints again, prints a third time.
GONE: name of a paper that cannot be printed any more."""
import sys, os, re, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kind_judge as J
def rd(p): return open(p, encoding='utf-8').read()
def blocks(t): return t.rstrip('\n').split('\n\n')[1:]
def main(prog, before, after, work, gone=None):
    run = lambda *a: subprocess.run([*prog.split(), *a], capture_output=True, text=True, timeout=120); os.makedirs(work + '/old'); N = sorted(f[:-6] for f in os.listdir(before + '/papers') if f.endswith('.paper')); box = work + '/box'
    for n in N:
        r = run('paper', f'{before}/papers/{n}.paper', '--kinds', before + '/kinds', '--shared', before + '/shared', '--out', f'{work}/old/{n}.txt', '--answers', f'{work}/old/{n}-answers.txt', '--box', box)
        if r.returncode: return f'{n}: exit code {r.returncode}: {r.stderr[:200]}'
    r = run('reprint', '--box', box, '--kinds', after + '/kinds', '--shared', after + '/shared', '--out', work + '/new'); L = r.stdout.rstrip('\n').split('\n')
    if r.returncode != (1 if gone else 0) or len(L) != len(N): return f'reprint: exit code {r.returncode}, {len(L)} lines: {(r.stdout + r.stderr)[:300]}'
    kept = fresh = quiet = 0
    for n, l in zip(N, L):
        if n == gone:
            if not l.startswith(n + ': ') or '.kind' not in l or os.path.exists(f'{work}/new/{n}.txt'): return f'{n} cannot be printed: {l}'
            continue
        w = J.paper(f'{before}/papers/{n}.paper', after + '/kinds', f'{work}/new/{n}.txt', f'{work}/new/{n}-answers.txt', after + '/shared')
        if not w.startswith('a good paper'): return f'{n}, printed again: {w}'
        I = []; lang = 'en'; ch = False
        for x in rd(f'{before}/papers/{n}.paper').split('\n'):
            y = x.split()
            if y[:1] == ['lang']: lang = y[1]
            if y == ['choices']: ch = True
            if len(y) == 2 and y[0].isdigit(): I += [y[1]] * int(y[0])
        a, b = (rd(f'{work}/{d}/{n}.txt') for d in ('old', 'new')); c, d = (rd(f'{work}/{d}/{n}-answers.txt') for d in ('old', 'new')); A, B = blocks(a), blocks(b); C, D = c.rstrip('\n').split('\n')[2:], d.rstrip('\n').split('\n')[2:]; chg = [i + 1 for i in range(len(I)) if A[i] != B[i]]; ans = [i + 1 for i in range(len(I)) if C[i] != D[i]]; new = []
        for i, k in enumerate(I):
            o, m = J.Kind(f'{before}/kinds/{k}.kind', before + '/shared'), J.Kind(f'{after}/kinds/{k}.kind', after + '/shared'); tx = lambda b: ' '.join(x[4:] for x in (b.split('\n')[:-4] if ch else b.split('\n'))); V, U = o.read(tx(A[i]), lang), m.read(tx(B[i]), lang); p = lambda V, K: {x: J.Fr(y) for x, y in V.items() if K.v[x][0] == 'pick'}; V_, U_ = p(V, o), p(U, m)
            Z = {x: f'{y:.{max(len(q.partition(".")[2]) for q in (m.v[x][1], m.v[x][3]))}f}' if x in m.v else '0' for x, y in ((x, float(y)) for x, y in V_.items())}; t = {x: v[4] for x, v in o.v.items() if v[0] == 'pick'} == {x: v[4] for x, v in m.v.items() if v[0] == 'pick'}; w = m.wrong(Z, '') if t else 'other picks'; w = None if w and w.startswith('the answer is written') else w; maybe = False
            if ch and not w and not m.eq: few = [not J.four(m, Z, d) for d in (2, 12)]; w = 'not four answers' if all(few) else None; maybe = few[0] != few[1]  # it looks the same when written with few digits: both are right
            if maybe: w = None if V_ == U_ else 'not four answers'
            if w:
                new.append(i + 1); fresh += 1
                if V_ == U_: return f'{n}, problem {i + 1}: {w}, and it has the same numbers'
            elif V_ != U_: return f'{n}, problem {i + 1}: {k} had {dict(V)} and now has {dict(U)}, and nothing was wrong with the numbers'
            else: kept += 1
        s = lambda w, L: [w + ' ' + ' '.join(map(str, L))] if L else []
        want = f'{n}: ' + (', '.join(s('changed', chg) + s('answers', ans) + s('new numbers', new)) or 'the same')
        if l != want: return f'it says {l!r}, it is {want!r}'
        if a == b and c == d: quiet += 1
        elif not chg and not ans: return f'{n}: not the same to the byte'
    r2 = run('reprint', '--box', box, '--kinds', after + '/kinds', '--shared', after + '/shared', '--out', work + '/third')
    if [x for x in r2.stdout.rstrip('\n').split('\n') if not x.startswith(f'{gone}: ')] != [f'{n}: the same' for n in N if n != gone]: return f'a third time: {r2.stdout[:300]}'
    for n in N:
        if n != gone and rd(f'{work}/new/{n}.txt') != rd(f'{work}/third/{n}.txt'): return f'{n}: the third time is not the second'
    return f'good: {quiet} papers the same, ' + ('some' if kept else 'no') + ' numbers kept, ' + ('some' if fresh else 'no') + ' new'
print(main(*sys.argv[1:]))
