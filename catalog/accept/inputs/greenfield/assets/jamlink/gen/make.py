#!/usr/bin/env python3
"""Seeded maker of every generated input of jamlink. usage: python3 -I gen/make.py [ROOT]"""
import array, importlib.util, math, os, random, struct, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(H)
spec = importlib.util.spec_from_file_location('ref', H + '/ref.py'); ref = importlib.util.module_from_spec(spec); spec.loader.exec_module(ref)


def path(p): p = os.path.join(ROOT, p); os.makedirs(os.path.dirname(p), exist_ok=True); return p
def text(p, t): open(path(p), 'w', encoding='utf-8').write(t)
def put(p, rec): open(path(p), 'wb').write(ref.MAGIC + b''.join(struct.pack('>QH', t, len(b)) + b for t, b in sorted(rec, key=lambda x: x[0])))


SC = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16]


def tune(seed, secs, base=440, breath=0):
    """a reel of a kind: notes of 150 ms, sometimes a pause, and before an entry a breath that is nearly nothing"""
    r = random.Random(seed); a = []; n = int(secs * 24000)
    while len(a) < n:
        if r.random() < (.18 if breath else .05):
            k = 3600 * r.randint(2, 5); a += [int(r.uniform(-1, 1) * breath * math.sin(math.pi * i / k)) for i in range(k)]
        else:
            f = base * 2 ** (r.choice(SC) / 12) * 2 * math.pi / 24000; v = r.randint(5000, 13000); g = r.choice([.3, .5, .8])
            a += [int(v * math.exp(-i / 2400) * min(1, i / 60) * (math.sin(f * i) + g * math.sin(2 * f * i) / 2 + math.sin(3 * f * i) / 5)) for i in range(3600)]
    return array.array('h', [max(-32768, min(32767, x)) for x in a[:n]])


def send(a, who, num, gate=0, twice=False):
    a = array.array('h', a); a.extend([0] * (-len(a) % 120)); o = []; prev = None
    for k in range(len(a) // 120):
        x = a[k * 120:k * 120 + 120]; q = gate and max(map(abs, x)) < gate; b = b'' if q else bytes(ref.enc(v) for v in x); o.append(ref.packet(2 if q else 1, who, num + k, b, b'\x01\x00\x78' + prev if twice and prev else b'')); prev = b
    return o


def line(pk, seed, jitter=3000, lost=0., dup=0., start=20000, bad=None, burst=0., ppm=0):
    """over the internet: (arrival, packet). bad: list of (from s, to s, jitter us)"""
    r = random.Random(seed); o = []
    for k, p in enumerate(pk):
        s = k * 5000 * (1 + ppm / 1e6); j = next((x for a, b, x in bad or [] if a <= s / 1e6 < b), jitter); d = r.expovariate(1 / j) if j else 0
        if r.random() < burst: d += r.uniform(15000, 45000)
        if r.random() < lost: continue
        t = int(start + s + min(d, 120000)); o.append((t, p))
        if r.random() < dup: o.append((t + r.randint(0, 9000), p))
    return o


def wav(p, a): ref.wav(path(p), array.array('h', a))


# s1
wav('samples/odile.wav', tune(1, 3)); put('samples/samedi.rec', line(send(tune(1, 3), 3, 65300), 1, 2500, .01, .01))
D = 'check_inputs/s1/'; put(D + 'wrap.rec', line(send(tune(2, 2.5), 7, 65400), 2, 6000, .03, .04)); put(D + 'late.rec', line(send(tune(3, 1), 9, 5), 4, 30000, .02, .05))
a, b = line(send(tune(4, 1.2), 3, 100), 5), line(send(tune(5, .8), 200, 65530), 6, start=150000); put(D + 'two.rec', a + b); put(D + 'one.rec', a[5:6]); put(D + 'none.rec', []); text(D + 'not.rec', 'JAMREC2\nhello')
r = random.Random(8); wav(D + 'loud.wav', [r.choice([-32768, 32767, 0, -1, 1, 132, -132, r.randint(-32768, 32767), r.randint(-300, 300)]) for _ in range(5003)]); wav(D + 'short.wav', [5, -5, 1000])
w = open(path(D + 'short.wav'), 'rb').read(); open(path(D + 'stereo.wav'), 'wb').write(w[:22] + b'\x02\x00' + w[24:]); open(path(D + '48000.wav'), 'wb').write(w[:24] + struct.pack('<I', 48000) + w[28:]); open(path(D + 'chunk.wav'), 'wb').write(w[:36] + b'LIST\x04\x00\x00\x00abcd' + w[36:])
# s2, s3: lines
bad = [(8, 15, 14000)]; put('samples/remi.rec', line(send(tune(10, 22), 5, 12000), 10, 1200, .004, .002, bad=bad))
D = 'check_inputs/s2/'; put(D + 'gap.rec', [x for x in line(send(tune(11, 6), 3, 0), 11, 4000, .02) if not 2200000 < x[0] < 4100000]); put(D + 'far.rec', line(send(tune(12, 3), 3, 65000), 12, 2000, burst=.03, bad=[(1, 1.1, 90000)], dup=.1)); put(D + 'same.rec', line(send(tune(13, .2), 3, 9), 13, 0))
D = 'check_inputs/s3/'
put(D + 'calm.rec', line(send(tune(20, 20), 3, 60000), 20, 700)); put(D + 'evening.rec', line(send(tune(21, 24), 3, 65000), 21, 2500, .003, bad=[(6, 9, 11000), (16, 20, 8000)])); put(D + 'steady.rec', line(send(tune(22, 20), 3, 0), 22, 9000, .01, .02)); put(D + 'lossy.rec', line(send(tune(23, 20), 3, 1000), 23, 2500, .04, .01)); put(D + 'steps.rec', line(send(tune(24, 24), 3, 0), 24, 1000, bad=[(8, 16, 5000), (16, 20, 12000)]))
# s4
E = 'evening samedi, chez Odile\n# trois personnes, un chien\n3 Odile violon odile.rec 100\n5 Rémi accordéon remi.rec 70\n\n1 Bastien pieds bastien.rec 130\n'
def night(folder, seed, secs, txt=E, kw=({}, {}, {}), gate=0, twice=False):
    text(folder + '/evening.txt', txt)
    for k, (w, n, f, kk) in enumerate(((3, 'odile', 440, kw[0]), (5, 'remi', 330, kw[1]), (1, 'bastien', 110, kw[2]))): put(f'{folder}/{n}.rec', line(send(tune(seed + k, secs, f), w, seed * 7919 % 65536 + k * 100, gate, twice), seed + k, **dict(dict(jitter=3000 + 2500 * k, lost=.005, start=17011 + 31777 * k), **kk)))
night('samples/samedi', 40, 6); D = 'check_inputs/s4/'
night(D + 'two', 50, 3, '\n# only two\nevening à deux\n1 Bastien pieds bastien.rec 250\n3 Odile violon odile.rec\n', ({'jitter': 25000}, {}, {'start': 999979}))
for n, t in (('bad1', 'evening x\n3 Odile violon odile.rec\n5 Rémi accordéon nowhere.rec\n'), ('bad2', 'evening x\n\n3 Odile violon\n'), ('bad3', '3 Odile violon odile.rec\n')): text(D + n + '/evening.txt', t); put(D + n + '/odile.rec', a)
wav(D + 'breath.wav', tune(60, 4, breath=190)); put(D + 'quiet.rec', line(send(tune(61, 3, breath=190), 3, 65400, 200), 61, 2500, .01))
# s5
def times(p, seed, ppm, wander, secs):
    import subprocess; subprocess.run([sys.executable, '-I', os.path.join(os.path.dirname(H), 'check_inputs/tools/clockcheck.py'), 'make', path(p), str(seed), str(ppm), str(wander), str(secs)], check=True)
times('samples/longue.times', 5, 125, 0, 1200)
D = 'check_inputs/s5/'; times(D + 'a.times', 6, -60, 3, 420); t = open(path(D + 'a.times')).read().split('\n'); k = next(i for i, l in enumerate(t) if int(l.split()[0]) > int(t[0].split()[0]) + 300 * 1000000); r = random.Random(9)
text(D + 'b.times', '\n'.join(t[:k] + [f'{int(l.split()[0]) + 25000 + r.randint(0, 9000)} {l.split()[1]}' for l in t[k:] if l]) + '\n'); wav(D + 'small.wav', [0, 1000, -1000, 32767, -32768, 5, 6, 7] * 900)
# s6
W = '3 1 14.5\n1 3 22.0\n3 5 9.0\n5 3 14.5\n1 5 31\n5 1 28.3\n'; text('samples/samedi/ways.txt', W); D = 'check_inputs/s6/'
def seats(n, people, ways): text(f'{D}{n}/evening.txt', 'evening ' + n + '\n' + ''.join(f'{i} {p} x {i}.rec\n' for i, p in people)); text(f'{D}{n}/ways.txt', ways); [put(f'{D}{n}/{i}.rec', []) for i, _ in people]
P = [(1, 'Bastien'), (3, 'Odile'), (5, 'Rémi'), (9, 'Ghislaine'), (12, 'Wen')]; r = random.Random(4); far = {9: 260}
seats('five', P, '# Gaspé by satellite\n' + ''.join(f'{a} {b} {r.randint(40, 300) / 10 + far.get(a, 0) + far.get(b, 0) * .9:.1f}\n' for a, _ in P for b, _ in P if a != b)); seats('two', P[:2], '1 3 10\n3 1 10.0\n'); seats('hole', P[:3], '1 3 10\n3 1 10.0\n1 5 3\n5 1 3\n3 5 1\n'); seats('same', P[:4], ''.join(f'{a} {b} 12.5\n' for a, _ in P for b, _ in P if a != b)); seats('bad', P[:2], '1 3 10\n3 1 ten\n')
# s7: rough
def junk(seed, n, until, who=3, real=0):
    r = random.Random(seed); o = []; good = send(tune(1, .5), who, 0)
    for k in range(n):
        t = r.randrange(80000, until); p = bytearray(r.choice(good)); w = k % 7
        if w == 0: p = p[:r.randint(0, 129)]
        elif w == 1: p = bytes(r.randrange(256) for _ in range(6)) + bytes([0, r.randint(0, 9)]) + bytes(r.randrange(256) for _ in range(r.randint(14, 300)))
        elif w == 2: p[1] = r.choice([0, 2, 9])
        elif w == 3: p[r.randint(8, 129)] ^= 1 << r.randrange(8)
        elif w == 4: p = ref.packet(r.choice([1, 2, 4, 77]), who, r.randrange(65536), bytes(r.randint(1, 119)))
        else: p = ref.packet(1, who, real + 8000 + r.randrange(50000), bytes(p[8:128]))
        o.append((t, bytes(p)))
    return o
D = 'check_inputs/s7/'; g = line(send(tune(70, 5), 3, 30000), 70, 3000, .03, .03)
put('samples/orage.rec', line(send(tune(71, 5), 3, 64900), 71, 3500, .03, .04) + junk(71, 200, 5000000, 3, 64900)); put(D + 'junk.rec', g + junk(72, 90, 5000000, 3, 30000)); put(D + 'alljunk.rec', junk(73, 40, 900000, 8)[1:2] * 3); b = open(path(D + 'junk.rec'), 'rb').read(); open(path(D + 'cut.rec'), 'wb').write(b[:len(b) // 2 + 3])
pk = send(tune(74, 4), 3, 500); holes = {50, 51, 100, 101, 102, 103, 104, 200, 300, 301, 302, 799}; put(D + 'holes.rec', [(20000 + 5000 * k, p) for k, p in enumerate(pk) if k not in holes]); put(D + 'quiet.rec', [(20000 + 5000 * k, ref.packet(2, 3, 500 + k, b'') if k % 50 in (10, 11, 12) else p) for k, p in enumerate(pk[:400]) if k % 50 not in (13, 14, 20, 21)])
a, b = send(tune(75, 2), 5, 60000), send(tune(76, 2), 5, 9000); put(D + 'restart.rec', line(a, 75, 2000, .01) + line(b, 76, 2000, .02, start=3200000) + [(3000000 + 977 * k, ref.packet(1, 5, 65000 + (k * 9001) % 5000 - 12000 * (k % 3), bytes(120))) for k in range(30)]); c = send(tune(77, 1), 5, 40000)
put(D + 'restart2.rec', line(a[:200], 75, 900) + line(b[:19], 76, 0, start=1300000) + line(a[200:300], 78, 900, start=1500000) + line(c, 77, 900, start=2600000) + line(b[:150], 79, 900, start=4000000)); r = random.Random(7); put(D + 'flood.rec', g + [(r.randrange(80000, 5000000), ref.packet(1, 3, 38000 + r.randrange(50000), bytes(120))) for _ in range(5000)])
night(D + 'night', 80, 3, kw=({'lost': .04}, {'lost': .03, 'dup': .05}, {'jitter': 20000})); f = path(D + 'night/odile.rec'); x = list(ref.records(f)); put(D + 'night/odile.rec', x + junk(81, 60, 3000000, 3, 80 * 7919 % 65536)); put(D + 'rough_live.rec', line(send(tune(82, 20), 3, 100), 82, 3000, .02, .05, bad=[(9, 13, 9000)]) + junk(83, 700, 20000000, 3, 100))
# s8
put('samples/novembre.rec', line(send(tune(90, 14, breath=190), 3, 65000, 200), 90, 2500, .004)); D = 'check_inputs/s8/'; q = lambda n: [ref.packet(2, 3, 0, b'')] * n
def pattern(p, seq): put(p, [(20000 + 5000 * k, ref.packet(2 if c == 'q' else 1, 3, k + 65500, b'' if c == 'q' else bytes([k % 256] * 120))) for k, c in enumerate(seq) if c != '.'])
pattern(D + 'runs.rec', 'q' * 45 + 's' * 10 + 'q' * 39 + 's' * 5 + 'q' * 40 + '.' * 3 + 's' + 'q' * 20 + '..' + 'q' * 18 + 's' * 400 + '.' * 9 + 'q' * 60 + '.' + 's' * 3 + 'q' * 90); pattern(D + 'never.rec', 's' * 30); wav(D + 'breath.wav', tune(91, 5.5, breath=190)); wav(D + 'steps.wav', [int((-1) ** k * 10 ** ((k // 24000 * 2 - 24.001) / 20) * 32768) if k // 24000 % 5 else 0 for k in range(24000 * 12)])
# s9
D = 'check_inputs/s9/'; pk = send(tune(100, 4), 3, 65200, twice=True); put('samples/twice.rec', line(pk, 100, 3000, .035)); hb = lambda body, **k: ref.packet(3, 5, 0, body)
for n, b in (('new', hb(b'\x01')), ('future', hb(b'\xff\x07abc') + b'\x09\x00\x01x'), ('other', hb(b'\x02')), ('old', hb(b'')), ('broken', hb(b'\x01')[:-1] + b'\0'), ('sound', ref.packet(1, 5, 0, b'\x01'))): open(path(f'{D}{n}.bin'), 'wb').write(b)
open(path('samples/hello_remi.bin'), 'wb').write(hb(b''))
def ext(k): p = pk[k][:130]; b = pk[k][133:253] if k else b''; return p, b
def wrap(p, e, ok=True): c = ref.crc(e); return p + e + struct.pack('>H', c if ok else c ^ 1)
o = []
for k in range(800):
    p, b = ext(k); m = k % 10; t = 20000 + 5000 * k
    if m in (3, 6, 8) and k: continue
    if not b: e = p
    elif m == 4: e = wrap(p, b'\x07\x00\x02zz\x01\x00\x78' + b + b'\x63\x00\x00')
    elif m == 7: e = wrap(p, b'\x01\x00\x78' + b, k % 20 == 7)
    elif m == 9: e = wrap(p, b'\x01\x00\x78' + b + (b'\x05\x00\x09x' if k % 20 == 9 else b''))
    else: e = p + b'zz'
    o.append((t, e))
put(D + 'future.rec', o + [(777777, hb(b'\x01'))]); wav(D + 'tune.wav', tune(101, 3)); put(D + 'live.rec', line(send(tune(102, 20), 3, 0, twice=True), 102, 2500, .04, bad=[(8, 12, 8000)])); night(D + 'night', 103, 3, kw=({'lost': .05}, {'lost': .05, 'jitter': 9000}, {'lost': .03}), twice=True)
# s10
D = 'check_inputs/s10/'; night(D + 'before', 110, 8, kw=({'lost': .04, 'jitter': 8000}, {'bad': [(3, 5, 20000)]}, {'lost': 0.}), gate=0); night(D + 'after', 120, 8, E.replace('Rémi accordéon', 'Wenceslas harmonica-basse').replace('samedi, chez Odile', 'mardi'), kw=({'lost': .04, 'jitter': 4000}, {}, {'jitter': 12000}), twice=True)
f = path(D + 'before/remi.rec'); x = list(ref.records(f)); put(D + 'before/remi.rec', x[:900] + line(send(tune(130, 3), 5, 4000), 130, 2000, start=6000000) + junk(131, 120, 7000000, 5, 110 * 7919 % 65536 + 100)); put(D + 'rough.rec', list(ref.records(f)))
night(D + 'alone2', 140, 2, 'evening tout seul\n5 Wen flûte remi.rec\n')
