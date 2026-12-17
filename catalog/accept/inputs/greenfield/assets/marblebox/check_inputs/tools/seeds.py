"""seeds.py PROGRAM KIND LANG HOWMANY DIFFERENT [EVERY] : `problem KIND --seed S --answer` for many seeds. Each a good problem, the same seed the same, at least DIFFERENT different ones; with EVERY: each value of each pick at least once."""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kind_judge as J
def main(prog, kind, lang, many, diff, every=''):
    k = J.Kind(kind); S = set(); V = {}
    def one(s): r = subprocess.run([*prog.split(), 'problem', kind, '--seed', str(s), '--lang', lang, '--answer'], capture_output=True, text=True, encoding='utf-8', timeout=120); return r.returncode, r.stdout, r.stderr
    for s in range(1, int(many) + 1):
        rc, o, e = one(s); L = o.rstrip('\n').split('\n')
        if rc or len(L) != 2: return f'seed {s}: exit code {rc}, {len(L)} lines: {(o + e)[:200]}'
        v = k.read(L[0], lang)
        if v is None: return f'seed {s}: not a problem of this kind: {L[0][:80]}'
        w = k.wrong(v, L[1])
        if w: return f'seed {s}: {w}'
        if s < 4 and one(s)[1] != o: return f'seed {s}: another problem the second time'
        S.add(tuple(v.items()))
        for a, b in v.items(): V.setdefault(a, set()).add(b)
    if len(S) < int(diff): return f'only {len(S)} different ones in {many}'
    if every:
        for n, d in k.v.items():
            if d[0] == 'pick' and len(V[n]) != int((J.Fr(d[2]) - J.Fr(d[1])) / J.Fr(d[3])) + 1: return f'{n}: only {sorted(V[n])} in {many} problems'
    return 'good ones'
print(main(*sys.argv[1:]))
