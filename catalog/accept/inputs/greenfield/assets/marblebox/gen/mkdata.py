"""python3 mkdata.py OUTDIR : writes check_inputs/ (but tools/) and truth/; samples/ are written by hand."""
import sys, os, re, subprocess, tempfile, shutil
O = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, 'marbleref.py'); S0 = os.path.join(HERE, '../samples'); TL = os.path.join(HERE, '../check_inputs/tools'); TMP = tempfile.mkdtemp(); V = '-v' in sys.argv
if not os.path.exists(O + '/samples'): shutil.copytree(S0, O + '/samples')
def wr(p, t): p = os.path.join(O, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)
def rd(p): return open(os.path.join(O, p), encoding='utf-8').read()
def ref(*a, stage=10, rc=0):
    r = subprocess.run([sys.executable, '-I', REF, *a], capture_output=True, text=True, env=dict(os.environ, REF_STAGE=str(stage), REF_BUG=''), cwd=O); assert rc is None or r.returncode == rc, (a, r.returncode, r.stdout[-300:], r.stderr[-1500:])
    if V: print('$', ' '.join(a)[:200], f'[{stage}]\n' + r.stdout[:1200] + r.stderr[:500])
    return r
def truth(n, *a, stage=10, rc=0): wr('truth/' + n, ref(*a, stage=stage, rc=rc).stdout)
DIRS = {'k': 'samples/kinds', 'k2': 'samples/kinds2', 's': 'samples/shared'}
def many(n, tab, calls, stage=10, bug='', **d):
    """writes the table and what the reference says to it"""
    L = [[re.sub(r'^samples/kinds/', '{k}/', re.sub(r'^samples/kinds2/', '{k2}/', re.sub(r'^samples/shared$', '{s}', x))) for x in c] for c in calls]
    for q, v in d.items(): L = [[x.replace(v + '/', '{' + q + '}/') if x.startswith(v) else x for x in c] for c in L]
    wr(tab, ''.join('\t'.join(c) + '\n' for c in L)); r = subprocess.run([sys.executable, TL + '/many.py', f'{sys.executable} -I {REF}', tab, *(f'{a}={b}' for a, b in {**DIRS, **d}.items())], capture_output=True, text=True, cwd=O, env=dict(os.environ, REF_STAGE=str(stage), REF_BUG=bug)); assert not r.returncode and '[' not in r.stdout.replace('[stopped]', ''), r.stderr[-900:]
    if n: wr('truth/' + n, r.stdout)
    if V: print('##', n, tab, stage, '\n' + r.stdout)
    return r.stdout
def judge(t, *a): r = subprocess.run([sys.executable, os.path.join(TL, t), *a], capture_output=True, text=True, cwd=O); print(t, r.stdout.strip() or r.stderr[-800:])
open(TMP + '/prog', 'w').write(f'#!/bin/sh\nexec {sys.executable} -I {REF} "$@"\n'); os.chmod(TMP + '/prog', 0o755)
K = 'samples/kinds/'; C = 'check_inputs/'; K2 = 'samples/kinds2/'
# s1
wr(C + 's1/odd/odd.kind', '''
# every kind of formula

pick a 1 .. 10 step 1 m
pick b_2 0.25 .. 5 step 0.5 m
pick c 2.50 .. 2.50 step 1 s
fact k 0.5 1
find x = (a^2 + b_2^2 * 4 / 2 - a * b_2) / sqrt(c * c) - k * a ^ 3 / c / (a + b_2) * 1.5 in m2/s
en   {a}, {b_2} and {a} again; {c}, {k}: how much is it?
so {k} {a}, {b_2}, {c}: waa imisa?
''')
for n, w, st in (('cart', [('12', '1.5'), ('2.5', '0.75'), ('20', '4')], 'm a'), ('walk', [('1.3', '90'), ('0.7', '870')], 'v t'), ('well', [('11.5', '29'), ('2', '5')], 'm h')):
    L = [('problem', K + n + '.kind', '--with', ','.join(f'{x}={y}' for x, y in zip(st.split(), q)), '--lang', l, '--answer') for q in w for l in ('en', 'so')]
    for s in (1, 4, 6): many(f's1_{n}_{s}.txt', f'{C}s1/{n}.tsv', L, stage=s)
W1 = ('a=3,b_2=0.75,c=2.5', 'a=10,b_2=4.75,c=2.5', 'a=1,b_2=0.25,c=2.50')
for s in (1, 4): many(f's1_odd_{s}.txt', C + 's1/odd.tsv', [('problem', C + 's1/odd/odd.kind', '--with', w, '--lang', l, '--answer') for w in W1 for l in ('en', 'so')], stage=s, d=C + 's1/odd')
BAD = {'noname': ('# x\npick m 2 .. 20 step 0.5 kg\nfind F = m * a in N\nen {m}\nso {m}\n', 3), 'text': ('pick m 2 .. 20 step 0.5 kg\n\nfind F = m * 2 in kg\nen {m} and {F}\nso {m}\n', 4), 'bracket': ('pick m 2 .. 20 step 0.5 m\nen {m}\nso {m}\nfind F = (m * 2 in m\n', 4), 'step': ('pick m 2 .. 20 step 0 m\nen {m}\nso {m}\nfind F = m * 2 in m\n', 1), 'what': ('pick m 2 .. 20 step 1 m\nen {m}\npikc a 1 .. 2 step 1 m\nso {m}\nfind F = m * 2 in m\n', 3)}
def bad(d, B, *sh):
    for n, (t, l) in B.items(): wr(f'{d}/{n}.kind', t)
    wr(d + '/mistakes.txt', ''.join(f'{n} {l}\n' for n, (t, l) in B.items())); judge('mistakes.py', TMP + '/prog', d, *sh)
bad(C + 's1/bad', BAD); wr(C + 's1/few.kind', 'pick a 1 .. 3 step 1 m\npick b 0.5 .. 2 step 0.5 m\nfind x = a * b in m2\nen {a} and {b}?\nso {a}, {b}?\n'); judge('seeds.py', TMP + '/prog', C + 's1/few.kind', 'en', '60', '9', 'every'); judge('seeds.py', TMP + '/prog', K + 'cart.kind', 'so', '40', '20')
ref('problem', K + 'walk.kind', '--with', 'v=1.3,t=90', '--answer')
# s2
wr(C + 's2/long.paper', '# a long one\ntitle Form 4, all sorts\nlang so\nseed 77\n9 cart\n1 well\n4 walk\n\n1 cart\n2 well\n'); wr(C + 's2/small.paper', 'title Only these\nseed 5\n4 three\n'); wr(C + 's2/kinds/three.kind', 'pick a 1 .. 2 step 1 m\npick b 1 .. 2 step 1 m\nfind x = a * 3 + b in m\nen One side is {a} long, the other {b}, and between them there are three more like the first one, if you look at the drawing on the blackboard. How long is it all together?\nso {a} {b}\n')
wr(C + 's2/class/class.paper', 'title Names\nlang en\nseed 9\nnames class.txt\n2 walk\n1 cart\n5 walk\n'); wr(C + 's2/class/class.txt', 'Deeqa\nMaxamed Cali\nIfrax\nYuusuf\nFaadumo\n')
for p, k in ((K[:-6] + 'papers/form2.paper', K[:-1]), (C + 's2/long.paper', K[:-1]), (C + 's2/small.paper', C + 's2/kinds')): ref('paper', p, '--kinds', k, '--out', TMP + '/p', '--answers', TMP + '/a', stage=2); judge('kind_judge.py', 'paper', p, k, TMP + '/p', TMP + '/a')
# s3
E = {'window': 'pick v 5 .. 40 step 0.5 m/s\npick h 1 .. 60 step 0.5 m\nfact g 10 m/s2\nfind t in s from 0 .. 10 where v*t - g*t^2/2 = h\nen With {v} up: when is it at {h}?\nso {v} {h}\n',
 'meet': 'pick v 1 .. 12 step 1 m/s\npick w 1 .. 12 step 1 m/s\npick d 5 .. 60 step 5 s\nfind t in s from 0 .. 300 where v * t = w * (t + d)\nneed v > w and t >= 20\nneed t <= 200\nen One goes {v}, the other went {w} and left {d} earlier. When do they meet?\nso {v} {w} {d}\n',
 'tight': 'pick a 1 .. 60 step 1 m\npick b 1 .. 60 step 1 m\npick c 1 .. 15 step 1 m\nfact e 1.5 m\nfind x = sqrt(a^2 + b^2) + c * 0 in m\nneed a < b and a + b > c * 3\nneed x < b + e and c > 14\nneed a > 8\nby-head\nen {a} {b} {c}?\nso {a}, {b}, {c}?\n',
 'one': 'pick a 1 .. 50 step 1 m\npick b 1 .. 50 step 1 m\npick c 1 .. 20 step 1 m\nfind x = a * b * c in m3\nneed x >= 49000 and a < b\nby-head\nen {a} {b} {c}?\nso {a}, {b}, {c}?\n',
 'none': 'pick a 1 .. 50 step 1 m\npick b 1 .. 50 step 1 m\nfind x = sqrt(a * a + b * b) in m\nneed a < b and x < b\nen {a} {b}?\nso {a}, {b}?\n',
 'edges': 'pick a 0 .. 6 step 1 m\npick b 0 .. 6 step 1 1\nfind x in m from 0 .. 3 where b * x = a\nen {a} {b}?\nso {a}, {b}?\n',
 'head': 'pick a 0.5 .. 90 step 0.5 m\npick b 1 .. 16 step 1 1\nfind x = a / b in m\nby-head\nen {a} for {b}?\nso {a}, {b}?\n'}
for n, t in E.items(): wr(f'{C}s3/{n}.kind', t)
def allof(n):
  for st in (3, 10): r = ref('problems', f'{C}s3/{n}.kind', '--count', 'all', '--answer', rc=None, stage=st); wr(f'truth/s3_{n}_{st}.txt', r.stdout); open(TMP + '/l', 'w').write(r.stdout); print(n, len(r.stdout.splitlines()), r.stdout[:60].strip()); judge('kind_judge.py', 'lines', f'{C}s3/{n}.kind', 'en', TMP + '/l')
for n in ('window', 'tight', 'one', 'edges'): allof(n)
for n in ('meet', 'tight'): judge('seeds.py', TMP + '/prog', f'{C}s3/{n}.kind', 'en', '20', '2')
judge('seeds.py', TMP + '/prog', K + 'ball.kind', 'so', '25', '10')
for n, k, c in (('fall', K + 'fall.kind', 12), ('ball', K + 'ball.kind', 30)):
    r = ref('problems', k, '--count', str(c), '--seed', '4', '--answer', '--lang', 'so', stage=3); open(TMP + '/l', 'w').write(r.stdout); judge('kind_judge.py', 'lines', k, 'so', TMP + '/l', str(c)); print(len(ref('problems', k, '--count', 'all').stdout.splitlines()))
for n in ('window', 'meet'): wr(f'{C}s3/hand/{n}.kind', E[n])
for s in (3, 4): many(f's3_with_{s}.txt', C + 's3/with.tsv', [('problem', C + 's3/hand/window.kind', '--with', w, '--answer') for w in ('v=20,h=15', 'v=20,h=20', 'v=5,h=60')] + [('problem', C + 's3/hand/meet.kind', '--with', w, '--answer') for w in ('v=2,w=2,d=5', 'v=3,w=2,d=10', 'v=3,w=2,d=5')] + [('problem', K + 'fall.kind', '--with', 'h=3')], stage=s, d=C + 's3/hand')
ref('problem', C + 's3/none.kind', rc=1); ref('problems', C + 's3/head.kind', '--count', '5000', rc=1); wr(C + 's3/sane.paper', 'title Without a calculator\nlang en\nseed 1\n6 fall\n3 ball\n'); ref('paper', C + 's3/sane.paper', '--kinds', 'samples/kinds', '--out', TMP + '/p', '--answers', TMP + '/a', stage=3); judge('kind_judge.py', 'paper', C + 's3/sane.paper', 'samples/kinds', TMP + '/p', TMP + '/a')
# s4
D = {'kettle': 'pick m 0.20 .. 1.50 step 0.05 kg\npick T 20 .. 80 step 5 K\nfact c 4.2 kJ/kg/K\nfind Q = c * m * T in kJ\nen {m} of tea, {T} hotter, {c}.\nso {m} {T} {c}\n', 'milk': 'pick V 250 .. 1500 step 50 mL\npick m 250 .. 1600 step 10 g\nfind r = m / V in g/cm3\nen {m} of camel milk are {V}.\nso {m} {V}\n', 'drop': 'pick h 0.5 .. 40 step 0.5 m\nfact g 9.81 m/s2\nfind v = sqrt(2 * g * h) in km/h\nneed v < 90 and h > 2\nen {h}\nso {h}\n', 'climb': 'pick m 40 .. 90 step 1 kg\npick h 2.0 .. 9.5 step 0.1 m\npick t 0.1 .. 2.5 step 0.1 min\nfact g 9.8 m/s2\nfind P = m*g*h/t in kW\nneed P * t < 5 * h * 1000 * m / m * g * 1 * m\nen {m} {h} {t}\nso {m} {h} {t}\n'.replace('need P * t < 5 * h * 1000 * m / m * g * 1 * m\n', 'need t > 0.2 and P * t > g * h * 45 * m / 45\n'.replace('P * t > g * h * 45 * m / 45', 'P * t >= g * h * m')), 'people': 'pick n 2 .. 12 step 1 1 exact\npick m 45 .. 85 step 0.5 kg\nfact g 9.8 m/s2 exact\nfind F = n * m * g in kN\nen {n} people of {m}.\nso {n} {m}\n', 'count': 'pick n 2 .. 12 step 1 1 exact\nfact l 2.5 m exact\nfind s = n * l / 8 in cm\nen {n} times {l}\nso {n} {l}\n', 'brake': 'pick v 20 .. 120 step 5 km/h\npick a 1.0 .. 8.0 step 0.5 m/s2\nfind s in m from 0 .. 200 where v^2 = 2 * a * s\nen {v} {a}\nso {v} {a}\n'}
for n, t in D.items(): wr(f'{C}s4/set/{n}.kind', t)
Q = [('kettle', 'm=0.25,T=80'), ('kettle', 'm=1.2,T=25'), ('milk', 'V=250,m=260'), ('milk', 'V=1000,m=1030'), ('drop', 'h=5'), ('drop', 'h=3.5'), ('drop', 'h=2.5'), ('climb', 'm=60,h=5,t=0.5'), ('climb', 'm=75,h=9.5,t=2.5'), ('people', 'n=5,m=60.5'), ('people', 'n=12,m=85'), ('count', 'n=3'), ('count', 'n=7'), ('brake', 'v=50,a=6.5'), ('brake', 'v=100,a=2')]
many('s4_units.txt', C + 's4/units.tsv', [('problem', f'{C}s4/set/{n}.kind', '--with', w, '--answer') for n, w in Q], d=C + 's4/set'); Q2 = [('truck', 'v=60,t=45'), ('truck', 'v=75,t=110'), ('truck', 'v=90,t=120'), ('berkad', 'h=3.2'), ('berkad', 'h=0.5'), ('well', 'm=12,h=14'), ('well', 'm=2,h=5'), ('cart', 'm=12,a=1.5'), ('cart', 'm=2,a=0.5')]
many('s4_teacher.txt', C + 's4/teacher.tsv', [('problem', K + n + '.kind', '--with', w, '--answer') for n, w in Q2], d=C + 's4/set')
wr(C + 's4/set/digits.kind', 'pick a 0.0001 .. 9999.9999 step 0.0001 m\npick b 1 .. 9 step 1 1 exact\nfind x = a / b in m\nen {a} {b}\nso {a} {b}\n'); wr(C + 's4/set/two.kind', 'pick a 0.1 .. 99.9 step 0.1 m\npick b 1 .. 900000 step 1 1 exact\nfind x = a * b in m\nen {a} {b}\nso {a} {b}\n')
Q3 = [('two', f'a={a},b={b}') for a, b in (('1.5', 1), ('1.5', 5), ('1.5', 66), ('1.5', 67), ('9.9', 10), ('0.5', 19), ('0.5', 20), ('0.5', 15), ('0.5', 13), ('12.3', 1000), ('99.9', 1), ('2.5', 37), ('99.5', 900000))] + [('digits', f'a={a},b={b}') for a, b in (('0.0012', 8), ('0.0095', 9), ('0.0080', 9), ('1.0005', 2), ('9.9996', 4), ('0.0100', 7), ('12.0000', 3))]
many('s4_digits.txt', C + 's4/digits.tsv', [('problem', f'{C}s4/set/{n}.kind', '--with', w, '--answer') for n, w in Q3], d=C + 's4/set')
B4 = {'add': ('pick a 1 .. 2 step 1 m\npick b 1 .. 2 step 1 s\nen {a}\nso {b}\nfind x = a + b in m\n', 5), 'joule': ('pick a 1 .. 2 step 1 kg\npick b 1 .. 2 step 1 m/s2\nfind x = a * b in J\nen {a}\nso {b}\n', 3), 'unit': ('pick a 1 .. 2 step 1 kg\nfact b 3 furlong\nfind x = a * b in J\nen {a}\nso {b}\n', 2), 'root': ('pick a 1 .. 2 step 1 m3\nfind x = sqrt(a) in m\nen {a}\nso {a}\n', 2), 'need': ('pick a 1 .. 2 step 1 m\npick b 1 .. 2 step 1 s\nfind x = a / b in m/s\nneed a * 2 < b * 3\nen {a}\nso {b}\n', 4), 'sides': ('pick a 1 .. 2 step 1 m\npick b 1 .. 2 step 1 s\nfind x in m from 0 .. 5 where x * b = a\nen {a}\nso {b}\n', 3)}
bad(C + 's4/bad', B4)
for n in ('drop', 'brake', 'climb', 'milk'): judge('seeds.py', TMP + '/prog', f'{C}s4/set/{n}.kind', 'en', '25', '10')
# s5
wr(C + 's5/near.kind', 'pick a 10 .. 99 step 1 m\npick b 2 .. 9 step 1 m\nfind x = a * b in m2\nwrong "near" a * b * 1.03\nwrong "nothing" b - b\nwrong "again" a * b\nwrong "added" a + b\nwrong "below" b - a\nwrong "nearly the same" a + b + 1\nwrong "half" a * b / 2\nwrong "double" a * b * 2\nen {a} {b}\nso {a} {b}\n'); wr(C + 's5/poor.kind', 'pick a 2.0 .. 9.0 step 0.1 m\npick b 1 .. 9 step 1 1 exact\nfind x = a * b / b in m\nwrong "with b" a * b\nen {a} {b}\nso {a} {b}\n')
Q5 = [('samples/kinds/truck4.kind', 'v=60,t=45'), ('samples/kinds/truck4.kind', 'v=40,t=60'), ('samples/kinds/moving.kind', 'm=1.2,v=90'), ('samples/kinds/berkad.kind', 'h=2.15'), (C + 's5/near.kind', 'a=40,b=3'), (C + 's5/near.kind', 'a=12,b=9'), (C + 's5/poor.kind', 'a=3.5,b=4'), (C + 's5/poor.kind', 'a=3.5,b=1'), (C + 's5/poor.kind', 'a=3.5,b=9')] + [(C + 's5/poor.kind', f'a={a},b={b}') for a, b in (('2.0', 2), ('2.0', 3), ('2.0', 1), ('9.0', 9), ('7.7', 8))] + [(C + 's5/near.kind', f'a={a},b={b}') for a, b in ((99, 9), (10, 2), (13, 7), (40, 2))]
for k, n in (('samples/kinds/truck4.kind', ''), ('samples/kinds/moving.kind', ''), ('samples/kinds/berkad.kind', '')): wr(C + 's5/kinds/' + k.split('/')[-1], rd(k))
for n in ('near', 'poor'): os.replace(f'{O}/{C}s5/{n}.kind', f'{O}/{C}s5/kinds/{n}.kind')
many('s5_choices.txt', C + 's5/choices.tsv', [('problem', f"{C}s5/kinds/{n.split('/')[-1]}", '--with', w, '--choices', '--answer') for n, w in Q5], d=C + 's5/kinds'); wr(C + 's5/hard.paper', 'title Four answers\nlang so\nseed 12\nchoices\n6 poor\n4 near\n3 moving\n'); ref('paper', C + 's5/hard.paper', '--kinds', C + 's5/kinds', '--out', TMP + '/p', '--answers', TMP + '/a', stage=5); judge('kind_judge.py', 'paper', C + 's5/hard.paper', C + 's5/kinds', TMP + '/p', TMP + '/a'); ref('paper', 'samples/papers/exam.paper', '--kinds', 'samples/kinds', '--out', TMP + '/p', '--answers', TMP + '/a', stage=5); judge('kind_judge.py', 'paper', 'samples/papers/exam.paper', 'samples/kinds', TMP + '/p', TMP + '/a'); V and print(open(TMP + '/p').read()[:900])
# s6
wr(C + 's6/kinds/talk.kind', 'pick v 0.5 .. 2 step 0.1 m/s\nfind s = v * 10 in m/s\nen {name} walks. {name} runs {v}! Does {name} stop? {name} does not.\nso {name}, {v}: {name}? {name}.\n'); many('s6_talk.txt', C + 's6/talk.tsv', [('problem', C + 's6/kinds/talk.kind', '--with', 'v=1.5', '--lang', l) for l in ('en', 'so')], d=C + 's6/kinds'); wr(C + 's6/old.paper', 'title Names\nlang en\nseed 9\nnames class2019.txt\n2 walk\n1 cart\n5 walk\n'); wr(C + 's6/without.paper', 'title Names\nlang en\nseed 9\n2 walk\n1 cart\n5 walk\n'); judge('names.py', TMP + '/prog', C + 's2/class/class.paper', 'samples/kinds', C + 's2/class/class.txt', TMP + '/n')
# s7
T = [('truck4', 'v=60,t=45', s) for s in ('45 km', '45.0 km', '4.5 x 10^1 km', '45000 m', '45 J', '45', '50 km', '2700 km', '2.7 km', '450 km', '1.3 km', '80 km', '48 km', '162000 km', '12.5 km', '47 km')] + [('well', 'm=2,h=5', s) for s in ('1 x 10^2 J', '0.1 kJ', '98 J', '1 x 10^1 J', '9.8 J', '10 J')] + [('moving', 'm=1.2,v=90', s) for s in ('380 kJ', '375 kJ', '4900 kJ', '4860 kJ', '750 kJ', '30000 kJ', '15 kJ', '30 kJ', '4.9 kJ', '375000 kJ', '0.38 kJ', '9720 kJ', '54 kJ', '3.8 x 10^2 kJ', '3.8 x 10^2 J')]
wr(C + 's7/kinds/car.kind', 'pick v 10 .. 30 step 0.5 m/s\npick w 0 .. 8 step 0.5 m/s\npick t 2 .. 9 step 0.5 s\nfact g 9.8 m/s2\nfind s = (v - w)^2 / (2 * g) + sqrt(v * w) * 0.5 * t in m\nen {v} {w} {t}\nso {v} {w} {t}\n'); wr(C + 's7/kinds/speed.kind', 'pick h 1.0 .. 20.0 step 0.1 m\nfact g 9.8 m/s2\nfind v = sqrt(2 * g * h) in m/s\nen {h}\nso {h}\n'); wr(C + 's7/kinds/wall.kind', 'pick v 20 .. 120 step 5 km/h\npick a 1.0 .. 8.0 step 0.5 m/s2\nfind s in km from 0 .. 1 where v^2 = 2 * a * s\nwrong "only the speed" v / a\nen {v} {a}\nso {v} {a}\n')
T += [('speed', 'h=5', s) for s in ('9.9 m/s', '98 m/s', '7 m/s', '7.0 m/s', '3.2 m/s', '49 m/s', '10 m/s', '31 m/s')] + [('car', 'v=25,w=4,t=3', s) for s in ('38 m', '37.5 m', '170 m', '16 m', '7.5 m', '58 m', '53 m', '60 m', '240 m', '15 m', '17 m', '1.1 m', '370 m', '3.8 m', '36 m', '22 m')] + [('wall', 'v=50,a=5', s) for s in ('19 km', '0.019 km', '19.3 m', '250 km', '2.8 km', '2.78 km', '0.19 km')] + [('berkad', 'h=3.2', s) for s in ('31 kPa', '31.4 kPa', '31360 kPa', '3.2 kPa', '31360 Pa', '3200 Pa', '33 kPa')]
for n in ('truck4', 'moving', 'berkad', 'well'): wr(f'{C}s7/kinds/{n}.kind', rd(K + n + '.kind'))
call = lambda n, w, t: ('trace', f'{C}s7/kinds/{n}.kind', '--with', w, '--said', t)
H = [('truck4', 'v=60,t=45', t) for t in ('45.0 km', '2700 km', '0.75 km', '46 km')]
def said(n, w, t, bug=''): return subprocess.run([sys.executable, '-I', REF, *call(n, w, t)], capture_output=True, text=True, cwd=O, env=dict(os.environ, REF_STAGE='10', REF_BUG=bug)).stdout
two = [c for c in T + H if said(*c) != said(*c, 'single')]; one = [c for c in T + H if c not in two]; print('one', len(one), 'two', len(two))
right = [c for c in one if 'right' in said(*c).split('\n')[0]]; unknown = [c for c in one if said(*c).startswith('I do')]; single = [c for c in one if c not in right + unknown]
for n, L in (('right', right), ('unknown', unknown), ('single', single), ('two', two)): print(n, len(L)); many(f's7_{n}.txt', f'{C}s7/{n}.tsv', [call(*c) for c in L], d=C + 's7/kinds')
# s8
SH = ['--shared', 'samples/shared']; truth('s8_uses.txt', 'uses', '--kinds', 'samples/kinds2', *SH); Q8 = [('well', 'm=12,h=14'), ('berkad', 'h=3.2'), ('cart', 'm=12,a=1.5')]; many('s8_kinds.txt', C + 's8/kinds.tsv', [('problem', K2 + n + '.kind', '--with', w, '--lang', l, '--answer', *SH) for n, w in Q8 for l in ('en', 'so')])
wr(C + 's8/shared/facts.txt', 'fact g 9.81 m/s2\n# air\nfact air 1.2 kg/m3\n'); wr(C + 's8/shared/words.txt', 'word so en and the rest so iyo wixii la mid ah\nword big_word en very big so aad u weyn\n'); wr(C + 's8/kinds/x.kind', 'use air\npick V 1 .. 9 step 1 m3\nfind m = V * air in kg\nen [So], [big_word]! [Big_word]: {V} of {air}\nso {V} [big_word] [so] {air}.\n')
BB = {'nofact': ('pick a 1 .. 9 step 1 m\nuse gg\nfind m = a in m\nen {a}\nso {a}\n', 2), 'noword': ('pick a 1 .. 9 step 1 m\nfind m = a in m\nen {a}\nso {a} [bigword]\n', 4), 'both': ('use g\npick a 1 .. 9 step 1 m\nfact g 10 m/s2\nfind m = a in m\nen {a}\nso {a}\n', 3)}
bad(C + 's8/bad', BB, C + 's8/shared')
many('s8_x.txt', C + 's8/x.tsv', [('problem', C + 's8/kinds/x.kind', '--with', 'V=3', '--lang', l, '--answer', '--shared', '{sh}') for l in ('en', 'so')], d=C + 's8/kinds', sh=C + 's8/shared'); truth('s8_x_uses.txt', 'uses', '--kinds', C + 's8/kinds', '--shared', C + 's8/shared')
# s9
B9 = C + 's9/before/'; kd = {n: rd(K2 + n + '.kind') for n in ('well', 'berkad', 'cart')}; kd['walk'] = rd(K + 'walk.kind').replace('{name}', 'a pupil'); kd['stone'] = 'pick h 2.0 .. 60.0 step 0.5 m\nuse g\nfind t = sqrt(2 * h / g) in s\nen A [stone] falls {h}. How long does that take?\nso [Stone] ayaa ka soo dhacay {h}. Waa imisa ilbiriqsi?\n'
PP = {'form2': 'title Form 2, forces and work\nlang so\nseed 14\n3 cart\n2 well\n2 walk\n', 'form3': 'title Form 3\nlang en\nseed 15\n2 stone\n3 walk\n2 berkad\n1 stone\n', 'form4': 'title Form 4\nlang en\nseed 14\n5 walk\n4 cart\n', 'exam': 'title Exam\nlang so\nseed 1\nchoices\n3 cart\n3 well\n', 'little': 'title Cart only\nlang en\nseed 1\n1 cart\n', 'both': 'title Work\nlang en\nseed 8\n4 well\n3 berkad\n'}
def tree(d, kinds, facts=None, words=None, papers=None):
    for n, t in kinds.items(): wr(f'{d}/kinds/{n}.kind', t)
    wr(d + '/shared/facts.txt', facts or rd('samples/shared/facts.txt')); wr(d + '/shared/words.txt', words or rd('samples/shared/words.txt'))
    for n, t in (papers or {}).items(): wr(f'{d}/papers/{n}.paper', t)
tree(C + 's9/before', kd, papers=PP); F = rd('samples/shared/facts.txt'); Wd = rd('samples/shared/words.txt'); tree(C + 's9/g', kd, F.replace('9.8 ', '9.81 ')); tree(C + 's9/word', kd, None, Wd.replace('so xoogga', 'so xoogga guud'))
tree(C + 's9/nothing', {**{n: '# read again, 3 May\n\n' + t for n, t in kd.items()}, 'cart': kd['cart'] + '# and one more\n', 'kettle': D['kettle'], 'walk': kd['walk'] + 'wrong "divided" v / t\n'}, F + 'fact air 1.2 kg/m3\n', 'word air en air so hawada\n' + Wd)
tree(C + 's9/range', {**kd, 'cart': kd['cart'].replace('2 .. 20 step 0.5 kg', '2 .. 11 step 0.5 kg').replace('find F', 'need a < 3.5\nfind F').replace('need a < 3.5\nfind F = m * a in N', 'find F = m * a in N\nneed a < 3.5'), 'walk': kd['walk'].replace('60 .. 900 step 30 s', '60 .. 1200 step 60 s')}); tree(C + 's9/gone', {n: t for n, t in kd.items() if n != 'berkad'} | {'berkad': kd['berkad']}, F.replace('9.8 ', '10 ')); os.remove(f'{O}/{C}s9/gone/kinds/stone.kind')
for n in ('g', 'word', 'nothing', 'range', 'gone'): judge('box_judge.py', TMP + '/prog', C + 's9/before', f'{C}s9/{n}', f'{TMP}/b{n}', *(['form3'] if n == 'gone' else []))
# s10
wr(C + 's10/five.box', 'lang so\n# five colours\ngreen cart 1\nblue well 4\nred stone 2\nwhite berkad 0\nblack walk 5\n'); 
wr(C + 's10/kinds/small.kind', 'pick a 1 .. 12 step 1 m\nfind x = a * 2 in m\nen {a}, twice?\nso {a} laba jeer?\n'); wr(C + 's10/small.box', 'lang en\nred small 3\n')
for b, k, s, p in (('samples/marbles/forces.box', 'samples/kinds2', '5', 'rrrrr'), ('samples/marbles/forces.box', 'samples/kinds2', '6', 'wrtwwrtwrr'), (C + 's10/five.box', B9 + 'kinds', '2', 'rwrwwrrwrrwwrr'), (C + 's10/small.box', C + 's10/kinds', '1', 'wwwrrrrrrr')): judge('play_judge.py', TMP + '/prog', b, k, 'samples/shared', s, f'{TMP}/g{s}{len(p)}', p)
shutil.rmtree(TMP)
