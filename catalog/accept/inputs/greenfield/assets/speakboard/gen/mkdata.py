"""python3 mkdata.py OUTDIR : writes the generated samples (talk/, voice/), check_inputs/ (but tools/) and truth/."""
import sys, os, random, subprocess, math, struct, wave, shutil, tempfile, re, datetime
O = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, 'speakref.py'); SRC = os.path.join(HERE, '..', 'samples'); TL = os.path.join(HERE, '..', 'check_inputs', 'tools'); TMP = tempfile.mkdtemp()
def wr(p, t): p = os.path.join(O, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)
def rd(p): return open(os.path.join(O, p), encoding='utf-8').read()
def ref(*a, stage=10, ok=True):
    r = subprocess.run([sys.executable, '-I', REF, *a], capture_output=True, text=True, env=dict(os.environ, REF_STAGE=str(stage), REF_BUG=''), cwd=O); assert not ok or r.returncode == 0, (a, r.stderr); return r
def truth(n, *a, stage=10): wr('truth/' + n, ref(*a, stage=stage).stdout)
def tool(n, *a): r = subprocess.run([sys.executable, os.path.join(TL, n), *a], capture_output=True, text=True, cwd=O); assert not r.returncode, r.stderr; print(n, r.stdout.strip()); return r.stdout
K = 'samples/boards/kitchen.board'
if not os.path.exists(os.path.join(O, K)): wr(K, open(os.path.join(SRC, 'boards/kitchen.board'), encoding='utf-8').read())
# --- what she says: a small grammar with habits
FOOD = 'juice milk boudin gumbo rice toast popsicle banana yogurt crackers beignets cereal apples grapes pasta cheese soup pancakes waffles cookies lemonade carrots peaches oatmeal pudding sausage popcorn pretzels noodles melon corn strawberries'.split(); WHO = 'mama daddy eli boudreaux kayla'.split() + ['maw maw', 'ms guidry', 'paw paw', 'ms thibodeaux', 'nonc ray', 'tante rose', 'jules', 'beau', 'camille', 'mr broussard']; PLAY = ['my tablet', 'the swing', 'my puzzle', 'music', 'the water table', 'my markers', 'the train book', 'the bubbles', 'my drum', 'the blocks', 'my kitchen', 'the magnets', 'my ponies', 'the bean bag', 'my crayons', 'the marbles', 'my radio', 'the parachute', 'my stickers']; PLACE = ["maw maw's", 'the park', 'school', 'the library', 'the bayou', 'church', 'the store', 'the pool', 'the zoo', 'the museum', "kayla's", 'the farm', 'the market', 'the movies', 'the fire station', 'the barber', 'the bakery']; FEEL = 'tired hungry mad happy scared cold hot sad'.split(); BODY = 'tummy head ear leg tooth'.split(); ODD = 'dentist pelican thunder hospital crawfish trampoline wheelchair birthday volcano octopus escalator pajamas dinosaur helicopter tornado pirate'.split()
VT = '''feed the dog|pet the cat|push the swing|ring the bell|open the door|close the window|read the story|turn on the fan|turn off the light|look at the moon|look at the birds|look at the rain|water the plants|stir the batter|knock over the tower|chase the geese|start the engine|find the remote|press the button|smell the coffee|wash the car|climb the hill|splash the water|hear the train|kick the ball|throw the frisbee|roll the dice|brush my hair|find my shoes|hold my hand|fix my chair|zip my jacket|fill my cup|wipe my face|hang up my picture|open my present|scratch my back|lift my foot|charge my tablet|braid my hair|warm up my blanket|tie my ribbon'''.split('|')
def talkdays(seed, start, n, per=(14, 30)):
    r = random.Random(seed); D = []; day = datetime.date.fromisoformat(start); fav = {}
    for _ in range(n):
        we = day.weekday() > 4; food, play, who, place = r.choice(FOOD), r.choice(PLAY), r.choice(WHO), r.choice(PLACE); S = ['good morning ' + r.choice(('mama', 'daddy', 'daddy'))]
        pk = lambda f, L: f if r.random() < .72 else r.choice(L)
        for _ in range(r.randint(*per)):
            S.append(r.choice([lambda: r.choice(('', 'please ', 'can you ', 'can you ', 'eli can you ', 'i want to ')) + r.choice(VT)] * 16 + [lambda: f'can i have {pk(food, FOOD)}', lambda: f'can i have {pk(food, FOOD)}', lambda: 'can i have more ' + pk(food, FOOD), lambda: f'i want to play with {pk(play, PLAY)}', lambda: f'i want to go to {pk(place, PLACE)}', lambda: f'i want to see {pk(who, WHO)}', lambda: f"i don't want {pk(food, FOOD)}", lambda: f"i don't want to go to {pk(place, PLACE)}", lambda: 'i need help', lambda: 'i need to go to the bathroom', lambda: f'i am {r.choice(FEEL)}', lambda: f'my {r.choice(BODY)} hurts',
              lambda: f'where is {pk(who, WHO)}', lambda: f"that's not funny {r.choice(('eli', 'eli', 'daddy'))}", lambda: 'yes please', lambda: 'no', lambda: 'no thank you', lambda: 'all done', lambda: 'leave me alone', lambda: f'i love you {pk(who, WHO)}', lambda: 'what are we doing today', lambda: f"it's my turn {r.choice(('eli', 'eli', 'kayla'))}", lambda: f'tell {pk(who, WHO)} i am {r.choice(FEEL)}', lambda: 'it is too loud', lambda: 'turn it off', lambda: f'because i am {r.choice(FEEL)}', lambda: f'boudreaux ate my {pk(food, FOOD)}', lambda: f'i saw a {r.choice(ODD)}', lambda: 'i want to stay home', lambda: 'ask me again later'])())
        S.append(r.choice(('good night', 'good night', 'i am not tired'))); D.append((day.isoformat(), S)); day += datetime.timedelta(1)
    return D
def daytext(D): return ''.join(d + '\n' + '\n'.join(S) + '\n\n' for d, S in D)
def logs(p, D, seed):
    r = random.Random(seed)
    for d, S in D:
        t = sorted(r.sample(range(6 * 60 + 40, 20 * 60 + 10), len(S))); wr(f'{p}/{d}.txt', ''.join(f'{x // 60:02}:{x % 60:02} {s}\n' for x, s in zip(t, S)))
# s1, s2
def play(r, n, lo=180, hi=2600, start=300): t = start; return [t := t + (r.randint(20, 240) if r.random() < .12 else r.randint(lo, hi)) for _ in range(n)]
H = lambda L: '\n'.join(map(str, L)) + '\n'
def hitsfor(board, picks, r): # the hits that choose these cells, like somebody who waits for the light
    sys.path.insert(0, HERE); import speakref as S
    cwd = os.getcwd(); os.chdir(O); B, f = S.load(board); os.chdir(cwd); p = S.Play(B, f); o = []; t = 0
    for w in picks:
        b = p.b; i, j = next((i, j) for i, x in enumerate(b.rows) for j, (s, y) in enumerate(x[1]) if w in (s, y)); base = p.t0; n = len(b.rows); u = base + (i + n * r.choice((0, 0, 0, 1))) * b.dwell + r.randint(260 if i == 0 else 0, b.dwell - 1)
        o.append(u); p.hit(u); m = len(b.rows[i][1]); v = u + j * b.dwell + (m * b.dwell if r.random() < .15 else 0) + r.randint(260 if j == 0 else 0, b.dwell - 1); o.append(v); p.hit(v)
        if r.random() < .15: o.append(v + r.randint(30, 200))
    return sorted(o)
r = random.Random(1)
wr('samples/boards/breakfast.hits', H(hitsfor(K, ['I want', 'juice', '{speak}', 'no', '!', 'Boudreaux', '{undo}', 'Eli', '{speak}', '{go Letters}', 'm', '{go Letters}', 'i'], r))); HB = 'samples/boards/breakfast.hits'
wr('check_inputs/s1/house.board', '# every kind of cell\n\nboard House\ndwell 700\nok | all done|wait = wait a minute | ha\n. | ? | ! | ,\n{space} | {undo} | {clear} | {speak}\n{go Numbers 1-9} | x | {go Slow}\n\nboard Numbers 1-9\n1 | 2 | 3\n4\nback = {go House} | {undo} | {speak}\n\nboard Slow\ndwell 2000\ny = yes\n{go Numbers 1-9}\n')
P = ['ok', '.', 'wait', '?', '{space}', 'x', 'x', '{undo}', '{undo}', '{undo}', '{go Numbers 1-9}', '1', '{go Numbers 1-9}', '4', 'ok', '{speak}', '{undo}', '{speak}', ',', 'ha', '{clear}', '{undo}', '!', '{clear}', 'x', '{undo}', '{undo}', '{go Slow}', 'y', '{go Slow}', '{go Numbers 1-9}', 'back', 'ha', '{clear}', '{go Slow}', '{go Numbers 1-9}', '{undo}', 'all done', '{space}', '{space}', 'x']; HO = 'check_inputs/s1/house.board'
wr('check_inputs/s1/house.hits', H(hitsfor(HO, P, r))); wr('check_inputs/s1/shaky.hits', H([0, 100, 249, 250, 260, 499, 500, 800] + play(r, 60, 200, 3000, 900))); wr('check_inputs/s1/long.hits', H(play(random.Random(5), 400, 100, 7000)))
truth('s1_breakfast.txt', 'run', K, HB); truth('s1_house.txt', 'run', HO, 'check_inputs/s1/house.hits'); truth('s1_shaky.txt', 'run', K, 'check_inputs/s1/shaky.hits'); truth('s1_long.txt', 'run', HO, 'check_inputs/s1/long.hits')
wr('check_inputs/s1/bad.board', 'board A\na | b\n{go C}\n\nboard B\nc\n')
HL = [int(x) for x in rd('check_inputs/s1/house.hits').split()]; hb = [int(x) for x in rd(HB).split()]
truth('s2_begin.txt', 'show', K, HB, '--at', '0'); truth('s2_word.txt', 'show', K, HB, '--at', str(hb[4] + 1)); truth('s2_after.txt', 'show', K, HB, '--at', str(hb[-1] + 9000)); truth('s2_house.txt', 'show', HO, 'check_inputs/s1/house.hits', '--at', str(HL[21])); HT = {'word': hb[4] + 1, 'after': hb[-1] + 9000, 'house': HL[21]}; print('AT', HT)
ref('run', HO, 'check_inputs/s1/long.hits', '--log', TMP + '/log', '--day', '2026-02-28', '--from', '23:52', stage=2); wr('truth/s2_log.txt', ''.join(f'== {f}\n' + open(TMP + '/log/' + f).read() for f in sorted(os.listdir(TMP + '/log'))))
# s3
TR = talkdays(3, '2026-01-05', 70); TA = talkdays(8, '2026-04-01', 60, (8, 22)); flat = lambda D: '\n'.join(s for _, S in D for s in S) + '\n'; wr('samples/talk/winter.txt', flat(TR[:30])); wr('check_inputs/s3/spring.txt', flat(TA)); wr('check_inputs/s3/alphabet.board', 'board Home\n' + '\n'.join(' | '.join(x) for x in ("abcdef", "ghijkl", "mnopqr", "stuvwx", "yz'")) + '\n{space} | {undo} | {clear} | {speak}\n')
for f in ('samples/talk/winter.txt', 'check_inputs/s3/spring.txt'): ref('arrange', f, '--out', TMP + '/b'); tool('arrange_judge.py', f, TMP + '/b'); tool('arrange_judge.py', f, 'check_inputs/s3/alphabet.board')
# s4
LG = talkdays(21, '2026-02-16', 21, (5, 22)); LG = [x for i, x in enumerate(LG) if i not in (9, 16)]; logs('samples/talk/said', LG[:13], 2); logs('check_inputs/s4/said', LG, 3); wr('check_inputs/s4/said/notes.txt', 'not a day\n'); q = rd('check_inputs/s4/said/2026-03-05.txt').split('\n'); q[3] = q[3][:6] + "I don't want to go to the dentist, because it HURTS me so-so much!"; wr('check_inputs/s4/said/2026-03-05.txt', '\n'.join(q)); wr('check_inputs/s4/said/2026-03-07.txt', '')
truth('s4_sample.txt', 'week', 'samples/talk/said', '--monday', '2026-02-16', stage=4); truth('s4_march.txt', 'week', 'check_inputs/s4/said', '--monday', '2026-03-02', stage=4); truth('s4_empty.txt', 'week', 'check_inputs/s4/said', '--monday', '2026-03-16', stage=4); truth('s4_first.txt', 'week', 'check_inputs/s4/said', '--monday', '2026-02-16', stage=4)
# s5
wr('samples/talk/days.txt', daytext(TR[:28])); wr('check_inputs/s5/learn.txt', daytext(TR[:56])); wr('check_inputs/s5/new.txt', daytext(TR[56:70])); wr('check_inputs/s5/ask.txt', 'good morning / can i have juice | can i have | p\n | |\n | can i | h\n | | zzz\ncan i have gumbo | can i have |\n | i want to | \n')
for s in (5, 10):
    ref('learn', 'check_inputs/s5/learn.txt', '--model', TMP + '/m', stage=s); tool('guess_judge.py', 'make', 'check_inputs/s5/new.txt', TMP + '/q'); open(TMP + '/a', 'w').write(ref('guess', TMP + '/m', '--ask', TMP + '/q').stdout); tool('guess_judge.py', 'score', 'check_inputs/s5/learn.txt', 'check_inputs/s5/new.txt', TMP + '/a', '85', TMP + '/m'); tool('tell_judge.py', 'check_inputs/s5/learn.txt', TMP + '/m')
# s6
wr('samples/boards/common.board', '# everywhere the same\nboard Letters\na | e | i | o | {space}\nt | n | s | r | h | u\nl | d | c | m | y\np | w | g | b | f | v\nk | x | j | q | z\n{undo} | {speak} | {go Talk}\n\nboard Talk\ndwell 900\nrow start: I want | I need | can I have\nrow people: Mama | Daddy | Eli\nrow answers: yes | no | all done\nrow tools: {undo} | {clear} | {speak} | {go Letters}\n')
wr('samples/boards/school.board', 'use common.board\n\nboard School from Talk\ndwell 1100\nrow people: Ms. Guidry = Ms. Guidry, | Kayla\nrow class after people: my turn | too loud | bathroom\nwhere is | when is lunch\n')
wr('samples/boards/mawmaw.board', "use common.board\nboard Talk from Talk\nrow people: Maw Maw | Paw Paw | Boudreaux\nrow answers: -\n")
wr('check_inputs/s6/base/all.board', 'board One\ndwell 500\nrow a: aa | bb\ncc | dd = DD\nrow b: ee\n\nboard Two\nrow q: {go One} | x\n'); wr('check_inputs/s6/base/more.board', 'use all.board\nboard Three from One\nrow b after a: again\nrow z: zz\nboard Two from Two\nrow q: {go Three}\ny\n')
wr('check_inputs/s6/home.board', '# order matters\nuse base/more.board\nuse extra.board\n\nboard Mine from Three\nrow a: -\ndwell 1234\nrow new after z: {go Two} | {go Five} | h = {speak}\nrow z: ZZ\n\nboard One from Mine\nlast\n'); wr('check_inputs/s6/extra.board', 'board Five\n5 | five = 5 5\nboard One from Five\nrow one: {undo}\n')
for n, f in (('school', 'samples/boards/school.board'), ('mawmaw', 'samples/boards/mawmaw.board'), ('home', 'check_inputs/s6/home.board'), ('only', 'check_inputs/s6/only.board')):
    if n == 'only': wr(f, 'use base/more.board\n')
    truth(f's6_{n}.txt', 'flat', f, stage=6)
for n, t in (('norow', 'use base/all.board\nboard X from One\nrow zz: a | b\nrow c after zzz: d\n'), ('circle', 'use circle2.board\nboard A\na\n'), ('circle2', 'use circle.board\nboard B\nb\n'), ('full', 'board F\na\nb\nc\nd\ne\nf\ng\nh\n\nboard G from F\ni\n'), ('nofrom', 'board A from Z\na\n')): wr(f'check_inputs/s6/{n}.board', t); print(n, ref('flat', f'check_inputs/s6/{n}.board', ok=False).stderr.strip())
wr('check_inputs/s6/school.hits', H(play(random.Random(9), 80, 300, 4000))); truth('s6_play.txt', 'run', 'samples/boards/school.board', 'check_inputs/s6/school.hits')
# s7
def lines(board, hf, name, frm='23:58', day='2026-08-29'):
    L = ['']; S = []; out = ref('run', board, hf).stdout.split('\n'); import speakref as X
    os.chdir(O); B, f = X.load(board); p = X.Play(B, f); n = 0
    for t in X.hits(hf):
        o = p.hit(t)
        if o and '\tcell\t' in o[0]:
            n += 1; L.append(p.line.rstrip(' '))
            if len(o) > 1: h, m = map(int, frm.split(':')); d = datetime.datetime.fromisoformat(day) + datetime.timedelta(minutes=h * 60 + m, milliseconds=t); S.append(f"{n}\t{d:%Y-%m-%d}.txt\t{d:%H:%M} {p.said}")
    wr(f'check_inputs/s7/{name}_lines.txt', '\n'.join(L) + '\n'); wr(f'check_inputs/s7/{name}_said.txt', ''.join(x + '\n' for x in S))
r7 = random.Random(7); wr('check_inputs/s7/storm.hits', H(hitsfor(K, ['I want', 'Maw Maw', '{go Letters}', 'a', '{undo}', '{speak}', 'help', '!', '{clear}', '{undo}', '{speak}', 'yes', 'no', '{undo}', '{go Letters}', 'z', '{speak}', 'more', 'juice'], r7))); HS = 'check_inputs/s7/storm.hits'; lines(K, HS, 'storm'); lines(HO, 'check_inputs/s1/house.hits', 'house')
wr('check_inputs/s7/later.hits', H(hitsfor(K, ['{undo}', '{undo}', 'and', '{speak}', 'all done'], r7))); t7 = ref('run', K, HS, '--keep', TMP + '/k').stdout + ref('line', TMP + '/k').stdout + ref('run', K, 'check_inputs/s7/later.hits', '--keep', TMP + '/k').stdout; wr('truth/s7_goes_on.txt', t7)
for b, h, n, lg in ((K, HS, 'storm', []), (K, HS, 'storm', ['log']), (HO, 'check_inputs/s1/house.hits', 'house', [])):
    open(TMP + '/prog', 'w').write(f'#!/bin/sh\nexec {sys.executable} -I {REF} "$@"\n'); os.chmod(TMP + '/prog', 0o755); os.environ['REF_STAGE'] = '8'; tool('power_judge.py', TMP + '/prog', b, h, f'check_inputs/s7/{n}_lines.txt', f'check_inputs/s7/{n}_said.txt', TMP + '/w', *lg)
os.environ['REF_STAGE'] = '10'
# s8
def vow(p, ms, f0, F, seed, lead=40, tail=60, amp=9000):
    r = random.Random(seed); n = ms * 8; z = [r.randint(-300, 300) for _ in range(lead * 8)]; b = [int(amp * math.sin(math.pi * k / n) ** .5 * (.6 * math.sin(2 * math.pi * f0 * k / 8000) + .4 * math.sin(2 * math.pi * F * k / 8000))) for k in range(n)]; z += b + [r.randint(-300, 300) for _ in range(tail * 8)]; p = os.path.join(O, p); os.makedirs(os.path.dirname(p), exist_ok=True)
    with wave.open(p, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(struct.pack(f'<{len(z)}h', *z))
VO = "i want i_want juice more more_juice please no yes maw_maw mama good good_morning don't where is where_is the dog help".split()
for i, w in enumerate(VO): vow(f'samples/voice/{w}.wav', 140 + 45 * len(w.split('_')) + 12 * len(w), 210 + 7 * (i % 5), 500 + 90 * (i % 11), i, 20 + 13 * (i % 4), 30 + 17 * (i % 3), 6000 + 500 * (i % 7))
for i, c in enumerate('abcdefghijklmnopqrstuvwxyz'): vow(f'samples/voice/letters/{c}.wav', 110, 220, 400 + 55 * i, 100 + i, 10, 15, 8000)
for n, t in (('want', 'I want more juice, please!'), ('spell', "good morning Eli. Where is the dog? I don't want 2 crackers"), ('odd', '  ...MORE 22  "help" 22 - 7up '), ('please', 'please'), ('eli', 'eli')):
    z = ref('say', t, '--voice', 'samples/voice', '--out', TMP + '/s.wav'); wr(f'truth/s8_{n}.txt', z.stdout + tool('wavsum.py', TMP + '/s.wav'))
# s9
LN = talkdays(3, '2026-01-05', 70); logs('check_inputs/s9/said', LN[:42], 6); logs('check_inputs/s9/few', LN[42:56], 6); wr('check_inputs/s9/few/read me.txt', 'Andre: keep\n'); wr('check_inputs/s9/learn14.txt', daytext(LN[:42])); ref('learn', 'check_inputs/s9/learn14.txt', '--model', TMP + '/old', stage=5); wr('check_inputs/s9/ask.txt', rd('check_inputs/s5/ask.txt')); shutil.copytree(os.path.join(O, 'check_inputs/s9/said'), TMP + '/sd'); print(ref('forget', TMP + '/sd', '--model', TMP + '/mm').stdout.strip()); tool('tell_judge.py', 'check_inputs/s9/said', TMP + '/mm'); open(TMP + '/a', 'w').write(ref('guess', TMP + '/mm', '--ask', TMP + '/q').stdout); tool('guess_judge.py', 'score', 'check_inputs/s9/learn14.txt', 'check_inputs/s5/new.txt', TMP + '/a', '60', 'first')
for x in ('said', 'few'): tool('forget_judge.py', TMP + '/prog', 'check_inputs/s9/' + x, '-', 'check_inputs/s9/ask.txt', TMP + '/w', *(['plug'] if x == 'few' else []))
# s10
wr('check_inputs/s10/odd.board', 'board Every kind of thing\nsupercalifragilistic | a | I want to go | I want to go to the park with you today | nevertheless | ok ok ok ok | to be or not to be\n{go House of cards} | {undo} | {clear} | {speak} | {space} | b = bathroom | Boudreaux ate | eight\none\ntwo | three\n\nboard House of cards\n1\n')
for n, f in (('kitchen', K), ('school', 'samples/boards/school.board'), ('odd', 'check_inputs/s10/odd.board')): ref('paper', f, '--out', TMP + '/p'); wr(f'truth/s10_{n}.txt', open(TMP + '/p', encoding='utf-8').read())
shutil.rmtree(TMP)
