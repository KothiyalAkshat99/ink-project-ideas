"""job_judge.py PROGRAM WORKDIR JOBFOLDER JOB RESULTS SEEDS JAM SHOP ... : the job with each shop ("sorter 2, tabulator 1") and SEEDS seeds: files as in RESULTS to the byte, and a log that could have happened"""
import sys, os, re, shutil, subprocess
NEED = {'sort': 'sorter', 'copy': 'reproducer', 'merge': 'collator', 'tab': 'tabulator'}
def steps(path):
    S = {}
    for n, l in enumerate(open(path).read().split('\n'), 1):
        w = l.split()
        if not w or w[0][0] == '#': continue
        if w[1:3] == ['=', 'deck']: S[n] = ('deck', [], [w[0]])
        elif w[0] == 'sort': S[n] = ('sort', [w[1]], [])
        elif w[0] == 'tab': S[n] = ('tab', [w[1]], [])
        elif w[0] == 'keep': S[n] = ('keep', [w[1]], [])
        elif w[2] == 'copy': S[n] = ('copy', [w[3]], [w[0]])
        else: S[n] = ('merge', w[3:5], [w[0]])
    return S
def log(L, S, shop, jam):
    """None if this could have happened"""
    need = {}
    for j in S:
        ch = set(S[j][2]) | (set(S[j][1]) if S[j][0] in ('sort', 'merge') else set()); need[j] = {i for i in S if i < j and ((set(S[i][2]) | (set(S[i][1]) if S[i][0] in ('sort', 'merge') else set())) & set(S[j][1] + S[j][2]) or ch & set(S[i][1]))} - {i for i in S if S[i][0] == 'deck'}
    done = set(); busy = {}; now = 0; jams = {}; both = 0; free = lambda: [j for j in S if S[j][0] in NEED and j not in done and j not in [x[0] for x in busy.values()] and need[j] <= done and not set(S[j][1]) & {t for x in busy.values() for t in S[x[0]][1]} and sum(m[0] == NEED[S[j][0]] for m in busy) < shop.get(NEED[S[j][0]], 0)]
    for l in L:
        m = re.fullmatch(r'(\d+) (?:(\w+) (\d+) (begins|ends|jams)|carry) line (\d+)', l)
        if not m: return f'{l!r} in the log'
        t, j = int(m[1]), int(m[5])
        if t < now: return f'{l!r}: the clock goes back'
        if t > now and free(): return f'before {l!r}: line {free()[0]} could have been done and a machine stood there'
        now = t
        if j not in S: return f'{l!r}: there is no such line'
        k, use, out = S[j]
        if m[4] in (None, 'begins'):
            if j in done: return f'{l!r}: done already'
            if not need[j] <= done: return f'{l!r}: line {min(need[j] - done)} is not done yet'
            if set(use) & {x for b in busy.values() for x in S[b[0]][1]}: return f'{l!r}: this tray is at another machine'
        if m[4] is None:
            if k != 'keep': return f'{l!r}: nothing to carry'
            done.add(j); continue
        mc = (m[2], int(m[3]))
        if NEED.get(k) != m[2] or not 1 <= mc[1] <= shop.get(m[2], 0): return f'{l!r}: wrong machine'
        if m[4] == 'begins':
            if mc in busy: return f'{l!r}: this machine is busy'
            busy[mc] = (j, t); both = max(both, len(busy))
        else:
            if busy.get(mc, (0,))[0] != j: return f'{l!r}: it has not begun there'
            busy.pop(mc)
            if m[4] == 'jams':
                jams[j] = jams.get(j, 0) + 1
                if not jam or jams[j] > 3: return f'{l!r}: a jam too many'
            else: done.add(j)
    left = [j for j in S if j not in done and S[j][0] != 'deck']
    return (f'line {left[0]} is not done' if left else 'something is still on a machine' if busy else None), both, sum(jams.values())
def main(prog, work, folder, job, results, seeds, jam, *shops):
    os.makedirs(work); S = steps(f'{folder}/{job}'); R = {f: open(f'{results}/{f}', 'rb').read() for f in os.listdir(results)}; most = jams = 0; logs = set()
    for sh in shops:
        shop = {p.split()[0]: int(p.split()[1]) for p in sh.split(',')}
        for s in range(1, int(seeds) + 1):
            o = f'{work}/o'; shutil.rmtree(o, ignore_errors=True); q = subprocess.run([*prog.split(), 'run', f'{folder}/{job}', '--shop', sh, '--seed', str(s), '--out', o] + (['--jam', jam] if jam != '0' else []), capture_output=True, text=True, timeout=200); w = f'{sh}, seed {s}: '
            if q.returncode: return w + f'exit code {q.returncode}: {q.stderr[:200]}'
            F = sorted(os.listdir(o))
            if F != sorted([*R, 'log.txt']): return w + f'files {F}'
            for f, b in R.items():
                if open(f'{o}/{f}', 'rb').read() != b: return w + f'{f} is another one'
            t = open(o + '/log.txt').read(); e = log(t.split('\n')[:-1], S, shop, jam != '0')
            if isinstance(e, str): return w + e
            if e[0]: return w + e[0]
            most = max(most, e[1]); jams += e[2]; logs.add((sh, t))
    if len(logs) < len(shops) * int(seeds) // 2: return 'the seed changes nothing'
    if most < 2: return 'never two machines at the same time'
    if jam != '0' and not jams: return 'nothing ever jams'
    return 'one result'
print(main(*sys.argv[1:]))
