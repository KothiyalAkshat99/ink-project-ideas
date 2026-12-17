"""sound_judge.py PROGRAM WORKDIR TONES WHAT ARGUMENTS ... : runs the program with --out, listens to the WAV and compares it with a list of tones (as `tones` prints it).
WHAT: play | click | gone (the click is not there, and a word about it) | tape VOICE"""
import sys, os, re, math, wave, array, subprocess
from fractions import Fraction as Fr
def pf(t): return sum(Fr(x) for x in t.split('+'))
def amp(X, a, b, f):
    n = b - a; w = 2 * math.pi * f / 22050; c = 2 * math.cos(w); p = q = 0.
    for i in range(a, b): p, q = X[i] * (.5 - .5 * math.cos(2 * math.pi * (i - a) / n)) + c * p - q, p
    return math.sqrt(max(0, p * p + q * q - c * p * q)) * 4 / n
def main(prog, work, tones, what, *args):
    os.makedirs(work, exist_ok=True); voice = None
    if what == 'tape': voice, *args = args
    slow = int(args[args.index('--slow') + 1]) if '--slow' in args else 100; rng = tuple(map(int, args[args.index('--bars') + 1].split('-'))) if '--bars' in args else None; f = work + '/o.wav'; r = subprocess.run([*prog.split(), *args, '--out', f] + (['--voice', voice] if voice else []), capture_output=True, text=True, timeout=200)
    if r.returncode or not os.path.exists(f): return f'exit code {r.returncode}: {r.stderr[:200]}'
    H = {}; E = []; first = 0
    for l in open(tones, encoding='utf-8').read().splitlines():
        w = l.split()
        if w[0] in ('fasi', 'kanokano', 'tenoa', 'laulalo'): E.append((w[0], int(w[1]), pf(w[2]), pf(w[3]), float(w[6])))
        elif w[0] in ('time', 'speed', 'bars', 'first'): H[w[0]] = w[1]
    a, b = map(int, H['time'].split('/')); per = a // 3 if b == 8 else a; first = int(H.get('first', 0)); st = lambda bar: 0 if bar == 1 else (first or per) + per * (bar - 2); n = int(H.get('bars') or max(e[1] for e in E)); end = st(n) + per - first
    ev = [(v, st(b) + q - 1 - (per - first if first and b == 1 else 0), u, h) for v, b, q, u, h in E]; lo, hi = (st(rng[0]), st(rng[1] + 1) if rng[1] < n else end) if rng else (0, end); lead = 0
    ev = [(v, max(t, lo) - lo, min(t + u, hi) - max(t, lo), h) for v, t, u, h in ev if t < hi and t + u > lo]
    if voice: lead = 3; g = min((e for e in ev if e[0] == voice), key=lambda e: e[1]); ev = [(v, t + 3, u, h) for v, t, u, h in ev]; ev.append((voice, Fr(0), Fr(2), g[3]))
    total = hi - lo + lead; sp = Fr(int(H['speed']) * slow, 100); at = lambda t: int(Fr(t) * 60 * 22050 / sp + Fr(1, 2)); w = wave.open(f)
    if (w.getnchannels(), w.getsampwidth(), w.getframerate()) != (1, 2, 22050): return f'{w.getnchannels()} channels, {w.getsampwidth()} bytes, {w.getframerate()} samples a second'
    if abs(w.getnframes() - at(total)) > (1 if what != 'tape' else 4): return f'{w.getnframes()} samples, it should be {at(total)}'
    X = array.array('h'); X.frombytes(w.readframes(w.getnframes())); X = [x / 32768 for x in X]; pk = max(map(abs, X))
    if pk < .05: return 'nothing to hear'
    if sum(abs(x) > .9999 for x in X) > 3: return 'louder than a WAV can be'
    lev = {}; cuts = sorted({t for _, t, u, _ in ev} | {t + u for _, t, u, _ in ev} | {0, total})
    for a, b in zip(cuts, cuts[1:]):
        now = [(v, h) for v, t, u, h in ev if t <= a and t + u >= b]; i, j = at(a), min(at(b), len(X)); m = (j - i) // 6; i += m; j -= m; j = min(j, i + 6000)
        if j - i < 700: continue
        if not now:
            if max(map(abs, X[i:j])) > .02 * pk and what != 'click': return f'beat {float(a) + 1:.2f}: it should be silent'
            continue
        A = {h: amp(X, i, j, h) for _, h in now}; top = max(A.values())
        for v, h in now:
            if len(now) == 1:
                if A[h] < .02 * pk: return f'beat {float(a) + 1:.2f}, {v}: there is nothing'
                for k in (-2, -1, 1, 2, 12, -12, 7, -5):
                    o = amp(X, i, j, h * 2 ** (k / 12)) if abs(k) > 2 or (j - i) > 4 * 22050 / (h * (1 - 2 ** (-abs(k) / 12))) else 0
                    if o > A[h] * .95: return f'beat {float(a) + 1:.2f}, {v}: {h} Hz should be the strongest, {k} half tones beside it is stronger'
                lev.setdefault(v, []).append(A[h])
            if A[h] < top * .01: return f'beat {float(a) + 1:.2f}: {v} with {h} Hz cannot be heard'
    d = [abs(y - x) for x, y in zip(X, X[1:])]; mid = sorted(d)[int(len(d) * .995)]; cl = set(range(int(total))) if what == 'click' else set()
    for t in cuts[1:-1]:
        i = at(t)
        if t not in cl and max(d[max(0, i - 60):i + 60] or [0]) > 3 * mid + .01: return f'beat {float(t) + 1:.2f}: it clicks'
    if what in ('click', 'gone'):
        T = [amp(X, at(b), at(b) + 441, 1500) for b in range(int(total))]; Z = [amp(X, at(b) + (at(1) * 2 // 3), at(b) + (at(1) * 2 // 3) + 441, 1500) for b in range(int(total))]; n = sum(x > .015 and x > 3 * z for x, z in zip(T, Z))
        if what == 'click' and n <= len(T) // 4 and 'listen to each other' in r.stderr: return 'the click is gone, and it says so'
        if what == 'click': n = sum(max(x, y) > .015 and max(x, y) > 3 * z for x, y, z in zip(T, (amp(X, at(b), at(b) + 220, 1500) for b in range(int(total))), Z))  # a tick of a few ms is a tick
        if what == 'click' and n < len(T): return f'a tick on {n} of {len(T)} beats'
        if what == 'gone' and n > len(T) // 4: return f'a tick on {n} of {len(T)} beats'
        if what == 'gone':
            q = open(f, 'rb').read(); subprocess.run([*prog.split(), *[x for x in args if x != '--click'], '--out', f], timeout=200, capture_output=True)
            if open(f, 'rb').read() != q: return 'without --click it is another WAV'
            if 'listen to each other' not in r.stderr: return 'nothing is said'
    if len(lev) > 1:
        L = {v: sum(x) / len(x) for v, x in lev.items()}
        if voice:
            for v in L:
                if v != voice and not 2.9 < L[voice] / L[v] < 5.6: return f'{voice} is {L[voice] / L[v]:.1f} times as strong as {v}'
        elif max(L.values()) > 1.6 * min(L.values()): return f'not equally loud: {L}'
    return 'it sounds right'
print(main(*sys.argv[1:]))
