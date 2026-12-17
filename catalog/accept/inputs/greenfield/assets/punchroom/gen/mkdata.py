"""python3 mkdata.py OUTDIR : writes samples/{data,decks,jobs,paper} (seeded), check_inputs/ (but tools/) and truth/; docs, notes, boards and shops are written by hand."""
import sys, os, subprocess, tempfile, shutil, random
O = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, 'punchref.py'); S0 = os.path.join(HERE, '../samples'); TL = os.path.abspath(os.path.join(HERE, '../check_inputs/tools')); TMP = tempfile.mkdtemp(); V = '-v' in sys.argv; n_ = 0
if not os.path.exists(O + '/samples'): shutil.copytree(S0, O + '/samples')
sys.path.insert(0, TL); sys.path.insert(0, HERE); sys.dont_write_bytecode = True; import tabsim as T, punchref as P_
PROG = f'{sys.executable} -I {REF}'; C = 'check_inputs/'; DK = 'samples/decks'; BD = 'samples/boards'
def wr(p, t): p = os.path.join(O, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)
def rd(p): return open(os.path.join(O, p), encoding='utf-8').read()
def env(st): return dict(os.environ, REF_STAGE=str(st), REF_BUG='', PYTHONDONTWRITEBYTECODE='1')
def tsv(n, table): tab = f'{C}{n.split("_")[0]}/{n.split("_", 1)[1]}.tsv'; wr(tab, ''.join(l.strip().replace(' | ', '\t') + '\n' for l in table.strip().split('\n'))); return tab
def many(n, table, stages=(10,), **d):
    global n_
    tab = tsv(n, table); seen = []
    for st in stages:
        n_ += 1; r = subprocess.run([sys.executable, TL + '/many.py', PROG, tab, f'{TMP}/{n_}', *(f'{a}={b}' for a, b in d.items())], capture_output=True, text=True, cwd=O, env=env(st)); assert not r.returncode, r.stderr[-900:]
        assert TMP not in r.stdout, (n, r.stdout[:600])
        if r.stdout not in seen: seen.append(r.stdout); wr(f'truth/{n}_{st}.txt', r.stdout); V and print('##', n, st, '\n' + r.stdout, flush=True)
def mist(n, table, stages=(10,), **d):
    global n_
    tab = tsv(n, table)
    for st in stages: n_ += 1; r = subprocess.run([sys.executable, TL + '/mistakes.py', PROG, tab, f'{TMP}/{n_}', *(f'{a}={b}' for a, b in d.items())], capture_output=True, text=True, cwd=O, env=env(st)); print(n, st, r.stdout.strip(), r.stderr[-500:], flush=True)
def judge(t, *a, st=10):
    global n_
    n_ += 1; r = subprocess.run([sys.executable, f'{TL}/{t}.py', PROG, f'{TMP}/{n_}', *a], capture_output=True, text=True, cwd=O, env=env(st)); print(t, *a, '->', r.stdout.strip() or r.stderr[-900:], flush=True)
def ref(*a): return subprocess.run([sys.executable, '-I', REF, *a], capture_output=True, text=True, cwd=O, env=env(10), check=True).stdout
def holes(D): return ''.join(''.join(f'{h:03x}' for h in c) + '\n' for c in D)
def cards(p): return P_.load(f'{O}/{p}')
# samples
R = random.Random(1961)
def csv(r, n, dep, sign): return ''.join(f'{r.choice(T.NAMES).title()},{r.choice(dep)},{r.randrange(100, 9999)},{"-" if r.random() < sign else ""}{r.choice((r.randrange(1, 99), r.randrange(100, 9999), r.randrange(100, 99999)))},{770100 + r.randrange(1, 29)}\n' for _ in range(n))
dep = ['21', '24', '107', '112', '115', '203', '240']; wr('samples/data/sales.csv', csv(R, 60, dep, .08)); wr('samples/data/returns.csv', csv(R, 22, dep, 1))
for n in ('sales', 'returns'): t = ref('punch', f'samples/data/{n}.csv', '--layout', 'samples/data/sales.layout', '--out', f'{TMP}/x.deck'); t = open(TMP + '/x.deck').read(); wr(f'{DK}/{n}.deck', t); wr(f'samples/jobs/{n}.deck', t)
stairs = sorted(rd(DK + '/sales.deck').split('\n')[:40], key=lambda l: l[20:23]); stairs = [f'{l:72}{10 * i + 10:08}' for i, l in enumerate(stairs)]; R.shuffle(stairs); wr(DK + '/stairs.deck', '\n'.join(stairs) + '\n')
# march 1961: a deck by department, the paper with two digits of one card changed places
D = T.deck(random.Random(61), 130)
wr(DK + '/march61.deck', '\n'.join(x.rstrip() for x in D) + '\n'); wr(BD + '/march61.board', '# March 1961, from the box lot. Department totals, store total\ncard 1-20 -> print 1-20\ncard 21-23 -> print 23-25\ncard 30-35 -> print 30-35\ncard 30-35 -> counter 1.3-8\ncard 30-35 -> counter 2.3-8\nx 35 -> minus 1\nx 35 -> minus 2\ncard 21-23 -> minor 1-3\ncounter 1 at minor\ncounter 2 at final\ntotal 1.1-8 -> print 48-55\ncr 1.1-2 -> print 57-58\ntotal 2.1-8 -> print 68-75\ncr 2.1-2 -> print 77-78\n')
def paper(deck, board, change):
    """the listing of a deck in which some cards are another way, but with the cards printed as they are"""
    A = ref('tab', deck, '--board', board).split('\n')[:-1]; L = rd(deck).split('\n')[:-1]; M = change(L[:]); wr('p.deck', '\n'.join(M) + '\n'); B = P_.listing(P_.board(f'{O}/{board}', P_.Shop()), P_.load(O + '/p.deck')).out; X = P_.listing(P_.board(f'{O}/{board}', P_.Shop()), P_.load(f'{O}/{deck}')).out; os.remove(O + '/p.deck'); tb = iter([l for l, t, _ in B if t]); return '\n'.join(next(tb) if t else l for l, t, _ in X) + '\n'
def amt(l): return l[29:35]
def swap(L):
    for i in range(55, len(L)):
        a = amt(L[i]); s = a.lstrip('0')
        if a.strip().isdigit() and len(s) >= 4 and s[1] != s[2]: j = 6 - len(s) + 1; a = a[:j] + a[j + 1] + a[j] + a[j + 2:]; L[i] = L[i][:29] + a + L[i][35:]; return L
wr('samples/paper/march61.txt', paper(DK + '/march61.deck', BD + '/march61.board', swap))
# decks from upstate: lace, engineers' formulas, sales read by a real reader
X = cards(DK + '/sales.deck')[:25]; X[6][11] = P_.H(12, 5, 7); X[6][70] = P_.H(1, 2); X[15] = [4095] * 80; X[20][34] |= P_.H(12); wr(DK + '/upstate1.holes', holes(X)); P_.setcode('engineers'); E = [[P_.CODE[c] for c in l.ljust(80)] for l in ("X=(A+B)/2", "Y=SQRT(X**2+1.0)", "PRINT 5,X,Y", "FORMAT('X=',F8.3)")]; P_.setcode('office'); wr(DK + '/upstate3.holes', holes(E))
# s1
wr(C + 's1/d/some.csv', "Abel Stove Co,21,100,-350\nBaker & Sons #2,7,4711,1240\n,112,,\nzane,0,0,-0\nMiami $%*@<.,/-,999,1,-9\n".replace('.,/-', './-')); wr(C + 's1/d/some.layout', '1-18 name\n19-21 dept number\n\n30-33 item number\n34-40 amount signed\n'); wr(C + 's1/d/one.layout', '5 a signed\n80 b\n'); wr(C + 's1/d/one.csv', '-1,x\n-0,\n7,/\n-9,-\n')
many('s1_punch', 'punch | {d}/some.csv | --layout | {d}/some.layout | --out | {w}/a.deck\ncat | {w}/a.deck\npunch | {d}/one.csv | --layout | {d}/one.layout | --out | {w}/b.deck\ncat | {w}/b.deck\npunch | {h}/sales.csv | --layout | {h}/sales.layout | --out | {w}/c.deck\ncat | {w}/c.deck', (1, 10), d=C + 's1/d', h='samples/data')
wr(C + 's1/k/all.deck', ' 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ&-/{}.$,#<*%@\n\nabc\n' + ' ' * 79 + 'R\n'); many('s1_show', ''.join(f'show | {{k}}/all.deck | --card | {i}\n' for i in (1, 2, 3, 4)) + 'show | {s}/sales.deck | --card | 17', (1, 10), k=C + 's1/k', s=DK)
many('s1_number', '!punch | {d}/some.csv | --layout | {d}/some.layout | --number | --out | {w}/a.deck\ncat | {w}/a.deck', (1, 10), d=C + 's1/d')
B1 = {'long.csv': ('a,1,2,3\nabcdefghijklmnopqrstu,1,2,3\n', 2), 'number.csv': ('a,1,2,3\nb,1x,2,3\n', 2), 'commas.csv': ('a,1,2\n', 1), 'char.csv': ('a!b,1,2,3\n', 1), 'minus.csv': ('a,-1,2,3\n', 1)}
for n, (t, l) in B1.items(): wr(f'{C}s1/bad/{n}', t)
wr(C + 's1/bad/ok.layout', rd(C + 's1/d/some.layout')); wr(C + 's1/bad/twice.layout', '1-18 name\n18-21 dept number\n30-33 item number\n34-40 amount\n'); wr(C + 's1/bad/col.layout', '1-18 name\n\n70-81 dept number\n'); wr(C + 's1/bad/ok.csv', 'a,1,2,3\n'); wr(C + 's1/bad/c.deck', 'ABC\nAB~C\n'); wr(C + 's1/bad/l.deck', 'A' * 80 + '\n' + 'A' * 81 + '\n')
mist('s1_mistakes', ''.join(f'{n}:{l}: | punch | {{b}}/{n} | --layout | {{b}}/ok.layout | --out | {{b}}/x.deck\n' for n, (t, l) in B1.items()) + 'twice.layout:2: | punch | {b}/ok.csv | --layout | {b}/twice.layout | --out | {b}/x.deck\ncol.layout:3: | punch | {b}/ok.csv | --layout | {b}/col.layout | --out | {b}/x.deck\nc.deck:2:3: | show | {b}/c.deck | --card | 1\nl.deck:2:81: | show | {b}/l.deck | --card | 1', (1, 10), b=C + 's1/bad')
pics = '\n'.join(ref('show', C + 's1/k/all.deck', '--card', str(i)) for i in (4, 1, 2, 3)); L = pics.split('\n'); L[1] = '   NOT WHAT THE HOLES SAY'; wr(C + 's1/k/pics.txt', '\n'.join(L)); many('s1_read', 'read | {k}/pics.txt | --out | {w}/r.deck\ncat | {w}/r.deck', (1, 10), k=C + 's1/k')
# s2
poc = lambda q, zs: ''.join(f'cat | {{w}}/{q}/{z}.deck\n' for z in zs)
wr(C + 's2/k/mix.deck', ''.join(f'{c}{i % 3} {i:02}\n' for i, c in enumerate(random.Random(2).sample(' 0123456789ABCIJKRSTZ&-/{}.$,#<*%@' * 2, 60)))); many('s2_pockets', 'sort | {k}/mix.deck | --column | 1 | --out | {w}/a\n' + poc('a', [*'9876543210R']) + 'sort | {k}/mix.deck | --column | 1 | --zone | --out | {w}/b\n' + poc('b', ['12', '11', '0', 'R']), (2, 10), k=C + 's2/k')
many('s2_field', 'sort | {s}/sales.deck | --field | 21-23 | --out | {w}/a.deck\ncat | {w}/a.deck\nsort | {s}/stairs.deck | --field | 73-80 | --out | {w}/b.deck\ncat | {w}/b.deck\nsort | {k}/mix.deck | --field | 2 | --out | {w}/c.deck\ncat | {w}/c.deck', (2, 10), s=DK, k=C + 's2/k')
many('s2_letters', 'sort | {s}/sales.deck | --field | 1-12 | --letters | --out | {w}/a.deck\ncat | {w}/a.deck\nsort | {k}/mix.deck | --field | 1-2 | --letters | --out | {w}/b.deck\ncat | {w}/b.deck', (2, 10), s=DK, k=C + 's2/k'); wr(C + 's2/k/long.deck', ''.join(f'{i * 7919 % 1301:04}\n' for i in range(1301))); many('s2_minutes', 'sort | {k}/long.deck | --field | 1-4 | --out | {w}/a.deck\nsort | {k}/long.deck | --field | 4 | --out | {w}/b.deck', (2, 10), k=C + 's2/k')
srt = lambda D, a, b: [c for c in P_.sortfield(D, a, b, False, P_.Shop())[0]]
for n, q in (('a', cards(DK + '/sales.deck')), ('b', cards(DK + '/returns.deck'))): q = srt(q, 21, 23); q[0][20:23] = [0, 0, 0]; wr(f'{C}s2/m/{n}.deck', P_.text(q, 'x.deck'))
wr(C + 's2/m/wrong.deck', 'A 12\nB 17\nC 16\nD 01\n'); wr(C + 's2/m/right.deck', 'A 12\nB 12\nC 16\n'); many('s2_merge', 'merge | {m}/a.deck | {m}/b.deck | --field | 21-23 | --out | {w}/m.deck\ncat | {w}/m.deck\nmerge | {m}/right.deck | {m}/right.deck | --field | 3-4 | --out | {w}/n.deck\ncat | {w}/n.deck', (2, 10), m=C + 's2/m'); mist('s2_mistakes', 'wrong.deck: card 3 is out of order | merge | {m}/wrong.deck | {m}/right.deck | --field | 3-4 | --out | {m}/x.deck\nwrong.deck: card 3 is out of order | merge | {m}/right.deck | {m}/wrong.deck | --field | 3-4 | --out | {m}/x.deck', (2, 10), m=C + 's2/m')
# s3
BO = {
 'good': 'card 1-5 -> print 10-14\nemit * -> print 1-3\n', 'split': 'card 1 -> print 1-5\nprint 7 -> card 2\ncard 2 -> print 9\n',
 'lines': '# a\ncard 1-5 -> print 1-4\ncard 1 -> print 121\ncard 81 -> print 3\ncard 1 print 2\ncard 5-1 -> print 1-5\npickup 9 -> x 1\ncommon 1.11 -> print 5\ncard 1 -> printer 4\nemit AB -> print 4\n',
 'always': 'card 10 -> print 5\ncard 30 -> print 5\nemit A -> print 5\n', 'round': 'card 10 -> print 5\nprint 5 -> print 6\nprint 6 -> print 7\ncard 11 -> print 7\n',
 'when': 'x 35 -> pickup 1\ncard 10 -> common 1.1\ntransferred 1.1 -> print 4\ncard 30 -> print 4\nnormal 1.1 -> print 9\n',
 'both': 'x 35 -> pickup 1\nx 20 -> pickup 2\ncard 10 -> common 1.1\ntransferred 1.1 -> common 2.1\ntransferred 2.1 -> print 4\ncard 30 -> print 4\nnormal 1.1 -> print 8\nnormal 2.1 -> print 9\n',
 'same': 'x 35 -> pickup 1-2\ncard 10 -> common 1.1\ntransferred 1.1 -> normal 2.1\ncommon 2.1 -> print 4\ncard 30 -> print 4\nnormal 1.1 -> print 8\n',
 'same2': 'x 35 -> pickup 1\nx 36 -> pickup 2\ncard 10 -> common 1.1\ntransferred 1.1 -> normal 2.1\ncommon 2.1 -> print 4\ncard 30 -> print 4\nnormal 1.1 -> print 8\n',
 'offonly': 'card 10 -> common 3.1\nnormal 3.1 -> print 1\ntransferred 3.1 -> print 2\ncard 11 -> transferred 3.2\ncommon 3.2 -> print 3\n',
 'backwards': 'x 5 -> pickup 1\ncard 1 -> normal 1.1\ncard 2 -> transferred 1.1\ncommon 1.1 -> print 1\ncard 3 -> normal 1.2\ncard 3 -> transferred 1.3\ncommon 1.2-3 -> print 1-2\n',
 'pickups': 'card 5 -> pickup 1\nx 5 -> pickup 2\nx 6 -> pickup 2\nx 7 -> common 1.1\nnormal 1.1 -> pickup 3\nx 8 -> pickup 4\nemit 1 -> print 1\nemit 1 -> pickup 5\ncard 1 -> print 1\n',
 'nowhere': 'card 40-42 -> normal 1.1-3\nemit Z -> common 2.1\nx 9 -> transferred 1.5\ncard 1 -> print 1\ncommon 2.2 -> print 2\nprint 6 -> print 7\n',
 'circle': 'x 1 -> pickup 1\nx 2 -> pickup 2\ncommon 1.1 -> normal 2.1\ncommon 2.1 -> normal 1.1\ncard 4 -> transferred 1.1\ncard 5 -> transferred 2.1\ntransferred 2.1 -> print 1\n',
 'three': 'x 70 -> pickup 1\nx 12 -> pickup 2\nx 40 -> pickup 3\ncard 1 -> common 1.1, 2\n'.split('card 1 ->')[0] + 'card 1 -> common 1.1\ncard 1 -> common 2.1\ntransferred 1.1 -> common 3.1\ntransferred 2.1 -> common 3.2\ntransferred 3.1-2 -> print 5-6\ncard 2 -> print 5-6\n'}
for n, t in BO.items(): wr(f'{C}s3/boards/{n}.board', t)
for nm, ns in (('lines', ['good', 'split', 'lines']), ('pickups', ['pickups']), ('wires', [n for n in BO if n not in ('good', 'split', 'lines', 'pickups')])): many('s3_' + nm, ''.join(f'!board | {{b}}/{n}.board\n' for n in ns) + ('!board | {h}/smoke.board\n!board | {h}/list.board' if nm == 'wires' else ''), (3, 10), b=C + 's3/boards', h=BD)
wr(C + 's3/k/x.deck', '1234}ABCDEFGHIJKL\n12345MNO  -&{}\n1234RA-}\n\n&$.,#@\n'); wr(C + 's3/b/sel.board', 'x 5 -> pickup 1\nx 8 -> pickup 2\ncard 1-5 -> common 1.1-5\nnormal 1.1-5 -> print 1-5\ntransferred 1.1-5 -> common 2.1-5\nnormal 2.1-5 -> print 11-15\ntransferred 2.1-5 -> print 21-25\nemit / -> print 30\nx 8 -> print 32\ncard 6-12 -> print 34-40\ncard 1 -> print 42-44\n')
many('s3_tab', 'tab | {s}/sales.deck | --board | {h}/list.board\ntab | {k}/x.deck | --board | {b}/sel.board\ntab | {k}/x.deck | --board | {g}/good.board', (3, 10), s=DK, h=BD, k=C + 's3/k', b=C + 's3/b', g=C + 's3/boards')
many('s3_smoke', '!tab | {s}/sales.deck | --board | {h}/smoke.board\n!tab | {s}/sales.deck | --board | {g}/always.board', (3, 10), s=DK, h=BD, g=C + 's3/boards')
# s4
wr(C + 's4/d/wide.layout', '1-60 name\n61-72 b number\n73-80 amount signed\n'); wr(C + 's4/d/wide.csv', 'Abel,5,-12345678\nBaker,123456789012,7\n,,\n'); many('s4_wide', 'punch | {d}/wide.csv | --layout | {d}/wide.layout | --out | {w}/a.deck\ncat | {w}/a.deck\nshow | {w}/a.deck | --card | 1', (4, 10), d=C + 's4/d'); mist('s4_refused', 'nobody here numbers cards | punch | {d}/some.csv | --layout | {d}/some.layout | --number | --out | {d}/x.deck', (4, 10), d=C + 's1/d'); many('s4_nothing', 'punch | {d}/some.csv | --layout | {d}/some.layout | --number | --out | {w}/a.deck\ncat | {w}/a.deck', (4, 10), d=C + 's1/d')
many('s4_stairs', 'show | {s}/stairs.deck | --card | 1\nsort | {s}/stairs.deck | --field | 73-80 | --out | {w}/b.deck\ncat | {w}/b.deck\nsort | {w}/b.deck | --field | 1 | --letters | --out | {w}/c.deck\ncat | {w}/c.deck', (4, 10), s=DK)
# s5
A_ = lambda v: (f'{abs(v):08}'[:7] + ('}JKLMNOPQR'[abs(v) % 10] if v < 0 else str(v % 10)))
W = {'zero': [5, -5], 'zero2': [-5, 5], 'minuszero': [-5, 5, 3], 'around': [99999998, 5], 'red': [89999999, 1], 'black': [89999999], 'deep': [-99999999, -1], 'none': [], 'nothing': [0], 'long': [60000000, 60000000, -30000001, 7], 'minus0': [-1, 1, -1, 1]}
for n, v in W.items(): wr(f'{C}s5/wheels/{n}.deck', ''.join(A_(x) + '\n' for x in v))
wr(C + 's5/b/wheels.board', 'card 1-8 -> counter 1.1-8\nx 8 -> minus 1\ncounter 1 at final\ntotal 1.1-8 -> print 11-18\ncr 1.1-2 -> print 20-21\ncard 1-8 -> print 1-8\n'); many('s5_wheels', ''.join(f'tab | {{d}}/{n}.deck | --board | {{b}}/wheels.board\n' for n in W), (5, 10), d=C + 's5/wheels', b=C + 's5/b')
wr(C + 's5/k/lev.deck', 'A11 005\nA11 01K\nA12 003\nB12 0 4\nB12 #A}\nB13 1-2\nC13 00{\n'); wr(C + 's5/b/lev.board', 'tabulate\ncard 1 -> major 1\ncard 2-3 -> minor 1-2\ncard 5-7 -> counter 1.6-8\ncard 5-7 -> counter 2.6-8\ncard 5-7 -> counter 3.6-8\ncard 5-7 -> counter 4.1-3\nx 7 -> minus 1-3\ncounter 1 at minor\ncounter 2 at minor keep\ncounter 3 at major\ncounter 4 at final\nemit 1 -> counter 10.8\ncounter 10 at major keep\ntotal 1.1-8 -> print 1-8\ncr 1.1-2 -> print 9-10\ntotal 2.1-8 -> print 12-19\ncr 2.1 -> print 20\ntotal 3.1-8 -> print 1-8\ntotal 4.1-8 -> print 30-37\ntotal 10.5-8 -> print 40-43\n'); wr(C + 's5/b/lev2.board', rd(C + 's5/b/lev.board').replace('tabulate\n', 'card 1-7 -> print 50-56\n'))
many('s5_levels', 'tab | {s}/sales.deck | --board | {h}/totals.board\nsort | {s}/sales.deck | --field | 21-23 | --out | {w}/s.deck\ntab | {w}/s.deck | --board | {h}/totals.board\ntab | {k}/lev.deck | --board | {b}/lev.board\ntab | {k}/lev.deck | --board | {b}/lev2.board', (5, 10), s=DK, h=BD, k=C + 's5/k', b=C + 's5/b')
B5 = {'minor': 'card 1 -> counter 1.8\ncard 2 -> counter 2.8\ncounter 1 at minor\ncounter 2 at minor\ntotal 1.8 -> print 5\ntotal 2.8 -> print 5\ncard 3 -> minor 1\n', 'apart': 'card 1 -> counter 1.8\ncard 2 -> counter 2.8\ncounter 1 at minor\ncounter 2 at final\ntotal 1.8 -> print 5\ntotal 2.8 -> print 5\ncard 9 -> print 5\ncard 3 -> minor 1\n', 'both': 'card 1 -> counter 1.8\ncounter 1 at major\ntotal 1.7-8 -> print 5-6\ncr 1.1 -> print 6\ncard 1 -> print 9\ncard 2 -> print 9\ntotal 1.1 -> card 2\n', 'never': 'card 1 -> counter 1.8\ntotal 1.8 -> print 5\ncounter 4 at final\ntotal 4.8 -> print 7\ncr 2.1 -> print 8\nx 4 -> minus 6\n', 'minus': 'card 35 -> minus 1\nx 35 -> minus 2\nx 36 -> minus 2\ncard 1 -> counter 1.8\ncounter 1 at final\ntotal 1.8 -> print 1\n', 'empty': 'common 1.1 -> counter 3.8\ncommon 1.2 -> counter 3.7\ncard 1 -> counter 2.8\ncommon 1.3 -> counter 2.7\ncounter 2 at final\ncounter 3 at minor\ntotal 2.1-8 -> print 1-8\ntotal 3.8 -> print 9\nminor 2 -> transferred 1.1\nmajor 1 -> major 2\n', 'lines': 'counter 11 at final\ncounter 1 at noon\ntotal 1.9 -> print 1\ncr 1.3 -> print 2\ncounter 1 at final\ncounter 1 at minor\nminor 11 -> card 1\n'}
for n, t in B5.items(): wr(f'{C}s5/boards/{n}.board', t)
many('s5_boards', ''.join(f'!board | {{b}}/{n}.board\n' for n in B5) + '!board | {h}/totals.board\n!board | {h}/march61.board', (5, 10), b=C + 's5/boards', h=BD); judge('ledger_judge', '1', '4000', st=5); judge('ledger_judge', '2', '3000', st=5)
# s6
wr(C + 's6/k/formulas.deck', "X=(A+B)/2\nC'D'=)\n"); wr(C + 's6/k/office.deck', 'A&B #7 50% <X> @\n'.replace('>', ''))
many('s6_show', 'show | {s}/upstate1.holes | --card | 7\nshow | {s}/upstate1.holes | --card | 16\nshow | {s}/upstate3.holes | --card | 2\ntab | {s}/upstate1.holes | --board | {h}/list.board\ntab | {s}/upstate1.holes | --board | {h}/totals.board', (6, 10), s=DK, h=BD)
many('s6_keep', 'sort | {s}/upstate1.holes | --field | 21-23 | --out | {w}/a.holes\ncat | {w}/a.holes\nsort | {s}/upstate1.holes | --column | 12 | --out | {w}/p\ncat | {w}/p/9.holes\ncat | {w}/p/7.holes\ncat | {w}/p/R.holes\nsort | {s}/sales.deck | --field | 21 | --out | {w}/c.holes\ncat | {w}/c.holes\nsort | {s}/upstate3.holes | --field | 79-80 | --out | {w}/d.deck\ncat | {w}/d.deck', (6, 10), s=DK); many('s6_code', 'show | {s}/upstate3.holes | --card | 2 | --code | engineers\nsort | {s}/upstate3.holes | --field | 79-80 | --code | engineers | --out | {w}/e.deck\ncat | {w}/e.deck\nsort | {k}/formulas.deck | --field | 80 | --code | engineers | --out | {w}/f.holes\ncat | {w}/f.holes\nsort | {w}/f.holes | --field | 80 | --out | {w}/g.deck\ncat | {w}/g.deck\nshow | {k}/office.deck | --card | 1 | --code | office', (6, 10), s=DK, k=C + 's6/k')
many('s6_again', 'sort | {s}/sales.deck | --field | 80 | --out | {w}/c.holes\nsort | {w}/c.holes | --field | 80 | --out | {w}/d.deck\ncat | {w}/d.deck', (6, 10), s=DK)
wr(C + 's6/bad/short.holes', '000' * 80 + '\n\n' + '000' * 79 + '\n'); wr(C + 's6/bad/char.holes', '00g' + '000' * 79 + '\n'); wr(C + 's6/bad/eng.deck', 'ABC\nX=(1)\n'); wr(C + 's6/bad/off.deck', 'A 50%\n'); wr(C + 's6/bad/lace.holes', holes([[0] * 80, [0] * 11 + [P_.H(12, 5, 7)] + [4095] * 68]))
mist('s6_mistakes', 'short.holes:3: | show | {b}/short.holes | --card | 1\nchar.holes:1: | show | {b}/char.holes | --card | 1\ncard 2 column 12: 12-5-7 is not a character | sort | {b}/lace.holes | --field | 1 | --out | {b}/x.deck', (6, 10), b=C + 's6/bad'); mist('s6_other', 'eng.deck:2:2: = is engineers | show | {b}/eng.deck | --card | 1\noff.deck:1:5: % is office | show | {b}/off.deck | --card | 1 | --code | engineers', (6, 10), b=C + 's6/bad'); many('s6_odd', 'odd | {s}/upstate1.holes\nodd | {s}/upstate3.holes\nodd | {b}/lace.holes\nodd | {s}/sales.deck', (6, 10), s=DK, b=C + 's6/bad')
# s7
KEY = {'small': 'on\non\nback\non 3\nback 2\nto 7\nto 0\nback\non 99\nback\nend\nback 2\non\nend\non\nto 6\n', 'march': 'wrong\nback\nback 2\non\nto 130\nend\n', 'sus': 'wrong\nsuspects\n', 'first': 'suspects\non 3\n'}
for n, t in KEY.items(): wr(f'{C}s7/keys/{n}.keys', t)
wr(C + 's7/paper/right.txt', ref('tab', DK + '/march61.deck', '--board', BD + '/march61.board')); wr(C + 's7/paper/short.txt', '\n'.join(rd(C + 's7/paper/right.txt').split('\n')[:-5]) + '\n')
many('s7_small', 'desk | {k}/lev.deck | --board | {b}/lev2.board | --keys | {q}/small.keys\ndesk | {k}/lev.deck | --board | {b}/lev.board | --keys | {q}/small.keys', (7, 10), k=C + 's5/k', b=C + 's5/b', q=C + 's7/keys'); many('s7_march', 'desk | {s}/march61.deck | --board | {h}/march61.board | --keys | {q}/march.keys | --paper | {p}/march61.txt\ndesk | {s}/march61.deck | --board | {h}/march61.board | --keys | {q}/march.keys | --paper | {r}/right.txt\ndesk | {s}/march61.deck | --board | {h}/march61.board | --keys | {q}/march.keys | --paper | {r}/short.txt', (7, 10), s=DK, h=BD, p='samples/paper', q=C + 's7/keys', r=C + 's7/paper')
def left(L): L.pop(70); return L
def put(f):
    def g(L):
        for i in range(40, len(L)):
            x = f(amt(L[i]))
            if x: L[i] = L[i][:29] + x + L[i][35:]; return L
    return g
Z = '}JKLMNOPQR'; CH = {'lost': put(lambda a: a[:5] + str(Z.index(a[5])) if len(a) == 6 and a[5] in Z and int(a[:5] + '0') else None), 'many': put(lambda a: a[:5] + Z[int(a[5])] if a.isdigit() and int(a) else None), 'left': put(lambda a: '000000' if a.isdigit() and int(a) > 99 else None), 'other': put(lambda a: f'{int(a) + 1234567 % 700001:06}'[-6:] if a.isdigit() and int(a) > 99 else None), 'twice': put(lambda a: f'{2 * int(a):06}' if a.isdigit() and 99 < int(a) < 400000 else None)}
for n, f in CH.items(): wr(f'{C}s7/paper/{n}.txt', paper(DK + '/march61.deck', BD + '/march61.board', f))
many('s7_suspects', 'desk | {s}/march61.deck | --board | {h}/march61.board | --keys | {q}/sus.keys | --paper | {p}/march61.txt\n' + ''.join(f'desk | {{s}}/march61.deck | --board | {{h}}/march61.board | --keys | {{q}}/sus.keys | --paper | {{r}}/{n}.txt\n' for n in CH) + 'desk | {s}/march61.deck | --board | {h}/march61.board | --keys | {q}/first.keys', (7, 10), s=DK, h=BD, p='samples/paper', q=C + 's7/keys', r=C + 's7/paper')
judge('desk_judge', '1', 'walk', st=7); judge('desk_judge', '2', 'paper', st=7)
# s8
wr(C + 's8/plain.txt', 'Aiden\tAIDEN\nMary-Jo & Al\tMARY-JO & AL\nDr. Wu, 3/4\tDR. WU, 3/4\n' + 'Abcdefghij ' * 7 + 'Abcdefghij\t' + ('ABCDEFGHIJ ' * 8)[:80] + '\n'); wr(C + 's8/every.txt', "Zoë\tZOE\nNguyễn\tNGUYEN\nSiobhán\tSIOBHAN\nD'Andre\tDANDRE\nD’Andre\tDANDRE\nSøren\tSOREN\nŁucja\tLUCJA\nĐặng\tDANG\nIşıl\tISIL\nWeiß\tWEISS\nÆsa\tAESA\nÞóra\tTHORA\nZoe\u0308\tZOE\nAnne–Lise\tANNE-LISE\n"); judge('card_judge', C + 's8/plain.txt', st=8); judge('card_judge', C + 's8/every.txt', st=8)
mist('s8_ask', 'ask how she writes it on a form | souvenir | ليلى | --out | {d}/x.svg\nask how she writes it on a form | souvenir | 小雨 | --out | {d}/x.svg\nask how she writes it on a form | souvenir | Ana ♥ | --out | {d}/x.svg', (8, 10), d=C + 's1/d')
# s9
def results(folder, job, st=10):
    """one line after the other, with the machines of the other sessions"""
    R_ = {}; o = {}; S = P_.Shop()
    for l in rd(f'{folder}/{job}').split('\n'):
        w = l.split()
        if not w or w[0][0] == '#': continue
        if w[1:3] == ['=', 'deck']: R_[w[0]] = cards(f'{folder}/{w[3]}')
        elif w[0] == 'sort': R_[w[1]] = P_.sortfield(R_[w[1]], *P_.field(w[2]), len(w) > 3, S)[0]
        elif w[0] == 'tab': o[w[4]] = ''.join(x + '\n' for x, *_ in P_.listing(P_.board(f'{O}/{folder}/{w[2]}', S), R_[w[1]]).out)
        elif w[0] == 'keep': o[w[3]] = P_.text(R_[w[1]], w[3])
        elif w[2] == 'copy': R_[w[0]] = R_[w[3]][:]
        else: R_[w[0]] = P_.merge(R_[w[3]], R_[w[4]], *P_.field(w[5]), 'a', 'b')
    return o
J2 = C + 's9/big'; r = random.Random(9)
for i in range(4): wr(f'{J2}/d{i}.deck', '\n'.join(T.deck(r, 90 + 60 * i)) + '\n')
for b in ('list', 'totals'): wr(f'{J2}/{b}.board', rd(f'{BD}/{b}.board'))
wr(J2 + '/big.job', '# month end 1973\na = deck d0.deck\nb = deck d1.deck\nc = deck d2.deck\nd = deck d3.deck\ntab a list.board -> a1.txt\nsort a 21-23\ntab b list.board -> b1.txt\nsort b 21-23\nsort b 1-8 letters\ntab b list.board -> b2.txt\nsort b 21-23\nab = merge a b 21-23\ne = copy ab\nsort c 24-28\ntab c list.board -> c1.txt\nsort c 21-23\nsort d 21-23\ncd = merge c d 21-23\nall = merge ab cd 21-23\ntab all totals.board -> all.txt\nsort e 24-28\nkeep e -> e.deck\nsort e 35\nkeep e -> e.holes\nkeep all -> all.deck\ntab e list.board -> e.txt\nf = copy e\nsort f 1-20 letters\nkeep f -> f.deck\n')
for n, f, j in (('month', 'samples/jobs', 'month.job'), ('big', J2, 'big.job')):
    for k, t in results(f, j).items(): wr(f'{C}s9/results/{n}/{k}', t)
SH = ('sorter 2, collator 1, tabulator 2, reproducer 1', 'sorter 1, collator 1, tabulator 1, reproducer 1', 'sorter 4, collator 2, tabulator 3, reproducer 2'); judge('job_judge', 'samples/jobs', 'month.job', C + 's9/results/month', '12', '0', *SH, st=9); judge('job_judge', J2, 'big.job', C + 's9/results/big', '8', '0', *SH, st=9); judge('job_judge', J2, 'big.job', C + 's9/results/big', '8', '25', *SH, st=9)
hd = 'a = deck d0.deck\nb = deck d1.deck\n'; B9 = {'nodeck': ('a = deck d7.deck\n', 1), 'noname': (hd + 'sort c 1\n', 3), 'gone': (hd + 'sort a 21\nsort b 21\nm = merge a b 21\nsort a 21\n', 6), 'twice': (hd + 'b = copy a\n', 3), 'word': (hd + 'burn a\n', 3), 'field': (hd + 'sort a 79-81\n', 3), 'board': (hd + 'tab a no.board -> x.txt\n', 3), 'smoke': (hd + '\ntab a smoke.board -> x.txt\n', 4)}
for n, (t, l) in B9.items(): wr(f'{C}s9/bad/{n}.job', t)
for n in ('d0', 'd1'): wr(f'{C}s9/bad/{n}.deck', rd(f'{J2}/{n}.deck'))
wr(C + 's9/bad/smoke.board', rd(BD + '/smoke.board')); wr(C + 's9/bad/ok.job', hd + 'sort a 21\nsort b 21\nm = merge a b 21\nkeep m -> m.deck\n')
mist('s9_mistakes', ''.join(f'{n}.job:{l}: | run | {{b}}/{n}.job | --shop | sorter 1, collator 1, tabulator 1 | --seed | 1 | --out | {{b}}/o\n' for n, (t, l) in B9.items()) + 'there is no collator | run | {b}/ok.job | --shop | sorter 1, tabulator 1 | --seed | 1 | --out | {b}/o', (9, 10), b=C + 's9/bad')
# s10
wr(C + 's10/shops/six.shop', '# The annex\ntabulator wheels 6\ntabulator minus -*\nsorter speed 1\n'); wr(C + 's10/shops/plain.shop', 'sorter speed 900\n'); wr(C + 's10/b/six.board', 'card 3-8 -> counter 1.1-6\nx 8 -> minus 1\ncounter 1 at final\ntotal 1.1-6 -> print 11-16\ncr 1.1 -> print 18\ncard 1-8 -> print 1-8\n')
many('s10_shop', 'sort | {k}/long.deck | --field | 1-4 | --shop | {h}/dale.shop | --out | {w}/a.deck\nsort | {k}/mix.deck | --field | 1 | --shop | {q}/six.shop | --out | {w}/b.deck\nsort | {k}/long.deck | --field | 1 | --shop | {q}/plain.shop | --out | {w}/c.deck\n' + ''.join(f'tab | {{d}}/{n}.deck | --board | {{b}}/six.board | --shop | {s}\n' for n in W for s in ('{h}/dale.shop', '{q}/six.shop')) + 'desk | {d}/zero.deck | --board | {b}/six.board | --shop | {h}/dale.shop | --keys | {y}/small.keys', (10,), k=C + 's2/k', h='samples/shops', q=C + 's10/shops', d=C + 's5/wheels', b=C + 's10/b', y=C + 's7/keys')
wr(C + 's10/b/wide.board', 'card 1-4 -> print 86-89\nx 1 -> pickup 3\ncard 1 -> common 1.6\ncard 1 -> counter 5.1\ncard 1 -> counter 1.7\ncounter 1 at final\ncr 1.2 -> print 3\ncard 2-3 -> print 87-88\n'); many('s10_boards', '!board | {b}/wide.board | --shop | {h}/dale.shop\n!tab | {s}/sales.deck | --board | {e}/totals.board | --shop | {h}/dale.shop\n!board | {e}/list.board | --shop | {h}/dale.shop', (10,), b=C + 's10/b', h='samples/shops', s=DK, e=BD)
many('s10_fits', ''.join(f'!fits | {{{d}}}/{b}.board | --shop | {{{q}}}/{s}.shop\n' for d, b in (('b', 'wide'), ('b', 'six'), ('e', 'totals'), ('e', 'list'), ('e', 'smoke')) for q, s in (('h', 'dale'), ('q', 'six'), ('q', 'plain'))), (10,), b=C + 's10/b', h='samples/shops', e=BD, q=C + 's10/shops')
BS = {'word': ('# a\nsorter speed 9\nsorter colour 7\n', 3), 'zero': ('sorter gather 0\n', 1), 'big': ('tabulator print 1000\n', 1), 'minus': ('\ntabulator minus ~\n', 2), 'long': ('tabulator minus CR-CR\n', 1)}
for n, (t, l) in BS.items(): wr(f'{C}s10/bad/{n}.shop', t)
mist('s10_mistakes', ''.join(f'{n}.shop:{l}: | sort | {{k}}/mix.deck | --field | 1 | --shop | {{b}}/{n}.shop | --out | {{b}}/x.deck\n' for n, (t, l) in BS.items()), (10,), k=C + 's2/k', b=C + 's10/bad')
shutil.rmtree(TMP)
