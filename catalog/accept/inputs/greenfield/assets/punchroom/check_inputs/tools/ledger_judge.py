"""ledger_judge.py PROGRAM WORKDIR SEED CARDS : a deck with signs, blanks and amounts that go around the left wheel, printed with totals at three levels; every line is compared"""
import sys, os, random, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tabsim as T
def main(prog, work, seed, n):
    os.makedirs(work); r = random.Random('ledger' + seed); D = T.deck(r, int(n), True); p = T.plan(r, True); p.tabulate = seed == '2'; open(work + '/l.deck', 'w').write('\n'.join(D) + '\n'); open(work + '/l.board', 'w').write(p.board(r))
    q = subprocess.run([*prog.split(), 'tab', work + '/l.deck', '--board', work + '/l.board'], capture_output=True, text=True, timeout=300)
    if q.returncode: return f'exit code {q.returncode}: {(q.stdout + q.stderr)[:300]}'
    L = q.stdout.split('\n')[:-1]; W = p.run(D)[0]
    for i, (a, b) in enumerate(zip(L, W), 1):
        if a != b[0]: return f'line {i}{", a total," if b[1] else ""} is\n{a!r}, it should be\n{b[0]!r}'
    return 'every line' if len(L) == len(W) else f'{len(L)} lines, it should be {len(W)}'
print(main(*sys.argv[1:]))
