"""python3 mkdata.py OUTDIR : writes check_inputs/ (but tools/), truth/ and samples/me/log.txt; the other samples are written by hand."""
import sys, os, subprocess, tempfile, shutil
O = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, 'recallref.py'); S0 = os.path.join(HERE, '../samples'); TL = os.path.abspath(os.path.join(HERE, '../check_inputs/tools')); TMP = tempfile.mkdtemp(); V = '-v' in sys.argv; n_ = 0
if not os.path.exists(O + '/samples'): shutil.copytree(S0, O + '/samples')
sys.path.insert(0, TL); sys.dont_write_bytecode = True; import sched as S
PROG = f'{sys.executable} -I {REF}'
def wr(p, t): p = os.path.join(O, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)
def env(st): return dict(os.environ, REF_STAGE=str(st), REF_BUG='', PYTHONDONTWRITEBYTECODE='1')
STAGES = {}
def many(n, table, stages=(10,), **d):
    """table: lines of arguments with | between; truth for each stage in which something changes"""
    global n_
    tab = f'check_inputs/{n.split("_")[0]}/{n.split("_", 1)[1]}.tsv'; wr(tab, ''.join(l.strip().replace(' | ', '\t') + '\n' for l in table.strip().split('\n'))); seen = []
    for st in stages:
        n_ += 1; r = subprocess.run([sys.executable, TL + '/many.py', PROG, tab, f'{TMP}/{n_}', *(f'{a}={b}' for a, b in d.items())], capture_output=True, text=True, cwd=O, env=env(st)); assert not r.returncode, r.stderr[-900:]
        if r.stdout not in seen: seen.append(r.stdout); wr(f'truth/{n}_{st}.txt', r.stdout)
        if V and r.stdout is seen[-1]: print('##', n, st, '\n' + r.stdout)
    STAGES[n] = len(seen)
def mist(n, table, stages=(10,), **d):
    global n_
    tab = f'check_inputs/{n.split("_")[0]}/{n.split("_", 1)[1]}.tsv'; wr(tab, ''.join(l.strip().replace(' | ', '\t') + '\n' for l in table.strip().split('\n')))
    for st in stages: n_ += 1; r = subprocess.run([sys.executable, TL + '/mistakes.py', PROG, tab, f'{TMP}/{n_}', *(f'{a}={b}' for a, b in d.items())], capture_output=True, text=True, cwd=O, env=env(st)); print(n, st, r.stdout.strip(), r.stderr[-500:])
def judge(t, *a, st=10):
    global n_
    n_ += 1; r = subprocess.run([sys.executable, f'{TL}/{t}.py', PROG, *[f'{TMP}/{n_}' if x == 'W' else x for x in a]], capture_output=True, text=True, cwd=O, env=env(st)); print(t, *a, '->', r.stdout.strip() or r.stderr[-900:])
C = 'check_inputs/'; DK = 'samples/decks'
# his own log: five weeks
names = list(S.needs_of(os.path.join(O, DK))); N = S.needs_of(os.path.join(O, DK)); order = []
while len(order) < len(names): order += [c for c in names if c not in order and all(x in order for x in N[c])]
P = S.person(41, order[:34], 33, 11, S.moment('2026-01-26T04:00:00+06:30')[0]); L = []; a = b = 0
for i, (t, c, x, s, _) in enumerate(P):
    if i % 4 == 1: b += 1; L.append(f'{S.stamp(t)} phone-{b} {c} {x} {s}')
    else: a += 1; o = 28800 if S.moment('2026-02-10T09:00:00+06:30')[0] <= t < S.moment('2026-02-21T19:30:00+08:00')[0] else 23400; L.append(f'{S.stamp(t, o)} laptop-{a} {c} {x} {s}')
wr('samples/me/log.txt', ''.join(l + '\n' for l in L)); MINE = L
small = lambda n, t: wr(n, ''.join(l.strip() + '\n' for l in t.strip().split('\n')))
# s1
small(C + 's1/me/log.txt', '''
2026-03-01T23:41:07+06:30 laptop-1 artery good 4
2026-03-01T23:41:20+06:30 laptop-2 vein good 6
2026-03-01T23:52:10+06:30 laptop-4 heartbeat good 3
2026-03-01T23:41:31+06:30 laptop-3 heartbeat again 9
2026-03-03T22:10:40+07:00 laptop-6 vein hard 11
2026-03-03T22:10:00+06:30 laptop-5 artery good 3
2026-03-14T20:00:00+06:30 laptop-10 artery good 2
2026-03-06T21:00:00+06:30 laptop-8 artery hard 2
2026-03-04T21:00:00+06:30 laptop-7 heartbeat good 2
2026-03-04T22:00:00+06:30 laptop-9 old-card good 2
2026-03-14T20:00:09+06:30 laptop-11 goroutine good 2
2026-03-15T20:00:09+06:30 laptop-12 goroutine again 8
2026-03-15T20:05:00+06:30 laptop-13 vein again 8
''')
many('s1_log', '''
plan | --now | 2026-03-15T20:10:00+06:30 | --me | {m} | --decks | {d}
due | --now | 2026-03-15T20:10:00+06:30 | --new | 0 | --me | {m} | --decks | {d}
due | --now | 2026-03-15T20:20:00+08:00 | --me | {m} | --decks | {d}
due | --now | 2026-04-01T20:20:00+06:30 | --new | 200 | --me | {m} | --decks | {d}
answer | vein | good | --at | 2026-03-15T20:30:00+06:30 | --took | 5 | --me | {m} | --decks | {d}
answer | vein | hard | --at | 2026-03-17T21:30:00+06:30 | --took | 5 | --me | {m} | --decks | {d}
plan | --now | 2026-03-18T20:10:00+06:30 | --me | {m} | --decks | {d}
cat | {m}/log.txt
''', (1, 3, 5, 9, 10), m=C + 's1/me', d=DK)
many('s1_first', '''
due | --now | 2026-03-01T20:00:00+06:30 | --me | {m}/new | --decks | {d}
answer | artery | good | --at | 2026-03-01T20:00:05+06:30 | --took | 4 | --me | {m}/new | --decks | {d}
answer | vein | again | --at | 2026-03-01T20:00:15+06:30 | --took | 4 | --me | {m}/new | --decks | {d}
due | --now | 2026-03-01T20:01:00+06:30 | --new | 12 | --me | {m}/new | --decks | {d}
answer | vein | hard | --at | 2026-03-01T20:11:15+06:30 | --me | {m}/new | --decks | {d}
due | --now | 2026-03-01T20:12:00+06:30 | --new | 12 | --me | {m}/new | --decks | {d}
cat | {m}/new/log.txt
''', (1, 3, 10), m=C + 's1/me', d=DK)
grown = lambda ans: ''.join(f'answer | defer | {x} | --at | {S.stamp(S.moment("2026-01-01T21:00:00+06:30")[0] + 86400 * 400 * i, 23400)} | --me | {{m}} | --decks | {{d}}\n' for i, x in enumerate(ans.split()))
wr(C + 's1/one/device.txt', 'desk\n'); many('s1_grows', grown('good good good good good good hard hard good again hard hard hard good good good') + 'cat | {m}/log.txt', (1, 3, 10), m=C + 's1/one', d=DK)
many('s1_easy', grown('easy easy good easy again easy easy easy') + 'cat | {m}/log.txt', (1, 3, 6), m=C + 's1/one', d=DK)
B = {'twice': 'card a\nask ?\nsay !\n\ncard a\nask ?\nsay !\n', 'nosay': '# x\ncard a\nsay !\ncard b\nask ?\nsay !\n', 'needs': 'card a\nask ?\nsay !\nneeds b\n', 'word': 'card a\nask ?\nsya !\nsay !\n', 'name': 'card A a\nask ?\nsay !\n', 'before': '\nask ?\ncard a\nsay !\n'}
for n, t in B.items(): wr(f'{C}s1/bad/{n}/x.cards', t)
mist('s1_mistakes', '\n'.join(f'x.cards:{l}: | due | --now | 2026-03-01T20:00:00+06:30 | --me | {{m}} | --decks | {{b}}/{n}' for n, l in (('twice', 5), ('nosay', 2), ('needs', 4), ('word', 3), ('name', 1), ('before', 2))) + '\nno-such-card | answer | no-such-card | good | --at | 2026-03-01T20:00:00+06:30 | --me | {m} | --decks | {d}\nperfect | answer | vein | perfect | --at | 2026-03-01T20:00:00+06:30 | --me | {m} | --decks | {d}', (1, 10), m=C + 's1/one', d=DK, b=C + 's1/bad')
# s2
T2 = '--new | %d | --keys | {k}/%s.keys | --me | {m} | --decks | {d}'
for n, t in {'plain': '4 space\n2 3\n9 space\n3 3\n5 space\n1 2\n', 'again': '4 space\n2 1\n9 space\n3 3\n5 space\n1 1\n30 space\n2 3\n5 space\n2 1\n8 space\n700 3\n', 'wrong': '3 3\n1 x\n2 space\n1 space\n1 7\n4 3\n2 1\n3 space\n1 Space\n2 3\n', 'quit': '4 space\n2 3\n9 space\n3 q\n5 3\n', 'four': '4 space\n2 4\n3 3\n6 space\n2 4\n2 1\n6 space\n2 3\n'}.items(): wr(f'{C}s2/keys/{n}.keys', t)
def st(now, new, k): return f'study | --now | {now} | ' + T2 % (new, k)
A2 = dict(m=C + 's1/me', d=DK, k=C + 's2/keys')
many('s2_plain', st('2026-03-16T20:00:00+06:30', 1, 'plain') + '\ncat | {m}/log.txt', (2, 3, 10), **A2)
many('s2_again', st('2026-03-16T20:00:00+06:30', 1, 'again') + '\ncat | {m}/log.txt\nplan | --now | 2026-03-17T20:10:00+06:30 | --me | {m} | --decks | {d}', (2, 3, 5, 9, 10), **A2)
many('s2_wrong', st('2026-03-16T20:00:00+06:30', 2, 'wrong') + '\ncat | {m}/log.txt', (2, 3, 10), **A2)
many('s2_quit', st('2026-03-16T20:00:00+06:30', 5, 'quit') + '\n' + st('2026-03-16T20:30:00+06:30', 0, 'plain') + '\ncat | {m}/log.txt\n' + st('2026-03-10T20:30:00+06:30', 0, 'plain'), (2, 3, 10), **A2)
many('s2_nothing', st('2026-03-01T20:00:00+06:30', 0, 'plain').replace('{m}', '{m}/new'), (2, 10), **A2)
many('s2_four', st('2026-03-16T20:00:00+06:30', 1, 'four'), (2, 3, 6, 10), **A2)
# s3
small(C + 's3/me/where.txt', '''
2026-02-21T19:30:00+08:00 +06:30 Mandalay
2026-02-10T09:00:00+06:30 +08:00 Singapore
2026-04-02T10:00:00+06:30 +14:00 Kiritimati
2026-04-05T10:00:00+14:00 -10:00 Honolulu
''')
small(C + 's3/me/log.txt', '''
2026-02-08T23:50:00+06:30 laptop-1 artery good 4
2026-02-09T03:59:59+06:30 laptop-2 vein good 4
2026-02-09T04:00:00+06:30 laptop-3 heartbeat good 4
2026-02-10T02:29:00Z phone-1 packet good 4
2026-02-10T19:59:59Z phone-2 port good 4
2026-02-10T20:00:00Z phone-3 slice good 4
2026-02-11T21:29:59Z phone-4 defer again 4
2026-02-21T11:29:59Z phone-5 goroutine good 3
2026-02-21T21:29:59Z phone-6 mutex good 3
2026-02-21T21:30:00Z phone-7 channel good 3
2026-04-04T13:00:00Z phone-8 udp good 3
2026-04-04T14:00:00Z phone-9 tcp good 3
2026-04-04T20:00:00Z phone-10 dns good 3
2026-04-05T14:00:00Z phone-11 router good 3
''')
q = lambda c, t: f'{c} | --now | {t}' + (' | --new | 0' if c == 'due' else '') + ' | --me | {m} | --decks | {d}'
A3 = dict(m=C + 's3/me', d=DK)
many('s3_nights', '\n'.join([q('plan', '2026-02-09T12:00:00+06:30')] + [q('due', t) for t in ('2026-02-09T03:59:59+06:30', '2026-02-09T04:00:00+06:30', '2026-02-10T03:59:59+06:30', '2026-02-10T04:00:00+06:30', '2026-02-10T21:30:00Z', '2026-02-10T05:00:00+06:30')]), (3, 10), **A3)
many('s3_flights', '\n'.join([q('plan', '2026-04-06T12:00:00Z')] + [q('due', t) for t in ('2026-02-10T19:59:59Z', '2026-02-10T20:00:00Z', '2026-02-11T20:00:00Z', '2026-02-11T21:39:58Z', '2026-02-11T21:39:59Z', '2026-02-22T21:30:00Z')]), (3, 10), **A3)
many('s3_far', '\n'.join(q('due', t) for t in ('2026-04-05T13:59:59Z', '2026-04-05T14:00:00Z', '2026-04-06T13:59:59Z', '2026-04-06T14:00:00Z', '2026-04-07T14:00:00Z')), (3, 10), **A3)
many('s3_day', '\n'.join(q('day', t) for t in ('2026-02-09T03:59:59+06:30', '2026-02-09T03:59:00+06:30', '2026-02-09T04:00:00+06:30', '2026-02-10T18:00:00Z', '2026-02-11T12:00:00Z', '2026-02-22T00:10:00Z', '2026-04-04T13:30:00Z', '2026-04-05T09:00:00Z', '2026-04-05T13:00:30Z')), (3, 10), **A3)
many('s3_mine', '\n'.join([q('plan', '2026-03-01T01:00:00+06:30'), q('due', '2026-03-01T01:00:00+06:30'), q('due', '2026-03-01T12:00:00Z'), st('2026-03-01T01:00:00+06:30', 2, 'plain')]), (3, 5, 9, 10), m='samples/me', d=DK, k=C + 's2/keys')
# s4
for w in ('little', 'edited', 'windows'): judge('fast_judge', 'W', w, st=4); judge('fast_judge', 'W', w)
# s5
for st_ in (5, 10):
    for w, sd in (('two', '1'), ('stick', '2'), ('day', '3'), ('undo', '4'), ('reset', '5'), ('broken', '6'), ('where', '7')): judge('sync_judge', sd, 'W', w, st=st_)
small(C + 's5/me/log.txt', '''
2026-03-01T21:00:00+06:30 laptop-1 defer good 4
2026-03-02T21:00:00+06:30 laptop-2 defer good 4
2026-03-05T17:10:00+06:30 laptop-3 defer good 4
2026-03-05T23:30:00+06:30 laptop-4 defer good 4
2026-03-06T03:59:00+06:30 laptop-5 defer hard 4
2026-03-06T04:00:00+06:30 laptop-6 defer good 4
2026-03-06T05:00:00+06:30 laptop-7 defer again 4
2026-03-06T05:20:00+06:30 laptop-8 defer good 4
2026-03-06T05:30:00+06:30 laptop-9 defer good 4
''')
A5 = dict(m=C + 's5/me', d=DK); many('s5_once', q('plan', '2026-03-07T12:00:00+06:30') + '\nanswer | slice | good | --at | 2026-03-07T12:00:00+06:30 | --me | {m} | --decks | {d}\nanswer | slice | good | --at | 2026-03-07T23:00:00+06:30 | --me | {m} | --decks | {d}\n' + q('plan', '2026-03-07T23:30:00+06:30'), (5, 10), **A5)
u = lambda t: f'undo | --at | {t} | --me | {{m}} | --decks | {{d}}'
many('s5_undo', '\n'.join([u('2026-03-07T12:00:00+06:30'), u('2026-03-07T12:00:01+06:30'), u('2026-03-07T12:00:02+06:30'), q('plan', '2026-03-07T12:00:00+06:30'), 'answer | defer | good | --at | 2026-03-07T12:10:00+06:30 | --me | {m} | --decks | {d}', u('2026-03-07T12:10:01+06:30'), u('2026-03-07T12:10:02+06:30'), q('plan', '2026-03-07T12:20:00+06:30'), u('2026-02-01T12:00:00+06:30'), 'cat | {m}/log.txt']), (5, 10), **A5)
# s6
small(C + 's6/me/log.txt', '''
2026-03-01T21:00:00+06:30 laptop-1 defer easy 4
2026-03-01T21:00:09+06:30 laptop-2 slice good 4
2026-03-05T21:00:00+06:30 laptop-3 defer easy 1
2026-03-19T21:00:00+06:30 laptop-4 defer again 14
2026-03-19T21:20:00+06:30 laptop-5 defer easy 2
''')
A6 = dict(m=C + 's6/me', d=DK, k=C + 's2/keys'); many('s6_old', '\n'.join([q('plan', '2026-03-20T12:00:00+06:30'), q('due', '2026-03-24T12:00:00+06:30')]), (6, 10), **A6)
many('s6_refused', '\n'.join(['answer | slice | easy | --at | 2026-03-20T12:00:00+06:30 | --me | {m} | --decks | {d}', q('plan', '2026-03-20T12:00:00+06:30'), 'cat | {m}/log.txt']), (6, 10), **A6)
mist('s6_says', 'there is no easy any more | answer | slice | easy | --at | 2026-03-20T12:00:00+06:30 | --me | {m} | --decks | {d}', (6, 10), m=C + 's6/me', d=DK)
many('s6_study', st('2026-03-24T20:00:00+06:30', 1, 'four') + '\ncat | {m}/log.txt', (6, 10), **A6)
# s7
for w, sd in (('better', '1'), ('better', '11'), ('honest', '2'), ('falls', '3')): judge('memory_judge', sd, 'W', w, st=7)
judge('memory_judge', '1', 'W', 'numbers'); judge('memory_judge', '11', 'W', 'numbers'); wr(C + 's7/ask.txt', '2026-03-14 pulse\n2026-03-15 artery\n2026-03-15 nat\n')
# s8
for w, sd in (('model', '1'), ('model', '4'), ('back', '2')): judge('plan_judge', sd, 'W', w, DK, st=8); judge('plan_judge', sd, 'W', w, DK)
small(C + 's8/model/log.txt', '\n'.join(MINE)); mist('s8_mistakes', ''.join(f'plan.txt:1: | plan | --now | 2026-03-01T01:00:00+06:30 | --me | {{b}}/{n} | --decks | {{d}}\n' for n in ('low', 'high', 'word', 'number')) + 'fit first | plan | --now | 2026-03-01T01:00:00+06:30 | --me | {b}/nofit | --decks | {d}\nfit first | guess | --ask | {a}/ask.txt | --now | 2026-03-01T01:00:00+06:30 | --me | {b}/nofit | --decks | {d}', (), b=C + 's8/bad', d=DK, a=C + 's7')
for n, t in (('low', 'model 49'), ('high', 'model 98'), ('word', 'modell 90'), ('number', 'boxes 90'), ('nofit', 'model 90')): wr(f'{C}s8/bad/{n}/plan.txt', t + '\n'); wr(f'{C}s8/bad/{n}/log.txt', MINE[0] + '\n')
mist('s8_mistakes', open(f'{O}/{C}s8/mistakes.tsv').read().replace('\t', ' | '), (8, 10), b=C + 's8/bad', d=DK, a=C + 's7'); shutil.rmtree(f'{O}/{C}s8/model')
many('s8_compare', 'compare | --now | 2026-03-01T01:00:00+06:30 | --plans | boxes | --days | 30 | --me | {m} | --decks | {d}\ncompare | --now | 2026-03-01T04:00:00+06:30 | --plans | boxes, boxes | --days | 400 | --me | {m} | --decks | {d}\ncompare | --now | 2026-03-01T04:00:00+06:30 | --plans | boxes | --days | 1 | --me | {m} | --decks | {d}', (8, 9, 10), m='samples/me', d=DK)
# s9
for w, sd in (('one', '1'), ('late', '2'), ('undone', '3'), ('several', '4'), ('modelled', '5')): judge('plan_judge', sd, 'W', w, DK)
small(C + 's9/me/log.txt', '\n'.join(f'2026-0{m}-{d:02}T21:{i:02}:00+06:30 laptop-{k * 10 + i} {c} good 4' for k, (m, d) in enumerate(((1, 5), (1, 6), (1, 9), (1, 16), (2, 2), (3, 1))) for i, c in enumerate(('heartbeat', 'artery', 'vein', 'valve', 'capillary', 'pulse', 'blood-clot', 'stroke', 'systole')) if not (k == 5 and c in ('artery', 'pulse')) and not (k >= 3 and c == 'valve')))
A9 = dict(m=C + 's9/me', d=DK); y = lambda c, t='2026-03-05T21:00:00+06:30': f'why | {c} | --now | {t} | --me | {{m}} | --decks | {{d}}'; an = lambda c, x, t: f'answer | {c} | {x} | --at | {t} | --me | {{m}} | --decks | {{d}}'
many('s9_heart', '\n'.join([q('plan', '2026-03-04T21:00:00+06:30'), an('artery', 'again', '2026-03-05T20:00:00+06:30'), q('plan', '2026-03-05T21:00:00+06:30'), an('heartbeat', 'again', '2026-03-06T01:00:00+06:30'), an('artery', 'good', '2026-03-06T01:01:00+06:30'), an('artery', 'again', '2026-03-06T01:02:00+06:30'), an('pulse', 'good', '2026-03-07T20:00:00+06:30'), q('plan', '2026-03-07T21:00:00+06:30')]), **A9)
many('s9_why', '\n'.join([an('artery', 'again', '2026-03-05T20:00:00+06:30'), an('vein', 'again', '2026-03-05T20:01:00+06:30')] + [y(c) for c in ('stroke', 'pulse', 'capillary', 'artery', 'systole', 'tls', 'blood-clot')] + [u('2026-03-05T20:10:00+06:30'), y('stroke'), y('vein')]), **A9)
wr(C + 's9/circle/a.cards', 'card roof\nask ?\nsay !\nneeds wall\n\ncard door\nask ?\nsay !\n# the wall\n\ncard wall\nask ?\nsay !\nneeds door, ground\n'); wr(C + 's9/circle/b.cards', 'card ground\nask ?\nsay !\nneeds stone\n\ncard stone\nask ?\nsay !\nneeds wall\n'); wr(C + 's9/self/a.cards', 'card roof\nask ?\nsay !\nneeds roof\n')
mist('s9_circles', 'a.cards:14: | plan | --now | 2026-03-04T21:00:00+06:30 | --me | {m} | --decks | {c}\na.cards:4: | plan | --now | 2026-03-04T21:00:00+06:30 | --me | {m} | --decks | {s}', m=C + 's9/me', c=C + 's9/circle', s=C + 's9/self')
# s10
pp = lambda t, n: f'paper | --now | {t} | --nights | {n} | --out | {{w}}/q.txt | --key | {{w}}/a.txt | --me | {{m}} | --decks | {{d}}\ncat | {{w}}/q.txt\ncat | {{w}}/a.txt'
many('s10_paper', pp('2026-03-01T01:00:00+06:30', 3) + '\n' + pp('2026-03-01T12:00:00+06:30', 1), m='samples/me', d=DK); many('s10_nothing', pp('2026-03-01T01:00:00+06:30', 3), m=C + 's10/empty', d=DK) if 0 else None
many('s10_heart', an('valve', 'again', '2026-03-03T23:00:00+06:30') + '\n' + pp('2026-03-04T02:00:00+06:30', 30) + '\n' + pp('2026-01-12T12:00:00+06:30', 2).split('\n')[0], m=C + 's9/me', d=DK)
F = {'filled': 'night 2026-03-01 22:15\n1 g\n3 a\n2 h\n\nnight 2026-03-02 00:40\n17 h\n16 g\n', 'number': 'night 2026-03-01 22:15\n1 g\n77 g\n', 'letter': 'night 2026-03-01 22:15\n1 g\n2 x\n', 'twice': 'night 2026-03-01 22:15\n1 g\n2 g\n1 a\n', 'night': 'night 2026-03-01 22:15\n1 g\nnight 2026-03-09 22:15\n', 'other': 'night 2026-03-02 22:15\n1 g\n'}
for n, t in F.items(): wr(f'{C}s10/sheets/{n}.txt', t)
many('s10_look', pp('2026-03-01T12:00:00+06:30', 2) + '\ncat | {m}/log.txt', m='samples/me', d=DK) if V else None
en = lambda n: f'enter | {{s}}/{n}.txt | --now | 2026-03-04T12:00:00+06:30 | --me | {{m}} | --decks | {{d}}'
many('s10_enter', '\n'.join([pp('2026-03-01T12:00:00+06:30', 2).split('\n')[0], en('filled'), 'cat | {m}/log.txt', en('filled'), q('plan', '2026-03-04T12:00:00+06:30')] + [en(n) for n in ('number', 'letter', 'twice', 'night', 'other')] + [q('plan', '2026-03-04T12:00:00+06:30')]), m='samples/me', d=DK, s=C + 's10/sheets')
for f in ('truth/s10_look_10.txt', C + 's10/look.tsv'): os.path.exists(f'{O}/{f}') and os.remove(f'{O}/{f}')
print({k: v for k, v in STAGES.items() if v > 1}); shutil.rmtree(TMP)
