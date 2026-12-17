"""python3 mkdata.py OUTDIR : writes the generated samples (signs/ but first.sig), check_inputs/ (but tools/) and truth/."""
import sys, os, random, subprocess, shutil, tempfile, re
import signref as R
O = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, 'signref.py'); SRC = os.path.join(HERE, '..', 'samples'); TMP = tempfile.mkdtemp()
R.ROOT = SRC; [R.HANDS.__setitem__(r[0], tuple(map(int, r[1:]))) for r in R.table('hands')]; [R.BODY.__setitem__(r[0], (*map(int, r[1:4]), len(r) > 4)) for r in R.table('body')]
def wr(p, t): p = os.path.join(O, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)
def rd(p): return open(os.path.join(O, p), encoding='utf-8').read()
def ref(*a, stage=10, ok=True):
    r = subprocess.run([sys.executable, '-I', REF, *a], capture_output=True, text=True, env=dict(os.environ, REF_STAGE=str(stage), REF_BUG='', SIGN_ROOT=SRC), cwd=O); assert not ok or r.returncode == 0, (a, r.stderr); return r
def truth(n, *a, stage=10, ok=True): wr('truth/' + n, ref(*a, stage=stage, ok=ok).stdout)
FI = 'samples/signs/first.sig'
if not os.path.exists(os.path.join(O, FI)): wr(FI, open(os.path.join(SRC, 'signs/first.sig'), encoding='utf-8').read())
# s1
wr('check_inputs/s1/one-hand.sig', '''# every kind of posture
SOL
  D  5/a/c@fr(10,8,5) >400 @fr(20,0,10) =50 =50 >1 O
LUNA-2
  D  C/a/i@fr

  # a comment in between
\t  >300 nothing
ÁRBOL
  D  5/af/fb@es(-3,-4,-5) >200 /d/c >200 //a >200 @vi >200 A/b/f@na(0,0,0) >200 //df >200 B/ic/a@oj
NIÑO
  D  B/f/b@vi(15,10,20) =300 >250 @vi(15,0,20)
''')
wr('check_inputs/s1/wrong.sig', '''UNO
  D  B/a/i@es >300 Q
DOS
  D  B/a/a@es
TRES
  D  B/a/i@es >300 //ab
CUATRO
  D  B/a/i@ez
CINCO
  D  B/a/i@es >30x 5
SEIS
  D  B/a/i@es(1,2) =100
siete
  D  B/a/i@es
OCHO
  D  B/a@es
NUEVE
  D  B/a/i@es >0 5
DIEZ
  D  B/a/i@es >300
ONCE
  D  B/a/i@es >300 /fi
DOCE
  D  B/a/i@es >300 /f >200 //b
TRECE
  D  B/a/ic@es(1,2,3) =200 >100 @pe(0,0,40)
UNO
  D  B/a/i@pe
''')
truth('s1_casa.txt', 'read', FI, 'CASA'); truth('s1_first.txt', 'read', FI); truth('s1_all.txt', 'read', 'check_inputs/s1/one-hand.sig', ok=False); truth('s1_wrong_good.txt', 'read', 'check_inputs/s1/wrong.sig', ok=False)
def places(f): return [tuple(map(int, l[len(f) + 1:].split(':')[:2])) for l in ref('read', f, ok=False).stderr.split('\n') if l]
print('ERR1', places('check_inputs/s1/one-hand.sig'), places('check_inputs/s1/wrong.sig')); print(ref('read', 'check_inputs/s1/wrong.sig', ok=False).stderr)
# s2
def fig(name, f, n, t, stage=10):
    r = ref('figure', f, n, '--at', str(t), '--out', TMP + '/f.svg', stage=stage); s = open(TMP + '/f.svg').read()
    wr(f'check_inputs/{name}.txt', ''.join(' '.join((m[1], *re.findall(r'(?:x\d|y\d|cx|cy|r)="([^"]*)"', m[2]))) + '\n' for m in re.finditer(r'<(line|circle)\b([^>]*)/>', s)))
wr('check_inputs/s2/poses.sig', 'ALTO\n  D  Y/a/f@fr(12,14,10) >400 G/i/c@na(4,0,12)\nCERCA\n  D  V/i/c@pe(16,2,14) =200 >300 F/ic/a@pe(4,-12,22)\nLEJOS\n  D  5/f/b@es(20,10,50)\n')
fig('s2/casa_0', FI, 'CASA', 0, 2); fig('s2/casa_100', FI, 'CASA', 100, 2); fig('s2/alto_0', 'check_inputs/s2/poses.sig', 'ALTO', 0, 2); fig('s2/alto_400', 'check_inputs/s2/poses.sig', 'ALTO', 400, 2); fig('s2/cerca_350', 'check_inputs/s2/poses.sig', 'CERCA', 350, 2); fig('s2/cerca_900', 'check_inputs/s2/poses.sig', 'CERCA', 900, 2)
for x in ('casa_0', 'casa_100', 'alto_0', 'alto_400', 'cerca_350', 'cerca_900'): pass
# s3
CL = '''# the sign class of Doña Marta, as I write it down on Thursdays. Invented shapes; for the real ones come on Thursday.

BUENO
  D  B/a/c@bo(4,0,4) >300 //f@es(12,4,0)

CLARO
  D  5/a/c@bo(4,0,4) >300 //f@es(12,4,0)

LIBRO
  D  B/f/i@es(3,-5,0) =100 >350 //a@es(12,-5,0)
  I  =D

CAMINAR   # the hands take turns
  D  ( >200 B/f/b@es(10,0,5) >200 @es(10,-6,0) )*2
  I  =D+200

PREGUNTA
  D  1/a/f@oj(4,-2,12) ( >150 @oj(4,-6,14) >150 @oj(4,-2,12) )*2 =100
  I  5/a/f@mano(-24,-10,0) =200 >200 @mano(-20,-8,0)
  C  ceja:+[0-500] boca:o[100-] cabeza:si[200-400]

PUENTE
  D  U/i/b@es(14,0,0) >500^a8 @es(-6,0,0)
  I  B/d/b@es(-10,-6,0)

LUNES
  D  L/a/f@es(16,0,0) >250 //c

MARTES
  D  L/a/f@es(16,12,0) >250 //c

RISA
  D  Y/a/c@me(6,-2,6) >150 @me(9,-2,6) >150 @me(6,-2,6)
  C  boca:s[0-] ojos:-[0-200] ojos:+[200-300] mirada:d[0-100]
'''
CL = CL.replace('  D  ( >200 B/f/b@es(10,0,5) >200 @es(10,-6,0) )*2', '  D  B/f/b@es(10,-6,0) ( >200 @es(10,0,5) >200 @es(10,-6,0) )*2')
wr('samples/signs/class.sig', CL); CS = 'samples/signs/class.sig'
wr('check_inputs/s3/two.sig', '''TREN
  I  =D+75
  D  U/f/b@ho(-4,0,20) >300^d12 //i@oj(6,0,9) ( =50 >100 5/a/f >150^fa3 B/f/b@ho(-4,2,20) )*3
RELOJ
  D  1/d/b@mano(1,4,2) >160 @mano(-1,4,2) >240 @mano(3,4,0) =100
  I  S/d/b@es(-8,-10,0) >250 @es(-8,0,10) =130 >70 5/d/b@vi(-9,3,12)
  C  mirada:ib[0-200] cabeza:-[0-100] cabeza:+[100-] ceja:-[100-400] boca:m[0-100] ceja:+[400-]
ZURDO
  D  =I
  I  X/a/d@ho(5,5,10) ( >120 //f >120 //d )*2
SOLA
  I  A/a/d@oj
CORTA
  D  B/a/i@es =40
  C  ceja:+[0-]
''')
wr('check_inputs/s3/wrong.sig', '''UNO
  D  B/a/i@es =300
  C  ceja:+[0-400]
DOS
  D  B/a/i@es =300
  C  ceja:+[0-200] boca:a[0-] ceja:-[150-]
TRES
  D  1/a/i@mano(5,0,0) =300
  I  1/a/d@mano(-5,0,0) =200
CUATRO
  D  1/a/i@es =300 >200 @mano
  I  =D
CINCO
  D  B/a/i@es ( >200 @pe ( >200 @vi )*2 )*2
SEIS
  D  B/a/i@es ( >200 @pe )*1
SIETE
  D  B/a/i@es ( >200 @pe
OCHO
  D  B/a/i@es
  D  B/a/i@pe
NUEVE
  C  ceja:+[0-]
DIEZ
  D  B/a/i@es >200^a0 @pe
ONCE
  D  B/a/i@es =300
  C  ceja:+[200-200]
DOCE
  D  B/a/i@es >200^af5 @pe =10
  I  =D+20
  C  boca:a[0-100] boca:o[100-230]
TRECE
  D  B/a/i@es =300
  C  nariz:+[0-]
CATORCE
  D  B/a/i@es =300
  C  boca:x[0-]
QUINCE
  D  B/a/i@es =300
  I  B/a/d@mano >100 @mano =10
''')
def noties(): # one decimal must not depend on how halves are rounded
    for f in (CS, 'check_inputs/s3/two.sig'):
        F = R.File(os.path.join(O, f))
        for s in F.good:
            for L in s.K.values():
                for x in L:
                    for v in x[2].pos: assert R.Fr(v * 10 - R.Fr(1, 2)).denominator != 1, (s.name, v)
noties(); truth('s3_class.txt', 'read', CS); truth('s3_two.txt', 'read', 'check_inputs/s3/two.sig'); truth('s3_wrong_good.txt', 'read', 'check_inputs/s3/wrong.sig', ok=False); print('ERR3', places('check_inputs/s3/wrong.sig')); print(ref('read', 'check_inputs/s3/wrong.sig', ok=False).stderr)
fig('s3/pregunta_450', CS, 'PREGUNTA', 450); fig('s3/risa_250', CS, 'RISA', 250); fig('s3/risa_50', CS, 'RISA', 50)
# s4, s5: many signs
r = random.Random(12); HN = list(R.HANDS); PL = list(R.BODY)
def posture(r):
    while True:
        f, p = r.choice(R.ALLD), r.choice(R.ALLD)
        if not R.dot(R.dirv(f), R.dirv(p)): break
    return [r.choice(HN), f, p, r.choice(PL), r.randint(-14, 14), r.randint(-14, 14), r.randint(0, 24)]
def wp(p): return f'{p[0]}/{p[1]}/{p[2]}@{p[3]}({p[4]},{p[5]},{p[6]})'
def many(n, kinds, seed, stem):
    r = random.Random(seed); P = []
    for _ in range(kinds): P.append([[[posture(r)] + [(r.randint(2, 12) * 50, posture(r)) for _ in range(r.choice((1, 1, 1, 2, 3)))] for _ in range(1 + (r.random() < .45))], r.random()])
    o = []; W = 'CASA MESA PERRO GATO LUZ RIO MONTE PAN SAL MANO OJO VERDE ROJO ANDAR CORRER VER OIR DAR TOMAR NUBE LLUVIA CAFE MAIZ PAPA TIO ABUELA AMIGO CALLE BUS PUERTA'.split()
    for i in range(n):
        q, k = r.choice(P); L = []
        for who, h in zip('DI', q):
            def wob(p):
                p = list(p); p[4] += r.randint(-3, 3); p[5] += r.randint(-3, 3); p[6] += r.randint(-3, 3)
                if r.random() < .12: p[0] = r.choice(HN)
                return p
            L.append(f'  {who}  {wp(wob(h[0]))} ' + ' '.join(f'>{max(50, t + r.choice((-50, 0, 0, 50)))} {wp(wob(p))}' for t, p in h[1:]))
        if len(L) == 1 and k < .25: L.append('  I  =D')
        if r.random() < .2: L.append(f"  C  {r.choice(('ceja:+', 'boca:o', 'cabeza:no'))}[0-]")
        o.append(f'{r.choice(W)}-{i + 1}\n' + '\n'.join(L) + '\n')
    wr(stem, '\n'.join(o))
many(300, 40, 4, 'check_inputs/s4/some.sig'); many(6000, 260, 5, 'check_inputs/s5/many.sig'); SO = 'check_inputs/s4/some.sig'; MA = 'check_inputs/s5/many.sig'
truth('s4_class.txt', 'near', CS, 'BUENO', '--count', '4'); ns = [s.name for s in R.File(os.path.join(O, SO)).good]; wr('check_inputs/s4/ask.txt', '\n'.join(ns[7::60]) + '\n'); wr('truth/s4_some.txt', ''.join(f'== {n}\n' + ref('near', SO, n).stdout for n in ns[7::60])); truth('s4_like.txt', 'near', SO, 'LIBRO', '--like', CS, '--count', '5'); truth('s4_level.txt', 'level', CS, stage=4); truth('s4_level_some.txt', 'level', SO, stage=4)
mn = [s.name for s in R.File(os.path.join(O, MA)).good]; Q = random.Random(9).sample(mn, 20); wr('check_inputs/s5/ask.txt', '\n'.join(Q) + '\n'); shutil.copy(os.path.join(O, MA), TMP + '/m.sig'); ref('index', TMP + '/m.sig'); t = 0; o = ''
for q in Q: x = ref('near', TMP + '/m.sig', q, '--stats'); t += int(x.stderr.split()[1]); o += f'== {q}\n' + x.stdout
wr('truth/s5_many.txt', o); print('compared with index', t, 'of', 5999 * 20)
# s6
wr('samples/signs/with-stars.sig', ''.join(l + '\n' + (f'  * {1 + i % 5}\n' if re.fullmatch('[A-Z]+', l) and i % 4 else '') for i, l in enumerate(CL.rstrip('\n').split('\n')))); ST = 'samples/signs/with-stars.sig'; assert ref('read', ST).stdout == ref('read', CS).stdout
wr('check_inputs/s6/stars.sig', '# *\nUNO\n  * 3\n  D  B/a/i@es   # * 3\n\nDOS   \n  * 1\n\n  D  B/a/i@es >100 @pe\nTRES\n  D  B/a/i@es\n'); wr('check_inputs/s6/bad-star.sig', 'UNO\n  D  B/a/i@es\n  * 3\nDOS\n\n  * 2\n  D  B/a/i@es\nTRES\n  D  B/a/i@es\n'); truth('s6_read.txt', 'read', ST); r_ = ref('clean', 'check_inputs/s6/stars.sig', '--out', TMP + '/c'); wr('truth/s6_clean.txt', open(TMP + '/c', encoding='utf-8').read()); wr('truth/s6_class_clean.txt', CL); ref('clean', ST, '--out', TMP + '/c'); assert open(TMP + '/c', encoding='utf-8').read() == CL; print(r_.stdout, places('check_inputs/s6/bad-star.sig')); truth('s6_bad_good.txt', 'read', 'check_inputs/s6/bad-star.sig', ok=False)
# s7
MO = '''HOMBRO     # from one side of the shoulder to the other: the straight way goes through the joint
  D  B/d/f@ho(30,-2,-9) >600 B/i/c@ho(-28,0,7) =200
VUELTA     # the fingers turn right round
  D  1/a/f@es(10,0,0) >500 1/b/c@es(10,-6,0) >500 1/a/f@es(10,0,0)
  I  =D+100
NUCA
  D  5/i/c@fr(14,4,0) >450 5/ac/af@oj(12,-6,16) =150 >450 5/i/c@fr(14,4,0)
ARCO
  D  U/i/b@es(14,0,0) >500^a8 @es(-6,0,0) >500^b8 @es(14,0,0)
  I  B/d/b@es(-10,-6,0)
LEJOS
  D  B/f/b@es(10,4,18) >400 B/a/f@pe(22,8,12) =100 >700 B/f/i@es(14,-12,14)
  I  B/f/b@es(-10,4,18) >400 B/a/f@pe(-22,8,12) =100 >700 B/f/d@es(-14,-12,14)
CRUCE
  D  S/di/c@es
CRUZ
  D  B/ai/c@pe(-14,4,12) =200 >500 B/ad/f@es(26,8,0)
  I  B/ad/c@pe(14,0,9) =200 >500 B/ai/f@es(-26,8,0)
IMPOSIBLE
  D  B/a/f@es >300 B/a/f@es(0,0,40)
DOBLADA
  D  B/a/f@es >300 B/c/a@es(12,0,30)
'''.replace('CRUCE\n  D  S/di/c@es\n', '')
wr('check_inputs/s7/move.sig', MO); assert not R.File(os.path.join(O, 'check_inputs/s7/move.sig')).errs, [(e.l,e.c,e.m) for e in R.File(os.path.join(O, 'check_inputs/s7/move.sig')).errs]; MV = 'check_inputs/s7/move.sig'
def keys(name, f, names):
    F = R.File(os.path.join(O, f)); o = []; t0 = 0
    for i, n in enumerate(names):
        s = F.by[n]; t0 += 300 if i else 0
        for k in 'DI':
            for t, kd, p, a, ms in s.K.get(k) or [(0, 'go', R.rest(k), None, 0)]:
                b = tuple(a[1] * c for c in R.unit(R.dirv(a[0]))) if a else (0, 0, 0); o.append((t0 + t, k, f"{t0 + t} {k} {'go' if not t else kd} " + ' '.join(f'{float(x):.4f}' for x in (*p.pos, *R.unit(R.dirv(p.f)), *b))))
        t0 += s.ms
    wr(f'check_inputs/s7/{name}.txt', ''.join(x[2] + '\n' for x in o)); z = ref('motion', f, *names, '--out', TMP + '/m.tsv', ok=False); print(name, z.stderr.strip() or subprocess.run([sys.executable, os.path.join(HERE, '..', 'check_inputs/tools/motion_judge.py'), os.path.join(O, f'check_inputs/s7/{name}.txt'), TMP + '/m.tsv'], capture_output=True, text=True).stdout.strip())
for n in ('HOMBRO', 'VUELTA', 'NUCA', 'ARCO', 'LEJOS', 'CRUZ'): keys(n.lower(), MV, [n])
keys('story', MV, ['CRUZ', 'HOMBRO', 'ARCO', 'NUCA', 'LEJOS']); keys('class', CS, ['BUENO', 'LIBRO', 'CAMINAR', 'PREGUNTA', 'PUENTE', 'RISA'])
for n in ('IMPOSIBLE', 'DOBLADA'): print(ref('motion', MV, n, '--out', TMP + '/m', ok=False).stderr.strip())
# s8
def variant(txt, name, *subs):
    t = re.search(r'(?ms)^' + name + r'\b.*?(?=^\S|\Z)', txt)[0]
    for a, b in subs: assert a in t, (name, a); t = t.replace(a, b)
    return t
PA = CL + variant(CL, 'LUNES', ('LUNES', 'JUEVES'), ('(16,0,0)', '(17,-2,1)')) + variant(CL, 'LUNES', ('LUNES', 'DOMINGO'), ('L/a/f', 'L/d/f')) + variant(CL, 'RISA', ('RISA', 'LLANTO'), ('boca:s', 'boca:a')) + variant(CL, 'PUENTE', ('PUENTE', 'ARCOIRIS'), ('^a8', '^a12')) + variant(CL, 'LIBRO', ('LIBRO', 'PUERTA'), ('=D', 'B/f/d@es(-3,-5,0) =100 >350 //a@es(-12,-5,0)')) + variant(CL, 'LUNES', ('LUNES', 'TARDE'), ('>250', '>260')) + variant(CL, 'MARTES', ('MARTES', 'ENERO'), ('L/a/f', 'G/a/f'), ('(16,12,0)', '(16,10,0)')) + variant(CL, 'BUENO', ('BUENO', 'GRACIAS'), ('B/a/c', 'B/a/f')) + 'NORTE\n  D  1/af/d@es =200\nFRENTE\n  D  1/fa/d@es(0,2,0) =200\nSUR\n  D  1/fa/i@es(0,2,0) =200\n'
wr('check_inputs/s8/pairs.sig', PA); truth('s8_class.txt', 'pairs', CS); truth('s8_pairs.txt', 'pairs', 'check_inputs/s8/pairs.sig'); print(rd('truth/s8_pairs.txt'))
# s9
for n, f in (('class', CS), ('two', 'check_inputs/s3/two.sig'), ('move', MV), ('some', SO), ('one', 'check_inputs/s1/one-hand.sig')):
    ref('upgrade', f, '--out', TMP + '/u', ok=False)
    if n == 'one': continue
    u = open(TMP + '/u', encoding='utf-8').read(); wr(f'truth/s9_{n}.txt', u); assert ref('read', TMP + '/u').stdout == ref('read', f).stdout, n; assert ref('read', TMP + '/u', '--zurda').stdout == ref('read', f, '--zurda').stdout
    shutil.copy(TMP + '/u', TMP + '/u2'); assert ref('upgrade', TMP + '/u2', '--out', TMP + '/u3').stdout == 'already 2\n' and open(TMP + '/u3', encoding='utf-8').read() == u
N2 = '''notacion 2
# written new, not converted
TOMAS   # he is left-handed and this is his name
  F  V/ao/f@oj(2,-2,8) =80 >300^o6 V/a/e@ho(5,-10,12) >200 //ef
  S  5/b/c@mano(30,-12,2) >250 @mano(34,-8,2)
  C  mirada:d[0-200] boca:o[200-]

AMIGO
  S  =F+50
  F  X/e/b@pe(6,0,8) ( >120 @pe(2,0,8) >120 @pe(6,0,8) )*2

SOLO-DOS
  F  =S
  S  1/a/e@es(5,0,0) >200 @es(9,4,0)
'''
wr('check_inputs/s9/new.sig', N2); wr('samples/signs/tomas.sig', N2.split('\nSOLO-DOS')[0]); truth('s9_new_read.txt', 'read', 'check_inputs/s9/new.sig'); truth('s9_new_zurda.txt', 'read', 'check_inputs/s9/new.sig', '--zurda'); truth('s9_old_zurda.txt', 'read', 'check_inputs/s3/two.sig', '--zurda')
wr('check_inputs/s9/wrong.sig', 'notacion 2\nUNO\n  F  B/a/i@es\nDOS\n  D  B/a/o@es\nTRES\n  F  B/a/o@es(1,2,3) >100^oe5 @pe\nCUATRO\n  F  B/a/o@es =100\n  C  mirada:o[0-]\nCINCO\n  F  B/a/o@es\n  S  =D\nSEIS\n  F  B/ao/c@es(-1,0,0)\n'); truth('s9_wrong_good.txt', 'read', 'check_inputs/s9/wrong.sig', ok=False); print('ERR9', places('check_inputs/s9/wrong.sig'))
r_ = ref('figure', 'check_inputs/s9/new.sig', 'TOMAS', '--at', '400', '--zurda', '--out', TMP + '/f.svg'); s_ = open(TMP + '/f.svg').read(); wr('check_inputs/s9/tomas_400.txt', ''.join(' '.join((m[1], *re.findall(r'(?:x\d|y\d|cx|cy|r)="([^"]*)"', m[2]))) + '\n' for m in re.finditer(r'<(line|circle)\b([^>]*)/>', s_)))
# s10
D10 = '''ABUELA
  D  5/a/c@es(8,-5,0) >300 @es(8,-8,4) =100
PERRO
  D  U/f/b@es(6,0,0) ( >120 X >120 U )*2
  I  B/f/b@mano(-14,-6,0)
MIRAR
  D  V/f/b@es =50 >400 @es(5,5,5) >400 @es(10,0,0) =100
DAR
  D  O/f/i@es(0,0,0) >500^a4 5/f/i@es(0,0,10)
  I  O/f/d@mano(-12,0,0)
  C  ceja:+[0-]
CASA
  D  B/a/i@es(12,8,0) >300 @es(12,-5,0) =100
  I  =D
SUENO
  D  5/a/c@fr(6,0,4) >500 S
PUNTO
  D  1/f/b@es =100
'''
wr('samples/signs/story.sig', D10); DS = 'samples/signs/story.sig'; wr('samples/signs/grandmother.txt', '# the grandmother and the dog\nABUELA:1 PERRO:2\nMIRAR(1,2) CASA\n'); wr('check_inputs/s10/long.txt', 'CASA ABUELA:1 PERRO:2 2   # he is there\n\nMIRAR(1,2) MIRAR(2,1)\nPERRO:3 DAR(1,3) 3 SUENO:4 4\nDAR(3,4) ABUELA:2 1 MIRAR(4,2) PERRO CASA:1\n')
wr('check_inputs/s10/wrong.txt', '2 ABUELA:1\nGATO MIRAR(1,2) PERRO:2 1\nPUNTO(1,2) PERRO(2,4) DAR(3,4)\n  2 casa 3\n'); truth('s10_story.txt', 'phrase', DS, 'samples/signs/grandmother.txt'); truth('s10_long.txt', 'phrase', DS, 'check_inputs/s10/long.txt'); z = ref('phrase', DS, 'check_inputs/s10/wrong.txt', ok=False); print(z.stdout, z.stderr)
shutil.rmtree(TMP)
