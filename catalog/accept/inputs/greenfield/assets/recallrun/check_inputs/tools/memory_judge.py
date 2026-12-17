"""memory_judge.py PROGRAM SEED WORKDIR WHAT : somebody who forgets (sched.person) has answered 600 cards for a long time (better: four persons, all questions together). The program gets the log of the first part and says how sure it is about the next review of each card.
WHAT: better (than the two stupid ways), honest (does not look at the day asked for or later), falls (a later day is never higher), numbers (prints the errors). The error has to be smaller than the better of both by 0.005; numbers also says how far that is on the way to somebody who knows the true chances"""
import sys, os, math, subprocess, bisect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sched as S
def main(prog, seed, work, what):
    if what not in ('better', 'numbers'): return one(prog, seed, work, what)
    L = [one(prog, int(seed) + i, f'{work}/{i}', what) for i in range(4)]
    for x in L:
        if isinstance(x, str): return x
    n = sum(x[0] for x in L); a, t, g, z = (sum(x[0] * x[i] for x in L) / n for i in (1, 2, 3, 4)); best = min(a, t)
    if what == 'numbers': return f'{n} questions; average {a:.4f}, table {t:.4f}, program {g:.4f}, truth {z:.4f}: {(best - g) / (best - z):.2f} of the way'
    return 'clearly better' if g <= best - BOUND else f'not clearly better: {g:.4f}, the best stupid way {best:.4f}'
def one(prog, seed, work, what):
    cards = [f'word-{i:03}' for i in range(600)]; P = S.person(int(seed), cards, 420, 45, S.moment('2025-01-06T04:00:00+06:30')[0]); day = lambda r: S.night(r[0], 23400); cut = day(P[int(len(P) * .72)]); A = [r for r in P if day(r) < cut]; N = []; seen = set()
    for r in P:
        if day(r) >= cut and r[1] not in seen: seen.add(r[1]); N.append(r)
    had = {}; [had.setdefault(r[1], []).append(r) for r in A]; N = [r for r in N if r[1] in had]
    os.makedirs(work + '/me'); os.makedirs(work + '/decks'); w = lambda p, t: open(f'{work}/{p}', 'w', encoding='utf-8').write(t); w('decks/words.cards', ''.join(f'card {c}\nask {c}?\nsay {c}.\n\n' for c in cards)); LA = ''.join(l + '\n' for l in S.log(A, 'laptop')); w('me/log.txt', LA); w('ask.txt', ''.join(f'{S.date(day(r))} {r[1]}\n' for r in N))
    def run(*a): r = subprocess.run([*prog.split(), *a, '--me', work + '/me', '--decks', work + '/decks'], capture_output=True, text=True, timeout=400); return r.returncode, r.stdout, r.stderr
    def ask(f):
        rc, o, e = run('guess', '--ask', f'{work}/{f}'); G = []
        if rc: return f'guess: exit code {rc}: {e[:200]}'
        for l, q in zip(o.splitlines(), open(f'{work}/{f}').read().splitlines()):
            x = l.rsplit(' ', 1)
            if x[0] != q or not (len(x[1]) == 6 and .01 <= float(x[1]) <= .99): return f'guess says {l!r} to {q!r}'
            G.append(float(x[1]))
        return G if len(G) == len(open(f'{work}/{f}').read().splitlines()) else f'{len(G)} guesses'
    rc, o, e = run('fit')
    if rc: return f'fit: exit code {rc}: {e[:200]}'
    G = ask('ask.txt')
    if isinstance(G, str): return G
    if what == 'honest':
        LB = ''.join(l + '\n' for l in S.log(P, 'laptop')); w('me/log.txt', LB); H = ask('ask.txt'); return H if isinstance(H, str) else 'the same' if H == G else f'{sum(a != b for a, b in zip(G, H))} of {len(G)} guesses are others when the log goes on'
    if what == 'falls':
        C = [r[1] for r in N][::12]; X = (0, 1, 2, 3, 5, 8, 13, 21, 34, 60, 120, 300); w('ask2.txt', ''.join(f'{S.date(cut + x)} {c}\n' for c in C for x in X)); H = ask('ask2.txt')
        if isinstance(H, str): return H
        for i, c in enumerate(C):
            q = H[i * len(X):(i + 1) * len(X)]
            if any(b > a for a, b in zip(q, q[1:])): return f'{c}: {q}'
        return 'it falls' if sum(H[i * len(X)] - H[(i + 1) * len(X) - 1] > .05 for i in range(len(C))) > len(C) / 2 else 'it stays where it is'
    Y = [r[2] != 'again' for r in N]; loss = lambda G: sum(-math.log(min(.99, max(.01, p)) if y else 1 - min(.99, max(.01, p))) for p, y in zip(G, Y)) / len(Y); av = sum(r[2] != 'again' for r in A) / len(A); B = [[1, 2] for _ in range(7)]; b = lambda e: bisect.bisect_left((0, 1, 3, 7, 15, 31), e)
    for c, L in had.items():
        for x, y in zip(L, L[1:]): q = B[b(day(y) - day(x))]; q[0] += y[2] != 'again'; q[1] += 1
    T = [B[b(day(r) - day(had[r[1]][-1]))] for r in N]; a, t, g, z = loss([av] * len(N)), loss([x / y for x, y in T]), loss(G), loss([r[4] for r in N])
    return len(Y), a, t, g, z
BOUND = .005
if __name__ == '__main__': print(main(*sys.argv[1:]))
