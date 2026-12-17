"""A plain command line over talamodel.py, used to run the hidden checks against the reference (never shipped to the project)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import talamodel as T
from fractions import Fraction as F
a = sys.argv[1:]


def opt(n, d=None):
    if n in a: i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return v
    return d


def main():
    cmd = a.pop(0); stats = '--stats' in a
    if stats: a.remove('--stats')
    out, cyc, frm, to, fc = opt('--out'), opt('--cycles'), opt('--from'), opt('--to'), int(opt('--from-cycle', '1'))
    only, mute = opt('--only'), opt('--mute'); only = only and only.split(','); mute = mute.split(',') if mute else ()
    if cmd in ('render', 'strokes'):
        P = T.load(a[0])
        if P.human and T.AS_OF >= 7: print(f'note: {a[0]} asks for human; this plays on the grid', file=sys.stderr)
        if cmd == 'strokes': sys.stdout.write(T.csv(T.strokes(P, fc, int(cyc or 1), only, mute))); return 0
        if frm or to: s0, s1 = int(T.parse_time(frm or '0') * 48000), int(T.parse_time(to) * 48000)
        else: s0, s1 = T.to_sample(T.cycle_start(P, fc)), T.to_sample(T.cycle_start(P, fc + int(cyc or 1)))
        ring = max([T.voice_ms(v) for v in P.voices.values()] or [0]); c0 = 1
        while T.to_sample(T.cycle_start(P, c0 + 1)) < s0 - ring * 48 - 24000: c0 += 1
        c1 = c0
        while T.to_sample(T.cycle_start(P, c1)) < s1 + 24000: c1 += 1
        rows = T.strokes(P, c0, c1 - c0, only, mute)
        if T.BUG == 'cutring': rows = [r for r in rows if r[5] >= s0]
        big = s1 - s0 > 4_000_000; step = 480_000 if big else s1 - s0
        if big:
            import struct
            f = open(out, 'wb'); n = s1 - s0; f.write(b'RIFF' + struct.pack('<I', 36 + 2 * n) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, 1, 48000, 96000, 2, 16) + b'data' + struct.pack('<I', 2 * n)); i = 0
            for b in range(s0, s1, step):
                e = min(s1, b + step); part = []
                while i < len(rows) and rows[i][5] < b - ring * 48 - 96: i += 1
                j = i
                while j < len(rows) and rows[j][5] < e: part.append(rows[j]); j += 1
                f.write(T.render(P, part, b, e).tobytes())
            f.close()
        else: T.write_wav(out, T.render(P, rows, s0, s1))
        if stats:
            n = len([r for r in rows if s0 <= r[5] < s1]); nb = (s1 - s0 + 255) // 256
            print(f'stats: blocks={nb} strokes={n} looked={2 * len(rows) + (nb * len(P.layers) if T.BUG == "scan" else 0)}', file=sys.stderr)
        return 0
    if cmd == 'where': sys.stdout.write(T.where(T.load(a[0]), T.parse_time(a[1]))); return 0
    if cmd == 'sheet':
        names = {}
        nf = opt('--names')
        if nf: names = dict(l.split('\t')[:2] for l in open(nf, encoding='utf-8').read().splitlines() if l and l[0] != '#')
        P = T.load(a[0]); sys.stdout.write(T.sheet(P, opt('--layer') or P.layers[0].name, fc, int(cyc or 1), names)); return 0
    if cmd == 'lean':
        rows = [l.split(',') for l in open(a[0]).read().splitlines()[1:]]; by = {}
        for m, ms in rows: by.setdefault(int(m), []).append(F(ms))
        for m in sorted(by):
            x = sum(by[m]) / len(by[m]); q = T.math.floor(abs(x) * 10 + F(1, 2)); sg = '-' if x < 0 and q else '+'
            if q: print(f'lean {m} {sg}{q // 10}.{q % 10}ms')
        return 0
    if cmd == 'live':
        sc = opt('--script'); st = opt('--strokes'); lg = opt('--log'); D = os.path.dirname(sc); ed = []
        for l in open(sc, encoding='utf-8').read().splitlines():
            if l.split('#')[0].strip(): t, f = l.split()[:2]; ed.append((T.parse_time(t), t, os.path.join(D, f), f))
        L = T.Live(a[0], ed); end = T.parse_time(to); rows = L.strokes(end, only)
        if st: open(st, 'w', encoding='utf-8').write(T.csv(rows))
        if out: T.write_wav(out, T.render(L.P, rows, 0, int(end * 48000)))
        if lg: open(lg, 'w', encoding='utf-8').write(''.join(x + '\n' for x in L.log))
        if stats: print(f'stats: layers_built={L.built}', file=sys.stderr)
        return 0
    if cmd == 'tihai':
        P = T.load(a[0]); ph = opt('--phrase'); Q = T.Parser('phrase', ph, P); Q.bars = []
        pat = T.cat(Q.seq('', 0))
        for cy, tot, g, st in T.tihais(P, pat): print(f'cycles {cy} start {T.fmt_m(st)} gap {T.fmt_w(g)} length {T.fmt_w(tot)}')
        return 0
    if cmd == 'stems':
        P = T.load(a[0]); os.makedirs(out, exist_ok=True); n = int(cyc or 1); s1 = T.to_sample(T.cycle_start(P, 1 + n))
        for L in P.layers: T.write_wav(f'{out}/{L.name}.wav', T.render(P, T.strokes(P, 1, n, [L.name]), 0, s1))
        return 0
    print('commands: render strokes sheet where lean live tihai stems', file=sys.stderr); return 2


if __name__ == '__main__':
    try: sys.exit(main())
    except T.TalaError as e: print(e, file=sys.stderr); sys.exit(2)
