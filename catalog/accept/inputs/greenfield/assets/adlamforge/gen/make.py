"""Makes adlamforge's check inputs and truth with the reference model.  python3 -I gen/make.py"""
import os, sys, re, random, shutil, math
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(H); sys.path.insert(0, H); sys.dont_write_bytecode = True
import penmodel as K
p = lambda f: os.path.join(A, f); CI = 'check_inputs/'
def w(f, t):
    os.makedirs(os.path.dirname(p(f)), exist_ok=True); open(p(f), 'wb').write(t if isinstance(t, bytes) else t.encode())
for d in os.listdir(p('check_inputs')):
    if d != 'tools': shutil.rmtree(p(CI + d))
shutil.rmtree(p('truth'), ignore_errors=True)
def tree(dst, *dirs, src='samples/drawings/'):
    for d in dirs:
        for f in sorted(os.listdir(p(src + d))) if d != '.' else ['font.txt']: w(f'{CI}{dst}/{"" if d == "." else d + "/"}{f}', open(p(src + ('' if d == '.' else d + '/') + f), 'rb').read())


def sample(f, box, tol, rnd, n=150, far=50):
    """points a little more than tol from the edge of the ink, and some anywhere"""
    o = []; x0, y0, x1, y1 = box; guard = 0
    while len(o) < n and guard < 400000:
        guard += 1; x, y = rnd.uniform(x0 - 15, x1 + 15), rnd.uniform(y0 - 15, y1 + 15); d = f(x, y); want = len(o) % 2
        if tol + .3 <= abs(d) <= tol + 5 and (d < 0) == bool(want): o.append((x, y, want))
    for _ in range(far):
        x, y = rnd.uniform(x0 - 30, x1 + 30), rnd.uniform(y0 - 30, y1 + 30); d = f(x, y)
        if abs(d) > tol + .3: o.append((x, y, int(d < 0)))
    return o
def box(S): R = max(r for _, _, r in S); X = [q[0] for a, b, _ in S for q in (a, b)]; Y = [q[1] for a, b, _ in S for q in (a, b)]; return min(X) - R, min(Y) - R, max(X) + R, max(Y) + R
def rows(o, svg=False, k=1.0): return ''.join(f'{x:.2f} {800 - y if svg else y:.2f} {i}\n' for x, y, i in o)


def glyphpoints(out, folder, nm, tol, form='isol', style=None):
    f, G, e = K.load_font(p(folder), style and p(style)); S = G[nm].segs(form, f); w(out, rows(sample(K.field(S), box(S), tol, random.Random(out)), True))


class NoOutline(K.Font):      # only metrics, joining and segments
    def add(s, nm, fm, segs, adv, cache): i = len(s.order); s.order.append((nm, fm)); s.forms.setdefault(nm, {})[fm] = i; s.adv[i] = adv; s.con[i] = []; s.segs = getattr(s, 'segs', {}); s.segs[i] = segs
def laid(folder, text, asof, style=None):
    K.AS_OF = asof; f, G, e = K.load_font(p(folder), style and p(style)); F = NoOutline(f, G); q, ln = F.shape(text); S = []; K.AS_OF = 10
    nd = [((60, 25), (440, 25), 25)] and [((60 + i, 0), (60 + i, 0), .1) for i in ()]
    for g, x, y in q:
        if g == 0: S += [((x + a[0], a[1]), (x + b[0], b[1]), 25) for a, b in zip([(85, 25), (85, 675), (415, 675), (415, 25)], [(85, 675), (415, 675), (415, 25), (85, 25)])]
        S += [((a[0] + x, a[1] + y), (b[0] + x, b[1] + y), r) for a, b, r in F.segs.get(g, [])]
    return S
U = lambda h: ''.join(' ' if x == '_' else chr(int(x, 16) if len(x) > 2 else 0x1e900 + int(x, 16)) for x in h.split())
def words(out, folder, W, tol, asof=9, style=None, n=150):
    t = ''
    for h in W: s = U(h); S = laid(folder, s, asof, style); t += 'text ' + ' '.join(f'{ord(c):X}' for c in s) + '\n' + rows(sample(K.field(S), box(S), tol, random.Random(out + h), n, n // 3))
    w(out, t)
SET = CI + 'set'
tree('set', '.', 'letters', 'parts', 'marks', 'capitals')
# a few letters only the checks know
w(CI + 'set/parts/twohooks.pen', 'use hook at 0,0\npen 40\nuse hook at 220.5,-20\nstroke 145,480\n'); w(CI + 'set/letters/kaf.pen', 'char 1E933\nadvance 640\npen 55\nuse twohooks at 90,10\ncurve 120,310 40,160 260,35 420,-30 560,140\nstroke 300,620 360.5,700 420,620\ntop 350,800\njoint right 560,140\njoint left 260,35\nin init medi: stroke 260,35 40,35\n')
w(CI + 'set/letters/ya.pen', 'char 1E934\nadvance 500\nuse bowl\nstroke 230,440 60,240 230,40\npen 130\nstroke 380,600 380,602\ntop 230,580\nbottom 230,-80\njoint right 230,35\njoint left 230,35\n')
ISO = ['22', '24', '25', '26', '28', '2A', '2D', '32', '33', '34', '00', '06']
# s1
for nm in ('ba', 'miim', 'ra', 'kaf', 'ya'): glyphpoints(f'{CI}s1/{nm}.txt', SET, nm, 4)
BAD = dict(word='char 1E922\nadvance 400\nstrok 1,1 2,2\n', number='char 1E922\nadvance 400\npen 70\n# so\nstroke 100,0 100,3o0\n', curve='char 1E922\nadvance 400\ncurve 0,0 100,100 200,0 300,10\n', part='char 1E922\nadvance 400\nstroke 10,10 20,20\nuse belly at 5,5\n', point='char 1E922\nadvance 400\nstroke 100 200\n')
for n, t in BAD.items(): w(f'{CI}s1/bad/letters/{n}.pen', t)
w(CI + 's1/bad/parts/x.pen', 'stroke 1,1\n'); w('truth/s1_mistakes.csv', 'name,line\ncurve,3\nnumber,5\npart,4\npoint,3\nword,3\n')
tree('s1/few', '.', 'capitals')
# s2
words(CI + 's2/letters.txt', SET, ISO, 4)
# s3
WORDS = ['06 35 24 22 2A', '22 44 23 24 22 44 25', '28 2B 32 4A 2D _ 26 2E 46 2A', '33 33 33', '34 4A 34 44 33', '00 22 _ 34', '25 _ 25 26']
words(CI + 's3/words.txt', SET, WORDS[:2] + WORDS[3:4] + WORDS[5:7], 4); words(CI + 's3/marks.txt', SET, [WORDS[1], WORDS[2], WORDS[4], '26 44 _ 34 4A', '2D 46 2D'], 4)
# s4
w(CI + 's4/old.txt', open(p('samples/docs/keys/primer.txt')).read() + 'Pun-la e barua\n#a b c\n?? a1b2\n')
# s5
for nm, fm in (('ba', 'isol'), ('e', 'medi'), ('kaf', 'medi'), ('ya', 'isol'), ('nun', 'fina'), ('cap-pe', 'init')): glyphpoints(f'{CI}s5/{nm}-{fm}.txt', SET, nm, 1, fm)
words(CI + 's5/words.txt', SET, ['06 35 24 22 2A', '25 2B 26 2E', '33 34 33', '2D 32 23', '34 44 _ 2A'], 1, n=300)
# crossings in the rough
tree('s5/set', '.', src='samples/drawings/'); X = 'advance 800\npen 60\n'
w(CI + 's5/set/letters/star.pen', 'char 1E93A\n' + X + ''.join(f'stroke {400 + 350 * math.cos(a):.1f},{350 + 350 * math.sin(a):.1f} {400 - 350 * math.cos(a):.1f},{350 - 350 * math.sin(a):.1f}\n' for a in (i * math.pi / 5 + .1 for i in range(5))))
w(CI + 's5/set/letters/knot.pen', 'char 1E93B\n' + X + 'curve 100,100 900,300 400,600 -100,900 100,400 250,100 600,100 800,130 700,500\nstroke 100,650 700,50\n')
w(CI + 's5/set/letters/rings.pen', 'char 1E93C\n' + X + 'use ring at 200,200\nuse ring at 420,200\nuse ring at 310,420\nuse ring at 310,420\n'); w(CI + 's5/set/parts/ring.pen', 'pen 44\ncurve -170,0 -170,-170 0,-170 170,-170 170,0 170,170 0,170 -170,170 -170,0\n')
w(CI + 's5/set/letters/grid.pen', 'char 1E93D\n' + X + ''.join(f'stroke {100 + 150 * i},50 {100 + 150 * i},650\nstroke 50,{100 + 150 * i} 650,{100 + 150 * i}\n' for i in range(4)))
words(CI + 's5/hard.txt', CI + 's5/set', ['3A', '3B', '3C', '3D'], 1, n=400)
# s6
def sheetpoints(out, lines, size, asof=9, style=None, folder=SET):
    k = size / 1000; S = []
    for i, l in enumerate(lines): S += [((1950 + a[0] * k, -(150 + size + 1.5 * size * i) + a[1] * k), (1950 + b[0] * k, -(150 + size + 1.5 * size * i) + b[1] * k), r * k) for a, b, r in laid(folder, l, asof, style)]
    o = sample(K.field(S), box(S), .8, random.Random(out), 500, 200); w(out, ''.join(f'{x:.2f} {-y:.2f} {i}\n' for x, y, i in o))
T6 = [U('06 35 24 22 2A _ 26 2E 46 2A'), '', U('22 44 23 24 22 44 25'), U('2B 41 _ 34 4A 2D')]; w(CI + 's6/text.txt', '\n'.join(T6) + '\n'); sheetpoints(CI + 's6/text-points.txt', T6, 180)
w(CI + 's6/full.txt', '\n'.join([U('26 2E')] * 12) + '\n')
L6 = [U('26 2E 2A _ 22 24 24 22 _ 28 35 24 22 2A _ 25 35 32 _ 2D 32'), U('25 2E 26 2E 25 2E 26 2E 25 2E 26 2E 25 2E'), U('26 _ 26')]; w(CI + 's6/long.txt', '\n'.join(L6) + '\n')
f, G, e = K.load_font(p(SET)); F = NoOutline(f, G); out = []
for l in L6:
    while F.shape(l)[1] * .24 > 1800:
        c = [i for i, ch in enumerate(l) if ch == ' ' and F.shape(l[:i])[1] * .24 <= 1800]
        if not c: break
        out.append(l[:c[-1]]); l = l[c[-1] + 1:]
    out.append(l)
print('wrapped', len(L6), len(out), [round(F.shape(l)[1] * .24) for l in out]); sheetpoints(CI + 's6/long-points.txt', out, 240)
# s7: what she changes between two builds
w(CI + 's7/bowl/parts/bowl.pen', open(p(SET + '/parts/bowl.pen')).read().replace('400,445', '390,470')); w(CI + 's7/nested/parts/hook.pen', open(p(SET + '/parts/hook.pen')).read().replace('290,480', '300,500')); w(CI + 's7/one/letters/daali.pen', open(p(SET + '/letters/daali.pen')).read().replace('510,430', '500,420'))
w(CI + 's7/more/letters/new.pen', 'char 1E940\nadvance 300\nstroke 100,35 200,300\n'); w(CI + 's7/comment/letters/nun.pen', '# nicer tomorrow\n' + open(p(SET + '/letters/nun.pen')).read()); w(CI + 's7/fontpen/font.txt', 'family Bailo Pular\npen 76\nline 35\n')
def users(part): f, G, e = K.load_font(p(SET)); return ' '.join(sorted(n for n, g in G.items() if part in g.uses))
f, G, e = K.load_font(p(SET)); own = [n for n, g in G.items()]
w('truth/s7.txt', f'bowl {users("bowl")}\nhook {users("hook")}\nall {" ".join(sorted(own))}\n'); print(open(p('truth/s7.txt')).read())
# s8
w(CI + 's8/bold.txt', '# for signs\nstyle Bold\nweight 700\nthick 1.5\n'); w(CI + 's8/hair.txt', 'style Hair Line\nweight 100\nthick 0.35\n')
words(CI + 's8/bold-points.txt', SET, WORDS[:3] + WORDS[4:5], 1.5, style=CI + 's8/bold.txt', n=220); words(CI + 's8/hair-points.txt', SET, WORDS[:1] + WORDS[2:4], 1.5, style=CI + 's8/hair.txt', n=220); words(CI + 's8/regular-points.txt', SET, WORDS[:3], 1.5, n=220)
w(CI + 's8/styles/bold.txt', open(p(CI + 's8/bold.txt')).read()); w(CI + 's8/styles/hair.txt', open(p(CI + 's8/hair.txt')).read())
# s9
tree('s9/mixed', '.', 'letters', 'parts', 'marks')
B = 'char %s\nadvance 400\n'; n = 0x1e910
def bad(name, body, char=True, d='letters', raw=None):
    global n; n += 1; w(f'{CI}s9/mixed/{d}/{name}.pen', raw if raw is not None else (B % f'{n:X}' if char else '') + body)
S = 'stroke 100,0 100,300\n'
bad('z-half', 'stroke 100,0 100,300\nstro'); bad('z-nan', 'stroke nan,0 100,300\n'); bad('z-sci', S + 'stroke 1e5,0 100,300\n'); bad('z-semicolon', 'stroke 12;40 100,300\n'); bad('z-far', S + 'stroke 0,0 40000,0\n'); bad('z-curve2', 'curve 0,0 100,100\n'); bad('z-curve4', S + S + 'curve 0,0 100,100 200,0 1,1\n'); bad('z-pen0', 'pen 0\n' + S); bad('z-pen', S + 'pen 900\n' + S)
bad('z-advance', f'char {n + 1:X}\nadvance -20\n' + S, False); bad('z-advance2', 'advance 300\n' + S); bad('z-char2', S + 'char 1E939\n'); bad('z-charbig', 'char 110000\nadvance 300\n' + S, False); bad('z-surrogate', 'advance 300\nchar D800\n' + S, False); bad('z-nochar', 'advance 300\n' + S, False); bad('z-noadvance', 'char 1E93F\n' + S, False); bad('z-empty', '', False); bad('z-onlyhead', 'top 1,1\n')
bad('z-joint', 'joint left 1,1\njoint right 2,2\njoint left 3,3\n' + S); bad('z-loop', S + 'use snake\n'); bad('z-nopart', 'use elbow at 3,4\n'); bad('z-badpart', S + 'use torn at 0,0\n'); bad('z-form', 'in initial: ' + S); bad('z-inpen', S + 'in init: pen 30\n' + S); bad('z-same', 'char 1E926\nadvance 400\n' + S, False); bad('z-mark', 'mark 1E947 above\n' + S, False, 'marks'); bad('z-aside', 'mark 1E948 beside\nanchor 0,0\n' + S, False, 'marks')
bad('z-bytes', '', raw=b'char 1E93E\nadvance 300\nstroke 100,0 \xff\xfe,300\n'); w(CI + 's9/mixed/parts/snake.pen', 'stroke 0,0 10,10\nuse tail at 5,5\n'); w(CI + 's9/mixed/parts/tail.pen', 'use snake\n'); w(CI + 's9/mixed/parts/torn.pen', 'stroke 0,0 10,\n')
f, G, e = K.load_font(p(CI + 's9/mixed')); R = sorted((os.path.relpath(x.path, p(CI + 's9/mixed')), x.line) for x in e); w('truth/s9_broken.csv', 'file,line\n' + ''.join(f'{a},{b}\n' for a, b in R)); print(len(R), open(p('truth/s9_broken.csv')).read()); print('\n'.join(str(x).split('/mixed/')[1] for x in e))
words(CI + 's9/mixed-points.txt', CI + 's9/mixed', ['35 24 22 2A', '22 44 23 24', '26 2E 46 2A'], 1.5)
w('truth/s9_check.txt', f'{len(G) + len(e)} drawings, {len(e)} broken\n')
r = random.Random(5); X, Y = [300.0], [300.0]
for _ in range(1499): X.append(min(600, max(0, X[-1] + r.uniform(-9, 9.3)))); Y.append(min(650, max(0, Y[-1] + r.uniform(-9, 9.3))))
O = lambda name, body, adv=500: w(f'{CI}s9/odd/letters/{name}.pen', f'char {0x1e922 + len(os.listdir(p(CI + "s9/odd/letters"))) if os.path.isdir(p(CI + "s9/odd/letters")) else 0x1e922:X}\nadvance {adv}\n' + body)
O('a-point', 'stroke 200,200 200,200 200,200\n'); O('b-back', 'stroke 100,100 400,400 100,100 400,400\n'); O('c-twice', 'stroke 100,0 100,500\nstroke 100,0 100,500\nstroke 100,0 100,500\n'); O('d-tremble', 'pen 30\nstroke ' + ' '.join(f'{a:.2f},{b:.2f}' for a, b in zip(X, Y)) + '\n'); O('e-far', 'stroke -3900,3900 -3800,3900\n', 0); O('f-thin', 'pen 2\nstroke 100,100 400,400\ncurve 100,400 250,-100 400,400\n')
O('g-closed', 'pen 200\ncurve 200,300 200,200 300,200 400,200 400,300 400,400 300,400 200,400 200,300\n'); O('h-touch', 'pen 100\nstroke 100,0 100,400\nstroke 200,0 200,400\nstroke 300.5,0 300.5,400\n'); O('i-fold', 'curve 100,100 400,100 100,100\ncurve 100,300 400,300 399,300 100,301 100,302\n'); O('j-sharp', 'pen 60\nstroke 50,0 600,20 50,40 600,61 50,80\n')
w(CI + 's9/odd/letters/k-windows.pen', b'\xef\xbb\xbfchar 1E92C\r\nadvance 350\r\npen 70\r\nstroke 100,35 250,500\r\n'); w(CI + 's9/odd/font.txt', b'\xef\xbb\xbffamily Odd\r\npen 60\r\nline 30\r\n')
words(CI + 's9/odd-points.txt', CI + 's9/odd', ['22', '23', '24', '25', '28', '29', '2A', '2B', '2C'], 1.5, n=200); w(CI + 's9/nothing/font.txt', 'family Nothing Yet\n')
# s10
tree('s10/set', '.', 'letters', 'parts', 'marks', 'pairs'); w(CI + 's10/set/pairs/twice.pen', 'pair alif alif\nadvance 700\nstroke 600,35 600,600 100,600 100,35\nstroke 350,200 350,400\njoint right 600,35\njoint left 100,35\nin isol fina: stroke 100,35 40,-80\nbottom 350,-60\n')
words(CI + 's10/pairs.txt', CI + 's10/set', ['32 23', '26 32 23 35', '32 32 23', '32 23 23', '22 22 22', '25 22 22 4A 2B', '22 22 _ 32 23'], 1.5, asof=10, n=220); words(CI + 's10/apart.txt', CI + 's10/set', ['32 4A 23', '22 44 22 26', '23 32', '35 24 22 2A', '32 _ 23'], 1.5, asof=10)
T10 = [U('26 32 23 35 _ 22 22'), U('32 4A 23')]; w(CI + 's10/text.txt', '\n'.join(T10) + '\n'); sheetpoints(CI + 's10/text-points.txt', T10, 200, 10, None, CI + 's10/set')
w(CI + 's10/proverb.txt', U('25 2D 3A 2E _ 41 2E 43 43') + ', 12\n\n' + U('3A 3A _ 1E944 1E950 41') + '.\n')
w('truth/s10_missing.txt', ''.join(f'{k:X} {v}\n' for k, v in sorted({0x2c: 1, 0x2e: 1, 0x31: 1, 0x32: 1, 0x1e93a: 3, 0x1e941: 2, 0x1e943: 2, 0x1e950: 1}.items())))
w('truth/s3_list.txt', open(p('truth/s3_list.txt')).read() if os.path.exists(p('truth/s3_list.txt')) else ''); import subprocess
def cli(*x, asof=10): return subprocess.run([sys.executable, '-I', p('gen/refcli.py'), *map(str, x)], capture_output=True, text=True, env=dict(os.environ, REF_S=str(asof))).stdout
w('truth/s3_list.txt', cli('list', p(SET))); cli('untype', p(CI + 's4/old.txt'), '--keys', p('samples/docs/keys/clavier.txt'), '--drawings', p(SET), '--out', p('truth/s4_new.txt'))
