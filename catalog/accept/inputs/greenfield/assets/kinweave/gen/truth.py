#!/usr/bin/env python3
"""Writes truth/ by running every spec of this card that names a truth file through checks/<card>/reference_adapter.py with gen/ref.py in the
place of the product. usage: python3 gen/truth.py [OUTDIR]   (needs PyYAML to read the specs; standard library otherwise)
A truth file named ..._fromN.txt is the same action as it answers from session N on."""
import glob, os, re, shutil, subprocess, sys, tempfile, yaml
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CARD = os.path.basename(HERE)
CK = os.path.join(HERE, '..', '..', 'checks', CARD); OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, 'truth')


class Ctx:
    def __init__(s, src, out): s.src, s.out, s.timeout, s.inputs = src, out, 600, {}
    def run(s, cmd, stdin=None, env=None, cwd=None, timeout=None, sigint_after=None):
        e = dict(os.environ); e.update({k: str(v) for k, v in (env or {}).items()})
        p = subprocess.run(cmd if isinstance(cmd, str) else [str(c) for c in cmd], shell=isinstance(cmd, str), cwd=cwd or s.src, env=e,
                           input=stdin.encode() if isinstance(stdin, str) else stdin, capture_output=True)
        return dict(rc=p.returncode, out=p.stdout.decode('utf-8', 'replace'), err=p.stderr.decode('utf-8', 'replace'))
    def read(s, p): return open(p if os.path.isabs(p) else os.path.join(s.src, p), 'rb').read().decode('utf-8', 'replace')
    def files(s): return sorted(os.path.relpath(p, s.out) for p in glob.glob(s.out + '/**', recursive=True) if os.path.isfile(p))


def leaves(e): return sum(map(leaves, e), []) if isinstance(e, list) else leaves(e['any_of']) if 'any_of' in e else [e]
def fill(v, inp):
    if isinstance(v, str):
        for k, p in inp.items(): v = v.replace('{in:%s}' % k, p)
    return v


ns = {}; exec(compile(open(os.path.join(CK, 'reference_adapter.py')).read(), 'adapter', 'exec'), ns); ns['EXE'] = ['python3', os.path.join(HERE, 'gen', 'ref.py')]
ns['Unsupported'] = Exception; os.makedirs(OUT, exist_ok=True); done = set()
for f in sorted(glob.glob(CK + '/s*.yaml'), key=lambda p: int(re.findall(r's(\d+)\.yaml', p)[0])):
    y = yaml.safe_load(open(f))
    for sp in y.get('specs') or []:
        for e in leaves(sp['expected']):
            if 'truth' not in e or 'key' in e or e['truth'] in done: continue
            m = re.search(r'_from(\d+)\.', e['truth']); os.environ['REF_ASOF'] = m[1] if m else str(y['session']); done.add(e['truth'])
            with tempfile.TemporaryDirectory() as t:
                os.makedirs(t + '/src'); os.makedirs(t + '/out'); inp = {k: os.path.join(HERE, v) for k, v in (sp.get('inputs') or {}).items()}
                ctx = Ctx(t + '/src', t + '/out'); r = ns['act_' + sp['action']['name']](ctx, **{k: fill(v, inp) for k, v in (sp['action'].get('args') or {}).items()})
                of = e.get('of', 'result'); res = r.get('result'); res = r['out'] if res is None else res
                txt = {'out': r['out'], 'err': r['err'], 'all': r['out'] + '\n' + r['err']}.get(of, res)
                with open(os.path.join(OUT, os.path.basename(e['truth'])), 'w', encoding='utf-8') as g: g.write(txt if txt.endswith('\n') else txt + '\n')
print(len(done), 'truth files')
