"""play_judge.py PROGRAM BOXFILE KINDS SHARED SEED WORKDIR PLAN : plays the game. PLAN is a row of r (right), w (wrong), t (ten times too much: what it says has to be what `trace` says), q. The program is started again for every answer, with all answers until then."""
import sys, os, re, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kind_judge as J
def play(prog, box, kinds, shared, seed, work, plan):
    os.makedirs(work, exist_ok=True); B = []; lang = 'en'
    for l in open(box, encoding='utf-8'):
        w = l.split()
        if w[:1] == ['lang']: lang = w[1]
        elif len(w) == 3 and w[2].isdigit() and w[0] != '#': B.append([w[0], w[1], int(w[2])])
    K = {b[1]: J.Kind(f'{kinds}/{b[1]}.kind', shared) for b in B}; keys = []; drawn = right = 0; seen = set(); colours = set(); shown = 0
    def run():
        f = f'{work}/keys.txt'; open(f, 'w', encoding='utf-8').write(''.join(k + '\n' for k in keys)); r = subprocess.run([*prog.split(), 'play', box, '--kinds', kinds, '--shared', shared, '--seed', seed, '--keys', f], capture_output=True, text=True, timeout=60)
        return r.stdout.rstrip('\n').split('\n\n') if r.returncode == 0 else [f'exit code {r.returncode}: {r.stderr[:200]}']
    for step in range(len(plan) + 1):
        R = run(); left = sum(b[2] for b in B)
        if not left: return 'a good game' if R[-1] == f'The box is empty. {drawn} drawn, {right} right.' else f'at the end: {R[-1]!r}'
        L = R[-1].split('\n'); n = drawn + 1
        if len(R) != n or len(L) != 4: return f'round {n}: {len(R)} rounds, {len(L)} lines: {L[-1][:100]}'
        if L[0] != 'In the box: ' + ', '.join(f'{b[0]} {b[2]}' for b in B if b[2]): return f'round {n}: {L[0]!r}'
        b = [b for b in B if L[1] == f'You draw {b[0]}.' and b[2]]
        if not b: return f'round {n}: {L[1]!r}'
        b = b[0]; k = K[b[1]]; V = k.read(L[2], lang); colours.add(b[0])
        if V is None: return f'round {n}: not a problem of {b[1]}: {L[2][:80]}'
        if L[3] != f'{left} left in the box. {drawn} drawn, {right} right.': return f'round {n}: {L[3]!r}'
        q = (b[1], tuple(V.items()))
        if q in seen: return f'round {n}: the same problem again'
        seen.add(q); c = plan[step] if step < len(plan) else 'q'
        if c == 'q':
            keys.clear()
            for s in range(1, 31): seed = str(s); colours |= {m for m in re.findall(r'(?m)^You draw (\S+)\.$', run()[0])}  # one game may be all red by luck; thirty first marbles are not
            return f'a good game, {len(colours)} colours'
        # ask for the answer by typing nonsense, then type it or something else
        keys.append('12345678 ' + k.u); X = [r for r in run()][n - 1].split('\n'); keys.pop(); m = re.fullmatch(r'It is (.+)\. The marble goes back(?:, and another (\w+) one with it)?\.', X[-1])
        if not m: return f'round {n}: {X[-1]!r}'
        a = k.wrong(V, k.find + ' = ' + m[1])
        if a: return f'round {n}: {a}'
        e = re.fullmatch(r'(\S+)(?: x 10\^(-?\d+))?( .+)?', m[1]); ten = f'{e[1]} x 10^{int(e[2] or 0) + 1}{e[3] or ""}'; keys.append(m[1] if c == 'r' else ten if c == 't' else '12345678 ' + k.u); X = run()[n - 1].split('\n'); drawn += 1
        if X[:3] != L[:3] or X[3] != '> ' + keys[-1]: return f'round {n}: something else after the answer'
        if c == 'r':
            if X[4:] != ['Right. The marble is yours.']: return f'round {n}: {X[4:]}'
            right += 1; b[2] -= 1
        else:
            more = b[2] < 5
            if not X[4].startswith('No') or X[5] != f'It is {m[1]}. The marble goes back' + (f', and another {b[0]} one with it.' if more else '.'): return f'round {n}: {X[4:]}'
            b[2] += more
            if c == 't':
                t = subprocess.run([*prog.split(), 'trace', f'{kinds}/{b[1]}.kind', '--shared', shared, '--with', ','.join(f'{x}={V[x]}' for x in V if k.v[x][0] == 'pick'), '--said', ten], capture_output=True, text=True).stdout.split('\n')
                if len(t) < 2 or X[4] != 'No: ' + t[1].strip(): return f'round {n}: {X[4]!r}, trace says {t}'
    return 'a good game'
print(play(*sys.argv[1:]))
