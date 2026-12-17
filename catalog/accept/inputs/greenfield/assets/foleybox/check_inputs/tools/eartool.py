"""Listens to what `foley` writes (standard library). Prints `ok` or what is wrong. Sounds are WAV files of 32000 Hz, 16 bits, one channel.
 tone WAVE HZ PEAK% START A H R F | length MS F | same F G | different F G | above HZ DB F G | below HZ DB F G (F has at least so much less there than G)
 noise F | rough N F | glide HZ1 HZ2 MS F | strikes N EVERY START LEN F | own F G | echo MS PERCENT F G | quiet F MS
 spread WHAT P F0 F.. | mix SCRIPT DIR OUT STATSFILE | fade .. as mix | dist A B | levels CSV DIR [OVER] | script SCENE OUT | fold PLAY LOOP MS | curve F1 F2 F3 | allocs EXE SHORT LONG REST.."""
import sys, os, array, math, cmath, subprocess, tempfile, re


class Bad(Exception): pass


def wav(p):
    b = open(p, 'rb').read(); n = os.path.basename(p)
    if b[:4] != b'RIFF' or b[8:16] != b'WAVEfmt ' or len(b) < 44: raise Bad(f'{n}: no WAV')
    u = lambda i, k: int.from_bytes(b[i:i + k], 'little')
    if (u(16, 4), u(20, 2), u(22, 2), u(24, 4), u(34, 2)) != (16, 1, 1, 32000, 16): raise Bad(f'{n}: not PCM, one channel, 32000 Hz, 16 bits')
    if b[36:40] != b'data' or u(40, 4) != len(b) - 44 or u(4, 4) != len(b) - 8: raise Bad(f'{n}: lengths in the head are wrong')
    a = array.array('h'); a.frombytes(b[44:]); return a


def crossings(d):
    o = []
    for i in range(1, len(d)):
        if d[i - 1] < 0 <= d[i]: o.append(i - 1 + -d[i - 1] / (d[i] - d[i - 1]))
    return o


def pitch(d):
    c = crossings(d)
    return 32000 * (len(c) - 1) / (c[-1] - c[0]) if len(c) > 2 else 0


def harm(d, hz):
    n = int(int(len(d) * hz / 32000) * 32000 / hz); return abs(sum(d[i] * cmath.exp(-2j * math.pi * hz * i / 32000) for i in range(n))) * 2 / max(n, 1)


def near(a, b, t, w):
    if abs(a - b) > t: raise Bad(f'{w}: {a:.4g} and not {b:.4g}')


def tone(w, hz, pk, st, A, H, R, p):
    d = wav(p); hz, pk = float(hz), float(pk); st, A, H, R = (int(x) * 32 for x in (st, A, H, R)); near(len(d), st + A + H + R, 0, 'samples')
    if any(d[:st]): raise Bad('sound before its start')
    d = d[st:]; h = d[A:A + H]; near(pitch(h), hz, hz * .006 + .3, 'Hz'); full = 327.67 * pk; near(max(map(abs, h)), full, full * .08 + 3, 'peak while it holds')
    if max(map(abs, d)) > full * 1.02 + 3: raise Bad('louder than its gain')
    a = [harm(h, hz * k) for k in (1, 2, 3)]; want = {'sine': (0, 0), 'triangle': (0, 1 / 9), 'saw': (1 / 2, 1 / 3), 'square': (0, 1 / 3)}[w]
    for k in (1, 2): near(a[k] / a[0], want[k - 1], .05, f'harmonic {k + 1} of a {w}')
    env = lambda x: [max(map(abs, x[i:i + 320]), default=0) for i in range(0, len(x) - 319, 320)]
    e = env(d[:A]); r = env(d[A + H:]); q = full * .06 + 30
    if any(y < x - q for x, y in zip(e, e[1:])) or (A >= 1280 and (e[0] > full * .6 or e[-1] < full * .6)): raise Bad('the attack does not rise from nothing to full')
    if any(y > x + q for x, y in zip(r, r[1:])) or (R >= 1280 and (r[0] < full * .4 or r[-1] > full * .35)): raise Bad('the release does not fall from full to nothing')
    if max(map(abs, d[-8:])) > full * .03 + 8: raise Bad('a click at the end')
    if A >= 64 and max(map(abs, d[:4])) > full * .1 + 8: raise Bad('a click at the beginning')
    if w in ('sine', 'triangle'):
        lim = full * (2 * math.pi if w == 'sine' else 4) * hz / 32000 * 1.15 + full / max(min(A or R, R), 32) * 3 + 6; s = max(abs(x - y) for x, y in zip(d, d[1:]))
        if s > lim: raise Bad(f'a click: a step of {s}, the wave makes {lim:.0f}')


def power(d, lo, hi):
    n = 1024; s = 0.0
    for f in range(0, max(1, len(d) - n + 1), n):
        X = fft([complex(x) for x in d[f:f + n]] + [0j] * max(0, n - len(d[f:f + n]))); s += sum(abs(X[k]) ** 2 for k in range(1, 512) if lo <= k * 31.25 < hi)
    return s + 1e-9


_T = {}
def fft(x):
    n = len(x)
    if n == 1: return x
    a, b = fft(x[::2]), fft(x[1::2]); t = _T.get(n)
    if not t: t = _T[n] = [cmath.exp(-2j * math.pi * k / n) for k in range(n // 2)]
    u = [c * d for c, d in zip(t, b)]; return [p + q for p, q in zip(a, u)] + [p - q for p, q in zip(a, u)]


BANDS = [1, 4, 7, 13, 26, 51, 103, 205, 410]
def feat(d, n):
    o = []
    for f in range(n):
        x = d[f * 512:f * 512 + 1024]
        if any(x): X = fft([complex(v / 32768) for v in x] + [0j] * (1024 - len(x))); P = [z.real * z.real + z.imag * z.imag for z in X[:410]]
        else: P = [0.0] * 410
        o += [10 * math.log10(sum(P[a:b]) / 1024 + 1e-6) for a, b in zip(BANDS, BANDS[1:])]
    return o
def dist(a, b): n = max((len(a) + 511) // 512, (len(b) + 511) // 512, 1); x, y = feat(a, n), feat(b, n); return sum(abs(p - q) for p, q in zip(x, y)) / len(x)


def corr(a, b): s = sum(x * y for x, y in zip(a, b)); return s / math.sqrt(sum(x * x for x in a) * sum(y * y for y in b) + 1)
def rms(d): return math.sqrt(sum(x * x for x in d) / max(1, len(d)))


def noise(p):
    d = wav(p); h = d[len(d) // 8:-len(d) // 8]; b = []
    if abs(corr(h, h[1:])) > .06 or abs(corr(h, h[2:])) > .06: b.append('neighbours are alike, it is not white')
    q = [power(h, i * 2000, i * 2000 + 2000) for i in range(8)]
    if max(q) > 2 * min(q): b.append('some pitches are louder')
    if max(h) < 29000 or min(h) > -29000: b.append('not the full range')
    return b


def rough(n, p):
    d = wav(p); n = int(n); h = d[6400:-3200]; r = [corr(h, h[k:]) for k in (max(1, n // 2), n + 1)]; return [] if r[0] > .35 and abs(r[1]) < .08 else ['the steps do not have that length']


def spread(what, P, fs):
    P = float(P); D = [wav(f) for f in fs]; v = []
    for d in D:
        k = next((i for i, x in enumerate(d) if abs(x) > 40), 0)
        v.append({'freq': lambda: pitch(d[len(d) // 4:len(d) * 3 // 4]), 'gain': lambda: max(map(abs, d)), 'release': lambda: len(d), 'start': lambda: k / 32}[what]())
    b = v[0]; v = v[1:]; lo, hi = (b, b + P) if what == 'start' else (b * (1 - P / 100), b * (1 + P / 100)); t = (hi - lo) * .04 + (1 if what == 'start' else b * .004); w = hi - lo
    if min(v) < lo - t or max(v) > hi + t: return [f'{what}: from {min(v):.1f} to {max(v):.1f}, allowed {lo:.1f} to {hi:.1f}']
    if min(v) > lo + w * .25 or max(v) < hi - w * .25: return [f'{what}: only {min(v):.1f} to {max(v):.1f} of {lo:.1f} to {hi:.1f}']
    s = sorted(v); s2 = sum(abs(x - y) for x, y in zip(v, v[1:])) / (len(v) - 1)
    if len({round(x, 2) for x in v}) < len(v) / 3: return [f'{what}: hardly any different values']
    return [] if s2 > w * .15 else [f'{what}: seeds one after another are neighbours']


def script(p): return [(int(w[0]), w[1], int(w[2]), int(w[3]), int(w[4])) for w in (l.split('#')[0].split() for l in open(p)) if w]


def mix(sp, d, out, stats):
    """simulates the 64 voices with the lengths of the single renders, then compares the mix"""
    E = script(sp); R = {}; o = wav(out); alive = []; stolen = dropped = most = 0; V = []
    for k, (ms, p, sd, pr, g) in enumerate(E):
        r = R.setdefault((p, sd), wav(os.path.join(d, f'{p}_{sd}.wav'))); t = ms * 32; alive = [a for a in alive if a[2] > t]
        if len(alive) == 64:
            m = min(a[0] for a in alive)
            if m > pr: dropped += 1; continue
            v = min(a for a in alive if a[0] == m); alive.remove(v); V[v[3]][3] = t; stolen += 1
        alive.append((pr, k, t + len(r), len(V))); V.append([t, r, g, None]); most = max(most, len(alive))
    n = max((min(t + len(r), c + 128) if c is not None else t + len(r)) for t, r, g, c in V); full = max((t + len(r) if c is None else c) for t, r, g, c in V)
    if not full <= len(o) <= n + 128 or (not stolen and len(o) - full >= 128): return [f'{len(o)} samples, the last sound ends at {full}']
    s = [0] * (n + 128); fz = [0] * (n + 128); c_ = [0] * (n + 128)
    for t, r, g, c in V:
        e = len(r) if c is None else min(c - t, len(r))
        for i in range(e): s[t + i] += r[i] * g / 100; c_[t + i] += 1
        if c is not None and c > t:
            for i in range(e, min(len(r), e + 128)): fz[t + i] += abs(r[i]) * g / 100; s[t + i] += 0
    sure = 0
    for i, v in enumerate(o):
        w = max(-32768, min(32767, s[i] / 2)); tol = c_[i] + 2 + fz[i] / 2
        if abs(v - w) > tol: return [f'sample {i}: {v} and not {w:.0f}']
        sure += 1
    if stolen:      # graceful: just after a theft a good part of the stolen sound is still there
        tot = got = 0.0
        for t, r, g, c in V:
            if c is None or c <= t: continue
            for i in range(c - t, min(len(r), c - t + 24)):
                if t + i < len(o) and abs(s[t + i]) < 60000 - fz[t + i]: x = r[i] * g / 200; tot += x * x; got += x * (o[t + i] - s[t + i] / 2)
        if tot and got / tot < .45: return ['stolen sounds stop dead']
    l = open(stats).read(); m = re.search(r'stats: voices=(\d+) stolen=(\d+) dropped=(\d+) work=(\d+)', l)
    if not m: return ['no line `stats:`']
    g = list(map(int, m.groups()))
    if g[:3] != [most, stolen, dropped]: return [f'voices {g[0]}, stolen {g[1]}, dropped {g[2]}; by the rules {most}, {stolen}, {dropped}']
    return [] if 0 < g[3] <= 65536 else [f'work {g[3]} in one block']


def levels(c, d, over=None):
    L = open(c).read().split(); w = ['patch,ms,peak,rms,loudest']
    for f in sorted(os.listdir(d), key=lambda f: f[:-4].encode()):
        x = wav(os.path.join(d, f)); q = [v * v for v in x]; s = b = sum(q[:3200])
        for i in range(3200, len(q)): s += q[i] - q[i - 3200]; b = max(b, s)
        pk = max(map(abs, x))
        if over is None or pk > int(over): w.append(f'{f[:-4]},{len(x) // 32},{pk},{math.isqrt(sum(q) // len(q))},{math.isqrt(b // 3200)}')
    return [] if L == w else [next((f'{a} and not {b}' for a, b in zip(L, w) if a != b), f'{len(L)} lines and not {len(w)}')]


def scene(sc, out):
    n = 0; S = script(out); R = []; b = []
    for l in open(sc):
        w = l.split('#')[0].split()
        if w[:1] == ['length']: n = int(w[1])
        if w[:1] == ['play']: a = {'chance': 100, 'vary': 0, 'gain': 100, 'priority': 5, 'from': 0}; a.update({k: int(v) for k, v in zip(w[2::2], w[3::2])}); R.append((w[1], a))
    if [x[0] for x in S] != sorted(x[0] for x in S): b.append('times go down')
    if S and S[-1][0] >= n: b.append('a start after the end')
    if len({x[2] for x in S}) < len(S) * .95: b.append('the same seed again and again')
    if {x[1] for x in S} - {r[0] for r in R}: b.append('a patch that is not in the scene')
    for p, a in R:
        got = sorted(x[0] for x in S if x[1] == p); T = [a['at']] if 'at' in a else list(range(a['from'], n, a['every'])); v = a['vary']
        if any((x[3], x[4]) != (a['priority'], a['gain']) for x in S if x[1] == p): b.append(f'{p}: priority or gain')
        if a['chance'] == 100:
            must = [t for t in T if t + v < n]
            if not len(must) <= len(got) <= len(T) or any(not t <= g <= t + v for t, g in zip(T, got)) and v < a.get('every', 1 << 30): b.append(f'{p}: {len(got)} starts, not where they should be')
        else:
            e = len(T) * a['chance'] / 100; s = 4.5 * math.sqrt(e * (1 - a['chance'] / 100)) + 2 + v * a['chance'] / 100 / a.get('every', 1 << 30)
            if abs(len(got) - e) > s: b.append(f'{p}: {len(got)} starts of {len(T)} with chance {a["chance"]}')
        if v < a.get('every', 1 << 30):
            off = [min((g - t for t in T if t <= g), default=-1) for g in got]
            if any(not 0 <= x <= v for x in off): b.append(f'{p}: a start out of its time')
            elif len(off) > 20 and v > 20 and (max(off) < v * .6 or min(off) > v * .4): b.append(f'{p}: not varied enough')
    return b


COUNT = '#define _GNU_SOURCE\n#include <dlfcn.h>\n#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\nstatic long n; static char t[65536]; static size_t u; static void *(*M)(size_t), *(*R)(void*, size_t), *(*C)(size_t, size_t); static void (*F)(void*);\n#define G(p, s) if (!p) *(void**)&p = dlsym(RTLD_NEXT, s)\nvoid *malloc(size_t s) { G(M, "malloc"); __atomic_add_fetch(&n, 1, 5); return M(s); }\nvoid *realloc(void *p, size_t s) { G(R, "realloc"); __atomic_add_fetch(&n, 1, 5); return R(p, s); }\nvoid *calloc(size_t a, size_t b) { static int in; if (!C) { if (in) { void *p = t + u; u += (a * b + 15) & ~15ul; return p; } in = 1; G(C, "calloc"); } __atomic_add_fetch(&n, 1, 5); return C(a, b); }\nvoid free(void *p) { if ((char*)p >= t && (char*)p < t + sizeof t) return; G(F, "free"); F(p); }\n__attribute__((destructor)) static void end(void) { const char *f = getenv("COUNT_OUT"); if (f) { FILE *o = fopen(f, "w"); if (o) { fprintf(o, "%ld\\n", n); fclose(o); } } }\n'
def allocs(exe, a, b, rest):
    with tempfile.TemporaryDirectory() as d:
        open(d + '/c.c', 'w').write(COUNT); subprocess.run(['gcc', '-O1', '-fPIC', '-shared', '-o', d + '/c.so', d + '/c.c', '-ldl'], check=True); r = []
        for s in (a, b):
            subprocess.run([exe, 'play', s] + rest + ['--out', d + '/o.wav'], env=dict(os.environ, LD_PRELOAD=d + '/c.so', COUNT_OUT=d + '/n'), check=True, timeout=300)
            if not os.path.exists(d + '/n'): return ['cannot count: linked statically?']
            r.append(int(open(d + '/n').read())); os.remove(d + '/n')
    return [] if r[1] <= r[0] + 4 else [f'{r[0]} allocations for the short script, {r[1]} for the long one']


def run(a):
    c, r = a[0], a[1:]
    if c == 'tone': return tone(*r) or []
    if c == 'length': near(len(wav(r[1])), int(r[0]) * 32, 0, 'samples'); return []
    if c == 'same': return [] if wav(r[0]) == wav(r[1]) else ['different']
    if c == 'different': x, y = wav(r[0]), wav(r[1]); return [] if sum(p != q for p, q in zip(x, y)) > len(x) / 4 else ['the same']
    if c in ('above', 'below'): hz, db = float(r[0]), float(r[1]); x, y = wav(r[2]), wav(r[3]); lo, hi = (hz, 16000) if c == 'above' else (30, hz); g = 10 * math.log10(power(y, lo, hi) / power(x, lo, hi)); return [] if (g >= db if db >= 0 else abs(g) <= -db) else [f'{g:.1f} dB less']
    if c == 'noise': return noise(r[0])
    if c == 'rough': return rough(*r)
    if c == 'glide': d = wav(r[3]); f, t, n = float(r[0]), float(r[1]), int(r[2]) * 32; near(pitch(d[n // 2 - n // 8:n // 2 + n // 8]), (f + t) / 2, (f + t) * .02, 'Hz in the middle of the glide'); near(pitch(d[n + 64:n + 64 + (len(d) - n) // 2]), t, t * .01, 'Hz after the glide'); return []
    if c == 'strikes':
        n, ev, st, ln = (int(x) for x in r[:4]); d = wav(r[4]); near(len(d), (st + (n - 1) * ev + ln) * 32, 0, 'samples')
        for k in range(n):
            s = (st + k * ev) * 32
            if not any(abs(x) > 3000 for x in d[s:s + 160]): return [f'strike {k + 1} is not there']
            if any(d[s + ln * 32:s + ev * 32 if k < n - 1 else len(d)]): return [f'sound after strike {k + 1}']
        return []
    if c == 'own': x, y = wav(r[0]), wav(r[1]); q = rms(x) / rms(y); return [] if .62 < q < .8 else ['two layers make the same noise']
    if c == 'ownstrikes': d = wav(r[1]); n = int(r[0]) * 32; return [] if abs(corr(d[:n], d[n:2 * n])) < .2 else ['both strikes make the same noise']
    if c == 'echo':
        n, p = int(r[0]) * 32, int(r[1]); x, y = wav(r[2]), wav(r[3]); near(len(x), len(y) + n, 0, 'samples'); y = list(y) + [0] * n
        for i, v in enumerate(x): near(v, max(-32768, min(32767, y[i] + (y[i - n] * p / 100 if i >= n else 0))), 2, f'sample {i}')
        return []
    if c == 'spread': return spread(r[0], r[1], r[2:])
    if c == 'mix': return mix(*r)
    if c == 'dist': print(f'{dist(wav(r[0]), wav(r[1])):.3f}'); sys.exit()
    if c == 'levels': return levels(*r)
    if c == 'script': return scene(*r)
    if c == 'fold':
        x, y = wav(r[0]), wav(r[1]); n = int(r[2]) * 32; near(len(y), n, 0, 'samples'); s = [0] * n
        for i, v in enumerate(x): s[i % n] += v
        return [] if len(x) > n and all(abs(max(-32768, min(32767, a)) - b) <= 3 for a, b in zip(s, y)) else ['it does not go round']
    if c == 'curve': q = [rms(wav(f)) for f in r]; return [] if q[0] > q[1] * 1.05 > q[2] * 1.1 else ['curve 1, 2, 3 do not fall faster and faster']
    if c == 'allocs': return allocs(r[0], r[1], r[2], r[3:])
    return ['?']


if __name__ == '__main__':
    try: b = run(sys.argv[1:]); print('ok' if not b else '; '.join(b)[:400])
    except Bad as e: print(e)
    except (OSError, ValueError, KeyError, IndexError, subprocess.SubprocessError) as e: print('cannot read:', type(e).__name__, str(e)[:200])
