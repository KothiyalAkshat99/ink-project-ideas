"""Command line over knitmodel.py, to run the hidden checks against the reference (never shipped)."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import knitmodel as K
a = sys.argv[1:]


def opt(n, d=None):
    if n in a: i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return v
    return d


def main():
    cmd = a.pop(0); st = opt('--stitches', 'stitches/taller.st'); size, sf, lang, mx = opt('--size'), opt('--sizes'), opt('--lang', 'en'), opt('--max', '5'); rows = opt('--rows')
    S = K.read_sizes(sf) if sf else {}
    def get(f):
        if size and size not in S: print(f'no size {size} in {sf}: {", ".join(S)}', file=sys.stderr); sys.exit(2)
        return K.Pattern(f, st, size, S.get(size, {}))
    if cmd == 'knit': P = get(a[0]); sys.stdout.write(K.worklist(P)); return 0
    if cmd == 'chart':
        P = get(a[0]); x, y = map(int, rows.split('-')) if rows else (1, len(P.rows)); sys.stdout.write(K.chart(P, x, y)); return 0
    if cmd == 'write': sys.stdout.write(K.leaflet(get(a[0]), lang)); return 0
    if cmd in ('read', 'prove'):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'check_inputs', 'tools')); import knittool as T
        d = K.load_stitches(st, 10**6 if cmd == 'read' else get(a[0]).edition); L = T.leaflet(open(a[-1], encoding='utf-8').read(), T.words(d))
        if cmd == 'read': sys.stdout.write(T.worklist(L)); return 0
        want = K.worklist(get(a[0])).splitlines(); got = T.worklist(L).splitlines()
        for i in range(max(len(want), len(got))):
            w, g = (want[i] if i < len(want) else ''), (got[i] if i < len(got) else '')
            if w != g: print(f'differs at {" ".join((w or g).split()[:2]) if (w or g).startswith("row") else (w or g).rsplit(" ", 1)[0]}'); return 1
        print('same'); return 0
    if cmd == 'total':
        P = get(a[0]); print(f'rows {len(P.rows)}, widest {max([P.cast] + [r[3] for r in P.rows])}, stitches {sum(len(r[4]) for r in P.rows)}'); return 0
    if cmd == 'changes':
        P = get(a[0]); new = K.load_stitches(st, 10**6); seen = {}
        for r in P.rows:
            for x in r[4]: n = x[0].split('@')[0]; seen[n] = x[1]
        for n in sorted(seen):
            e, f = seen[n], new.get(n); g = lambda e: f'uses {e["uses"]} makes {e["makes"]}'
            if f is None: print(f'{n}: {g(e)} -> gone')
            elif (e['uses'], e['makes']) != (f['uses'], f['makes']): print(f'{n}: {g(e)} -> {g(f)}')
        return 0
    if cmd == 'floats': sys.stdout.write(K.floats(get(a[0]), int(mx))); return 0
    if cmd == 'sizes':
        for n in S: P = K.Pattern(a[0], st, n, S[n]); print(f'{n}: cast on {P.cast}, {len(P.rows)} rows, widest {max([P.cast] + [r[3] for r in P.rows])}, at the end {P.end}')
        return 0
    if cmd == 'next':
        pr = opt('--piece'); undo = '--undo' in a; peek = '--peek' in a; f = [x for x in a if x[:2] != '--'] if a else []
        old = dict(l.split('=', 1) for l in open(pr).read().splitlines()) if os.path.exists(pr) else dict(file=os.path.abspath(f[0]), size=size or '', sizes=os.path.abspath(sf) if sf else '', done='0')
        S2 = K.read_sizes(old['sizes']) if old['sizes'] else {}; P = K.Pattern(old['file'], st, old['size'], S2.get(old['size'], {})); L = K.leaflet(P, lang, True).splitlines(); d = int(old['done'])
        if undo: d = max(0, d - 2) if d else 0
        if d >= len(L): print('finished'); return 0
        print(L[d]); print(f'{len(L) - d - 1} to go')
        if not peek: old['done'] = str(d + 1)
        open(pr + '.new', 'w').write(''.join(f'{k}={v}\n' for k, v in old.items())); os.replace(pr + '.new', pr); return 0
    print('commands: knit chart write read prove floats sizes next', file=sys.stderr); return 2


if __name__ == '__main__':
    try: sys.exit(main())
    except K.KnitError as e: print(e, file=sys.stderr); sys.exit(2)
