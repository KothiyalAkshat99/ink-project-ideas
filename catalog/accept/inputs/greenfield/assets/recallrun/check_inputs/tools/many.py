"""many.py PROGRAM TABLE WORKDIR NAME=PATH ... : copies the folders to WORKDIR/NAME and runs the lines of TABLE one after the other (arguments with tabs between, {NAME} is the copy). `cat` and a path: prints this file. `write`, a path, text: writes it. `[stopped]` after a run whose exit code is not 0."""
import sys, os, shutil, subprocess
prog, table, work, *names = sys.argv[1:]; D = {}
for n in names: k, p = n.split('=', 1); D[k] = f'{work}/{k}'; os.makedirs(work, exist_ok=True); (shutil.copytree if os.path.isdir(p) else shutil.copy)(p, D[k])
for l in open(table, encoding='utf-8').read().splitlines():
    a = l.split('\t')
    for n, p in D.items(): a = [x.replace('{' + n + '}', p) for x in a]
    a = [x.replace('{w}', work) for x in a]
    if a[0] == 'cat': print(open(a[1], encoding='utf-8').read() if os.path.exists(a[1]) else 'no such file\n', end=''); continue
    if a[0] == 'write': os.makedirs(os.path.dirname(a[1]), exist_ok=True); open(a[1], 'w', encoding='utf-8').write(a[2] + '\n'); continue
    r = subprocess.run([*prog.split(), *a], capture_output=True, text=True, encoding='utf-8', timeout=100); sys.stdout.write(r.stdout + ('' if r.returncode == 0 else '[stopped]\n')); sys.stdout.flush()
