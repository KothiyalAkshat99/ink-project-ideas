"""WAV questions for the checks (standard library).  All times in 48 kHz samples.
 info F                        rate, channels, bits, frames
 strokes F CSV S0 TOL [THR]    onsets found in F against the `sample` column of CSV (start of F = sample S0): one line of counts
 same A B OFFSET TOL           A equals B from frame OFFSET on, within TOL steps of a 16-bit sample
 sum OUT TOL PART...           the parts add up to OUT within TOL
 level F A B                   rms of frames A..B in 1/1000 of full scale"""
import sys, struct, array


def read(p):
    b = open(p, 'rb').read(); assert b[:4] == b'RIFF' and b[8:12] == b'WAVE', 'not a WAV file'; i = 12; fmt = None
    while i + 8 <= len(b):
        k, n = b[i:i + 4], struct.unpack('<I', b[i + 4:i + 8])[0]
        if k == b'fmt ': fmt = struct.unpack('<HHIIHH', b[i + 8:i + 24])
        if k == b'data':
            assert fmt[5] == 16, 'not 16 bit'
            d = array.array('h', b[i + 8:i + 8 + n - n % 2]); ch = fmt[1]
            return fmt, (d if ch == 1 else d[::ch])
        i += 8 + n + n % 2
    raise AssertionError('no data')


def onsets(d, thr, quiet=240):
    out, last = [], -10**9
    for i, x in enumerate(d):
        if x > thr or x < -thr:
            if i - last > quiet: out.append(i)
            last = i
    return out


def main(a):
    c = a[0]
    if c == 'info': f, d = read(a[1]); print(f'rate={f[2]} channels={f[1]} bits={f[5]} frames={len(d)}')
    elif c == 'strokes':
        s0, tol, thr = int(a[3]), int(a[4]), int(a[5]) if len(a) > 5 else 600
        f, d = read(a[1]); got = onsets(d, thr); want = []
        rows = [l.split(',') for l in open(a[2], encoding='utf-8').read().splitlines()[1:]]
        for r in rows:
            x = int(r[5]) - s0
            if 0 <= x < len(d) - 48 and (not want or x - want[-1] > 48): want.append(x)
        hit = miss = 0; j = 0
        for w in want:
            while j < len(got) and got[j] < w - tol: j += 1
            if j < len(got) and abs(got[j] - w) <= tol: hit += 1; j += 1
            else: miss += 1
        print(f'strokes={len(want)} heard={hit} missing={miss} extra={len(got) - hit}')
    elif c == 'same':
        x, y, off, tol = read(a[1])[1], read(a[2])[1], int(a[3]), int(a[4]); n = len(x)
        if off + n > len(y): print('length differs'); return
        bad = [i for i in range(n) if abs(x[i] - y[off + i]) > tol]
        print('same' if not bad else f'differs at frame {bad[0]} ({len(bad)} frames)')
    elif c == 'sum':
        o, tol = read(a[1])[1], int(a[2]); ps = [read(p)[1] for p in a[3:]]
        if any(len(p) != len(o) for p in ps): print('length differs'); return
        bad = [i for i in range(len(o)) if abs(sum(p[i] for p in ps) - o[i]) > tol and abs(o[i]) < 32766]
        print('adds up' if not bad else f'differs at frame {bad[0]} ({len(bad)} frames)')
    elif c == 'level':
        d = read(a[1])[1][int(a[2]):int(a[3])]; print(round((sum(x * x for x in d) / max(1, len(d))) ** .5 / 32.767))


try: main(sys.argv[1:])
except (AssertionError, OSError, IndexError) as e: print('cannot read:', e)
