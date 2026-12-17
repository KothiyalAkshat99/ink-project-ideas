"""Makes chiproll's songs, uncle's listings, check inputs and truth.  python3 -I gen/make.py   (standard library; registers are calculated a second way by gen/second.py)"""
import hashlib, os, random, shutil, subprocess, sys, tempfile, re
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(H); sys.path.insert(0, H); sys.dont_write_bytecode = True; import roll as Q, second
TMP = tempfile.mkdtemp()
def p(f): return os.path.join(A, f)
def w(f, t): os.makedirs(os.path.dirname(p(f)), exist_ok=True); open(p(f), 'wb').write(t if isinstance(t, bytes) else t.encode('utf-8'))
def ref(*a, ok=(0,), s=10, cwd=A, err=False):
    r = subprocess.run([sys.executable, '-I', os.path.join(H, 'refcli.py')] + [str(x) for x in a], capture_output=True, text=True, cwd=cwd, env={**os.environ, 'REF_S': str(s), 'REF_BUG': ''}); assert r.returncode in ok, (a, r.returncode, r.stderr[:600]); return r.stderr if err else r.stdout
def song(f): return Q.parse(open(p(f), encoding='utf-8').read(), f)
def log(f, rate=60): s = song(f); return Q.logtext(Q.player(s, rate), rate)
def check(f): s = song(f); a = [r[:] for r in Q.player(s, 60)]; b = second.registers(s); k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None); assert k is None and len(a) == len(b), (f, k, k is not None and (a[k], b[k]), len(a), len(b))
def digest(t): return f'{len(t.splitlines())} lines\n{hashlib.sha256(t.encode()).hexdigest()}\n'
def lines(f, *a, s=10): e = ref(*(a or ('log', p(f))), ok=(2,), s=s, err=True); return 'exit 2: ' + ' '.join(sorted(set(re.findall(r':(\d+): ', e)), key=int)) + '\n'

# ---- composing: a melody that answers itself, a bass, chords or drums
PENTA = (0, 2, 4, 7, 9); MINOR = (0, 3, 5, 7, 10)
def compose(seed, title, tempo, order, rows=16, fx=False, drums=False, ins=True, root=48, scale=PENTA, head='', extra=None):
    R = random.Random(seed); N = Q.nname; names = list(dict.fromkeys(order)); o = f'chiproll 1\ntitle {title}\ntempo {tempo}\n{head}order {" ".join(order)}\n\n'
    if ins: o += 'instrument lead\nvolume F E D C | B A\n\ninstrument bass\nvolume F F C A 8 | 7\narp 12 0\n\ninstrument bell\nvolume F D C B A 9 8 7 6 5 4 3\n\n'
    if drums: o += 'instrument kick\nvolume F E C 9 5 0\narp 0 -5 -10 -14 -18\n\ninstrument snare\nvolume E D B 8 5 2 0\nnoise 12 12 16 | 20\ntone 1 0\n\ninstrument hat\nvolume A 5 0\nnoise 3\ntone 0\n\n'
    motif = [R.choice((0, 1, 2, 3, 4, 5)) for _ in range(8)]; rhythm = [R.random() < .62 or i % 4 == 0 for i in range(16)]
    for k, n in enumerate(names):
        o += f'pattern {n}\n'; ch = [R.choice((0, 3, 4, 0)) for _ in range(4)]; tr = R.choice((0, 0, 1, 2)); rest = R.randrange(3)
        for r in range(rows):
            c = ['', '', '']
            def pitch(d, oc=0): return root + 12 * (d // 5 + oc) + scale[d % 5]
            if rhythm[(r + (k % 2) * 4) % 16] or r == 0:
                m = motif[(r // 2 + k) % 8] + tr; nt = min(95, pitch(m)); c[0] = N(nt) + (' @lead' if ins and r == 0 else '') + (' ' + R.choice('FEDC') if r % 4 == 0 and not (r == 0 and not ins) else '')
                if fx and R.random() < .25: c[0] = N(nt) + R.choice((' vib:46', ' vib:38', ' arp:047', ' arp:037', ' up:2', ' down:1', ' to:6', ' to:12', ' cut:4', ' vib:2A arp:07'))
            elif fx and R.random() < .12: c[0] = R.choice(('vib:54', 'up:0', 'cut:2', 'arp:', 'down:2', 'vib:0', '9'))
            elif R.random() < .1: c[0] = '==='
            if r % 4 == 0 or (r % 8 == 6 and rest): c[1] = N(max(0, pitch(ch[r * 4 // rows], -2))) + (' A' if r % 8 else ' D') + (' @bass' if ins and r == 0 else '')
            elif r % 4 == 2: c[1] = '==='
            if drums: c[2] = {0: 'C-3 @kick', 4: 'G-4 C @snare', 2: 'C-6 8 @hat', 6: 'C-6 6 @hat'}.get(r % 8, '')
            elif r % 2 == rest % 2 and R.random() < .6: c[2] = N(min(95, pitch(ch[r * 4 // rows] + 2, 1))) + (' @bell' if ins and r < 4 else '') + (' 7' if r < 4 else '')
            if extra: c = extra(n, r, c)
            o += ' | '.join(x if x else '...' for x in c) + '\n'
        o += '\n'
    return o[:-1]
def save(f, t): w(f, t); check(f); return f
G = 'samples/songs/'
save(G + 'ash.roll', compose(1, '灰の朝', 150, 'A A B A C C B A'.split(), ins=False).replace('\npattern A', '\n; the part everybody remembers\npattern A', 1))
save(G + 'ferry.roll', compose(2, '桜島フェリー', 150, 'A A B B A C A B D D A'.split(), rows=32, fx=True, drums=True))
save(G + 'shirokuma.roll', compose(3, '白熊', 180, 'in A B A B C A B out'.replace('in', 'I').replace('out', 'O').split(), rows=32, drums=True, root=50))
save(G + 'tram.roll', compose(4, '市電2系統', 140, 'A B A B C D A B'.split(), rows=24, fx=True, root=45, scale=MINOR, head='beat 3\nswing 2 1\n', extra=lambda n, r, c: [c[0], c[1], (c[2] + ' tempo:%s' % {0: '152.5', 12: '140'}[r]).strip()] if n == 'C' and r in (0, 12) else c))
save(G + 'night.roll', compose(5, '祭りの夜', 132.5, 'A A B C A A B C D E D E A B C C'.split(), rows=32, fx=True, drums=True, root=47, scale=MINOR))
T = {}
# ---- s1
for f in ('ash',): w(f'truth/s1/{f}.txt', log(G + f + '.roll')); assert ref('log', p(G + f + '.roll'), s=1) == log(G + f + '.roll')
w('check_inputs/s1/corners.roll', 'chiproll 1\r\n; a remark; not a title\r\ntempo 225\r\ntitle   ドーナツ  \r\norder x1 Y x1\r\n\r\n\r\n; here\r\npattern Y\r\nB-8|C-1|A-4 0\r\n8\r\n===| 5 |F\r\n| C-1\r\n||\r\nD#5 3 | ...|\r\n; still nothing\r\n'.replace('; still nothing\r\n', '\r\n; still nothing\r\n') + '\r\npattern x1\r\nC#4\r\nC#4\r\n9 | G#7 | ===\r\n'); w('truth/s1/corners.txt', ref('log', p('check_inputs/s1/corners.roll'), s=1)); check('check_inputs/s1/corners.roll')
w('check_inputs/s1/wrong.roll', 'chiproll 1\ntitle x\ntempo 140\norder A B\ncolour 3\n\npattern A\nC-4 F | H-4\nC-4 G\nE#4\nDb4\nC-9\nC-4 | D-4 | E-4 | F-4\n; no remark here\nF C-4\nC-4 | === | 5\n\npattern A\nC-4\n'); w('truth/s1/wrong.txt', 'exit 2: 3 4 5 8 9 10 11 12 13 14 15 18\n'); assert lines('check_inputs/s1/wrong.roll', s=1) == open(p('truth/s1/wrong.txt')).read(), lines('check_inputs/s1/wrong.roll', s=1)
w('truth/s1/wrong_later.txt', lines('check_inputs/s1/wrong.roll'))
w('check_inputs/s1/long.roll', 'chiproll 1\ntitle 64\ntempo 300\norder A\n\npattern A\n' + 'C-4\n' * 65); w('truth/s1/long.txt', 'exit 2: 71\n'); assert lines('check_inputs/s1/long.roll') == 'exit 2: 71\n'
w('check_inputs/s1/lists.roll', '''chiproll 1
title lists
tempo 100
order A B A

pattern A
C-4 F @lead | E-3 C @bass | G-4
... | ... | 9
5 | === | B-8 @high
E-4 | E-3 | C-1 F

instrument lead
volume F E D C | B A
arp 0 0 12 | 0

instrument bass
volume 8
instrument high
arp 24 -24 | 12 -12 0

pattern B
C-4 @bass 7 | C-4 @plain
=== | B | C-2 @high

instrument plain
'''); check('check_inputs/s1/lists.roll'); w('truth/s1/lists.txt', ref('log', p('check_inputs/s1/lists.roll'), s=1)); w('check_inputs/s1/lists_wrong.roll', 'chiproll 1\ntitle x\ntempo 150\norder A\n\ninstrument a\nvolume G\narp 25\n\ninstrument b\nvolume | F | E\narp 3 |\n\npattern A\nC-4 @a | @b | C-4 @c\n=== @a\n'); w('truth/s1/lists_wrong.txt', 'exit 2: 7 8 11 12 15 16\n'); assert lines('check_inputs/s1/lists_wrong.roll') == 'exit 2: 7 8 11 12 15 16\n', lines('check_inputs/s1/lists_wrong.roll')
w('check_inputs/s1/tones.roll', 'chiproll 1\ntitle tones\ntempo 60\norder A\n\npattern A\nA-4 F\n===\n... | C-6 F\n... | C-6 D\n... | C-6 9\n... | === | C-3 F\nA-4 F | C-6 F | C-3 F\n=== | === | ===\n')
# ---- s2
PLAIN = 'chiproll 1\ntitle fx\ntempo 100\norder A\n\ninstrument i\nvolume F E | D C\narp 0 3 | 7\n\npattern A\n'
for n, t in (('slides', 'C-4 up:3 | C-4 down:30 | B-8 up:9\n... | ... | ...\ndown:2 | up:0 |\n... | up:1 | C-1 down:200\n9 | E-4 |\n=== | to:5 | up:4\n'.replace('to:5', '7') + 'E-4 | ... | G-2 up:1 cut:4\n'), ('glides', 'C-4 | C-2 to:9 | C-5\nG-4 to:8 | ... | C-3 to:40\n... | E-2 to:200 | up:5\nC-4 to:1 | === | C-5 to:1\n... | C-4 to:7 | ...\nE-4 to:3 vib:22 | ... | to:3\n'.replace('| to:3\n', '| ...\n') + 'C-5 to:20 | D-4 |\n'), ('wobble', 'C-3 vib:46 | C-5 vib:F1 | C-2 vib:1F\n... | vib:0 | ...\nvib:83 | arp:047 | vib:95\n... | vib:34 | ...\n... | arp: | cut:3\n... | ... | 4\nC-4 @i arp:0C vib:26 | B-8 vib:F3 arp:F | G-3 cut:99\narp: | ... | vib:11\n')): w(f'check_inputs/s2/{n}.roll', PLAIN + t); check(f'check_inputs/s2/{n}.roll'); w(f'truth/s2/{n}.txt', log(f'check_inputs/s2/{n}.roll'))
w('truth/s2/ferry.txt', log(G + 'ferry.roll')); w('check_inputs/s2/wrong.roll', PLAIN + 'C-4 up:x\nC-4 vib:40\nC-4 vib:4\nto:5\n... to:4\n=== to:4\nC-4 to:0\narp:01234\nC-4 up:1 down:2\ncut:0\nC-4 wah:3\nC-4 vib:46 cut:5 arp:047 up:3 F\nC-4 cut:100\nC-4 @i to:5\nC-4 to:5 up:1\n'); w('truth/s2/wrong.txt', lines('check_inputs/s2/wrong.roll')); print(open(p('truth/s2/wrong.txt')).read())
DR = PLAIN.replace('instrument i\n', 'instrument k\nvolume F C 8 4 0\narp 0 -7 -12\n\ninstrument s\nvolume F C 9 6 3 0\nnoise 12 12 16 | 20 21\ntone 1 0\n\ninstrument h\nnoise 3 - 4 -\ntone 0\n\ninstrument i\n')
w('check_inputs/s2/drums.roll', DR + 'C-3 @k | C-3 @s | C-6 @h\n... | E-4 @s | ...\nC-4 @s | ... | ===\n... | === | C-5 @i\nC-4 @h 0 | C-5 @s 9 | ...\n=== | ... | C-4 @s cut:2\n... | C-2 @k | ...\n'); check('check_inputs/s2/drums.roll'); w('truth/s2/drums.txt', log('check_inputs/s2/drums.roll'))
w('check_inputs/s2/hiss.roll', 'chiproll 1\ntitle hiss\ntempo 60\norder A\n\ninstrument n\nnoise 31\ntone 0\n\npattern A\nC-4 @n\n...\n... | A-4 F\n===\n'); PAN = 'chiproll 1\ntitle pan\ntempo 60\npan left middle right\norder A\n\npattern A\nA-4 F | === | ===\n=== | A-4 F | ===\n=== | === | A-4 F\n=== | === | ===\n'; w('check_inputs/s2/pan.roll', PAN); w('truth/s2/pan.txt', log('check_inputs/s2/pan.roll')) 
# ---- s3
for f in ('tram', 'night', 'ferry', 'shirokuma'):
    for r in (50, 60): w(f'truth/s3/{f}_{r}.txt', digest(log(G + f + '.roll', r)))
R = random.Random(33); ev = compose(6, '二十分', 133.37, ['ABCDEFGH'[R.randrange(8)] for _ in range(172)], rows=64, fx=True, drums=True, root=49, extra=lambda n, r, c: [c[0], c[1], (c[2] + ' tempo:%s' % ('133.37' if n == 'C' else '131.01')).strip()] if r == 40 and n in 'CF' else c); save('check_inputs/s3/twenty.roll', ev); s = song('check_inputs/s3/twenty.roll'); print('twenty minutes:', Q.clocktime(Q.timeline(s)[1]))
for r in (50, 60): t = log('check_inputs/s3/twenty.roll', r); w(f'truth/s3/twenty_{r}.txt', digest(t)); w(f'truth/s3/twenty_end_{r}.txt', '\n'.join(t.splitlines()[-1:]) + '\n')
w('check_inputs/s3/steps.roll', 'chiproll 1\ntitle steps\ntempo 77.7\nbeat 5\nswing 3 1\norder A B A\n\ninstrument i\nvolume F E D C B A 9 | 8 7 6 5 4\narp 0 1 2 3 4 5 | 6 7 8 9 10 11 12\n\ninstrument n\nnoise 1 2 3 4 5 6 7 8 9 10 11 | 12 13\nvolume F E D | C B\n\npattern A\nC-4 @i | C-3 vib:87 | C-5 up:1\n... | arp:0123 | cut:7\nE-4 to:3 | ... | C-5 @n\n\npattern B\nG-4 | C-3 tempo:30 | C-6 @n tempo:299.99\n... | down:9 | ...\n... | cut:11 tempo:45.5 | ...\n===\nC-4\n'); check('check_inputs/s3/steps.roll')
for r in (50, 60): w(f'truth/s3/steps_{r}.txt', log('check_inputs/s3/steps.roll', r))
w('check_inputs/s3/wrong.roll', 'chiproll 1\ntitle x\ntempo 29.99\nbeat 17\nswing 1 4\norder A\n\npattern A\nC-4 tempo:301\nC-4 tempo:100.125\nC-4 tempo:100.12\nC-4 tempo:fast\n'); w('truth/s3/wrong.txt', 'exit 2: 3 4 5 9 10 12\n'); assert lines('check_inputs/s3/wrong.roll') == 'exit 2: 3 4 5 9 10 12\n', lines('check_inputs/s3/wrong.roll')
w('truth/s3/times.txt', ref('time', p(G + 'tram.roll')) + ref('time', p(G + 'tram.roll'), '--rate', 50) + ref('time', p('check_inputs/s3/steps.roll'), '--rate', 50))
for f in ('tram', 'night', 'ferry'): w(f'truth/s3/{f}_both.txt', ''.join(open(p(f'truth/s3/{f}_{r}.txt')).read() for r in (60, 50)))
w('truth/s3/steps_both.txt', ''.join(open(p(f'truth/s3/steps_{r}.txt')).read() for r in (60, 50))); n = int(log(G + 'ash.roll', 50).split()[-1]); w('truth/s3/length.txt', f'{n * 882} samples\n')
# ---- s4: the tracker. Keys are written down; the screens and files come from the reference
PARTS = []
def short(): return ''.join(f'{a} {hashlib.sha256(b.encode()).hexdigest()[:16]}\n' for a, b in PARTS)
def edit(f, keys, base, wants, s=10):
    d = TMP + '/e'; shutil.rmtree(d, True); os.makedirs(d); shutil.copy(p(base), d + '/song.roll'); w(f'check_inputs/{f}.keys', '\n'.join(keys) + '\n'); ref('edit', d + '/song.roll', '--keys', p(f'check_inputs/{f}.keys'), s=s); o = ''; PARTS[:] = [(x, open(f'{d}/{x}', encoding='utf-8').read()) for x in wants]
    for x in wants: o += f'== {x}\n' + open(f'{d}/{x}', encoding='utf-8').read()
    w(f'truth/{f}.txt', o); return o
k = 'down down right z s :screen|1 > z u < < c right . . = up up up g :screen|2 pgdn pgdn down down down down :screen|3 pgup left left left q :screen|4 :save|a.roll :screen|5 :save :save|b.roll'.replace('|', ' ').split(' '); ks = []
for x in k: ks[-1:] = [ks[-1] + ' ' + x] if ks and ks[-1] in (':screen', ':save') and (x.isdigit() or x.endswith('.roll')) else [ks[-1], x] if ks else [x]
edit('s4/first', ks, G + 'ash.roll', ['1', '2', '3', '4', '5', 'a.roll', 'b.roll', 'song.roll'])
WIDE = 'chiproll 1\n; 一つ\ntitle とても長い題名で、四十の桁には入らない歌のことx\ntempo 150\norder long s long\n; before\ninstrument lead\nvolume F | E\n\n; and this\n; one\npattern s\nC-4 F @lead vib:46 up:3 cut:12 | 5 |\n| |\n\npattern long\n' + ''.join(f'{"C-4" if r % 5 == 0 else ""} | {"===" if r % 7 == 0 else ""} | {r % 10}\n' for r in range(40)) + '\n; the last word\n'
w('check_inputs/s4/wide.roll', WIDE); edit('s4/far', ['pgup', 'up', 'left'] + ['down'] * 17 + ['right', ':screen 1'] + ['down'] * 30 + ['n', ':screen 2', 'pgdn', ':screen 3', '=', 'm', 'up', 'up', ':screen 4', 'pgdn', 'pgdn', ':screen 5'] + ['>'] * 5 + ['u', 'm'] + ['<'] * 9 + ['z', 'u', ':save out.roll', 'X', ':screen 6'], 'check_inputs/s4/wide.roll', ['1', '2', '3', '4', '5', '6', 'out.roll'])
for f in ('ferry', 'tram', 'night'): x = edit('s4/same', [':save'], G + f + '.roll', ['song.roll']); w('truth/s4/same_' + f + '.txt', digest(x)); w('x.roll', x.split('\n', 1)[1]); assert log('x.roll') == log(G + f + '.roll')
os.remove(p('x.roll')); os.remove(p('truth/s4/same.txt')); [os.remove(p(f'truth/s3/{f}_{r}.txt')) for f in ('tram', 'night', 'ferry', 'shirokuma') for r in (50, 60)]; [os.remove(p(f'truth/s3/steps_{r}.txt')) for r in (50, 60)]
CM = ['down', ':volume 8', ':volume', ':volume G', ':sound lead', 'z', 'up', ':sound bass', ':fx up:3 cut:5', ':fx wah', ':volume 7', ':screen 1', ':insert', 'down', ':delete', ':shift 2', 'right', ':shift -3', ':shift -60', 'left', ':new D 32', ':new D 3', ':new E 65', ':copy A X', ':order A X D A', 'pgdn', 'pgdn', 'down'] + ['down'] * 25 + [':screen 2', ':order A B', ':screen 3', ':drop A', ':screen 4', ':drop B', ':instrument lead volume F E | D', ':instrument lead arp', ':instrument new noise 3 - | 4', ':instrument new volume', ':instrument new tone 2', ':tempo 132.5', ':tempo 20', ':title 灰の夜', ':nonsense', ':save out.roll']
edit('s4/commands', CM, G + 'shirokuma.roll', ['1', '2', '3', '4', 'out.roll'])
# ---- s5: undo. A player of dice presses keys; states are saved in between
def dice(seed, n, marks, big=False):
    R = random.Random(seed); o = []; names = ['A', 'B']; k = 0
    for i in range(n):
        x = R.random()
        if x < .3: o.append(R.choice('zsxdcvgbhnjmq2w3er5t6y7u'))
        elif x < .45: o += [R.choice(('up', 'down', 'left', 'right', 'pgup', 'pgdn', '<', '>'))] * R.randrange(1, 4)
        elif x < .5: o.append(R.choice('=.'))
        elif x < .78: o.append(R.choice((':volume %X' % R.randrange(16), ':volume', ':sound lead', ':sound bell', ':sound', ':fx vib:46', ':fx up:%d' % R.randrange(5), ':fx', ':insert', ':delete', ':shift %d' % R.randrange(-5, 6), ':tempo %d' % R.randrange(60, 200), ':title 歌%d' % i, ':instrument lead volume F E D | %X' % R.randrange(16), ':instrument lead arp 0 %d' % R.randrange(13), ':instrument neu%d volume 5 4 3' % (i % 5), ':instrument bass arp')))
        elif x < .84: nm = f'N{k}'; k += 1; o += [R.choice((f':new {nm} {R.randrange(1, 40)}', f':copy {R.choice(names)} {nm}'))]; names.append(nm); o.append(':order ' + ' '.join(R.choice(names) for _ in range(R.randrange(1, 9))))
        elif x < .86: o.append(':drop ' + R.choice(names))
        elif x < .97: o += ['undo'] * R.choice((1, 1, 2, 3, 8)); o += ['redo'] * R.choice((0, 0, 1, 2, 5))
        else: o.append(':save now.roll')
        if (i + 1) % (n // marks) == 0: j = (i + 1) // (n // marks); o += [f':save m{j}.roll', f':screen s{j}', 'undo', f':screen u{j}', f':save u{j}.roll', 'redo']
    return o
edit('s5/small', ['z', ':screen 1', 'undo', ':screen 2', ':save', 'undo', 'undo', ':screen 3', 'redo', ':screen 4', 'undo', 'redo', 'redo', ':screen 5', 'right', 'down', ':volume 3', ':volume 3', 'undo', ':screen 6', 'pgdn', 'pgdn', ':drop B', ':screen 7', 'undo', ':screen 8', 'redo', 'undo', 'pgup', 'x', 'redo', ':screen 9', ':tempo 150', 'undo', 'undo', ':screen 10', ':save out.roll'], G + 'ash.roll', [str(i) for i in range(1, 11)] + ['out.roll'])
for i, (f, n) in enumerate((('ferry', 260), ('shirokuma', 420))): x = edit(f's5/dice{i + 1}', dice(50 + i, n, 8), G + f + '.roll', [a + str(j) + b for j in range(1, 9) for a, b in (('m', '.roll'), ('s', ''), ('u', ''), ('u', '.roll'))]); w(f'truth/s5/dice{i + 1}.txt', short())
edit('s5/history', ['down', 'right', ':history h0', 'z', ':tempo 150', ':tempo 225', 'pgdn', 'pgdn', '.', ':title とても長い題名で、四十の桁には', ':volume G', 'x', 'undo', 'undo', ':history h1', ':back 1', ':history h2', ':back 9', ':back 4', 'undo', 'undo', 'q', ':back 0', ':history h3'], G + 'ash.roll', ['h1', 'h2', 'h3'])
R = random.Random(55); many = []
for i in range(5000): many += [R.choice('zxcvbnm'), ':volume %X' % (i % 16)] if i % 3 else [':shift %d' % R.choice((1, -1)), 'down', ':title t%d' % i]
many = many[:9000]; x = edit('s5/many', many + [':save all.roll', ':screen a'] + ['undo'] * 9000 + [':screen b', ':save none.roll'] + ['redo'] * 9000 + [':screen c', ':save again.roll'], 'check_inputs/s3/twenty.roll', ['a', 'b', 'c', 'all.roll', 'none.roll', 'again.roll']); parts = PARTS; assert parts[3][1] == parts[5][1] != parts[4][1]; w('truth/s5/many.txt', short())
# ---- s6: uncle
U = 'samples/uncle/'
w(U + 'summer.bas', '''10 ' SUMMER 1986
20 A$="T120V12O4L8CDEFG4R4"
30 B$="V10O3L2CG"
40 PLAY A$,B$
50 PLAY A$,B$,"O5L16CECE"
60 C$="L8 G A B > C < B A G4"
70 PLAY C$+"E4C4",B$+"L4CR","V9O5L16CRERGRERCRERGRER"
''')
w(U + 'rain.bas', '''100 REM RAIN ON THE BAY
110 CLS
120 A1$="T96V11O5L12EGBEGBDGBDGB"
130 A2$="L16O5C8.D<B-8.A-G4"
140 B1$="V9O3L4ECGD"
150 B2$="L2O3CE-"
160 FOR I=1 TO 2
170 PLAY A1$,B1$,"O4V6L1R"
180 PLAY "T88"+A2$,B2$,"O4L8V7E-GE-GC2"
190 NEXT I
200 PLAY "O5C4.C8D4..","O2L1C&"
'''.replace('L1C&', 'L1C')); w(U + 'star.bas', "10 'HOSHI\n20 play \"t132 v13 o4 l4 c c g g a a g2\",\"o3 v8 l8 c e g e c e g e c f a f c e g e\"\n30 PLAY \"FFEEDDC2\",\"<B>DGD<B>CEGCG<G>DC2\",\"V5O5L32CDCDCDCDR8.S1M3000V5C64\"\n40 GOTO 20\n"); w(U + 'march.bas', '1 REM\n10 \'KAIGAN\n20 M$="O4V15L8C.D16E.F16G4>C4<G.E16C4R4"\n30 PLAY "T184"+M$,M$,"O2V12L4CGCGCGCR"\n40 PLAY "R1",M$\n50 PLAY M$+M$,"L1O2GCGC"\n')
for f in ('summer', 'rain', 'star', 'march'):
    ref('import', p(f'{U}{f}.bas'), '-o', TMP + '/i.roll'); w('x.roll', open(TMP + '/i.roll', 'rb').read()); check('x.roll')
    for r in (50, 60): w(f'truth/s6/{f}_{r}.txt', log('x.roll', r))
for f in ('summer', 'rain', 'star', 'march'): w(f'truth/s6/{f}_both.txt', ''.join(open(p(f'truth/s6/{f}_{r}.txt')).read() for r in (60, 50))); [os.remove(p(f'truth/s6/{f}_{r}.txt')) for r in (60, 50)]
os.remove(p('x.roll')); w('truth/s6/notes.txt', ''.join(f'{f}:{n}\n' for f in ('rain.bas', 'star.bas') for n in dict.fromkeys(re.findall(r':(\d+): skipped', ref('import', p(U + f), err=True))))); print(open(p('truth/s6/notes.txt')).read())
w('check_inputs/s6/wrong.bas', '10 \'X\n20 A$="T120CDEH"\n30 PLAY "C","T100D"\n40 PLAY Z$\n50 PLAY "CT100"\n60 PLAY "O9C"\n70 PLAY "C","D","E","F"\n80 PLAY A$\n90 PLAY "C65"\nPLAY "C"\n110 PLAY "V16C"\n'); w('truth/s6/wrong.txt', lines('', 'import', p('check_inputs/s6/wrong.bas'))); print(open(p('truth/s6/wrong.txt')).read()); w('check_inputs/s6/fine.bas', '10 PLAY "L64CDE.F"\n')
MT = lambda f, o: (ref('midi', p(f), '-o', TMP + '/m.mid'), w(o, subprocess.run([sys.executable, '-I', p('check_inputs/tools/rolltool.py'), 'midi', TMP + '/m.mid'], capture_output=True).stdout))
MT(G + 'tram.roll', 'truth/s6/tram_midi.txt'); MT('check_inputs/s2/glides.roll', 'truth/s6/glides_midi.txt')
# ---- s7: the packer
tab = []
for f in ('ferry', 'shirokuma', 'tram', 'night'): r = ref('pack', p(G + f + '.roll'), '-o', TMP + '/b'); n = re.findall(r'\d+', r); tab.append((f, int(n[0]), int(n[1]))); 0
print(tab)
for f in ('ferry', 'shirokuma', 'tram', 'night'): w(f'check_inputs/s7/{f}.log.sha', digest(log(G + f + '.roll')))
w('check_inputs/s7/wobble_50.log', log('check_inputs/s2/wobble.roll', 50)); w('check_inputs/s7/tones.log', log('check_inputs/s1/tones.roll'))
for f, rr in (('check_inputs/s2/wobble.roll', 50), ('check_inputs/s3/steps.roll', 50), ('check_inputs/s2/drums.roll', 60)): print(f, ref('pack', p(f), '--rate', rr, '-o', TMP + '/b').strip())
ref('pack', p('check_inputs/s2/drums.roll'), '-o', p('check_inputs/s7/drums.bin')) 
b = bytearray([50, 0x47, 0xB8, 0x40, 0xAB, 0x41, 0x01, 0x48, 0x0F, 2]); at = len(b); b += bytes([0x68, 0, 0x68, 1]); c = len(b); b += bytes([0x81, 0, at, 0x58, 0x58]); d = len(b); b += bytes([0x82, 0, c, 3, 0x82, 0, c]); b += bytes([0x84, 0, d, 0x3F, 0x7F]); w('check_inputs/s7/hand.bin', bytes(b)); w('truth/s7/unpacked.txt', ref('unpack', p('check_inputs/s7/hand.bin')) + ref('unpack', p('check_inputs/s7/drums.bin'))); assert ref('unpack', p('check_inputs/s7/drums.bin')) == log('check_inputs/s2/drums.roll')
w('check_inputs/s7/torn.bin', bytes([60, 0x47, 0xB8, 5, 0x80, 0, 4, 0x7F])); ref('unpack', p('check_inputs/s7/torn.bin'), ok=(2,))
# ---- s8
w('check_inputs/s8/stereo.roll', PAN.replace('pattern A\n', 'pattern A\nA-4 F | A-4 F | C-5 8\n')); w('truth/s8/stereo.txt', log('check_inputs/s8/stereo.roll')); w('check_inputs/s8/pan_wrong.roll', PAN.replace('left middle right', 'up down')); edit('s8/open', [':screen 1', 'z', 'undo', ':screen 2', ':save'], 'check_inputs/s8/stereo.roll', ['1', '2', 'song.roll'])
# ---- s9
V2 = lambda t, h='': t.replace('chiproll 1', 'chiproll 2', 1).replace('order ', h + 'order ', 1)
for n, f in (('wobble', 'check_inputs/s2/wobble.roll'), ('ferry', G + 'ferry.roll'), ('steps', 'check_inputs/s3/steps.roll')): w(f'check_inputs/s9/{n}2.roll', V2(open(p(f), encoding='utf-8').read()))
w('check_inputs/s9/kept.roll', V2(open(p('check_inputs/s2/wobble.roll'), encoding='utf-8').read(), 'vibrato periods\nstart 9\n')); w('check_inputs/s9/high.roll', 'chiproll 2\ntitle high\ntempo 120\nbeat 16\norder A\n\npattern A\n' + ''.join(f'{Q.nname(n)} | {Q.nname(95 - n)} {n % 16:X} | {Q.nname(n)} vib:{n % 15 + 1:X}{n % 3 + 1}\n' for n in range(0, 96, 2)) )
w('truth/s9/new.txt', ''.join(log(f'check_inputs/s9/{n}.roll', r) for n in ('wobble2', 'steps2', 'kept', 'high') for r in (60, 50))); w('truth/s9/ferry2.txt', digest(log('check_inputs/s9/ferry2.roll'))); w('check_inputs/s9/wrong.roll', 'chiproll 1\ntitle x\ntempo 150\npitch cut\norder A\n\npattern A\nC-4\n'); w('check_inputs/s9/wrong2.roll', 'chiproll 2\ntitle x\ntempo 150\npitch near\nstart G\norder A\n\npattern A\nC-4\n')
w('check_inputs/s9/quiet.roll', 'chiproll 1\ntitle quiet\ntempo 150\norder B A B\n\ninstrument i\nvolume F 8 F\n\npattern A\nE-2 F | E-2 5 | A-4 9\n... | === | 5\n\npattern B\nE-2 7 | E-2 9 | E-3 C\n... | 3\n'.replace('E-2', 'C-2').replace('E-3', 'A#1').replace('A-4', 'A-1')); same = [n for n in range(12, 72) if Q.CUT[n] == Q.NEAR[n]]; w('check_inputs/s9/lucky.roll', 'chiproll 1\ntitle lucky\ntempo 150\norder A\n\npattern A\n' + ''.join(f'{Q.nname(n)} {n % 5 + 8:X} | {Q.nname(same[-k - 1])} 7\n' for k, n in enumerate(same[:12])))
w('truth/s9/old.txt', ''.join(log(f, r) for f in (G + 'ash.roll', 'check_inputs/s1/corners.roll', 'check_inputs/s1/lists.roll') + tuple(f'check_inputs/s2/{n}.roll' for n in ('slides', 'glides', 'wobble', 'drums')) + ('check_inputs/s9/quiet.roll',) for r in (60, 50)))
up = ''
for f in (G + 'ferry.roll', G + 'ash.roll', 'check_inputs/s2/wobble.roll', 'check_inputs/s9/quiet.roll', 'check_inputs/s9/lucky.roll', G + 'shirokuma.roll', 'check_inputs/s2/slides.roll'): t = ref('upgrade', p(f)); up += os.path.basename(f) + ': ' + ' '.join(l for l in t.split('\norder')[0].split('\n') if l.split()[0] in Q.KEEP) + '\n'
w('truth/s9/upgraded.txt', up); print(up); edit('s9/stays', ['z', ':save'], G + 'ash.roll', ['song.roll'])
# ---- s10
w('check_inputs/s10/evening.txt', '; the evening\nash.roll\npause 0.333\ntram.roll\n\nsteps.roll\npause 3\n; and once more\nash.roll\nhigh.roll\n'); shutil.copy(p('check_inputs/s3/steps.roll'), p('check_inputs/s10/steps.roll')); shutil.copy(p('check_inputs/s9/high.roll'), p('check_inputs/s10/high.roll')); [shutil.copy(p(G + f), p('check_inputs/s10/' + f)) for f in ('ash.roll', 'tram.roll')]; w('truth/s10/evening.txt', ''.join(digest(ref('set', p('check_inputs/s10/evening.txt'), '--rate', r)) for r in (60, 50)))
w('check_inputs/s10/over.roll', 'chiproll 1\ntitle over\ntempo 150\norder A A\n\npattern A\nC-4 | C-4 | C-4\n... | === | D-4\n=== | C-4 | ...\nC-5 0 | ... | C-4\nB-4 to:3 | C-5 | C-5\n')
LIMITS = dict(ferry=2425, shirokuma=1475, tram=1975, night=3650)     # gen/plain_pack.py, a second plain packer, needs 2293, 1393, 1871, 3475 (2 minutes, so not run here); 5 percent more
assert all(c < LIMITS[a] for a, _, c in tab)
D_ = p('samples/docs/pack/PACK.md'); t = open(D_).read(); X = '| | log | at most |\n|---|---|---|\n' + ''.join(f'| {a}.roll | {b} | {LIMITS[a]} |\n' for a, b, c in tab); t = t.replace('%T%\n', X) if '%T%' in t else re.sub(r'(?s)\| \| log.*\Z', lambda m: X, t); open(D_, 'w').write(t)
shutil.rmtree(TMP)
