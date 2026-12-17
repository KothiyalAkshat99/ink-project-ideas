"""sync_judge.py PROGRAM SEED WORKDIR WHAT : a log is cut into two or three devices; they meet in some order, go on, meet again.
WHAT: two (phone and laptop), stick (three folders, and one that is only carried), day (the same cards on both on the same study day), undo, reset (the phone counts from 1 again), broken (half lines), where (flights)"""
import sys, os, random, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sched as S
NOW = '2026-03-05T21:00:00+06:30'; O = 23400
def main(prog, seed, work, what):
    r = random.Random(f'{seed}{what}'); cards = [f'word-{i:02}' for i in range(40)]; P = S.person(int(seed), cards, 60, 14, S.moment('2025-12-30T04:00:00+06:30')[0]); D = ['laptop', 'phone'] + (['tablet', 'stick'] if what == 'stick' else []); W = [('2026-02-10T09:00:00+06:30', '+08:00', 'Singapore'), ('2026-02-21T19:30:00+08:00', '+06:30', 'Mandalay')] if what == 'where' else []
    where = [(S.moment(a)[0], int(b[1:3]) * 3600 + int(b[4:]) * 60) for a, b, _ in W]; num = dict.fromkeys(D, 0); lines = []; w = lambda p, t: open(f'{work}/{p}', 'w', encoding='utf-8').write(t)
    for k, (t, c, a, s, _) in enumerate(P):
        d = r.choice([x for x in D if x != 'stick'])
        if what == 'reset' and d == 'phone' and k > len(P) * .6 and num.get('r') is None: num['phone'] = 0; num['r'] = 1
        num[d] += 1; z = None if d == 'phone' else O; lines.append((k, d, f'{S.stamp(t, z)} {d}-{num[d]} {c} {a} {s}')); q = r.random()
        if what in ('day', 'stick') and q < .35: e = r.choice([x for x in D if x not in ('stick', d)]); num[e] += 1; t2 = t + r.choice((-5400, 60, 3600, 12000)); lines.append((k, e, f'{S.stamp(t2, None if e == "phone" else O)} {e}-{num[e]} {c} {r.choice(("good", "good", "hard", "again"))} 5'))
        if what == 'undo' and q < .2: num[d] += 1; lines.append((k, d, f'{S.stamp(t + 3, z)} {d}-{num[d]} undo {d}-{num[d] - 1}'))
    os.makedirs(work); w2 = os.makedirs; 
    for d in D: w2(f'{work}/{d}'); w(f'{d}/device.txt', d + '\n'); w(f'{d}/log.txt', '')
    w2(work + '/decks'); w('decks/words.cards', ''.join(f'card {c}\nask {c}?\nsay {c}.\n\n' for c in cards))
    if W: w('phone/where.txt', ' '.join(W[1]) + '\n' + ' '.join(W[0]) + '\n'); w('laptop/where.txt', ' '.join(W[0]) + '\n')
    def run(*a): q = subprocess.run([*prog.split(), *a, '--now', NOW, '--decks', work + '/decks'], capture_output=True, text=True, timeout=100); return q.returncode, q.stdout, q.stderr
    have = {d: set() for d in D}; parts = 4; junk = 0; order = lambda X: sorted(X, key=lambda l: (S.moment(l.split()[0])[0], l.split()[1].rsplit('-', 1)[0], int(l.split()[1].rsplit('-', 1)[1]), l))
    def meet(a, b):
        nonlocal junk
        x, y = have[b] - have[a], have[a] - have[b]; rc, o, e = run('sync', '--me', f'{work}/{a}', '--with', f'{work}/{b}'); have[a] |= x; have[b] |= y; out = ''.join(l + '\n' for l in order(have[a]))
        if rc or o != f'{len(x)} new here, {len(y)} new there\n': return f'{a} meets {b}: exit code {rc}, it says {(o + e)[:200]!r}, it is {len(x)} and {len(y)}'
        if junk and e.count('not a review') != junk: return f'{junk} broken lines, it says {e[:300]!r}'
        junk = 0
        for d in (a, b):
            t = open(f'{work}/{d}/log.txt', encoding='utf-8').read()
            if t != out: L = t.split('\n'); return f'{a} has met {b}: {d} has {len(L) - 1} lines for {len(have[a])}, or another order: ' + next((repr(u) for u, v in zip(L, out.split('\n')) if u != v), '')
    for n in range(parts):
        for k, d, l in lines:
            if k * parts // len(P) == n:
                with open(f'{work}/{d}/log.txt', 'a', encoding='utf-8') as f: f.write(l + '\n')
                have[d].add(l)
        if what == 'broken':
            for d in D: open(f'{work}/{d}/log.txt', 'a').write(r.choice(('2026-02-11T15:07:1', '2026-02-11T15:07:12Z phone-9 word-0', '\0\0\0\0')) + (r.choice(('\n', '')))); junk += 1
            if n == 1: open(f'{work}/laptop/log.txt', 'a').write('\n2026-02-30T15:07:12Z laptop-9 word-01 good 4\n'); junk += 1
        M = [('laptop', 'phone'), ('phone', 'laptop')] if what != 'stick' else r.sample([(a, b) for a in D for b in D if a != b], 4)
        for a, b in M[:1 if what != 'stick' else 9] + (M[1:] if n == 2 and what != 'stick' else []):
            e = meet(a, b)
            if e: return e
        for d in D:
            if run('plan', '--me', f'{work}/{d}')[1] != S.plan(have[d], cards, O, where): g, t = run('plan', '--me', f'{work}/{d}')[1].split('\n'), S.plan(have[d], cards, O, where).split('\n'); return f'part {n + 1}, the plan of {d}: ' + next((f'{u!r}, it is {v!r}' for u, v in zip(g + [''] * 50, t) if u != v), 'more lines')
    if what == 'stick':
        for a, b in (('laptop', 'stick'), ('stick', 'phone'), ('tablet', 'stick'), ('stick', 'laptop'), ('phone', 'stick')):
            e = meet(a, b)
            if e: return e
        if len({len(x) for x in have.values()}) != 1 or len({run('plan', '--me', f'{work}/{d}')[1] for d in D}) != 1: return 'not the same plan everywhere'
    if W and len({open(f'{work}/{d}/where.txt').read() for d in D}) != 1: return 'where.txt is not the same'
    return 'the same plan everywhere'
print(main(*sys.argv[1:]))
