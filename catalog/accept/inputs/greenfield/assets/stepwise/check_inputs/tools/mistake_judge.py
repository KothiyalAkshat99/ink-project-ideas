"""mistake_judge.py PROGRAM FOLDER TABLE : runs every program of TABLE (name, line, column, what it must say) and looks where the mistake is reported"""
import sys, subprocess, re
prog, folder, table = sys.argv[1:4]; bad = []; n = 0
HARD = re.compile(r"\b(tokens?|syntax|pars(?:e|er|ing)|unexpected|expressions?|undefined|null|invalid|arguments?|strings?|booleans?|operands?|NaN|exceptions?|stack)\b", re.I)
for l in open(table, encoding='utf-8').read().split('\n'):
    if not l: continue
    name, ln, col, say = l.split('\t'); n += 1; r = subprocess.run([*prog.split(), 'run', f'{folder}/{name}.step'], capture_output=True, text=True, input='', timeout=60); t = r.stdout + r.stderr; P = re.findall(r'\.step:(\d+):(\d+):', t); w = None
    if r.returncode != 1: w = f'exit code {r.returncode}'
    elif len(P) != 1: w = f'{len(P)} places' + (f': {" ".join(":".join(p) for p in P[:4])}' if P else '')
    elif P[0] != (ln, col): w = f'place {":".join(P[0])}, it is at {ln}:{col}'
    elif say and f'`{say}`' not in t: w = f'it does not say `{say}`'
    elif '^' not in t: w = 'no ^ under the line'
    elif HARD.search(re.sub(r'\S+\.step|`[^`]*`', '', t)): w = f'a word no pupil knows: {HARD.search(re.sub(r"\S+[.]step|`[^`]*`", "", t))[0]}'
    if w: bad.append(f'{name}: {w}')
print('\n'.join([f'{len(bad)} of {n} wrong'] + bad[:12]) if bad else f'all {n} right')
