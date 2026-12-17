"""Makes foleybox's recordings and check inputs.  python3 -I gen/make.py   (seeded, standard library; the truth for `match` was measured once with gen/foley.cpp, see ASSETS.md)
The `recordings` are small models of struck and shaken things (damped modes, grains, resonators); they do not use the synthesis of a patch."""
import os, math, random, array, struct
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 32000
def w(f, t): p = os.path.join(A, f); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(t)
def wb(f, b): p = os.path.join(A, f); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b)
def wav(f, d):
    m = max(map(abs, d)); R = random.Random(len(d)); a = array.array('h', (int(x / m * 24000 + R.gauss(0, 3)) for x in d)); n = len(a) * 2
    wb(f, b'RIFF' + struct.pack('<I', 36 + n) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, 1, SR, SR * 2, 2, 16) + b'data' + struct.pack('<I', n) + a.tobytes())
def modes(ms, M, click=0, seed=1):
    R = random.Random(seed); n = ms * 32; return [sum(g * math.sin(2 * math.pi * f * i / SR) * math.exp(-i / SR / t) for f, g, t in M) * min(1, i / 24) + (R.gauss(0, click) * math.exp(-i / 60) if click else 0) for i in range(n)]
def reson(x, f, q):
    r = math.exp(-math.pi * f / q / SR); a, b = 2 * r * math.cos(2 * math.pi * f / SR), -r * r; y1 = y2 = 0; o = []
    for v in x: y = v + a * y1 + b * y2; y1, y2 = y, y1; o.append(y)
    return o
def grains(ms, rate, f, q, env, seed):
    R = random.Random(seed); n = ms * 32; x = [0.0] * n
    for _ in range(int(ms * rate)):
        i = R.randrange(n); g = env(i / n) * R.random() ** 3
        for k in range(R.randrange(4, 60)):
            if i + k < n: x[i + k] += g * R.gauss(0, 1)
    return [a + .3 * b for a, b in zip(reson(x, f, q), x)]
def bubble(ms, f, rise, t): ph = 0; o = []; return [(o.append(ph), math.sin(ph) * math.exp(-i / SR / t) * min(1, i / 40), ph := ph + 2 * math.pi * f * (1 + rise * i / SR) / SR)[1] for i in range(ms * 32)]
wav('samples/targets/bamboo.wav', modes(240, [(1310, 1, .018), (2870, .5, .008), (640, .3, .03)], .3, 3))
wav('samples/targets/gravel.wav', grains(520, .9, 1700, 2, lambda t: math.sin(math.pi * min(1, t * 1.6)) ** 2 + .02, 5))
wav('check_inputs/s7/shutter.wav', [a + 2.2 * b for a, b in zip(grains(620, 1.5, 900, 1.5, lambda t: .3 + .7 * (t > .6) * math.exp(-(t - .6) * 9), 8), [0] * (370 * 32) + modes(250, [(84, 1, .06), (212, .6, .04), (530, .4, .02)], .2, 4))])
wav('check_inputs/s7/jar.wav', modes(700, [(930, 1, .13), (2410, .6, .06), (4470, .25, .03)], .1, 9))
wav('check_inputs/s7/drip.wav', bubble(260, 780, 5, .045))
T = random.Random(16)
def events(n, ms, P, pr=lambda: 5): return sorted((T.randrange(ms), T.choice(P), T.randrange(1, 4), pr(), T.randrange(40, 101)) for _ in range(n))
def scr(f, E): w(f, ''.join('%d %s %d %d %d\n' % e for e in E))
def patch(f, *L, pre=''): w(f, pre + f'patch {os.path.basename(f)[:-6]}\n' + ''.join('layer\n' + ''.join(f'  {x}\n' for x in l.split('; ')) for l in L))
Q = 'check_inputs/patches/'
patch(Q + 'pad.foley', 'wave sine; freq 220; attack 60; hold 900; release 300; gain 30; vary freq 10', 'wave triangle; freq 331; attack 80; hold 800; release 400; gain 20; vary freq 10')
patch(Q + 'tick.foley', 'wave noise; high 2000; attack 0; release 25; gain 60; vary gain 30')
patch(Q + 'long.foley', *(f'wave saw; freq {f}; attack 400; hold 4000; release 500; low 2000; gain 12' for f in (70, 105, 141, 213)))
patch(Q + 'thud.foley', 'wave sine; freq 140; glide 60 90; attack 1; hold 20; release 190; gain 80; vary freq 20', 'wave noise; grain 4; low 700; attack 1; release 60; gain 40; repeat 2 110')
scr('check_inputs/s3/few.txt', events(12, 2600, ['pad', 'tick', 'thud']))
scr('check_inputs/s4/under64.txt', events(120, 2500, ['pad', 'tick', 'thud']))
scr('check_inputs/s4/steal.txt', events(160, 1500, ['pad', 'pad', 'thud']))
scr('check_inputs/s4/same_ms.txt', [(0, 'pad', 1 + i % 3, 5, 50 + i % 50) for i in range(80)] + [(700, 'thud', 1 + i % 3, 5, 90) for i in range(20)])
scr('check_inputs/s4/long.txt', [(0, 'long', 1, 5, 100)] * 60)
scr('check_inputs/s4/priority.txt', events(190, 1500, ['pad', 'pad', 'thud'], lambda: T.randrange(10)))
scr('check_inputs/s4/short.txt', events(40, 2000, ['pad', 'tick', 'thud'])); scr('check_inputs/s4/hours.txt', events(9000, 600000, ['pad', 'tick', 'thud']))
def bank(P):
    b = b'FBK1' + struct.pack('<HH', len(P), 0); W = ['sine', 'triangle', 'saw', 'square', 'noise']
    for p in sorted(P):
        L = []
        for l in open(os.path.join(A, p[1])).read().split('\n'):
            x = l.split('#')[0].split()
            if x[:1] == ['layer']: L.append(dict(wave=0, grain=1, freq=440, glide=(0, 0), attack=2, hold=0, release=100, start=0, low=0, high=0, repeat=(1, 0), gain=100, v={}))
            elif x and x[0] == 'vary': L[-1]['v'][x[1]] = int(x[2])
            elif x and x[0] == 'wave': L[-1]['wave'] = W.index(x[1])
            elif x and x[0] in ('glide', 'repeat'): L[-1][x[0]] = (int(x[1]), int(x[2]))
            elif x and x[0] not in ('patch', 'echo'): L[-1][x[0]] = int(x[1])
        b += p[0].encode().ljust(12, b'\0') + bytes([len(L), 1])
        for q in L: b += struct.pack('<BB10HBB4H', q['wave'], q['grain'], q['freq'], *q['glide'], q['attack'], q['hold'], q['release'], q['start'], q['low'], q['high'], q['repeat'][1] if q['repeat'][0] > 1 else 0, q['repeat'][0], q['gain'], *(q['v'].get(k, 0) for k in ('freq', 'gain', 'release', 'start')))
    return b
B = bank([(n, Q + n + '.foley') for n in ('pad', 'tick', 'long', 'thud')]); wb('check_inputs/s5/old.fbk', B); w('truth/s5/bank.txt', f'{len(B)} bytes\n{B.hex()}\n'); w('truth/s5/list.txt', 'long 142\npad 78\nthud 78\ntick 46\n'); wb('check_inputs/s5/cut.fbk', B[:150])
S = 'samples/patches/'; ns = [f[:-6] for f in sorted(os.listdir(os.path.join(A, S)))]; w('truth/s6/bank_all.txt', (lambda b: f'{len(b)} bytes\n{b.hex()}\n')(bank([(n, S + n + '.foley') for n in ns])))
O = []
for n in ns:
    for k, l in enumerate(open(os.path.join(A, S + n + '.foley')).read().split('\n'), 1):
        if l.startswith('echo'): O.append('%s:%d: %s ms, %s percent' % (n, k, *l.split()[1:]))
w('truth/s6/old.txt', '\n'.join(O) + '\n')
w('check_inputs/s10/night.scene', '''# for the checks
scene night
length 100000
play tick every 100 chance 30 vary 60 gain 50 priority 1
play thud every 2500 from 400 vary 900 priority 7
play bell at 99500 gain 80
play pad every 12000 from 5000
play long every 250 chance 4 gain 20 priority 0
''')
w('check_inputs/s10/short.scene', 'length 3000\nscene short\nplay thud every 450 from 100 vary 200 gain 70\nplay long at 1200 gain 60\nplay tick every 130 chance 50\n')
w('check_inputs/s10/broken.scene', 'scene broken\nlength 4000\nplay tick every 100\nplay tick evry 200\n')
w('check_inputs/s1/broken.txt', '\n'.join(['patch a;layer;wave sinus', 'patch a;layer;freq 12.5', 'patch a;layer;freq 15001', 'freq 440;layer', 'patch a;layer;attack 5 6', 'patch a;layer;hold', 'patch a;;# x;layer;release 0', 'layer;layer;layer;layer;layer', 'patch a;layer;volume 4']) + '\n')
w('truth/s1/lines.txt', '3 3 3 1 3 3 5 5 3\n')
