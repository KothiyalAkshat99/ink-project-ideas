"""python3 mkdata.py OUTDIR : writes check_inputs/ (but tools/) and truth/; samples/ are written by hand."""
import sys, os, subprocess, tempfile, shutil, random, itertools
O = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, 'chordref.py'); S0 = os.path.join(HERE, '../samples'); TL = os.path.abspath(os.path.join(HERE, '../check_inputs/tools')); TMP = tempfile.mkdtemp(); V = '-v' in sys.argv; n_ = 0
if not os.path.exists(O + '/samples'): shutil.copytree(S0, O + '/samples')
sys.path.insert(0, TL); sys.path.insert(0, HERE); sys.dont_write_bytecode = True; import songlib as B, chordref as C_
PROG = f'{sys.executable} -I {REF}'; C = 'check_inputs/'; SG = 'samples/songs'
def wr(p, t): p = os.path.join(O, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)
def env(st): return dict(os.environ, REF_STAGE=str(st), REF_BUG='', PYTHONDONTWRITEBYTECODE='1')
def many(n, table, stages=(10,), **d):
    global n_
    tab = f'{C}{n.split("_")[0]}/{n.split("_", 1)[1]}.tsv'; wr(tab, ''.join(l.strip().replace(' | ', '\t') + '\n' for l in table.strip().split('\n'))); seen = []
    for st in stages:
        n_ += 1; r = subprocess.run([sys.executable, TL + '/many.py', PROG, tab, f'{TMP}/{n_}', *(f'{a}={b}' for a, b in d.items())], capture_output=True, text=True, cwd=O, env=env(st)); assert not r.returncode, r.stderr[-900:]
        if r.stdout not in seen: seen.append(r.stdout); wr(f'truth/{n}_{st}.txt', r.stdout); V and print('##', n, st, '\n' + r.stdout)
def mist(n, table, stages=(10,), **d):
    global n_
    tab = f'{C}{n.split("_")[0]}/{n.split("_", 1)[1]}.tsv'; wr(tab, ''.join(l.strip().replace(' | ', '\t') + '\n' for l in table.strip().split('\n')))
    for st in stages: n_ += 1; r = subprocess.run([sys.executable, TL + '/mistakes.py', PROG, tab, f'{TMP}/{n_}', *(f'{a}={b}' for a, b in d.items())], capture_output=True, text=True, cwd=O, env=env(st)); print(n, st, r.stdout.strip(), r.stderr[-500:])
def judge(t, *a, st=10):
    global n_
    n_ += 1; r = subprocess.run([sys.executable, f'{TL}/{t}.py', PROG, f'{TMP}/{n_}', *a], capture_output=True, text=True, cwd=O, env=env(st)); print(t, *a, '->', r.stdout.strip() or r.stderr[-900:])
def ref(*a): return subprocess.run([sys.executable, '-I', REF, *a], capture_output=True, text=True, cwd=O, env=env(10), check=True).stdout
# s1
wr(C + 's1/songs/low.song', "key C\nspeed 120\ntime 2/4\nfasi 3,:9,,|3:3'|3'':-|0:0|9:8x'\n"); wr(C + 's1/songs/struck.song', "# all twelve\ntitle Twelve tones\nkey F#\ntime 3/4\nspeed 150\nfasi 3:3x:4|4x:5:6|6x:7:7x|8 : 8x : 9 | 3' : - : -|-:-:0\n"); wr(C + 's1/songs/long.song', 'key Ab\nspeed 61\nfasi 5:-:-:- | -:-:5:5 | 0:-:8,:0\n'); wr(C + 's1/songs/keys.song', 'key Bb\nfasi 3:4:5:6|7:8:9:6x|3x:7x:0:0\n')
T1 = ''.join(f'tones | {{{d}}}/{n}.song\n' for d, n in (('s', 'first'), ('x', 'low'), ('x', 'struck'), ('x', 'long'), ('x', 'keys'))); many('s1_tones', T1, (1, 3), s=SG, x=C + 's1/songs')
BAD = {'five': ('key F\nfasi 3:5x:7:8\n', 2), 'beats': ('key F\n\nfasi 3:4:5:6|3:4:5\n', 3), 'two': ('fasi 3:2:5:6\n', 1), 'key': ('title a\nkey H\nfasi 3:4:5:6\n', 2), 'word': ('speed 80\nsped 90\nfasi 3:4:5:6\n', 2), 'go': ('fasi -:4:5:6\n', 1), 'marks': ("fasi 3:4',:5:6\n", 1), 'none': ('key F\ntime 4/4', 2)}
for n, (t, l) in BAD.items(): wr(f'{C}s1/bad/{n}.song', t)
mist('s1_mistakes', ''.join(f'{n}.song:{l}: | play | {{b}}/{n}.song | --out | {{b}}/x.wav\n' for n, (t, l) in BAD.items()), (1, 10), b=C + 's1/bad')
for n in ('low', 'struck', 'long'): wr(f'{C}s1/{n}.tones', ref('tones', f'{C}s1/songs/{n}.song')); judge('sound_judge', f'{C}s1/{n}.tones', 'play', 'play', f'{C}s1/songs/{n}.song', st=1)
wr(C + 's1/first.tones', ref('tones', SG + '/first.song')); judge('sound_judge', C + 's1/first.tones', 'play', 'play', SG + '/first.song', st=1); judge('sound_judge', C + 's1/first.tones', 'click', 'play', SG + '/first.song', '--click', st=1); judge('sound_judge', C + 's1/first.tones', 'gone', 'play', SG + '/first.song', '--click', st=6)
# s2
for l, t, k, b in ((1, '4/4', 'F', 4), (2, '3/4', 'D', 4), (3, '4/4', 'Bb', 4), (2, '4/4', 'C', 8), (4, '4/4', 'G', 4), (1, '2/4', 'E', 6)): judge('sight_judge', str(l), t, k, str(b), st=2)
# s3
E = {'parts': "Title all kinds of beats\nkey D\nTIME 3/4\nFasi 34:345:3456|3-4:3--4:-345|3---:30:03|0--3:---3:33\nfasi 3--3--:3-3-3-:456789|3-:-3:- | 0::|5' 4' 3':x3 4:4x,,5,x\nKānokano |3:3:3|3:3:3|3:3:3|3:3:3\nkanokano 3:3:3|3:3:3|3:3:3|3:3:3||\nLea one two\nlea three\n".replace('x3', '3x').replace('5,x', '6,x'), 'pick': 'time 4/4\nfasi 3:4|5:-:-:6|7/7/7/7||5:5:5:5|-:-||\ntenoa 34:5|5:-:-:6|7/7/7/7|5:5:5:5|-:-\n', 'nine': "time 9/8\nkey Eb\nspeed 50\nlaulalo 3:345:3-4|3--:0:300|0-3:33:3333\n", 'twelve': "time 12/8\nkey A\nfasi 3:-:-4:5|3:4:5:6|0::-:0|3:3:3:3|3:3:3:3\n", 'half': "time 3/2\nkey G\nfasi 3:4:5|:-:3|-:0:3\nlaulalo 3:3:3|3:3:3|3:3:3\n"}
for n, t in E.items(): wr(f'{C}s3/songs/{n}.song', t)
names = ['morning', 'round', 'harbour'] + [f'x{n}' for n in E]; p_ = lambda n: f'{{x}}/{n[1:]}.song' if n[0] == 'x' else f'{{s}}/{n}.song'; D3 = dict(s=SG, x=C + 's3/songs')
many('s3_write', ''.join(f'write | {p_(n)}\n' for n in names), (3, 10), **D3); many('s3_tones', ''.join(f'tones | {p_(n)}\n' for n in names[:2] + names[3:]), (3, 10), **D3)
many('s3_again', ''.join(f'write | {p_(n)} | --out | {{w}}/a\nwrite | {{w}}/a | --out | {{w}}/b\ncat | {{w}}/b\n' for n in names), (3, 10), **D3)
wr(C + 's3/back.tones', ref('tones', SG + '/morning.song'))
many('s3_back', ''.join(f'notes | {{l}}/{n}.tones\n' for n in ('a', 'b', 'c', 'd', 'e')), (3, 10), l=(lambda: [wr(f'{C}s3/lists/{a}.tones', ref('tones', f)) for a, f in (('a', SG + '/morning.song'), ('b', C + 's3/songs/parts.song'), ('c', C + 's3/songs/pick.song'), ('d', C + 's3/songs/nine.song'), ('e', SG + '/round.song'))] and C + 's3/lists')()); os.remove(f'{O}/{C}s3/back.tones')
B3 = {'bars': ('fasi 3:3:3:3|3:3:3:3\ntenoa 3:3:3:3\n', 2), 'short': ('fasi 3:3|3:3:3:3|3:3:3\n', 1), 'tail': ('fasi 34:3x,5x:3:3\n', 1), 'six': ('time 6/8\nfasi 3:3|3:3:3\n', 2), 'octave': ("fasi 3:3\n3:4\n", 2), 'hold': ('fasi 3:3:3:3\nlaulalo -3:3:3:3\n', 2)}
for n, (t, l) in B3.items(): wr(f'{C}s3/bad/{n}.song', t)
mist('s3_mistakes', ''.join(f'{n}.song:{l}: | write | {{b}}/{n}.song\n' for n, (t, l) in B3.items()), (3, 10), b=C + 's3/bad'); wr(C + 's3/morning.tones', ref('tones', SG + '/morning.song')); judge('sound_judge', C + 's3/morning.tones', 'play', 'play', SG + '/morning.song', st=3)
# s4
wr(C + 's4/songs/wide.song', "title Wide\nkey E\ntime 4/4\nfasi |3456789:3x'4x'6x':3/4||3456:3456/3456:3456|3:3/3:3||\nlea a b\n"); many('s4_sheet', ''.join(f'sheet | {p_(n)}\n' for n in ('morning', 'round', 'harbour', 'xpick', 'xparts')) + 'sheet | {u}/wide.song', (4, 10), u=C + 's4/songs', **D3); many('s4_names', ''.join(f'sheet | {p_(n)} | --names\n' for n in ('morning', 'round', 'harbour', 'xpick')), (4, 10), **D3)
# s5
R = random.Random(5); ways = []
def tune(n, key, T, L=None): wr(f'{C}s5/tunes/{n}.song', f'title {n}\nkey {key}\ntime 4/4\nspeed 72\n\nfasi     |' + '|'.join('/'.join(':'.join(T[i:i + 4][j:j + 2]) for j in (0, 2)) for i in range(0, len(T), 4)) + '|\n')
i = 0
while sum(w == 'yes' for _, w in ways) < 9 or sum(w == 'no' for _, w in ways) < 7:
    lev = R.choice((1, 2, 3)); S, L = C_.line(R, lev, 4, 2 + i % 3); k = R.choice('CDEFGA'); M = [y.midi(k, 'fasi') for y in S]; ok = all(60 <= m <= 79 for m in M) and B.possible(M, B.doh(k)); w = 'yes' if ok else 'no'
    if i % 4 == 0 and ok:  # spoil it
        M2 = S[:]; j = R.randrange(1, len(S) - 2); S = S[:j] + [C_.hsym(S[j].h() + R.choice((-5, 5)))] + S[j + 1:]; M = [y.midi(k, 'fasi') for y in S]; w = 'yes' if all(60 <= m <= 79 for m in M) and B.possible(M, B.doh(k)) else 'no'
    i += 1
    if sum(x == w for _, x in ways) >= (9 if w == 'yes' else 7): continue
    n = f't{i:02}.song'; wr(f'{C}s5/tunes/{n}', C_.wsong(C_.lsong(S, L, k, '4/4', n))); ways.append((n, w))
for n, t in (('x1', 'fasi |3:4/6x:7|3:-/-:-|\n'), ('x2', 'fasi |3:4/0:4|3:-/-:-|\n')): wr(f'{C}s5/tunes/{n}.song', t); ways.append((n + '.song', 'no'))
wr(C + 's5/tunes/ways.txt', ''.join(f'{a} {b}\n' for a, b in ways)); judge('parts_judge', C + 's5/tunes', st=5); wr(C + 's5/his/ways.txt', 'tune.song yes\n'); wr(C + 's5/his/tune.song', open(O + '/' + SG + '/tune.song').read()); judge('parts_judge', C + 's5/his')
# wrong ones: a good song, spoiled in one place each
good = next(g for g in (C_.parts(C_.parse(O + '/' + SG + '/tune.song'), C_.Rules(), random.Random(k)) for k in range(8, 900)) if '57' in g.chords[:-2]); R = random.Random(3); seen = {}; k = 0; text = C_.wsong(good); wr(C + 's5/wrong/good.song', text)
while len(seen) < 14 and k < 30000:
    k += 1; s = C_.parse(f'{O}/{C}s5/wrong/good.song'); v = R.choice(C_.VOICES); i = R.randrange(len(s.chords))
    if R.random() < .75: y = s.v[v][i][2]; s.v[v][i][2] = C_.hsym(y.h() + R.choice((-9, -7, -4, -3, -2, -1, 1, 2, 3, 4, 7, 9)))
    else: s.chords[i] = R.choice(C_.NAMES)
    Q = C_.check(s, '', C_.Rules()); q = {l.split()[1] for l in Q}
    if not 1 <= len(Q) <= 4: continue
    for x in sorted(q):
        if x not in seen: seen[x] = 1; wr(f'{C}s5/wrong/{x}.song', C_.wsong(s)); break
# two voices that move against each other into the same fifth
hh = C_.Harm(C_.Rules(), 0); ok = lambda a, b: not C_.between(a[0], a[1], b[0], b[1], 0, hh.R); notes = [m for m in range(60, 80) if m % 12 in C_.SEMI]
def apart():
    V_ = [x for m in notes for x in hh.voicings(m, False)]; ones = [x for x in V_ if x[0] == '1']; fives = [x for x in V_ if x[0] == '5']; lasts = [x for m in notes for x in hh.voicings(m, True) if x[0] == '1']; r = random.Random(1)
    while True:
        P1, P2 = r.choice(V_), r.choice(V_); A, B_ = P1[1], P2[1]
        if not any((A[i] - A[j]) % 12 == (B_[i] - B_[j]) % 12 in (0, 7) and (B_[i] - A[i]) * (B_[j] - A[j]) < 0 for i in range(4) for j in range(i)): continue
        q = C_.between(P1[0], A, P2[0], B_, 0, hh.R)
        if len(q) != 1: continue
        first = next((x for x in ones if ok(x, P1)), None); end = next(((x, y) for x in fives if ok(P2, x) for y in lasts if ok(x, y)), None)
        if first and end: return [first, P1, P2, *end]
M_ = apart(); s = C_.Song(); s.title = 'apart'; s.bars = 2; s.v['fasi'] = [[C_.Fr(i), C_.Fr(1 if i < 4 else 4), C_.msym(x[1][0], 'C', 'fasi')] for i, x in enumerate(M_)]; C_.w2(s, M_); print('apart', C_.check(s, '', C_.Rules())); seen['apart'] = 1; wr(C + 's5/wrong/apart.song', C_.wsong(s))
W5 = sorted(seen); print('wrong ones:', W5); many('s5_check', ''.join(f'check | {{w5}}/{n}.song\n' for n in ['good'] + W5) + 'check | {s}/sione.song', (5, 10), w5=C + 's5/wrong', s=SG)
# s7: answers
F7 = {'tune': open(O + '/' + SG + '/tune.song').read(), 'mixed': "key G\ntime 4/4\nfasi |3-5:7/8:-|0:8/76:5|3':7/-:5|34:5/4:-|3:-/-:-|\n", 'struck': 'key F\ntime 3/4\nfasi |5:6x:7|8:7:6x|7:5:4|3:-:-|\n'}; AN = []
for n, t in F7.items(): wr(f'{C}s7/{n}.song', t)
def answer(src, name, E): s = C_.Song(); s.time = src.time; t = C_.Fr(0); X = []; [X.append([None, u, y]) for u, y in E]; per = s.beats(); tot = sum(u for u, _ in E); pad = -tot % per; X += [[None, pad, None]] if pad else []; s.v['fasi'] = []; [(s.v['fasi'].append([t, e[1], e[2]]), t := t + e[1]) for e in X]; s.bars = int(t / per); txt = C_.wsong(s); wr(f'{C}s7/answers/{name}.song', txt.replace('key C\n', '').replace('speed 80\n', ''))
def spoil(src, R, k):
    E = [[u, y] for _, u, y in src.v['fasi']]; n = len(E)
    for _ in range(k):
        w = R.choice(('run', 'run', 'one', 'miss', 'many', 'pair', 'len', 'x', 'rest')); i = R.randrange(len(E) - 2); y = E[i][1]
        if w == 'run' or w == 'one':
            d = R.choice((-2, -1, 1, 2)); m = 1 if w == 'one' else R.randrange(3, 9)
            for q in E[i:i + m]:
                if q[1]: q[1] = C_.Sym(*(lambda h: (h % 7, q[1].x and h % 7 not in (2, 6), h // 7))(q[1].h() + d))
        elif w == 'miss': del E[i]
        elif w == 'many': E.insert(i, [C_.Fr(1), C_.hsym(R.randrange(0, 7))])
        elif w == 'pair' and E[i][0] != E[i + 1][0]: E[i][0], E[i + 1][0] = E[i + 1][0], E[i][0]
        elif w == 'len': E[i][0] *= 2
        elif w == 'x' and y and y.d not in (2, 6): E[i][1] = C_.Sym(y.d, not y.x, y.o)
        elif w == 'rest': E[i][1] = None
    return E
R = random.Random(9); U_, N_ = [], []; pts = lambda src, E: [(None if y is None else y.h(), y is not None and y.x, u) for u, y in E]
for n in F7:
    src = C_.parse(f'{O}/{C}s7/{n}.song'); F = [(None if y is None else y.h(), y is not None and y.x, u) for _, u, y in src.v['fasi']]; a = b = 0
    for q in range(4000):
        E = spoil(src, R, R.randrange(1, 5)); pad = -sum(u for u, _ in E) % src.beats(); E2 = []
        for u, y in E:
            if y is None and E2 and E2[-1][1] is None: E2[-1][0] += u
            else: E2.append([u, y])
        if pad or any(u.denominator not in (1, 2, 3) for u, _ in E): continue
        c, P = C_.slips(F, pts(src, E2))
        if len(P) == 1 and a < 7 and c: a += 1; answer(src, f'{n}_u{a}', E2); U_.append((n, f'{n}_u{a}'))
        elif len(P) > 1 and b < 5: b += 1; answer(src, f'{n}_n{b}', E2); N_.append((n, f'{n}_n{b}'))
        if a == 7 and b == 5: break
wr(C + 's7/answers/nothing.song', 'fasi |0:-/-:-|\n'); N_.append(('tune', 'nothing')); D7 = dict(a=C + 's7/answers', f=(lambda: [wr(f'{C}s7/lines/{n}.song', t) for n, t in F7.items()] and C + 's7/lines')()); [os.remove(f'{O}/{C}s7/{n}.song') for n in F7]
many('s7_one', ''.join(f'mark | {{a}}/{a}.song | --for | {{f}}/{f}.song\n' for f, a in U_), (7, 10), **D7); many('s7_more', ''.join(f'mark | {{a}}/{a}.song | --for | {{f}}/{f}.song\n' for f, a in N_), (7, 10), **D7); many('s7_why', ''.join(f'mark | {{a}}/{a}.song | --for | {{f}}/{f}.song | --why\n' for f, a in U_), (7, 10), **D7)
many('s7_his', 'mark | {a}/ana.song | --for | {s}/tune.song\nmark | {a}/semisi.song | --for | {s}/tune.song\nmark | {s}/tune.song | --for | {s}/tune.song', (7, 10), a='samples/heard', s=SG)
# s8
RU = {'free': '# almost nothing\nwithout parallel\nwithout hidden\nwithout overlap\nwithout leap\nwithout order\nwithout end\nwithout leading\nwithout seventh\nwithout crossing\nwithout double\nwithout missing\nfar 30\nrange laulalo C1 C6\nrange tenoa C1 C6\nrange fasi C1 C7\nrange kanokano C1 C6\n', 'fifths': 'only parallel 5\nleap laulalo 12 10\nleap fasi 4\n', 'few': 'chords 1 1b 4 4b 5 5b 2\norder 5 1\nfar 10\nrange tenoa C3 E4\n'}
for n, t in RU.items(): wr(f'{C}s8/rules/{n}.rules', t)
many('s8_check', ''.join(f'check | {{w5}}/{n}.song | --rules | {{r}}/{r}.rules\n' for r in RU for n in W5) + 'check | {s}/sione.song | --rules | {q}/sione.rules', (8, 10), w5=C + 's5/wrong', s=SG, r=C + 's8/rules', q='samples/rules')
B8 = {'name': ('# a\nwithout paralel\n', 2), 'range': ('range tenoa C3 H4\n', 1), 'chord': ('chords 1 3 5\n', 1), 'far': ('\n\nfar away\n', 3)}
for n, (t, l) in B8.items(): wr(f'{C}s8/bad/{n}.rules', t)
mist('s8_mistakes', ''.join(f'{n}.rules:{l}: | check | {{s}}/sione.song | --rules | {{b}}/{n}.rules\n' for n, (t, l) in B8.items()), (8, 10), b=C + 's8/bad', s=SG)
many('s8_mine', ''.join(f'check | {{w5}}/{n}.song\n' for n in ['good'] + W5), (8, 10), w5=C + 's5/wrong'); wr(C + 's8/mine.tsv', ''.join(f'check\t{{w5}}/{n}.song\t--rules\trules/mine.rules\n' for n in ['good'] + W5))
many('s8_parts', 'parts | {s}/tune.song | --rules | {r}/few.rules | --out | {w}/a.song\ncheck | {w}/a.song | --rules | {r}/few.rules\nparts | {s}/tune.song | --rules | {r}/fifths.rules | --out | {w}/b.song\ncheck | {w}/b.song | --rules | {r}/fifths.rules\nparts | {s}/tune.song | --rules | {q}/sione.rules | --out | {w}/c.song\ncheck | {w}/c.song | --rules | {q}/sione.rules', (8, 10), s=SG, r=C + 's8/rules', q='samples/rules')
# s9
judge('year_judge', '2027-01-12', '50', '1', '200000', st=9); judge('year_judge', '2027-03-02', '20', '7', '200000', '2028-02-29'); judge('year_judge', '2026-04-14', '8', '3', '200000')
# s10
wr(C + 's10/songs/turns.song', "title One after the other\nkey F\ntime 4/4\nspeed 90\nfasi     |3:5/7:5|0:0/0:0|0:0/0:0|0:0/0:0|3:-/-:-|\nkanokano |0:0/0:0|3:7,/3:5|0:0/0:0|0:0/0:0|7,:-/-:-|\ntenoa    |0:0/0:0|0:0/0:0|3:7/5:7|-:-/6:7|5:-/-:-|\nlaulalo  |0:0/0:0|0:0/0:0|0:0/0:0|7:5/0:0|3:-/-:-|\n"); wr(C + 's10/turns.tones', ref('tones', C + 's10/songs/turns.song')); t_ = C + 's10/turns.tones'; tf = C + 's10/songs/turns.song'
judge('sound_judge', t_, 'play', 'play', tf); judge('sound_judge', t_, 'tape', 'tenoa', 'tape', tf); judge('sound_judge', t_, 'tape', 'kanokano', 'tape', tf, '--slow', '70'); judge('sound_judge', t_, 'tape', 'tenoa', 'tape', tf, '--bars', '4-5'); judge('sound_judge', C + 's3/morning.tones', 'tape', 'laulalo', 'tape', SG + '/morning.song')
for n in ('harbour', 'first'): wr(f'{C}s10/folder/{n}.song', open(f'{O}/{SG}/{n}.song').read())
wr(C + 's10/folder/turns.song', open(f'{O}/{tf}').read()); judge('tapes_judge', C + 's10/folder', 'harbour:fasi', 'first:fasi', 'turns:fasi,kanokano,tenoa,laulalo')
shutil.rmtree(TMP)
