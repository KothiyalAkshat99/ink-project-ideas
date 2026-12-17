"""parts_judge.py PROGRAM WORKDIR FOLDER : FOLDER/ways.txt names songs with `yes` or `no`; yes: four voices without a mistake, the fasi untouched; no: `no way`"""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import songlib as B
def main(prog, work, folder):
    os.makedirs(work); n = 0
    for l in open(folder + '/ways.txt').read().splitlines():
        name, way = l.split()
        for s in ('1', '2', '3') if way == 'yes' else ('1',):
            f = f'{work}/{name}{s}'; r = subprocess.run([*prog.split(), 'parts', f'{folder}/{name}', '--seed', s, '--out', f], capture_output=True, text=True, timeout=200)
            if way == 'no':
                if r.returncode == 0 or 'no way' not in r.stdout + r.stderr: return f'{name}: exit code {r.returncode}, {(r.stdout + r.stderr)[:100]!r}, there is no way'
                continue
            if r.returncode: return f'{name}: exit code {r.returncode}: {r.stderr[:200]}, there is a way'
            try: a, b = B.read(f'{folder}/{name}'), B.read(f)
            except ValueError as e: return f'{name}: {e}'
            if a['v']['fasi'] != b['v'].get('fasi') or any(a[k] != b[k] for k in ('title', 'key', 'time', 'speed')): return f'{name}: the fasi or the first lines are not the same'
            w = B.four(b)
            if w: return f'{name}, seed {s}: {w}'
        n += 1
    return f'all {n} right'
if __name__ == '__main__': print(main(*sys.argv[1:]))
