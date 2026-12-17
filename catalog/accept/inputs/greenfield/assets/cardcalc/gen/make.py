"""Makes cardcalc's programs, the manual's worked examples, the newsletter, check inputs and truth.  python3 -I gen/make.py   (standard library + g++ for gen/k61.cpp; arithmetic is checked against gen/arith.py)"""
import os, random, subprocess, sys, shutil, tempfile, re
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import arith as Q
A = os.path.dirname(H); R = random.Random(18); TMP = tempfile.mkdtemp()
def p(f): return os.path.join(A, f)
def w(f, t): os.makedirs(os.path.dirname(p(f)), exist_ok=True); open(p(f), 'w', encoding='utf-8', newline='').write(t)
def ref(*a, ok=(0,), s=10, env={}, cwd=None, err=False):
    r = subprocess.run([sys.executable, '-I', os.path.join(H, 'refcli.py')] + [str(x) for x in a], capture_output=True, text=True, cwd=cwd, env={**os.environ, 'REF_S': str(s), 'REF_BUG': '', **env}); assert r.returncode in ok, (a, r.returncode, r.stderr[:400]); return r.stderr if err else r.stdout
def prog(f, body, head=''):
    """body: keys divided by blanks; operands directly after a colon"""
    w(f, (f'# {head}\n' if head else '') + ''.join(f'{i:03d} {k.replace(":", " ")}\n' for i, k in enumerate(body.split()))); return len(body.split())

# ---- her... his programs
FARE = 'LBL:A STO:01 4 - X<0? CLX 1 . 8 * 1 3 + FIX:2 RTN'
LOAN = '''LBL:A STO:01 RTN LBL:B STO:02 RTN LBL:C 1 2 / 1 0 0 / STO:03 RTN
LBL:D RCL:03 X=0? GTO:1 1 + RCL:02 CHS YX CHS 1 + RCL:03 XY / RCL:01 * STO:04 RTN LBL:1 RCL:01 RCL:02 / STO:04 RTN
LBL:E RCL:02 STO:00 RCL:01 STO:05 ADV LBL:2 RCL:05 RCL:03 * PRX RCL:04 - CHS STO- 05'''
LOAN = LOAN.replace('STO- 05', 'STO-:05') + ' RCL:05 PRX ADV DSZ GTO:2 RTN'
PRIME = 'LBL:A STO:01 2 STO:02 LBL:1 RCL:01 RCL:02 / FRAC X=0? GTO:2 1 STO+:02 RCL:02 SQ RCL:01 X<Y? GTO:3 GTO:1 LBL:2 RCL:02 RTN LBL:3 RCL:01 RTN'
STAT = 'LBL:A STO:01 STO+:11 SQ STO+:12 1 STO+:10 RCL:10 RTN LBL:B RCL:11 RCL:10 / PRX RTN LBL:C RCL:12 RCL:11 SQ RCL:10 / - RCL:10 1 - / SQRT PRX RTN LBL:D 0 STO:10 STO:11 STO:12 RTN'
DEEP = 'LBL:A 1 STO+:01 GSB:1 1 0 STO+:01 RTN LBL:1 2 STO+:01 GSB:2 2 0 STO+:01 RTN LBL:2 3 STO+:01 GSB:3 3 0 STO+:01 RTN LBL:3 4 STO+:01 GSB:4 4 0 STO+:01 RTN LBL:4 5 STO+:01 RTN LBL:B 1 STO+:02 GSB:2 5 0 STO+:02 RTN'
TWICE = 'LBL:A GTO:5 1 1 RTN LBL:5 1 PRX GTO:5 9 9 RTN LBL:5 2 PRX RTN LBL:B X<0? GTO:5 3 PRX RTN LBL:5 4 RS 5 PRX'
S_ = 'samples/programs/'; prog(S_ + 'fare.prog', FARE, 'jeepney: 13 pesos for 4 km, 1.80 for each km after. km A'); prog(S_ + 'loan.prog', LOAN, 'principal A, months B, percent a year C, D gives the payment, E prints interest and what is left'); prog(S_ + 'prime.prog', PRIME, 'number A: its smallest divisor'); prog(S_ + 'statistics.prog', STAT, 'x A x A ... B mean, C standard deviation, D begin again')
w(S_ + 'old_fare.prog', ''.join(f'{i:03d} {k}\n' for i, k in enumerate('LBL A|store 01|4|minus|X<0?|clear|1|.|8|times|1|3|plus|FIX 2|RTN'.split('|'))) + '# clear is CLX here, and store 01 is never read\n')
w('samples/keys/monday.key', '# the electricity bill, as I do it\n412.6 ENTER 377.9 minus     # kWh\nstore 01\n11.8569 times\nenter 12 percent plus   # VAT\nrecall 01 over\n')
w('check_inputs/p/twice.prog', open(p(S_ + 'fare.prog')).read()); os.remove(p('check_inputs/p/twice.prog'))
prog('check_inputs/s2/twice.prog', TWICE); prog('check_inputs/s2/deep.prog', DEEP); prog('check_inputs/s2/ends.prog', 'LBL:A 1 LBL:1 1 STO+:05 5 RS 6 ENTER 7 X=Y? 8 X<Y? 9 + DSZ GTO:1 RCL:05 EEX 2 CHS'); prog('check_inputs/s2/error.prog', 'LBL:B 3 STO:01 LBL:A 1 STO-:01 RCL:01 INV PRX GTO:A'); prog('check_inputs/s2/forever.prog', 'LBL:A 1 + GTO:A')
w('check_inputs/s2/wrong.prog', '000 LBL A\n001 STO\n002 STO 20\n003 +\n004 sinus\n005 GTO F\n006 2 3\n# fine\n\n008 RTN\n')

# s1: rows `keys TAB display`; the checker's adapter runs each alone
ROWS = ['2 ENTER 3 +', '2', '2.', '.5', '1.50 CHS', '1.5 EEX 3', '1.5 EEX 3 CHS', 'EEX', 'EEX 4 5 6', '1 2 3 4 5 6 7 8 9 0 1 2', '1.2.3', '3 ENTER 4 - ', '3 ENTER 4 XY -', '12 ENTER 4 /', '1 ENTER 2 ENTER 3 ENTER 4 + + +', '1 ENTER 2 ENTER 3 ENTER 4 + + + +', '5 ENTER 6 CLX 7 +', '5 ENTER + ', '4 SQRT 9 *', '3 SQ 2 + LASTX', '3 ENTER 5 * LASTX', '8 ENTER 2 - CHS LASTX', '1 ENTER 2 ENTER 3 ENTER 4 RDN', '1 ENTER 2 ENTER 3 ENTER 4 RDN RDN RDN', '250 ENTER 12 PCT', '250 ENTER 12 PCT +', '7 STO 05 CLX RCL 05 RCL 05 *', '7 STO 05 2 STO* 05 3 STO- 05 4 STO/ 05 RCL 05', '9 STO 19 CLRG RCL 19', '3.7 CHS INT', '3.75 CHS FRAC', '3.75 CHS ABS', 'PI FIX 5', 'PI 2 * FIX 3', '0 INV', '0 INV 5', '0 INV 5 6', '9 CHS SQRT', '9 CHS SQRT CLX', '1 ENTER 0 / + ', '2 ENTER 5 0 INV CLX +', '1 EEX 60 ENTER *', '1 EEX 60 CHS ENTER *', '0.125 FIX 2 ENTER', '.004 CHS ENTER', '1234.5 FIX 0 ENTER', '1234.5 SCI 2 ENTER', '.00012345 SCI 3 ENTER', '9999999999 FIX 4 ENTER', '9999999999 ENTER 1 +', '123456.789 FIX 6 ENTER', '0 SCI 4 ENTER', '99.96 FIX 1 ENTER', '999.6 SCI 2 ENTER', '5 ENTER 3 X 2' if 0 else '5 ENTER 3 CLR 2 +', '1 EXP FIX 6', '2 ENTER .5 YX FIX 5', '10 LN FIX 4', '6 LASTX +', '3 STO 01 FIX 1 4 +', '2 ENTER CHS 3 +', '4 ENTER PI +', '1.5 CHS 2', '2 CHS CHS 5', '.5 EEX 12 ENTER', '12 STO 00 STO+ 00 RCL 00']
w('check_inputs/s1/keys.txt', '\n'.join(ROWS) + '\n'); w('truth/s1/keys.txt', ''.join(ref('keys', r) for r in ROWS))
for r in ROWS: assert ref('keys', r) == ref('keys', r, s=2), (r, ref('keys', r), ref('keys', r, s=2))     # the same with ordinary floating numbers
w('check_inputs/s1/bill.key', '# a bill\n412.6 ENTER 377.9 -    # kWh\nSTO 01\n11.85 *\nENTER 12 PCT +\r\nRCL 01 /\nFIX 4\n'); w('truth/s1/bill.txt', ref('keys', '--file', p('check_inputs/s1/bill.key'), '--all'))
w('check_inputs/s1/words.txt', '2 enter 3 plus\n10 ENTER 4 swap minus 2 power\n200 ENTER 15 percent plus store 07 clear recall 07 2 over\n5 negative squared root last\n1 ENTER 2 ENTER 3 down whole\npi 2 times log\n1.5 e 3 negative ENTER\n'); w('truth/s1/words.txt', ''.join(ref('keys', r, s=1) for r in open(p('check_inputs/s1/words.txt')).read().splitlines()))

# s2
def runs(f, pr, rows): w(f'check_inputs/{f}.txt', ''.join(f'{P}\t{k}\n' for P, k in rows)); return rows
def table(f, rows, s=10, *opt):
    w(f'check_inputs/{f}.txt', ''.join(f'{P}\t{k}\n' for P, k in rows)); o = ''
    for P, k in rows: o += ref('keys', k, '--prog', p(P), *opt, s=s).replace('\n', ' | ').strip(' |') + '\n'
    w(f'truth/{f}.txt', o)
Pg = lambda n: f'samples/programs/{n}.prog'; Ch = lambda n: f'check_inputs/s2/{n}.prog'
ROW2 = [(Pg('fare'), '2.5 A'), (Pg('fare'), '7.5 A'), (Pg('fare'), '4 A 12 A'), (Pg('loan'), '50000 A 12 B 18 C D'), (Pg('loan'), '50000 A 10 B 0 C D'), (Pg('prime'), '91 A'), (Pg('prime'), '97 A'), (Pg('statistics'), 'D 4 A 7 A 9 A 12 A B'), (Pg('statistics'), 'D 4 A 7 A 9 A 12 A C'), (Ch('twice'), 'A'), (Ch('twice'), '3 B'), (Ch('twice'), '3 CHS B'), (Ch('twice'), '3 CHS B 8'), (Ch('twice'), '3 CHS B 8 RS'), (Ch('twice'), 'RS'), (Ch('twice'), 'C'), (Ch('twice'), 'GTO 5 RS'), (Ch('twice'), 'GTO 5 RS GTO 5 RS RS'), (Ch('ends'), '3 STO 00 A'), (Ch('ends'), '3 STO 00 A 4'), (Ch('ends'), '3 STO 00 A RS'), (Ch('ends'), '3 STO 00 A RS RS RS'), (Ch('error'), 'B'), (Ch('error'), 'B CLX'), (Ch('error'), 'B CLX RCL 01'), (Ch('error'), 'B CLX RTN RS'), (Ch('error'), 'B 5 STO 01 RS CLX RS')]
table('s2/rows', ROW2)
for P, k in ROW2: assert ref('keys', k, '--prog', p(P)) == ref('keys', k, '--prog', p(P), s=2), (P, k)
table('s2/deep', [(Ch('deep'), k) for k in ('A RCL 01', 'B RCL 01', 'B RCL 02', 'B A RCL 01', 'GSB 4 RCL 01', 'GSB 3 RCL 01', 'GTO 2 RS RCL 01')])
w('truth/s2/wrong.txt', '2 3 5 6 7 10\n'); e = ref('keys', '', '--prog', p('check_inputs/s2/wrong.prog'), ok=(2,), err=True); assert ' '.join(re.findall(r'wrong\.prog:(\d+):', e)) == '2 3 5 6 7 10', e

# s3: arithmetic, twice
def num(x): return (f'{x[0] * 1}' and ('' if x[0] > 0 else '')) or ''
def rnd(lo=-12, hi=12, sg=True, d=10): n = R.randrange(1, d + 1); s = str(R.randrange(10 ** (n - 1), 10 ** n)); e = R.randrange(lo, hi + 1); return s, e, sg and R.random() < .4
def small(top, sg=True): s, _, n = rnd(0, 0, sg); return s, -len(s) + R.randrange(-2, top + 1), n
def ks(x): s, e, n = x; return f'{s}{" CHS" if n else ""} EEX {abs(e)}{" CHS" if e < 0 else ""}'
def val(x): s, e, n = x; return Q.norm(-1 if n else 1, int(s), e + 11)
L, T = [], []
def case(k, v): L.append(k); T.append(v)
for op, f in (('+', Q.add), ('-', lambda a, b: Q.add(a, Q.neg(b))), ('*', Q.mul), ('/', Q.div), ('PCT', lambda a, b: (lambda r: (r[0], r[1], r[2] - 2) if r[1] else r)(Q.mul(a, b)))):
    for _ in range(26): a, b = rnd(-3, 3), rnd(-4, 4) if op in '+-' else rnd(); case(f'{ks(a)} ENTER {ks(b)} {op}', f(val(a), val(b)))
for op, f in (('SQRT', Q.sqrt), ('INV', lambda a: Q.div((1, 10 ** 11, 0), a)), ('SQ', lambda a: Q.mul(a, a)), ('LN', Q.ln)):
    for _ in range(18): a = rnd(sg=op in ('SQ', 'INV')); case(f'{ks(a)} {op}', f(val(a)))
for _ in range(30): a = small(2); case(f'{ks(a)} EXP', Q.exp(val(a)))
for _ in range(30): a, b = small(3, False), small(1); case(f'{ks(a)} ENTER {ks(b)} YX', Q.power(val(a), val(b)))
one = (1, 10 ** 11, 0); three = (1, 3 * 10 ** 11, 0); third = Q.div(one, three)
for k, v in (('1 ENTER 3 / 3 *', Q.mul(third, three)), ('1 LN', Q.ln(one)), ('5 ENTER 2 YX', Q.power((1, 5 * 10 ** 11, 0), (1, 2 * 10 ** 11, 0))), ('5 ENTER 2 YX INT', (1, 24 * 10 ** 10, 1)), ('2 SQRT SQ 2 -', Q.add(Q.mul(Q.sqrt((1, 2 * 10 ** 11, 0)), Q.sqrt((1, 2 * 10 ** 11, 0))), (-1, 2 * 10 ** 11, 0))), ('1 EEX 12 ENTER 1 + 1 EEX 12 -', Q.Z), ('1 EEX 11 ENTER .9 + 1 EEX 11 -', None), ('1 ENTER 3 / STO 01 9 STO* 01 3 STO- 01 RCL 01', Q.add(Q.mul(third, (1, 9 * 10 ** 11, 0)), (-1, 3 * 10 ** 11, 0))), ('1 EXP', Q.exp(one)), ('1 CHS EXP', Q.exp(Q.neg(one))), ('229.9 EXP', Q.exp((1, 2299 * 10 ** 8, 2))), ('230 CHS EXP', Q.Z), ('PI FRAC', (1, 141592653590, -1)), ('10 LN EXP 10 -', Q.add(Q.exp(Q.ln((1, 10 ** 11, 1))), (-1, 10 ** 11, 1)))):
    case(k, v if v else Q.add(Q.add((1, 10 ** 11, 11), (1, 9 * 10 ** 11, -1)), (-1, 10 ** 11, 11)))
out = []
for k, v in zip(L, T): g = ref('inside', k).split('\n')[3][3:]; assert g == Q.text(v), (k, g, Q.text(v)); out.append(g)
w('check_inputs/s3/numbers.txt', '\n'.join(L) + '\n'); w('truth/s3/numbers.txt', '\n'.join(out) + '\n')
SH = ['5 ENTER 2 YX', '5 ENTER 2 YX INT', '7 ENTER 2 YX FIX 9', '1 ENTER 3 / 3 * 1 - SCI 2', '1 LN SCI 4', '2 SQRT SQ FIX 9', '2 SQRT SQ 2 - SCI 9', '100 ENTER 3 / INT', '12 ENTER 12 / 1 ENTER 12 / 12 * -', '1 EEX 99 ENTER 10 *', '9.999999999 EEX 99 ENTER 2 *  CLX', '2 ENTER 10 YX 1024 -', '3 CHS ENTER 3 YX', '0 ENTER 2 YX', '0 ENTER 0 YX', '230 EXP', '2 LN 3 LN + EXP FIX 8', '.1 ENTER .2 + .3 - SCI 3', '1.2345678 SQ 1.524157652 - SCI 4', '2 ENTER 3 / 3 * 2 - SCI 4', '50000 ENTER 1.015 ENTER 360 YX *']
w('check_inputs/s3/shown.txt', '\n'.join(SH) + '\n'); w('truth/s3/shown.txt', ''.join(ref('keys', r) for r in SH)); w('truth/s3/loan.txt', ref('inside', '250000 A 240 B 9.75 C D', '--prog', p(Pg('loan')))); w('truth/s3/stack.txt', ref('inside', '1 ENTER 3 / 2 ENTER 7 / 5 LN 2 SQRT *'))

# s4: cards
D4 = 'check_inputs/s4/'; os.makedirs(p(D4), exist_ok=True); os.makedirs(p('samples/cards'), exist_ok=True)
REG = '3.25 CHS STO 00 PI STO 07 1 EEX 12 CHS STO 08 9.87654321 EEX 45 STO 19 1 ENTER 3 / STO 11'
def card(f, *steps):
    if os.path.exists(p(f)): os.remove(p(f))
    for side, a, *more in steps: ref('card', 'write', p(f), '--side', side, *(['--prog', p(a)] if a.endswith('.prog') else ['--keys', a]), *more, ok=(0, 5))
card(D4 + 'both.card', (1, Pg('loan')), (2, REG)); card('samples/cards/benjie.card', (1, Pg('prime')), (1, Pg('statistics')), (2, '4 STO 10 32 STO 11 290 STO 12'))
w('truth/s4/both.hex', open(p(D4 + 'both.card'), 'rb').read().hex() + '\n'); card(D4 + 'x.card', (2, Pg('fare')), (2, Pg('prime')), (1, '5 STO 01'), (2, Pg('fare'))); w('truth/s4/again.hex', open(p(D4 + 'x.card'), 'rb').read().hex() + '\n'); os.remove(p(D4 + 'x.card'))
w('truth/s4/list.txt', ref('card', 'list', p(D4 + 'both.card'), '--side', 1) + ref('card', 'list', p(D4 + 'both.card'), '--side', 2)); w('truth/s4/use.txt', ref('inside', 'C', '--card', p('samples/cards/benjie.card')) + ref('keys', 'B RCL 19', '--card', p(D4 + 'both.card'), '--card', p('samples/cards/benjie.card'), '--all'))
b = bytearray(open(p(D4 + 'both.card'), 'rb').read())
for n, i in (('badblock', 100), ('badhead', 1), ('badside2', 300)): c = bytearray(b); c[i] ^= 16; open(p(f'{D4}{n}.card'), 'wb').write(c)
open(p(D4 + 'empty.card'), 'wb').write(bytes(468)); open(p(D4 + 'short.card'), 'wb').write(b[:400])

# s5: the printer, and the manual's worked examples
EX = [('1. Printing numbers (page 61)', None, '12.5 PRX CHS PRX SCI 3 PRX ADV 1 ENTER 2 ENTER 3 ENTER 4 FIX 1 PRS', ''), ('2. A column of sums (page 62)', None, '120.5 PRX 33.25 PRX + PRX ADV 8 PCT PRX +  PRX', ''), ('3. Storage (page 63)', None, '5 STO 02 2.5 CHS STO 10 PRG', ''), ('4. The fare, traced (page 65)', 'fare', '7.5 A', 'T'), ('5. A loan of three months (page 67)', 'loan', '9000 A 3 B 24 C D PRX E', ''), ('6. Smallest divisor, traced (page 69)', 'prime', '9 A PRX', 'T'), ('7. What is it doing? (page 71)', None, '5 ENTER 2 YX PRX FIX 9 PRX INT PRX 0 INV 3 PRX', 'T')]
def tape(k, pr=None, tr=False, card_=None, ok=(0,)): f = TMP + '/tape'; ref('keys', k, '--tape', f, *(['--prog', p(pr)] if pr else []), *(['--trace'] if tr else []), *(['--card', p(card_)] if card_ else []), ok=ok); return open(f).read()
doc = ['Worked examples from the manual, pages 61 to 71 (typed off, with the tapes)', '']
for t, pr, k, tr in EX:
    tp = tape(k, Pg(pr) if pr else None, bool(tr)); doc += [t, '    keys   ' + k + (f'      (programs/{pr}.prog' + (', TRACE on)' if tr else ')') if pr else '      (TRACE on)' if tr else '')]
    for l in tp.split('\n')[:-1]:
        doc.append(('    | ' + l).rstrip())
    if t[0] == '2': i = len(doc) - 1; good = doc[i]; doc[i] = good + '      <- in the manual: ' + '166.06' + '. They rounded the 8 percent first. Corrected, E.V. 1981'
    doc.append('')
w('samples/docs/printer/EXAMPLES.txt', '\n'.join(doc))
w('check_inputs/s5/examples.txt', ''.join(f'{Pg(pr) if pr else "-"}\t{"trace" if tr else "-"}\t{k}\n' for _, pr, k, tr in EX)); w('truth/s5/examples.txt', ''.join(f'== {i + 1}\n' + tape(k, Pg(pr) if pr else None, bool(tr)) for i, (_, pr, k, tr) in enumerate(EX)))
EX2 = [(Pg('statistics'), 'trace', 'D 4 A 7 A 9.5 A B C'), (Ch('ends'), 'trace', '3 STO 00 A 4 RS RS'), (Ch('error'), 'trace', 'B CLX PRS'), (Ch('error'), '-', 'B CLX PRS'), (Ch('twice'), 'trace', '3 CHS B 8 EEX 2 RS'), (Ch('twice'), 'trace', 'A C C'), (Ch('deep'), 'trace', 'A PRG'), (Pg('loan'), '-', '120000 A 12 B 14.5 C D PRX E PRX'), ('-', 'trace', '1 EEX 5 CHS ENTER 123456789.5 CHS FIX 9 ENTER SCI 9 3 / PRX PRS STO+ 04 PRG ADV RCL 04')]
w('check_inputs/s5/more.txt', ''.join('\t'.join(x) + '\n' for x in EX2)); w('truth/s5/more.txt', ''.join(f'== {i + 1}\n' + tape(k, pr if pr != '-' else None, tr == 'trace') for i, (pr, tr, k) in enumerate(EX2)))
w('check_inputs/s5/listing.txt', f'{Pg("loan")}\t-\tPRP 4 PRX\n-\ttrace\t1 PRP\n{Ch("twice")}\ttrace\tA PRP\n'); w('truth/s5/listing.txt', ''.join(f'== {i + 1}\n' + tape(k, pr, tr) for i, (pr, tr, k) in enumerate(((Pg('loan'), False, 'PRP 4 PRX'), (None, True, '1 PRP'), (Ch('twice'), True, 'A PRP')))))

# s6
w('check_inputs/s6/old.key', '# my words\r\n412.6 enter 377.9 minus     # times have changed\r\nstore 01   11.8569 times\r\n\tENTER 12 percent plus\nrecall 01 over clear#clear\nlast swap root pi plus'); w('check_inputs/s6/old.prog', open(p(S_ + 'old_fare.prog')).read())
f = TMP + '/new'; n = ref('convert', p('check_inputs/s6/old.key'), '--out', f); w('truth/s6/new.key', n + open(f, newline='').read()); os.remove(f); n = ref('convert', p('check_inputs/s6/old.prog'), '--out', f); w('truth/s6/new.prog', n + open(f, newline='').read())
w('truth/s6/lines.txt', '2 3 4 5 6\n'); w('truth/s6/prog_lines.txt', '2 4 6 10 13\n')

# s7: pulled cards
D7 = 'check_inputs/s7/'; os.makedirs(p(D7), exist_ok=True)
P7 = 'check_inputs/s7/table.prog'; prog(P7, 'LBL:B RCL:01 2 * PRX RTN LBL:A STO:01 1 2 STO:00 LBL:1 RCL:01 RCL:00 * STO+:07 PRX RCL:00 5 X=Y? ADV DSZ GTO:1 RCL:07 1 0 0 / FIX:4 SCI:3 RCL:07 LN EXP ABS XY RDN CLX RCL:07 2 5 X<Y? RTN 9 9 9 SQRT INT FRAC STO-:07 RTN LBL:C RCL:07 PI YX PRS RTN LBL:D CLRG RS 7 LASTX ENTER INV')
def pulled(n, first, second, side=1): f = TMP + '/c.card'; shutil.copy(p(D4 + 'both.card'), f) if first == 'both' else None; ref('card', 'write', f, '--side', side, *(['--prog', p(second)] if second.endswith('.prog') else ['--keys', second]), '--pull', n, ok=(5,)); r = open(f, 'rb').read(); os.remove(f); return r
o = ''; look = ''
for n in range(27):
    f = TMP + '/r.card'; open(f, 'wb').write(pulled(n, 'both', P7)); r = subprocess.run([sys.executable, '-I', H + '/refcli.py', 'keys', '50000 A', '--card', f, '--tape', TMP + '/t'], capture_output=True, text=True, env={**os.environ, 'REF_S': '10', 'REF_BUG': ''}); l = subprocess.run([sys.executable, '-I', H + '/refcli.py', 'card', 'list', f, '--side', '1'], capture_output=True, text=True, env={**os.environ, 'REF_S': '10', 'REF_BUG': ''}).stdout; o += f'{n}: exit {r.returncode}, {r.stderr.strip() or "-"}, {len(l.splitlines())} steps\n'; look += ref('card', 'look', f)
w('truth/s7/pulls.txt', o); w('truth/s7/look.txt', look)
o = ''
for n in (0, 1, 2, 13, 20, 21, 24, 25): open(f, 'wb').write(pulled(n, 'both', '1 STO 00 2 STO 07 3 STO 08 4 STO 11 5 STO 12 6 STO 19', 2)); o += f'{n}: ' + (ref('keys', 'RCL 00 RCL 07 RCL 11 RCL 12 RCL 19', '--card', f, '--all', ok=(0, 3)).replace('\n', ' ').replace('\t', '=') or 'ERROR 3') + '\n'
w('truth/s7/registers.txt', o)
open(p(D7 + 'mixed.card'), 'wb').write(pulled(9, 'both', P7)); w('truth/s7/mixed.txt', ref('inside', '8 A 5 B', '--prog', p(Pg('loan')), '--card', p(D7 + 'mixed.card')) )
# pulled exactly between two blocks: seven new ones, behind them whole blocks of the old program
a7 = bytearray(open(p(D4 + 'both.card'), 'rb').read()); half = pulled(8, 'both', P7); a7[:72] = half[:72]; open(p(D7 + 'between.card'), 'wb').write(a7); w('truth/s7/between.txt', ref('inside', '8 A 5 B', '--prog', p(Pg('prime')), '--card', p(D7 + 'between.card')))
g = bytearray(open(p(D7 + 'mixed.card'), 'rb').read()); g[9 * 4 + 2] ^= 4; open(p(D7 + 'scratched.card'), 'wb').write(g); w('truth/s7/scratched.txt', ref('card', 'look', p(D7 + 'scratched.card')) + ref('card', 'list', p(D7 + 'scratched.card'), '--side', 1))

# s8: the newsletter
NL = {'01_tides': 'LBL:A STO:01 2 4 . 8 4 / PI * 2 * STO:02 RTN LBL:B RCL:02 EXP RTN', '02_fare': FARE, '03_divisor': PRIME, '04_mean': STAT, '05_loan': LOAN, '06_gcd': 'LBL:A XY LBL:1 STO:01 XY STO:02 / FRAC RCL:02 * . 5 + INT RCL:02 XY X=0? GTO:2 GTO:1 LBL:2 XY RTN', '07_feet': 'LBL:A . 3 0 4 8 * RTN LBL:B . 3 0 4 8 / RTN LBL:C GSB:1 RTN LBL:1 2 . 5 4 * RTN', '08_countdown': 'LBL:A STO:00 LBL:1 RCL:00 PRX DSZ GTO:1 0 PRX RTN', '09_water': 'LBL:A STO:01 1 0 - X<0? GTO:1 1 5 . 3 * 7 8 + GTO:2 LBL:1 7 8 LBL:2 1 . 1 2 * RTN', '10_volume': 'LBL:A SQ PI * * RTN LBL:B 3 YX 4 * 3 / PI * RTN'}
DM = [('11_tax', '09_water', lambda b: b[:8] + b[9:]), ('12_dice', '08_countdown', lambda b: b[:-1] + ['GTO:7']), ('13_area', '10_volume', lambda b: b[:5] + ['RTN', '2', '*'] + b[5:]), ('14_rest', '06_gcd', lambda b: [x.replace('X=0?', 'X=O?') for x in b]), ('15_store', '04_mean', lambda b: [x.replace('STO+:12', 'STO+').replace('RCL:11', 'RCL:21') for x in b]), ('16_jump', '03_divisor', lambda b: [x if x != 'GTO:2' else 'GTO:4' for x in b]), ('17_long', '05_loan', lambda b: b + ['LBL:7'] + b[:60] + ['GTO:7']), ('18_two', '07_feet', lambda b: ['RTN', '1'] + b + ['X=0?', 'GTO:9', 'RTN', '5', '6', 'LBL:9', 'DSZ', 'GTO:9', 'GTO:9', '3'])]
for n, b in NL.items(): prog(f'samples/newsletter/{n}.prog', b, 'Ang Kidlat no. ' + str(int(n[:2]) + 3))
for n, src, fn in DM:
    body = fn(NL[src].split()); t = [f'{i:03d} {k.replace(":", " ")}' for i, k in enumerate(body)]
    if n == '11_tax': t[12] = '013' + t[12][3:]; t[13] = '014' + t[13][3:]
    w(f'samples/newsletter/{n}.prog', f'# Ang Kidlat no. {int(n[:2]) + 3}\n' + '\n'.join(t) + '\n')
w('samples/newsletter/19_empty.prog', '# Ang Kidlat no. 22. The page was missing.\n')
def chk(d): o = ref('check', *sorted(os.listdir(p(d))), ok=(1,), cwd=p(d)); return ''.join(re.sub(r'(:\d+: \w+).*', r'\1', l) + '\n' for l in o.splitlines())
w('truth/s8/newsletter.txt', chk('samples/newsletter'))
prog('check_inputs/s8/set/a.prog', 'LBL:A DSZ RTN 5 GTO:A 6 7 LBL:3 8 GSB:E LBL:B X<Y? GTO:B GTO:B RTN LBL:B 1 GTO:3 LBL:B RS 2'); w('check_inputs/s8/set/b.prog', '000 LBL A\n002 GTO 9   # two things\n002 LBL 4\n003\n004 GTO\n005 + 3\n006 sinus\n\n007 RTN\n008 LBL 10\n009 .\n'); prog('check_inputs/s8/set/c.prog', 'RTN'); w('truth/s8/set.txt', chk('check_inputs/s8/set'))
X = 'LBL:A GTO:1 LBL:2 RS LBL:3 GTO:2 LBL:1 GSB:3 RTN'; prog('check_inputs/s8/pair/one.prog', X); prog('check_inputs/s8/pair/same.prog', X.replace(':1', ':x').replace(':2', ':1').replace(':3', ':7').replace(':x', ':0')); prog('check_inputs/s8/pair/crossed.prog', X.replace('LBL:3 GTO:2', 'LBL:3 GTO:3')); prog('check_inputs/s8/pair/joined.prog', X.replace(':3', ':2')); prog('check_inputs/s8/pair/short.prog', X[:-4]); prog('check_inputs/s8/pair/letter.prog', X.replace(':A', ':B'))
w('truth/s8/same.txt', ''.join(f'{n}: ' + ref('same', p('check_inputs/s8/pair/one.prog'), p(f'check_inputs/s8/pair/{n}.prog'), ok=(0, 1)) for n in ('one', 'same', 'crossed', 'joined', 'short', 'letter')))

# s9
prog('check_inputs/s9/long.prog', 'LBL:A STO:01 0 STO:02 LBL:1 RCL:01 STO+:02 RCL:02 SQ 7 / FRAC STO:03 X=0? GSB:2 1 STO-:01 RCL:01 X=0? GTO:3 GTO:1 LBL:2 1 STO+:04 RCL:01 STO:05 RTN LBL:3 RCL:02 PRX RTN')
def steps(f, text, *a): w(f'check_inputs/{f}.txt', text); w(f'truth/{f}.txt', ref('steps', *a, '--script', p(f'check_inputs/{f}.txt')))
steps('s9/fare', 'key 7.5\nkey A\nstack\nstep 3\nstack\nback 1\nstack\nback 3\nstack\nback 1\nkey 9\nkey A\nrun\nback 100\nkey 4 CHS SQRT\nback 1\nback 1\nkey CHS ENTER\nkey 1 2\nkey FIX 4 3\nback 2\nkey 5 A\nkey 3\nstep 2\nstack\nrun\nregs\nback run\nstack\nstep 500\n', '--prog', p(Pg('fare')))
steps('s9/loan', 'key 9000 A\nrun\nkey 3 B\nrun\nkey 24 C\nrun\nkey D\nrun\nkey PRX E\nrun\ntape 20\nregs\nback line 5\ntape 3\nregs\nstep 1\ntape 2\nback line 1\ntape 5\ngoto 100\ntape 9\ngoto 5000\nback run\nregs\nback run\nback run\nback run\nstack\nback run\nback run\nrun\ngoto 60\nkey 1\nrun\nkey PRS\nback 1\ntape 1\nback 1\ngoto 5000\nback line 99\nback line 0\nstep\n', '--prog', p(Pg('loan')))
steps('s9/deep', 'key A\nstep 9\nregs\nrun\nregs\nback 7\nregs\nrun\nback run\nkey GSB 3\nback 1\nkey C\nkey 5\nback 1\nback 1\nkey 1 2 3 4\nback 2\nkey .\nkey 7 EEX 5\nback 1\nstack\n', '--prog', p(Ch('deep')))
steps('s9/long', 'key 200000 A\ngoto 3000000\nstack\nregs\nback 1\nback 1\nstack\nback 1234567\nregs\nstack\ngoto 2222222\nregs\ngoto 9\nstack\ngoto 2999999\nback 1\nregs\nback run\nstack\n', '--prog', p('check_inputs/s9/long.prog'))
steps('s9/when', 'key 400 A\nrun\nwhen 05\nregs\nwhen 04\nwhen 03\nwhen 09\nwhen X\ngoto 99999\nwhen 01\nwhen 02\nkey CLRG\n' 'goto 99999\nwhen 07\nwhen 77\n', '--prog', p('check_inputs/s9/long.prog'))

# s10
SHORT = {
 'loan_table': (LOAN.replace('LBL:D RCL:03', 'LBL:D GSB:8 RTN LBL:8 RCL:03').replace('ADV LBL:2', 'ADV GTO:2 LBL:2') + ' LBL:9 RCL:01 PRX RCL:02 PRX RCL:03 PRX ADV RTN LBL:7 RCL:04 RCL:02 * RCL:01 - PRX ADV RTN LBL:6 RCL:01 PRX RCL:02 PRX RCL:03 PRX RCL:04 PRX ADV GTO:5 LBL:5 RTN').replace('STO:03 RTN', 'STO:03 RCL:01 PRX RCL:02 PRX RCL:03 PRX ADV RTN').replace('/ STO:04 RTN', '/ STO:04 RCL:01 PRX RCL:02 PRX RCL:04 PRX ADV RTN'),
 'water': 'LBL:A STO:01 1 0 - X<0? GTO:1 1 5 . 3 * 7 8 + GTO:2 LBL:1 7 8 GTO:2 LBL:3 9 9 LBL:2 1 . 1 2 * PRX STO+:05 FIX:2 ADV RTN LBL:B STO:01 1 0 - X<0? GTO:4 2 3 . 7 * 1 1 5 + GTO:6 LBL:4 1 1 5 GTO:6 LBL:6 1 . 1 2 * PRX STO+:05 FIX:2 ADV RTN LBL:C RCL:05 PRX ADV RTN LBL:D 0 STO:05 STO:01 GTO:7 LBL:7 RTN LBL:E RCL:01 PRX GTO:8 5 5 LBL:8 GTO:9 LBL:9 RCL:05 PRX ADV RTN',
 'triangle': 'LBL:A STO:03 RDN STO:02 RDN STO:01 RCL:01 RCL:02 + RCL:03 + 2 / STO:04 RCL:04 RCL:01 - RCL:04 * RCL:04 RCL:02 - * RCL:04 RCL:03 - * SQRT STO:05 PRX RTN LBL:B RCL:05 2 * RCL:01 / PRX RCL:05 2 * RCL:02 / PRX RCL:05 2 * RCL:03 / PRX RTN LBL:C RCL:01 RCL:02 + RCL:03 + 2 / STO:04 2 * PRX RCL:05 PRX GTO:3 LBL:D RCL:01 PRX RCL:02 PRX RCL:03 PRX RCL:01 SQ RCL:02 SQ + RCL:03 SQ - PRX X=0? GTO:1 GTO:2 LBL:1 1 RTN LBL:2 0 RTN LBL:E RCL:01 PRX RCL:02 PRX RCL:03 PRX RCL:05 PRX GTO:3 LBL:3 ADV RTN',
 'cooperative': 'LBL:A STO:01 1 STO+:10 RCL:01 STO+:11 RCL:01 2 PCT STO+:12 PRX ADV RCL:10 RTN LBL:B STO:02 1 STO+:10 RCL:02 STO+:13 RCL:02 2 PCT STO+:12 PRX ADV RCL:10 RTN LBL:8 RCL:11 PRX RCL:13 PRX RCL:12 PRX RTN LBL:C GSB:8 RCL:01 PRX RCL:02 PRX RCL:11 RCL:13 - RCL:12 - STO:14 X<0? GTO:1 GTO:2 LBL:1 CHS PRX ADV RCL:10 RTN LBL:2 PRX ADV RCL:10 RTN LBL:D RCL:11 PRX RCL:13 PRX RCL:12 PRX RCL:14 PRX GTO:3 LBL:4 7 7 LBL:3 ADV RCL:10 RTN LBL:E RCL:11 PRX RCL:13 PRX RCL:12 PRX RCL:14 PRX ADV 0 STO:10 STO:11 STO:12 STO:13 STO:14 GTO:5 LBL:5 GTO:6 LBL:6 RTN 1 2 3 GTO:E',
 'digits': 'LBL:A 1 LBL:1 2 PRX + 3 LBL:2 RS 4 5 PRX GTO:3 LBL:3 6 RTN LBL:B 4 5 PRX GTO:3 LBL:4 7 RS LBL:5 8 RTN LBL:C STO:00 LBL:6 RCL:00 SQ PRX ADV DSZ GTO:6 GTO:7 LBL:7 5 GTO:9 LBL:9 RTN LBL:D X=0? GTO:8 1 2 PRX ADV RTN LBL:8 2 2 PRX ADV RTN LBL:E GSB:B GSB:B RTN'}
US = {'loan_table': ['9000 A 3 B 24 C D E', '50000 A 10 B 0 C D PRS', '1200 A 6 B 12 C D PRX E PRG', '5 D', '7 A 0 B 10 C D', 'RS', '3 A RS RS RS'], 'water': ['5 A', '25 A 8 B 30 B C E', 'D 12 A C PRS', '10 B 10 A E E PRG', '4 RS', '7 CHS A 3 E'], 'triangle': ['3 ENTER 4 ENTER 5 A B C D E', '2.5 ENTER 7 ENTER 6.1 A B PRS C D E PRG', '1 ENTER 1 ENTER 9 A', '1 ENTER 1 ENTER 9 A CLX B D', '5 ENTER 5 ENTER 5 A RS RS'], 'cooperative': ['E 100 A 250 A 80 B C D', 'E 40 A 300 B C D PRS', 'D RS RS RS', '12.5 B 3 A C PRG', 'E 5 A RS'], 'digits': ['A', 'A 9', 'A RS', 'A 7 RS PRS', 'B', 'B 3 PRS', '4 C', '3 C PRS', '0 D 5 D', 'E PRS', '8 RS']}
n = {k: prog(f'samples/docs/short/{k}.prog', v) for k, v in SHORT.items()}; ks_ = ''; tr = ''; tab = []
LIMITS = dict(loan_table=80, water=72, triangle=100, cooperative=80, digits=50)     # gen/plain_shorten.py, a second plain way, needs 75, 67, 96, 76, 47
def usage(prg, k, long=False): f = TMP + '/u'; e = {'REF_LONG': '1', 'REF_REGS': '1'}; ref('keys', k, '--prog', prg, '--tape', f, ok=(0,), env=e); return ref('keys', k, '--prog', prg, '--all', env=e) + ref('inside', k, '--prog', prg, env=e) + open(f).read()
for k in SHORT:
    f = TMP + '/s.prog'; m = int(ref('shorten', p(f'samples/docs/short/{k}.prog'), '--out', f).split()[-1]); tab.append((k, n[k], LIMITS[k]))
    for u in US[k]: a = usage(p(f'samples/docs/short/{k}.prog'), u); b = usage(f, u); assert a == b, (k, u, a, b)
    w(f'check_inputs/s10/{k}.txt', '\n'.join(US[k]) + '\n')
    o = ''
    for u in US[k]: q = TMP + '/u'; a = ref('keys', u, '--prog', p(f'samples/docs/short/{k}.prog'), '--all', '--tape', q, env={'REF_LONG': '1'}); o += f'== {u}\n' + a + '-- tape\n' + open(q).read() + '-- inside\n' + ref('inside', u, '--prog', p(f'samples/docs/short/{k}.prog'), env={'REF_LONG': '1'})
    w(f'truth/s10/{k}.txt', o)
prog('check_inputs/s10/tight.prog', FARE); TM = [(Pg('fare'), '7.5 A'), (Pg('loan'), '9000 A 3 B 24 C D PRX E'), (Ch('twice'), 'A'), (Pg('prime'), '91 A'), (Pg('statistics'), 'D 4 A 7 A C PRS PRG')]
w('check_inputs/s10/time.txt', ''.join(f'{a}\t{k}\n' for a, k in TM)); w('truth/s10/time.txt', ''.join(ref('time', k, '--prog', p(a)) for a, k in TM))
D_ = p('samples/docs/short/SHORT.md'); t = open(D_).read(); t = re.sub(r'(?s)(\|---\|---\|---\|\n).*?\n\nA program that', lambda m: m[1] + ''.join(f'| {a}.prog | {b} | {c} |\n' for a, b, c in tab) + '\nA program that', t); open(D_, 'w').write(t); print(tab)
shutil.rmtree(TMP)
