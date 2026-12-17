"""mistakes.py PROGRAM TABLE WORKDIR NAME=PATH ... : like many.py; each line begins with what the message has to contain. The program has to stop, say it, and say nothing on the normal output."""
import sys, os, shutil, subprocess
prog, table, work, *names = sys.argv[1:]; D = {}; n = 0
for x in names: k, p = x.split('=', 1); D[k] = f'{work}/{k}'; shutil.copytree(p, D[k])
for l in open(table, encoding='utf-8').read().splitlines():
    say, *a = l.split('\t')
    for k, p in D.items(): a = [x.replace('{' + k + '}', p) for x in a]
    r = subprocess.run([*prog.split(), *a], capture_output=True, text=True, encoding='utf-8', timeout=100); t = r.stdout + r.stderr
    if r.returncode == 0 or say not in t or r.stdout.strip() and r.stderr.strip() or len(t.strip().split('\n')) != 1: print(f'{" ".join(a)[:80]}: exit code {r.returncode}, {t[:200]!r}, it should say {say}'); break
    n += 1
else: print(f'all {n} said')
