"""power_judge.py PROGRAM BOARD HITS LINES SAID WORKDIR [log] : pulls the plug at every write and looks at what is left.
LINES has the line after 0, 1, 2 ... picks; SAID one per line "picks<TAB>day file<TAB>text of the log line"."""
import sys, os, subprocess, shutil
prog, board, hits, lines, said, work = sys.argv[1:7]; log = len(sys.argv) > 7; os.makedirs(work, exist_ok=True)
L = open(lines, encoding='utf-8').read().split('\n')[:-1]; S = [l.split('\t') for l in open(said, encoding='utf-8').read().split('\n')[:-1]]; empty = work + '/none.txt'; open(empty, 'w').close()
def run(h, k, d):
    e = dict(os.environ); e.pop('SPEAKBOARD_PLUG', None)
    if k: e['SPEAKBOARD_PLUG'] = str(k)
    return subprocess.run([prog, 'run', board, h, '--keep', d + '/keep', *(['--log', d + '/log', '--day', '2026-08-29', '--from', '23:58'] if log else [])], capture_output=True, text=True, env=e, timeout=60)
def logged(d):
    o = []
    for f in [f for f in sorted(os.listdir(d + '/log')) if f.endswith('.txt')] if os.path.isdir(d + '/log') else []: o += [(f, x) for x in open(d + '/log/' + f, encoding='utf-8').read().split('\n') if x]
    return o
def look(d, r, what):
    m = sum(1 for x in r.stdout.split('\n') if '\tcell\t' in x); q = subprocess.run([prog, 'line', d + '/keep'], capture_output=True, text=True)
    if q.returncode: return f'{what}: line does not answer: {(q.stdout + q.stderr).strip()[:120]}'
    got = q.stdout.rstrip('\n'); ok = [i for i in (m, m + 1) if i < len(L) and L[i] == got]
    if not ok: return f'{what}: {m} picks were printed, the line should be {L[m]!r}, it is {got!r}'
    return ok
def main():
    k = 0
    while True:
        k += 1; d = f'{work}/k{k}'; r = run(hits, k, d)
        if r.returncode == 0:
            if k < 4: return 'the plug does nothing'
            break
        if r.returncode != 9: return f'plug {k}: exit code {r.returncode}: {r.stderr.strip()[:200]}'
        ok = look(d, r, f'plug {k}')
        if isinstance(ok, str): return ok
        # and once more while it starts again
        for j in (0, 1, 2):
            if j == 0: shutil.copytree(d, d + '.as-it-was')
            else: shutil.rmtree(d); shutil.copytree(d + '.as-it-was', d)
            e = d; z = run(empty, j, e)
            if j and z.returncode == 0: continue
            if z.returncode not in (0, 9): return f'plug {k}, start again: exit code {z.returncode}: {z.stderr.strip()[:200]}'
            if z.returncode == 9: z = run(empty, 0, e)
            if z.returncode: return f'plug {k}, {j}, start again: exit code {z.returncode}: {z.stderr.strip()[:200]}'
            end = z.stdout.rstrip('\n').split('\t')[-1]
            if end not in [L[i] for i in ok]: return f'plug {k}, start again: the line was {L[ok[0]]!r}, now it is {end!r}'
            if log:
                g = logged(e); want = [[(f, x) for n, f, x in S if int(n) <= i] for i in ok]
                if g not in want: return f'plug {k}, {j}, start again: in the log there are {len(g)} lines, {len(want[0])} were said' + (f' (last {g[-1][1]!r})' if g else '')
        shutil.rmtree(d); shutil.rmtree(d + '.as-it-was')
        if k > 3000: return 'it never ends'
    return f'nothing is lost, {"enough" if k > 4 else "few"} plugs'
print(main()); shutil.rmtree(work, ignore_errors=True)
