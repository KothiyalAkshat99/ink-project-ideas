"""python3 mkdata.py OUTDIR : writes the generated samples (all but docs/ and notes/), check_inputs/ (but tools/) and truth/."""
import sys, os, random, subprocess, math, struct, wave, shutil, tempfile, hashlib
O = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, 'glossref.py'); TMP = tempfile.mkdtemp()
def wr(p, t): p = os.path.join(O, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)
def rd(p): return open(os.path.join(O, p), encoding='utf-8', newline='').read()
def ref(nb, *a, stage=10, ok=True):
    r = subprocess.run([sys.executable, '-I', REF, '-n', nb, *a], capture_output=True, text=True, env=dict(os.environ, REF_STAGE=str(stage), REF_BUG=''), cwd=O); assert not ok or r.returncode == 0, (a, r.stderr); return r
# the language of Lorevu is invented: word, part of speech, English, Bislama
LEX = '''mataruvi n person man|puma v come kam|e- pfx 3SG |a- pfx 1SG mi|ku- pfx 2SG yu|-ku sfx my blong_mi|-na sfx his blong_hem|nelori n path rod|naro v walk wokbaot|sua v go_up go_antap|uma n garden gaden|nuvi n yam yam
vori adj big bigfala|ngoro v sleep slip|mwele n cycad_palm |naiki n fish fis|tasi n sea solwota|lomwa v plant planem|natuo n child pikinini|raga v speak toktok|vale n house haos|sava v look luk|kapua n pig pig|mwiri n rain ren
savi n woman woman|tamate n ancestor |roto v fall foldaon|kangi v eat kakae|wai n water wota|nasiwi n bird pijin|tongo n mangrove natongtong|aru n casuarina |meta adj black blak|viti adj small smol|nge conj and mo|sa ptcl NEG no|ti ptcl PST |lo prep in long
teve n canoe kenu|ngau v bite kakae|bakura n breadfruit bredfrut|lave v carry karem|marau n night naet|rani n day dei|vatu n stone ston|suri v follow folem|mwera n chief jif|ola v call singaot|tanoa n ground graon|vuro v fight faet|aave n fire faea|pwena v sit sidaon
lango n fly lang|ririki adj quick kwik|malo n cloth kaliko|sinu v burn bon|ravi n evening sapa|toka v stay stap|kirai n rat rat|lele v fly flae|nelori n custom_way kastom|vale v help helpem|maavu adj heavy hevi|rongo v hear harem|gari n friend fren|tiu num one wan|rua num two tu|tolu num three tri'''.replace('\n', '|').split('|')
LEX = [(x.split(' ') + [''])[:4] for x in LEX]
def dic(rows, start=1, r=random.Random(1)):
    return '\n'.join(f'\\id {i}\n\\lx {w}\n\\ps {p}\n\\ge {g.replace("_", " ")}\n' + (f'\\gb {b.replace("_", " ")}\n' if b else '') + (f'\\nt {nt}\n' if nt else '') + f'\\dt {d}\n' for i, (w, p, g, b, nt, d) in enumerate(rows, start))
def rows(r): return [(*x, {'nelori': 'only for one that people use every day', 'tamate': 'do not say this word at night, says Nelly', 'lango': 'ask again in Lorevu'}.get(x[0], '') if x[2] != 'custom_way' else '', f'20{r.choice((21, 22, 23))}-0{r.randint(1, 9)}-{r.randint(10, 28)}') for x in LEX]
ID = {}; [ID.setdefault(x[0], i) for i, x in enumerate(LEX, 1)]
EN = {i: x[2].replace('_', ' ') for i, x in enumerate(LEX, 1)}
N = 'mataruvi natuo savi kapua mwera gari nasiwi kirai'.split(); OB = 'nuvi naiki wai bakura vatu teve malo nelori aru mwele lango'.split(); PL = 'uma tasi vale tongo tanoa nelori teve'.split(); VI = 'puma naro sua ngoro roto raga pwena toka lele'.split(); VT = 'kangi lave sava lomwa suri sinu ngau vuro'.split(); AD = 'vori viti meta ririki maavu'.split()
PAST = {'come': 'came', 'walk': 'walked', 'go up': 'went up', 'sleep': 'slept', 'fall': 'fell', 'speak': 'spoke', 'sit': 'sat', 'stay': 'stayed', 'fly': 'flew', 'eat': 'ate', 'carry': 'carried', 'look': 'saw', 'plant': 'planted', 'follow': 'followed', 'burn': 'burned', 'bite': 'bit', 'fight': 'fought'}
def S(r, unk=True):
    g = lambda w: EN[ID[w]]; mb = []; en = []
    def np(w, cap=''):
        mb.append(w); ow = r.choice(('my', 'his', '', '', ''))
        if ow: mb.append({'my': '-ku', 'his': '-na'}[ow])
        a = r.choice(AD) if r.random() < .3 else ''
        if a: mb.append(a)
        return (ow or 'the') + (' ' + g(a) if a else '') + ' ' + g(w)
    who = r.choice(('n', 'n', 'n', 'a', 'ku')); s = np(r.choice(N)) if who == 'n' else {'a': 'I', 'ku': 'you'}[who]
    t = r.random() < .4; neg = r.random() < .2
    if t: mb.append('ti')
    if neg: mb.append('sa')
    tr = r.random() < .55; v = r.choice(VT if tr else VI); mb += [{'n': 'e-', 'a': 'a-', 'ku': 'ku-'}[who], v]; o = np(r.choice(OB)) if tr else ''; p = ''
    if r.random() < .5: mb.append('lo'); p = ' in ' + np(r.choice(PL))
    if r.random() < .2: mb.append(r.choice(('marau', 'rani', 'ravi'))); p += {'marau': ' at night', 'rani': ' by day', 'ravi': ' in the evening'}[mb[-1]]
    if unk and r.random() < .18: mb += ['nge', r.choice(('lomai', 'sesepi', 'kulo', 'lomai'))]; p += ' and ...'
    if who == 'n': vb = ('did not ' + g(v) if neg else PAST[g(v)]) if t else 'does not ' + g(v) if neg else g(v) + ('es' if g(v)[-1] in 'shy' and g(v) not in ('stay',) and g(v)[-2:] not in ('ay',) else 's')
    else: vb = ('did not ' + g(v) if neg else PAST[g(v)]) if t else 'do not ' + g(v) if neg else g(v)
    vb = {'carrys': 'carries', 'flyes': 'flies', 'carryes': 'carries', 'go ups': 'goes up'}.get(vb, vb).replace('saw', 'looked at').replace('looks', 'looks at').replace('not look', 'not look at')
    if vb == 'look': vb = 'look at'
    f = f'{s} {vb}{" " + o if o else ""}{p}.'; f = f[0].upper() + f[1:]; w = ''
    for i, m in enumerate(mb): w += ('' if i == 0 or mb[i - 1][-1] == '-' or m[0] == '-' else ' ') + m.strip('-')
    return w[0].upper() + w[1:] + '.', mb, f
def text(r, name, title, by, n, rec=0, fix=()):
    o = [f'\\t {title}\n\\by {by}\n' + (f'\\rec {name}.wav\n' if rec else '')]; t = 0.8; au = []
    for k in range(1, n + 1):
        tx, mb, ft = fix[k - 1] if k <= len(fix) else S(r); li = [ID.get(p, 0) for p in mb]; ge = []
        for p, l in zip(mb, li): ge.append('?' if not l else ('-' if p[0] == '-' else '') + EN[l].replace(' ', '.') + ('-' if p[-1] == '-' else ''))
        a = ''
        if rec and k % 5: d = round(.5 + .13 * len(tx) / 2.2 + r.random() * .2, 3); a = f'\\au {t:.3f} {t + d:.3f}\n'; au.append((t, t + d, tx)); t = round(t + d + .3 + r.random() * .3, 3)
        o.append(f'\\ref {name}.{k:03d}\n\\tx {tx}\n\\mb {" ".join(mb)}\n\\li {" ".join(map(str, li))}\n\\ge {" ".join(ge)}\n\\ft {ft}\n{a}')
    return '\n'.join(o), au
def speak(p, au, rate, seed): # a hum with the rhythm of the sentences: one tone per syllable
    r = random.Random(seed); n = int((au[-1][1] + .6) * rate); d = [r.randint(-25, 25) for _ in range(n)]
    for a, b, tx in au:
        sy = [c for c in tx.lower() if c in 'aeiou']; L = (b - a) / len(sy)
        for i, c in enumerate(sy):
            f0 = 118 + 25 * math.sin(i / len(sy) * 3) + r.random() * 8; F = {'a': 730, 'e': 530, 'i': 290, 'o': 570, 'u': 320}[c]; x = int((a + i * L) * rate); m = int(L * rate)
            for k in range(m): d[x + k] += int(5200 * math.sin(math.pi * k / m) ** .7 * (math.sin(2 * math.pi * f0 * k / rate) + .5 * math.sin(2 * math.pi * (F // f0) * f0 * k / rate)))
    p = os.path.join(O, p); os.makedirs(os.path.dirname(p), exist_ok=True)
    with wave.open(p, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(struct.pack(f'<{n}h', *d))
def nb(d, name, dct, texts, ver=1):
    wr(d + '/notebook.txt', f'\\nb {name}\n\\v {ver}\n'); wr(d + '/dictionary.txt', dct)
    for n, t in texts.items(): wr(f'{d}/texts/{n}.txt', t)
def cat(d): # one text out of a whole notebook, the way the adapter does it
    o = ''
    for p in ['notebook.txt', 'dictionary.txt'] + sorted('texts/' + x for x in os.listdir(d + '/texts')): o += f'== {p}\n' + open(os.path.join(d, p), encoding='utf-8').read()
    return o
FIX = [('Mataruvi epuma.', ['mataruvi', 'e-', 'puma'], 'The person comes.'), ('Nuvi esua lo uma.', ['nuvi', 'e-', 'sua', 'lo', 'uma'], 'The yam goes up in the garden.'), ('Mataruvi epuma nelori.', ['mataruvi', 'e-', 'puma', 'nelori'], 'The person comes along the path.')]
R = random.Random(41); DIC = rows(R); T1, au1 = text(R, 'tavi', 'Tavi goes fishing', 'Tavi Malas, Lorevu', 14, 1, FIX); T2, au2 = text(R, 'yams', 'How we plant yams', 'Nelly Worwor, Lorevu', 16, 0)
def trim(t, n): return '\n'.join(t.split('\n\n')[0:n])
M = 'samples/notebook'; nb(M, 'Lorevu', dic(DIC), {'tavi': T1, 'yams': T2}); speak(M + '/recordings/tavi.wav', au1, 8000, 3)
B = 'check_inputs/s1/nb'; rb = random.Random(77); X = {}; AU = {}
for n, t, b, k in (('birds', 'The bird that could not sleep', 'Joel Tari, Lorevu', 45), ('kirai', 'The rat and the octopus', 'Nelly Worwor, Lorevu', 60), ('storm', 'After the cyclone', 'Pita Malas, Anelo', 55)): X[n], AU[n] = text(rb, n, t, b, k, n == 'birds')
DB = dic(rows(rb)).replace('\\lx pwena', '\\lx p̃ena')
X = {n: x.replace('pwena', 'p̃ena').replace('Pwena', 'P̃ena') for n, x in X.items()}; nb(B, 'Lorevu and Anelo', DB, X); shutil.copytree(os.path.join(O, B), TMP + '/plainB')
def truth(n, d, *a, stage=10): wr('truth/' + n, ref(d, *a, stage=stage).stdout)
# s1, s2
truth('s1_one.txt', M, 'show', 'tavi.003'); truth('s1_tavi.txt', M, 'show', 'tavi'); truth('s1_kirai.txt', B, 'show', 'kirai'); truth('s1_mixed.txt', B, 'show', 'birds.012', 'birds.030', 'birds.039')
def after(name, d, cmds, stages=((2, ''), (10, '_v2')), say=True):
    """runs the commands on a copy; truth: what they printed, and the notebook afterwards in both versions"""
    for st, suf in stages:
        c = tempfile.mkdtemp(dir=TMP) + '/nb'; shutil.copytree(os.path.join(O, d), c); o = ''.join(ref(c, *x, stage=st).stdout for x in cmds)
        if say: wr(f'truth/{name}_said.txt', o)
        wr(f'truth/{name}{suf}.txt', cat(c))
    return c
W = [('word', 'lova', 'v', 'swim', '--date', '2026-03-05'), ('word', 'sua', 'n', 'ladder', 'lada', '--date', '2026-03-05'), ('set', '8', 'ge', 'road', '--date', '2026-03-06'), ('sentence', 'tavi', 'Natuoku ti elova lo tasi nge esua.', 'natuo -ku ti e- lova lo tasi nge e- sua', 'My child swam in the sea and went up.'), ('set', '10', 'nt', 'hills and trees', '--date', '2026-03-07')]
after('s2_writes', M, W); truth('s2_uses_nelori.txt', B, 'uses', 'nelori', stage=2); truth('s2_uses_e.txt', B, 'uses', 'e-', stage=2); truth('s2_uses_vale.txt', M, 'uses', 'vale', stage=2); truth('s2_ask.txt', B, 'ask', stage=2)
OW = [('own', 'tavi.003', '4', 'trail'), ('own', 'tavi.001', '3', 'arrive early')]; c = tempfile.mkdtemp(dir=TMP) + '/nb'; shutil.copytree(os.path.join(O, M), c); wr('truth/s2_own.txt', ''.join(ref(c, *x, stage=2).stdout for x in OW) + ref(c, 'show', 'tavi.003', 'tavi.001', stage=2).stdout)
# s3
speak('check_inputs/s3/nb/recordings/birds.wav', [(a / 2, b / 2, t) for a, b, t in AU['birds'][:16]], 11025, 5); h = X['birds'].split('\n\n'); u = []
for s in h[1:22]:
    ls = s.strip('\n').split('\n')
    if ls[-1].startswith('\\au'): a, b = ls[-1][4:].split(); ls[-1] = f'\\au {float(a) / 2:.4f} {float(b) / 2:.4f}'
    u.append('\n'.join(ls) + '\n')
ls = u[-1].strip('\n').split('\n'); ls = [x for x in ls if not x.startswith('\\au')] + ['\\au 400.0 401.0']; u[-1] = '\n'.join(ls) + '\n'; nb('check_inputs/s3/nb', 'Birds', DB, {'birds': '\n'.join([h[0] + '\n'] + u)}); C3 = 'check_inputs/s3/nb'
def wav(name, d, *a):
    ref(d, *a, '--out', TMP + '/w.wav'); wr('truth/' + name, subprocess.run([sys.executable, os.path.join(HERE, '..', 'check_inputs/tools/wavsum.py'), TMP + '/w.wav'], capture_output=True, text=True).stdout)
wav('s3_clip.txt', M, 'clip', 'tavi.003'); wav('s3_clip_odd.txt', C3, 'clip', 'birds.007'); wav('s3_lesson.txt', M, 'lesson', 'tavi'); wav('s3_lesson_few.txt', C3, 'lesson', 'birds.003', 'birds.001', 'birds.003')
# s4
def use(d, i, n, skip=0): # the first n places of entry i
    o = []
    for f in sorted(os.listdir(os.path.join(O, d, 'texts'))):
        for s in rd(f'{d}/texts/{f}').split('\n\n')[1:]:
            q = dict(l[1:].split(' ', 1) for l in s.strip('\n').split('\n')); o += [f"{q['ref']}:{k + 1}" for k, x in enumerate(q['li'].split()) if x == str(i)]
    return ','.join(o[skip::3][:n])
EV = ID['e-']; SP = [('split', '8', 'custom way', '--gb', 'kastom', '--take', use(B, 8, 5), '--date', '2026-04-02'), ('split', str(EV), 'he (respect)', '--ps', 'pron', '--take', use(B, EV, 30, 1), '--date', '2026-04-03')]
MG = [('merge', '65', '--into', '21', '--date', '2026-04-04'), ('merge', str(ID['vale']), '--into', str(ID['toka']), '--date', '2026-04-05')]
MG = [('merge', str(ID['mwera']), '--into', str(ID['mataruvi']), '--date', '2026-04-04'), ('merge', str(ID['mataruvi']), '--into', str(ID['savi']), '--date', '2026-04-05'), ('set', str(ID['mwera']), 'ge', 'somebody', '--date', '2026-04-06'), ('merge', '63', '--into', str(ID['nelori']), '--date', '2026-04-07')]
wr('check_inputs/s4/split.txt', '\n'.join('\t'.join(x) for x in SP) + '\n'); wr('check_inputs/s4/merge.txt', '\n'.join('\t'.join(x) for x in MG) + '\n'); wr('check_inputs/s2/writes.txt', '\n'.join('\t'.join(x) for x in W) + '\n'); wr('check_inputs/s2/own.txt', '\n'.join('\t'.join(x) for x in OW) + '\n')
after('s4_split', B, SP, ((4, ''), (10, '_v2'))); after('s4_merge', B, MG, ((4, ''), (10, '_v2'))); UN = SP + MG; wr('check_inputs/s4/all.txt', '\n'.join('\t'.join(x) for x in UN) + '\n'); wr('truth/s4_before.txt', cat(os.path.join(O, B)))
c = tempfile.mkdtemp(dir=TMP) + '/nb'; shutil.copytree(os.path.join(O, B), c); [ref(c, *x) for x in UN]; wr('truth/s4_undone.txt', ''.join(ref(c, 'undo').stdout for _ in UN)); assert cat(c) == cat(os.path.join(O, B))
UR = UN[:3] + [('undo',), ('undo',), ('redo',), ('word', 'vava', 'n', 'mat', '--date', '2026-04-09')]; wr('check_inputs/s4/back-and-forth.txt', '\n'.join('\t'.join(x) for x in UR) + '\n'); after('s4_forth', B, UR, ((4, ''), (10, '_v2')))
# s5: a bigger dictionary
rs = random.Random(5); CON = 'p t k m n ng v s l r mw w'.split(); seen = set(); big = []
GL = 'reef taro banana coconut knee elbow shoulder smoke wind_from_the_south north west root leaf branch bark seed flower thorn vine rope basket mat pot knife axe spear bow arrow drum dance song story name village road_to_the_sea river spring lake hill valley cave beach sand salt shell crab octopus turtle shark eel prawn bat flying_fox hen egg feather wing tail horn bone blood skin hair eye ear nose mouth tooth tongue neck hand foot belly heart liver breath dream fear anger shame joy gift debt promise lie truth law work rest game race market money school book letter lamp oil soap needle thread button'.split()
for g in GL * 2:
    while True:
        w = ''.join(rs.choice(CON) + rs.choice('aeiou') for _ in range(rs.choice((2, 2, 3, 3, 4))))
        if w not in seen: seen.add(w); break
    big.append((w, rs.choice('nnnv'), g if len(big) < len(GL) else f'kind of {g}, not eaten'.replace(' ', '_') if rs.random() < .3 else f'old word for {g}'.replace(' ', '_'), rs.choice(('', rs.choice('samting bigwan wan_kaen olfala smolwan ples taem wok fasin toktok blong_bifo'.split()))), '', '2024-05-05'))
ALLW = rows(rs) + big; C5 = 'check_inputs/s5/nb'; nb(C5, 'All of it', dic(ALLW).replace('\\lx vale\n\\ps v', '\\lx Vale\n\\ps v'), {'tavi': T1})
def bk(name, d, *a, stage=5): ref(d, 'booklet', '--out', TMP + '/b', *a, stage=stage); wr('truth/' + name, open(TMP + '/b', encoding='utf-8').read())
bk('s5_small.txt', M, '--title', 'Words of Lorevu'); bk('s5_big.txt', C5, '--title', 'Words of Lorevu and Anelo'); bk('s5_bis.txt', C5, '--title', 'Bislama – Lorevu', '--bislama')
# s6: two islands
def island(name, seed, cmds, extra):
    d = f'check_inputs/s6/{name}'; shutil.copytree(os.path.join(O, 'check_inputs/s6/base'), os.path.join(O, d), dirs_exist_ok=True); wr(d + '/notebook.txt', f'\\nb {extra}\n\\v 1\n'); [ref(d, *c, stage=4) for c in cmds]; shutil.rmtree(os.path.join(O, d, 'history'))
bt = random.Random(6); b1, _ = text(bt, 'storm', 'After the cyclone', 'Pita Malas, Anelo', 20); b2, _ = text(bt, 'yams', 'How we plant yams', 'Nelly Worwor, Lorevu', 16); nb('check_inputs/s6/base', 'Both', dic(rows(bt)), {'storm': b1, 'yams': b2}); BS = 'check_inputs/s6/base'; i = lambda w: str(ID[w]); D = lambda n: ('--date', f'2026-05-{n:02d}')
island('lorevu', 1, [('set', '8', 'ge', 'road', *D(3)), ('set', i('uma'), 'gb', 'garen', *D(9)), ('word', 'lova', 'v', 'swim', 'swim', *D(4)), ('word', 'kulo', 'n', 'pot', *D(2)), ('merge', '63', '--into', '8', *D(5)), ('sentence', 'yams', 'Natuo elova lo tasi.', 'natuo e- lova lo tasi', 'The child swims in the sea.'), ('sentence', 'yams', 'Savi elave kulo.', 'savi e- lave kulo', 'The woman carries the pot.'),
  ('split', i('raga'), 'scold', '--take', use(BS, ID['raga'], 2), *D(6)), ('merge', i('gari'), '--into', i('mataruvi'), *D(7)), ('set', i('wai'), 'nt', 'sweet water only', *D(8)), ('merge', i('kirai'), '--into', i('nasiwi'), *D(8)), ('word', 'bisu', 'n', 'nail', *D(4)), ('set', i('mwiri'), 'ps', 'v', *D(1))], 'Lorevu side')
island('anelo', 2, [('set', '8', 'ge', 'track', *D(2)), ('set', '8', 'gb', 'smol rod', *D(2)), ('word', 'bisu', 'n', 'nail', 'nil', *D(6)), ('word', 'aelo', 'n', 'sail', 'sel', *D(1)), ('word', 'lova', 'v', 'bathe', *D(4)), ('set', '63', 'ge', 'tradition', *D(5)), ('sentence', 'yams', 'Natuo elova lo wai.', 'natuo e- lova lo wai', 'The child bathes in the water.'), ('sentence', 'yams', 'Savi elave kulo.', 'savi e- lave kulo', 'The woman carries the pot.'), ('sentence', 'storm', 'Aelo eroto.', 'aelo e- roto', 'The sail falls.'),
  ('merge', i('mataruvi'), '--into', i('savi'), *D(7)), ('merge', i('nasiwi'), '--into', i('kirai'), *D(9)), ('set', i('wai'), 'nt', 'also for soup', *D(8)), ('set', i('uma'), 'gb', 'garen', *D(3)), ('split', i('raga'), 'talk big', '--take', use(BS, ID['raga'], 3), *D(6)), ('set', i('mwiri'), 'ge', 'rain, to rain', *D(1))], 'Anelo side')
for f, a, z in (('lorevu/texts/storm.txt', '\\ft ', '\\ft Listen: '), ('anelo/texts/storm.txt', '\\ft ', '\\ft Now, ')):
    q = rd('check_inputs/s6/' + f).split('\n\n'); q[4] = q[4].replace(a, z); q[7 if 'lor' in f else 9] = q[7 if 'lor' in f else 9].replace(a, z)
    k = q[11].split('\n'); m = [x for x in range(len(k)) if k[x].startswith('\\mb')][0]
    if 'lor' in f: p = k[m].split(' '); l = k[m + 1].split(' '); g = k[m + 2].split(' '); k[m] = ' '.join(p[:1] + p[2:]); k[m + 1] = ' '.join(l[:1] + l[2:]); k[m + 2] = ' '.join(g[:1] + g[2:])
    else: p = k[m].split(' '); l = k[m + 1].split(' '); g = k[m + 2].split(' '); l[1] = '0'; g[1] = '?'; k[m + 1] = ' '.join(l); k[m + 2] = ' '.join(g)
    q[11] = '\n'.join(k); wr('check_inputs/s6/' + f, '\n\n'.join(q))
wr('check_inputs/s6/anelo/texts/sail.txt', '\\t The sail\n\\by Joel Tari, Anelo\n'.replace('Joel', 'Joel') + '\n\\ref sail.001\n\\tx Aelo evori.\n\\mb aelo e- vori\n\\li 0 3 13\n\\ge ? 3SG- big\n\\ft The sail is big.\n'); wr('check_inputs/s6/lorevu/texts/yams.txt', rd('check_inputs/s6/lorevu/texts/yams.txt').replace('How we plant yams', 'How my family plants yams'))
for nm, a, b in (('ab', 'lorevu', 'anelo'), ('ba', 'anelo', 'lorevu')):
    for st, suf in ((6, ''), (10, '_v2')): shutil.rmtree(TMP + '/new', ignore_errors=True); r = ref(f'check_inputs/s6/{a}', 'join', '--base', BS, '--other', f'check_inputs/s6/{b}', '--out', TMP + '/new', stage=st); wr(f'truth/s6_{nm}{suf}.txt', cat(TMP + '/new')); wr(f'truth/s6_said{"" if nm == "ab" else "_ba"}.txt', r.stdout)
assert rd('truth/s6_said.txt') == rd('truth/s6_said_ba.txt') and rd('truth/s6_ab.txt').split('\n')[2:] == rd('truth/s6_ba.txt').split('\n')[2:]; os.remove(os.path.join(O, 'truth/s6_said_ba.txt'))
shutil.copytree(os.path.join(O, 'check_inputs/s6/base'), os.path.join(O, 'samples/islands/base'), dirs_exist_ok=True); shutil.copytree(os.path.join(O, 'check_inputs/s6/base'), os.path.join(O, 'samples/islands/lorevu'), dirs_exist_ok=True); shutil.copytree(os.path.join(O, 'check_inputs/s6/base'), os.path.join(O, 'samples/islands/anelo'), dirs_exist_ok=True)
for d, c in (('lorevu', [('set', '9', 'gb', 'woka', *D(1)), ('word', 'sesepi', 'n', 'soap', 'sop', *D(2))]), ('anelo', [('set', '9', 'gb', 'go wokbaot', *D(3)), ('word', 'sesepi', 'n', 'soap', *D(1))])): [ref('samples/islands/' + d, *x, stage=4) for x in c]; shutil.rmtree(os.path.join(O, 'samples/islands', d, 'history'))
# s7
C7 = 'check_inputs/s7/nb'; shutil.copytree(os.path.join(O, M), os.path.join(O, C7), dirs_exist_ok=True); shutil.rmtree(os.path.join(O, C7, 'recordings'))
def places(f, n):
    for s in rd(f'{C7}/texts/{f}.txt').split('\n\n')[1:]:
        q = dict(l[1:].split(' ', 1) for l in s.strip('\n').split('\n')); yield q['ref'], q['mb'].split(), q['ge'].split()
ro = random.Random(8); k = 0
for f in ('tavi', 'yams'):
    for r_, mb, ge in list(places(f, 0))[1:11]:
        n = ro.randrange(len(mb)); ref(C7, 'own', r_, str(n + 1), ge[n].strip('-').replace('.', ' ') if k % 3 == 0 and ge[n] != '?' else ro.choice(('trail', 'old man', 'the one with the hat', 'arrive')), stage=6); k += 1
        if k % 6 == 0: ref(C7, 'own', r_, str((n + 1) % len(mb) + 1), 'this one here', stage=6)
shutil.rmtree(os.path.join(O, C7, 'history')); x = rd(C7 + '/texts/yams.txt').split('\n\n'); x[3] = x[3].replace('\n\\ft', '\n\\ft', 1).rstrip('\n') + '\n\\nt Nelly laughed here'; wr(C7 + '/texts/yams.txt', '\n\n'.join(x))
truth('s7_show.txt', C7, 'show', 'yams', stage=7); after('s7_clean', C7, [('cleanup',)], ((7, ''), (10, '_v2'))); after('s7_word', C7, [('word', 'lova', 'v', 'swim', '--date', '2026-07-01')], ((7, ''), (10, '_v2')), say=False)
# s8: the alphabet
AL = '''a
ā aa
e
i
k
g
l
m
m̃ mw
n
n̄ ng ŋ
o
p
p̃ pw
r
s
t
u
v
w
= tangoa t a n g o a
= laangi l ā n g i
'''
AL2 = '\n'.join(reversed(['= tangoa t a n g o a', 'ng n̄ ŋ', 'mw m̃', 'pw p̃', 'aa ā', *'utsrponmlkieagvw'])) + '\n'
wr('samples/committee/alphabet.txt', AL); C8 = 'check_inputs/s8/nb'
E8 = [(w, p, g, b, '', '2025-01-01') for w, p, g, b in (x.split('/') for x in 'mataruvi/n/person/man|puma/v/come/kam|e-/pfx/3SG/|-ku/sfx/my/|ngoro/v/sleep/slip|n̄aru/n/reef/rif|ŋavi/n/wave/wef|nuvi/n/yam/yam|nale/n/rib/bun|mwele/n/cycad/|m̃ata/n/snake/snek|mala/n/hawk/|muri/v/return/|maanga/n/mouth/maot|mānai/n/mat/mat|mana/n/power/|tangoa/n/tall man/longfala man|laangi/n/sky/skae|lango/n/fly/lang|an-/pfx/1PL/|goro/v/stir/|pwena/v/sit/sidaon|Pita/name/Pita/|pule/n/wedge/|ngau/v/bite/|N̄oro/name/Ngoro village/|xavi/n/taxi/taksi|naka'.replace('|naka', '').split('|'))]
T8 = '''\\t The committee meets
\\by Jerome

\\ref meet.001
\\tx Mataruvi engoro lo Ngoro.
\\mb mataruvi e- ngoro lo Ngoro
\\li 1 3 5 0 26
\\ge person 3SG- sleep ? Ngoro.village
\\ft The person sleeps in Ngoro.

\\ref meet.002
\\tx Angoro, etangoa!
\\mb an- goro e- tangoa
\\li 20 21 3 17
\\ge 1PL- stir 3SG- tall.man
\\ft We stir, he is tall!

\\ref meet.003
\\tx MWELE epwena maangaku (ngau).
\\mb mwele e- pwena maanga -ku ngau
\\li 10 3 22 14 4 25
\\ge cycad 3SG- sit mouth -my bite
\\ft The cycad sits in my mouth (bite).

\\ref meet.004
\\tx Mwata laangi, lango, NGAVI.
\\mb m̃ata laangi lango ŋavi
\\li 11 18 19 7
\\ge snake sky fly wave
\\ft Snake, sky, fly, wave.

\\ref meet.005
\\tx Nuvi epuma.
\\mb nuvi e- puma
\\li 8 3 2
\\ge yam 3SG- come
\\ft The yam comes.
'''
nb(C8, 'Committee', dic(E8), {'meet': T8}); wr(C8 + '/alphabet.txt', AL); shutil.copytree(os.path.join(O, C8), os.path.join(O, 'check_inputs/s8/next'), dirs_exist_ok=True); wr('check_inputs/s8/next/alphabet.txt', AL2); CN = 'check_inputs/s8/next'
truth('s8_uses.txt', C8, 'uses', 'n̄oro', stage=8); truth('s8_uses2.txt', C8, 'uses', 'MĀNGA', stage=8); bk('s8_book.txt', C8, '--title', 'Words', stage=8); bk('s8_next_book.txt', CN, '--title', 'Words', stage=8); bk('s8_main_book.txt', M, '--title', 'Words', stage=8)
after('s8_respell', C8, [('respell',), ('respell',)], ((8, ''), (10, '_v2'))); after('s8_next', CN, [('respell',)], ((8, ''), (10, '_v2'))); after('s8_sentence', C8, [('sentence', 'meet', 'Mwata en̄oro lo laangi.', 'mwata e- n̄oro lo laan̄i', 'x')], ((8, ''), (10, '_v2')))
# s9
Z = ['# Lorevu 2019', '', '= mataruvi | n | person | man', '= puma | v | come | kam', '= e- | pfx | 3SG', '= nelori | n | path | rod', '= nelori/2 | n | custom way', '= -ku | sfx | my | blong mi', '= vale | n | house | haos', '= naro | v | walk | wokbaot', '= vale/2 | v | help | helpem', '= vale/3 | n | shed | ', '= lo | prep | in', '',
 '> walk.1 | Mataruvi epuma nelori. | mataruvi e- puma nelori/2 | The person comes the custom way.', '> walk.2 | Enaro lo nelori. | e- naro lo nelori | He walks in the path.', '> walk.10 | Valeku evale valeku. | vale/3 -ku e- vale/2 vale -ku | My shed helps my house.', '> house.2 | Mataruvi lo vale. | mataruvi lo vale | A person in a house.', '> walk.3 | Sesepi elomai. | sesepi e- lomai | ...', '> house.1 | Epuma. | e- puma | He comes.']
wr('samples/old/notes.txt', '\n'.join(Z[:4] + Z[4:8] + Z[13:16]) + '\n'); wr('check_inputs/s9/v0/notes.txt', '\n'.join(Z) + '\n'); V0 = 'check_inputs/s9/v0'
truth('s9_v0_show.txt', V0, 'show', 'walk', 'house'); truth('s9_v0_uses.txt', V0, 'uses', 'vale'); after('s9_v0_up', V0, [('upgrade',), ('upgrade',)], ((10, ''),)); after('s9_v1_up', B, [('upgrade',)], ((10, ''),)); after('s9_go_up', C7, [('upgrade',)], ((10, ''),)); after('s9_mg_up', 'check_inputs/s6/lorevu', [('set', '63', 'ge', 'road of all', '--date', '2026-09-02')], ((10, ''),))
SE = [('sense', '8', 'custom way', '--gb', 'kastom', '--take', use(B, 8, 5), '--date', '2026-09-09'), ('sense', '8', 'parting in the hair', '--take', 'none', '--date', '2026-09-10'), ('set', '8.2', 'ge', 'the old way', '--date', '2026-09-11')]
wr('check_inputs/s9/senses.txt', '\n'.join('\t'.join(x) for x in SE) + '\n'); c = after('s9_sense', B, SE, ((10, ''),)); wr('truth/s9_sense_uses.txt', ref(c, 'uses', 'nelori').stdout); wr('truth/s9_sense_show.txt', ref(c, 'show', 'kirai').stdout)
shutil.copytree(c, os.path.join(O, 'check_inputs/s9/v2'), dirs_exist_ok=True); shutil.rmtree(os.path.join(O, 'check_inputs/s9/v2/history')); bk('s9_book.txt', 'check_inputs/s9/v2', '--title', 'Words with senses', stage=10)
# s10
wr('samples/course/known.txt', 'e- a- ku- -ku -na ti sa\nmataruvi puma lo nuvi nge sua'.replace(' ', '\n') + '\n'); wr('check_inputs/s10/known.txt', 'e- a- ku- -ku -na ti sa\nkapua naro lo'.replace(' ', '\n') + '\n'); wr('check_inputs/s10/little.txt', 'e-\nlele\nNatuo\nti\n')
for d, k in ((M, 'samples/course/known.txt'), (B, 'check_inputs/s10/known.txt'), (B, 'check_inputs/s10/little.txt') ):
    open(TMP + '/c', 'w', encoding='utf-8').write(ref(d, 'course', '--known', k).stdout); print(subprocess.run([sys.executable, os.path.join(HERE, '..', 'check_inputs/tools/course_judge.py'), os.path.join(O, d), os.path.join(O, k), TMP + '/c'], capture_output=True, text=True).stdout.strip())
# command files the adapter plays
for n, c in (('s4/undo', UN + [('undo',)] * len(UN)), ('s7/cleanup', [('cleanup',)]), ('s7/word', [('word', 'lova', 'v', 'swim', '--date', '2026-07-01')]), ('s8/respell', [('respell',), ('respell',)]), ('s8/respell-once', [('respell',)]), ('s8/sentence', [('sentence', 'meet', 'Mwata en̄oro lo laangi.', 'mwata e- n̄oro lo laan̄i', 'x')]),
             ('s9/read', [('show', 'kirai'), ('uses', 'nelori')]), ('s9/upgrade', [('upgrade',)]), ('s9/twice', [('upgrade',), ('upgrade',)]), ('s9/set', [('set', '63', 'ge', 'road of all', '--date', '2026-09-02')]), ('s9/undo', [('upgrade',), ('undo',)])): wr(f'check_inputs/{n}.txt', '\n'.join('\t'.join(x) for x in c) + '\n')
shutil.rmtree(TMP)
