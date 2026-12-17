"""mistakes.py PROGRAM FOLDER [SHARED] : FOLDER/mistakes.txt has a kind and a line for each file with a mistake. The program has to stop, name this place, and say nothing else."""
import sys, subprocess, re
prog, d, *sh = sys.argv[1:]; n = 0
for l in open(d + '/mistakes.txt', encoding='utf-8').read().splitlines():
    k, line = l.split(); r = subprocess.run([*prog.split(), 'problem', f'{d}/{k}.kind', '--seed', '1', *(['--shared', sh[0]] if sh else [])], capture_output=True, text=True, timeout=60); t = (r.stdout + r.stderr).strip()
    if r.returncode == 0: print(f'{k}: exit code 0, {t[:100]!r}'); break
    if not re.match(rf'\S*{k}\.kind:{line}: \S', t) or len(t.split('\n')) != 1: print(f'{k}, line {line}: {t[:200]!r}'); break
    n += 1
else: print(f'all {n} found')
