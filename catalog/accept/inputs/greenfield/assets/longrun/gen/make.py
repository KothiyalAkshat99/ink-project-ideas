#!/usr/bin/env python3
"""longrun data. `python3 -I gen/make.py [ROOT]` rewrites samples/ (not docs, notes) and check_inputs/ (not tools/). Seeded, standard library only."""
import json, os, random, shutil, struct, sys
from datetime import date, datetime, timedelta
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)
sys.path[:0] = [HERE, HERE + '/../check_inputs/tools']; sys.dont_write_bytecode = True
import ref, makeruns as M


def put(p, b):
    p = os.path.join(ROOT, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b if isinstance(b, bytes) else b.encode())


def hist(p, *a, **k): M.history(os.path.join(ROOT, p), *a, **k)


def fs(p): return sorted(x for x in os.listdir(os.path.join(ROOT, p)) if x.endswith('.run'))


def rd(p): return open(os.path.join(ROOT, p), 'rb').read()


def hurt(b, R, way):
    b = bytearray(b)
    if way == 'cut': return bytes(b[:len(b) * R.randrange(40, 90) // 100])
    if way == 'flip':
        for _ in range(25): b[R.randrange(9, len(b))] ^= 1 << R.randrange(8)
    if way == 'hole': a = R.randrange(9, len(b) // 2); b[a:a + 600] = bytes(R.randrange(256) for _ in range(R.randrange(200, 900)))
    if way == 'gone': a = R.randrange(9, len(b) // 2); del b[a:a + 400]
    if way == 'twice': a = R.randrange(9, len(b) // 2); b[a + 700:a + 700] = b[a:a + 700]
    if way == 'start': del b[:R.randrange(3, 60)]
    if way == 'zeros': a = R.randrange(9, len(b) // 2); b[a:a + 512] = bytes(512)
    if way == 'a5': a = R.randrange(9, len(b) // 2); b[a:a] = bytes([0xA5, 2, 255] * 90)
    if way == 'liar':      # good check, impossible values
        r = [x for x in split(bytes(b))]; k = len(r) // 3; t, d = struct.unpack('<HI', r[k][3:9]) if r[k][1] == 2 else (900, 20000)
        r[k:k] = [M.rec(2, t, d + 900000, 150, 2100, f='HIBh'), M.rec(2, 5, 10, 150, 2100, f='HIBh'), M.rec(2, t + 1, max(0, d - 4000), 150, 2100, f='HIBh'), M.rec(1, 7, f='I'), M.rec(4, 3, f='H'), M.rec(2, 1, 2, f='HI')]; return b''.join(r)
    return bytes(b)


def split(b):
    i = 0
    while i < len(b): n = 4 + b[i + 2]; yield b[i:i + n]; i += n


def main():
    for d in ['samples/' + x for x in 'watch rain season march abel group drawer'.split()] + ['check_inputs/' + x for x in 's1 s2 s3 s4 s5 s6 s7 s8 s9 s10'.split()]: shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    R = random.Random(5151); dt = datetime
    for k, (a, km, p) in enumerate(((dt(2026, 8, 3, 6, 2, 11), 10420, 300), (dt(2026, 8, 4, 6, 5, 0), 6000, 335), (dt(2026, 8, 6, 17, 20, 40), 8730, 262), (dt(2026, 8, 8, 6, 0, 3), 21140, 318))): put(f'samples/watch/{M.name(a)}', M.run(a, km * 10, p, 5, 70 + k, pauses=False))
    for k, (km, p, st, h) in enumerate(((5000, 241, 4, True), (12345, 333, 7, True), (900, 400, 3, True), (3007, 280, 60, False), (31500, 350, 9, True))): a = dt(2026, 3, 1 + k, 6, 10 * k, 5); put(f'check_inputs/s1/r{k + 1}.run', M.run(a, km * 10, p, st, 80 + k, pauses=False, heart=h))
    put('check_inputs/s1/photo.run', b'\xff\xd8\xff\xe0\x00\x10JFIF' + bytes(R.randrange(256) for _ in range(900))); put('check_inputs/s1/empty.run', b'')
    hist('check_inputs/s2/w', 12, '2025-12-15', 40, 24, 12); hist('samples/season', 21, '2026-07-06', 46, 34, 20)
    for k, (st, km) in enumerate(((6, 9000), (15, 14000))): put(f'check_inputs/s2/p{k + 1}.run', M.run(dt(2026, 4, 2 + k, 6, 0, 0), km * 10, 300, st, 5 + k))
    r = list(split(rd('check_inputs/s2/p1.run'))); put('check_inputs/s2/open.run', b''.join(r[:len(r) * 2 // 3] + [M.rec(3, struct.unpack('<H', [x for x in r[:len(r) * 2 // 3] if x[1] == 2][-1][3:5])[0] + 1, f='H')] + [M.rec(5, struct.unpack('<H', [x for x in r if x[1] == 2][-1][3:5])[0], struct.unpack('<I', [x for x in r[:len(r) * 2 // 3] if x[1] == 2][-1][5:9])[0], f='HI')]))
    def days(p, ds, seed, km=5000, hh=6):
        for k, d in enumerate(ds): x = dt.fromisoformat(str(d)) + timedelta(hours=hh); put(f'{p}/{M.name(x)}', M.run(x, km * 10, 320, 30, seed + k, pauses=False))
    D = date(2026, 7, 1); st = [D + timedelta(k) for k in range(41) if k not in (4, 5, 19, 27)]; days('check_inputs/s2/row', st, 300); days('check_inputs/s2/row', [D + timedelta(19)], 1, 900); put('check_inputs/s2/row/streak.txt', '2026-07-20 funeral in Iten\n2026-07-28 malaria\n'); put('samples/season/streak.txt', '2026-08-11 malaria\n2026-08-12 malaria\n')
    # damage
    for n, w in (('2026-04-18-0600', 'cut'), ('2026-04-25-0602', 'hole'), ('2026-05-02-0558', 'flip')): a = dt.strptime(n, '%Y-%m-%d-%H%M'); put(f'samples/rain/{n}.run', hurt(M.run(a, 211000, 310, 5, 9), R, w))
    W = 'cut flip hole gone twice start zeros a5 liar'.split()
    for k in range(18): a = dt(2026, 5, 1 + k, 6, 3, 0); b = M.run(a, R.choice([60000, 93000, 121000]), 300, 6, 400 + k); b = hurt(b, R, W[k % 9]); b = hurt(b, R, R.choice(W[:6])) if k >= 9 else b; put(f'check_inputs/s3/all/{M.name(a)}', b)
    for n, b in (('noise', bytes(R.randrange(256) for _ in range(20000))), ('a5', b'\xa5' * 5000), ('claims', bytes([0xA5, 2, 255]) * 3000), ('start-only', M.rec(1, 800000000, f='I')), ('photo', rd('check_inputs/s1/photo.run'))): put(f'check_inputs/s3/junk/{n}.run', b)
    # form
    hist('check_inputs/s4/a', 31, '2026-02-02', 110, 60, 30); hist('check_inputs/s4/few', 32, '2026-02-02', 200, 9, 30)
    x = dt(2026, 2, 3, 18, 0, 0); put(f'check_inputs/s4/few/{M.name(x)}', M.run(x, 60000, 290, 30, 4)); x = dt(2026, 2, 3, 6, 0, 0); put(f'check_inputs/s4/few/{M.name(x)}', M.run(x, 50000, 290, 30, 5))
    # book
    hist('check_inputs/s5/h', 51, '2025-01-06', 560, 85, 60); f = fs('check_inputs/s5/h'); o = f[60]; b = list(split(rd(f'check_inputs/s5/h/{o}')))
    put('check_inputs/s5/which.json', json.dumps(dict(old=o, gone=f[72], last=f[-1]))); put('check_inputs/s5/corrected.run', b''.join(M.rec(2, *struct.unpack('<HI', q[3:9]), 122, 2100, f='HIBh') if q[1] == 2 else q for q in b)); x = dt(2025, 9, 14, 21, 1, 0); put(f'check_inputs/s5/found-{M.name(x)}', M.run(x, 180000, 290, 60, 77))
    days('check_inputs/s6/hard', [date(2026, 8, 3) + timedelta(k) for k in range(9)], 900); hist('check_inputs/s6/none', 1, '2026-01-01', 10, 0, 60)
    # plans
    today = date(2026, 9, 14); cases = []
    for k in range(10):
        Q = random.Random(600 + k); p = f'check_inputs/s7/r{k + 1:02d}'; kind = k % 7; ds = [today - timedelta(q) for q in range(1, 31)]
        pick = {0: [d for d in ds if Q.random() < .6], 1: [d for d in ds if (today - d).days > 11 and Q.random() < .7], 2: [d for d in ds if (today - d).days <= 13 or Q.random() < .5], 3: [d for d in ds if (today - d).days > 7 and Q.random() < .7], 4: ds[:1], 5: [d for d in ds if Q.random() < .8], 6: []}[kind]
        os.makedirs(os.path.join(ROOT, p), exist_ok=True)
        for q, d in enumerate(pick):
            km = Q.choice([5, 6, 8, 8, 10, 12]) if kind != 5 else Q.choice([12, 14, 16, 21, 24])
            if kind == 2 and (today - d).days < 4: km = 18
            x = dt.fromisoformat(str(d)) + timedelta(hours=6, minutes=Q.randrange(50)); put(f'{p}/{M.name(x)}', M.run(x, km * 10000 + Q.randrange(9000), Q.choice([250, 290, 330]), 45, 3000 + 100 * k + q))
        if not pick: put(p + '/README.txt', 'has not run yet\n')
        race = today + timedelta(Q.choice([69, 69, 41, 90, 10, 22])); cases.append([f'r{k + 1:02d}', str(today), str(race)])
    put('check_inputs/s7/cases.json', json.dumps(cases)); key(os.path.join(ROOT, 'check_inputs/s7'), None)
    # group
    LIM = {'kiprop': 'grow 105\nlongest 30\nlongest km 24\nrest 2 in 7\nafter a gap of 5\ngap share 50\nheart 125 140 155 168\n', 'faith': '# as Chebet, but\nrest 2 in 7\n', 'abel': None, 'naliaka': 'grow 108\n', 'zoë': 'longest km 12\ngap share 40\n'}
    for q, (n, l) in enumerate(LIM.items()):
        for top, sd in (('samples/group', 700), ('check_inputs/s8/group', 800)):
            Q = random.Random(sd + q); ds = [today - timedelta(z) for z in range(1, 29)]; ds = [d for d in ds if Q.random() < (.6, .5, .75, .4, 0)[q]] if n != 'naliaka' else [d for d in ds if (today - d).days > 5 and Q.random() < .6]
            os.makedirs(os.path.join(ROOT, f'{top}/{n}'), exist_ok=True)
            for z, d in enumerate(ds): x = dt.fromisoformat(str(d)) + timedelta(hours=6, minutes=Q.randrange(50)); put(f'{top}/{n}/{M.name(x)}', M.run(x, Q.choice([5, 8, 10, 14]) * 10000 + Q.randrange(9000), Q.choice([250, 290, 330]), 45, sd * 10 + 50 * q + z))
            if l: put(f'{top}/{n}/limits.txt', l)
    put('check_inputs/s8/bad/limits.txt', 'grow 105\n# hm\nlongest maybe 20\n'); x = dt(2026, 9, 1, 6, 0); put(f'check_inputs/s8/bad/{M.name(x)}', M.run(x, 50000, 300, 60, 1)); key(os.path.join(ROOT, 'check_inputs/s8/group'), 'own')
    # best: small folders by hand size; the ten years are made at check time
    hist('check_inputs/s9/few', 91, '2025-11-20', 80, 14, 5); hist('samples/abel', 92, '2026-09-19', 2, 1, 1, 130); hist('samples/drawer', 93, '2017-03-01', 400, 12, 4)
    x = dt(2025, 12, 1, 6, 0, 0); p = [(0, 0)] + [(30 * k, 1000 * k) for k in range(1, 25)]; put(f'check_inputs/s9/even/{M.name(x)}', M.rec(1, int((x - M.T0).total_seconds()), f='I') + b''.join(M.rec(2, t + (7 if 8 < k < 17 else 0) * 0 - (3 * min(8, max(0, k - 8))), d, 150, 2000, f='HIBh') for k, (t, d) in enumerate(p[1:], 1)) + M.rec(5, 24 * 30 - 24 + 11, 24500, f='HI'))
    # message
    for n, q in (('abel', 3), ('chebet', 5), ('kiprop', 0), ('naliaka', 2)):
        put(f'check_inputs/s10/small/{n}/about.txt', 'x\n')
        if q: hist(f'check_inputs/s10/small/{n}', 1100 + q, '2026-09-14', 7, q, 60)
    for k in range(9):
        n = ['abel', 'beatrice', 'chebet', 'faith', 'kiprop', "ng'ang'a", 'naliaka', 'wambui2', 'zoë'][k]; os.makedirs(os.path.join(ROOT, f'check_inputs/s10/big/{n}'), exist_ok=True); put(f'check_inputs/s10/big/{n}/about.txt', 'x\n')
        if k != 4: hist(f'check_inputs/s10/big/{n}', 1000 + k, '2026-09-14', 7, (3, 5, 2, 6, 0, 4, 1, 7, 2)[k], 60)


def key(top, own):
    """what plancheck needs of each runner: metres, longest, load per day"""
    for n in sorted(os.listdir(top)):
        p = f'{top}/{n}'
        if not os.path.isdir(p): continue
        z = ref.limits(p)['heart']; o = {}
        for f in sorted(os.listdir(p)):
            if f.endswith('.run'): r = ref.Run(f'{p}/{f}'); v = o.setdefault(str(r.day), [0, 0, 0]); v[2] += r.load(z); r.dist >= 10000 and (v.__setitem__(0, v[0] + r.dist // 10), v.__setitem__(1, max(v[1], r.dist // 10)))
        put(os.path.relpath(f'{top}/{n}.json', ROOT), json.dumps(o, indent=0) + '\n')


main()
