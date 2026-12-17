"""many.py PROGRAM TABLE NAME=PATH ... : runs the program once for each line of TABLE (arguments with tabs between, {NAME} is a path) and prints what it prints; `[stopped]` after a run that ended with an exit code that is not 0"""
import sys, subprocess
prog, table, *names = sys.argv[1:]; D = dict(n.split('=', 1) for n in names)
for l in open(table, encoding='utf-8').read().splitlines():
    a = l.split('\t')
    for n, p in D.items(): a = [x.replace('{' + n + '}', p) for x in a]
    r = subprocess.run([*prog.split(), *a], capture_output=True, text=True, encoding='utf-8', timeout=60); sys.stdout.write(r.stdout + ('' if r.returncode == 0 else '[stopped]\n'))
