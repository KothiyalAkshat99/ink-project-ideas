"""many.py PROGRAM TABLE WORKDIR NAME=PATH ... : copies the folders to WORKDIR/NAME and runs the lines of TABLE one after the other (arguments with tabs between, {NAME} is the copy, {w} the workdir). `cat` and a path: prints this file. `[stopped]` after a run whose exit code is not 0. A line that begins with `!`: what it says on the error output is printed too."""
import sys, os, shutil, subprocess
prog, table, work, *names = sys.argv[1:]; D = {}; os.makedirs(work, exist_ok=True)
for n in names: k, p = n.split('=', 1); D[k] = f'{work}/{k}'; (shutil.copytree if os.path.isdir(p) else shutil.copy)(p, D[k])
for l in open(table, encoding='utf-8').read().splitlines():
    loud = l.startswith('!'); a = l.lstrip('!').split('\t')
    for n, p in D.items(): a = [x.replace('{' + n + '}', p) for x in a]
    a = [x.replace('{w}', work) for x in a]
    if a[0] == 'cat': print(open(a[1], encoding='utf-8').read() if os.path.exists(a[1]) else 'no such file\n', end=''); continue
    r = subprocess.run([*prog.split(), *a], capture_output=True, text=True, encoding='utf-8', timeout=100); sys.stdout.write(r.stdout + (r.stderr if loud else '') + ('' if r.returncode == 0 else '[stopped]\n')); sys.stdout.flush()
