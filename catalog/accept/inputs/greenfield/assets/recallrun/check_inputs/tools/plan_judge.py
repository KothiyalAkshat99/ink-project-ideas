"""plan_judge.py PROGRAM SEED WORKDIR WHAT DECKS : plans by the model and by what is built on what, on a log of somebody who forgets.
WHAT: model (the interval is the last day the model still gives as much as asked), back (boxes, model, boxes), one | late | undone | several | modelled (a lapse moves only what stands on it)"""
import sys, os, re, random, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sched as S
NOW = '2026-03-05T21:00:00+06:30'; O = 23400; TODAY = S.night(*S.moment(NOW))
def main(prog, seed, work, what, decks):
    N = S.needs_of(decks); names = list(N); r = random.Random(f'{seed}{what}'); cards = names[:]; order = []
    while len(order) < len(names): order += [c for c in names if c not in order and all(x in order for x in N[c])]
    P = S.person(int(seed), order, 150, 25, S.moment('2025-10-01T04:00:00+06:30')[0]); L = S.log(P, 'laptop'); me = work + '/me'; os.makedirs(me); log = me + '/log.txt'; w = lambda p, t: open(f'{me}/{p}', 'w').write(t); w('log.txt', ''.join(l + '\n' for l in L))
    def run(*a, t=('--now', NOW)): q = subprocess.run([*prog.split(), *a, *t, '--me', me, '--decks', decks], capture_output=True, text=True, timeout=100); return q.stdout if q.returncode == 0 else f'exit code {q.returncode}: {(q.stdout + q.stderr)[:300]}'
    def lines(t): return {l.split()[0]: l for l in t.rstrip('\n').split('\n')}
    boxes = run('plan')
    if boxes != S.plan(L, names, O, N=N) and not (what in ('model', 'back') and boxes == S.plan(L, names, O)): a, b = boxes.split('\n'), S.plan(L, names, O, N=N).split('\n'); return f'the plan with boxes: {[(x, y) for x, y in zip(a, b) if x != y][:1]}'
    last = {}
    for l in L: last[l.split()[2]] = l.split()
    if what in ('model', 'back', 'modelled'):
        e = run('fit')
        if e.startswith('exit'): return e
    if what == 'model':
        total = []
        for want in (90, 75, 96):
            w('plan.txt', f'model {want}\n'); G = lines(run('plan')); ask = []; iv = 0
            if list(G) != list(lines(boxes)): return f'model {want}: {len(G)} cards, {str(G)[:200]}'
            for c, l in G.items():
                m = re.fullmatch(r'\S+  interval (\d+)  due (\S+)  answers \d+  again \d+', l); d = S.night(*S.moment(last[c][0]))
                if not m: return l
                if last[c][3] == 'again':
                    if m[1] != '0' or m[2] != S.stamp(S.moment(last[c][0])[0] + 600, O): return f'model {want}: {l}, the last answer was again'
                    continue
                i = int(m[1]); iv += i
                if not 1 <= i <= 365 or m[2] > S.date(d + i): return f'model {want}: {l}, answered on {S.date(d)}'
                ask += [(c, i, want, d + i), (c, i, want, d + i + 1)]
            open(work + '/ask', 'w').write(''.join(f'{S.date(x[3])} {x[0]}\n' for x in ask)); g = [float(x.split()[2]) for x in run('guess', '--ask', work + '/ask').split('\n') if len(x.split()) == 3]; total.append(iv)
            if len(g) != len(ask): return 'guess does not answer'
            for k in range(0, len(g), 2):
                c, i, _, _ = ask[k]
                if i > 1 and g[k] < want / 100 - .0001 or i < 365 and g[k + 1] > want / 100 + .0001: return f'model {want}: {c} has interval {i}, the model gives {g[k]} on this day and {g[k + 1]} the day after'
        if not total[1] > total[0] > total[2]: return f'days planned for 90, 75, 96: {total}'
        return 'as far as the model allows'
    if what == 'back':
        w('plan.txt', 'model 85\n'); a = run('plan'); w('plan.txt', 'boxes\n'); b = run('plan'); return 'boxes again, to the byte' if b == boxes and a != boxes else 'the plan is the same with both' if a == boxes else 'boxes are not the old boxes'
    # lapses
    if what == 'modelled': w('plan.txt', 'model 92\n')
    before = run('plan'); B = lines(before); low = {}; [low.__setitem__(x, set(N[x]).union(*(low[y] for y in N[x]))) for x in order]; up = lambda c: {x for x in names if c in low[x]}; live = [c for c in names if c in B and ' interval 0 ' not in B[c]]; far = [c for c in live if any(x in B and B[x].split()[4] > S.date(TODAY + 8) for x in up(c))]
    if not far: return 'nothing stands on anything here'
    def add(l, **k): L.append(l); open(log, 'a').write(l + '\n')
    n = len(L)
    def same_others(C, A):
        hit = set().union(*(up(c) | {c} for c in C))
        for c in B:
            if c not in hit and B[c] != A.get(c): return f'{c} has nothing to do with {", ".join(C)}: {B[c]!r} became {A.get(c)!r}'
        return None if sum(A[c] != B[c] for c in hit if c in B and c not in C) else 'nothing moved'
    if what == 'modelled':
        c = max(far, key=lambda c: len(up(c) & set(B))); add(f'2026-03-05T20:00:00+06:30 laptop-{n + 1} {c} again 4'); A = lines(run('plan')); e = same_others([c], A)
        if e: return e
        dist = {c: 0}; ring = [c]
        while ring: ring = [x for y in ring for x in names if y in N[x] and x not in dist and not dist.update({x: dist[y] + 1})]
        for x in up(c) & set(B):
            b, a = B[x].split(), A[x].split(); q = b[4] if 'T' in b[4] else min(b[4], S.date(TODAY + 2 * dist[x]))
            if a != b[:4] + [q] + b[5:]: return f'{B[x]!r} became {A[x]!r}, it is {q}'
        return 'only what stands on it'
    T = ['2026-03-05T20:00:00+06:30'] if what in ('one', 'undone') else ['2026-02-12T23:00:00+06:30'] if what == 'late' else ['2026-03-05T20:00:00+06:30', '2026-03-04T23:30:00+06:30', '2026-03-03T01:30:00+06:30']; C = r.sample(far, min(len(far), len(T)))
    for t, c in zip(T, C): add(f'{t} phone-{len(L)} {c} again 4')
    a = run('plan'); t = S.plan(L, names, O, N=N)
    if a != t: return f'after {what}: {[(x, y) for x, y in zip(a.split(chr(10)), t.split(chr(10))) if x != y][:1]}'
    if what != 'late' or 1:
        e = same_others(C, lines(a))
        if e and not (what == 'late' and e == 'nothing moved'): return e
    if what == 'undone':
        add(f'2026-03-05T20:05:00+06:30 phone-{len(L)} undo phone-{len(L) - 1}')
        if run('plan') != before: return 'undone, and the plan is not what it was'
    return 'only what stands on it'
print(main(*sys.argv[1:]))
