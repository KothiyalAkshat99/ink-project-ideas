#!/usr/bin/env python3
"""Seeded maker of every generated input of cowright. usage: python3 -I gen/make.py [ROOT]. It lets gen/ref.py (as of the session in question) write the folders, so nothing is typed by hand."""
import importlib.util, json, os, random, shlex, shutil, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(H); DRAFT = os.path.join(os.path.dirname(H), 'samples', 'draft.txt')
spec = importlib.util.spec_from_file_location('ref', H + '/ref.py'); ref = importlib.util.module_from_spec(spec); spec.loader.exec_module(ref)


def at(p, n):
    ref.ASOF = n; d = os.path.join(ROOT, p); os.makedirs(d, exist_ok=True); os.chdir(d)


def go(l):
    """a command line, as it stands in a scene"""
    ref.NOTE.clear()
    try: return ref.run(shlex.split(l) if isinstance(l, str) else l)
    except ref.Stop as e: return ['! ' + str(e)]


def fresh(*names):
    for n in names: shutil.rmtree(n, ignore_errors=True)


def scene(name, text): open(name + '.scene', 'w', encoding='utf-8').write(text.strip('\n') + '\n')


def begin(who, text=DRAFT, others=()):
    fresh(who, *others); go(['start', who, who]); go(['read', who, text])
    if others:
        go(['pack', who, '_p'])
        for o in others: go(['start', o, o]); go(['join', o, '_p'])
        os.remove('_p')


PEOPLE = ['MOIRA', 'CALUM', 'DOLINA', 'THE MINISTER', 'THE MOTHER']
A = 'the ferry;the rain;my mother;the bull;Mr Macaulay;that timetable;the wind;your suitcase;the minister;a scone;the last sailing;the whole island;Tuesday;the kettle;nobody'.split(';')
B = 'is late again;was never on time;has a ticket;knows the way home;said nothing;is what I remember;will not wait;smells of diesel;came back in March;is older than both of us;cannot swim;has been cancelled;sings when it thinks it is alone'.split(';')
C = 'Perhaps.;And you know it.;I checked.;Ask Dolina.;Twice.;Since 1971.;That is all.;In this weather?;Seadh.;Not today.;God help us.;Well then.'.split(';')


def words(r, who=None, short=False):
    t = r.choice(A) + ' ' + r.choice(B); t = t[0].upper() + t[1:] + '.'
    if not short and r.random() < .5: t += ' ' + r.choice(C)
    return f'{who or r.choice(PEOPLE)}: {t}' if r.random() < .85 else f'({t})'


def play(name, seed, n, who, kinds, start=6, every=8):
    """a random evening: commands that work, with what people see in between"""
    r = random.Random(seed); out = []; fresh(*who)
    def do(l, show='.'): x = go(l); assert not x or x[0][:2] != '! ', (l, x); out.append(f'{show} {l}')
    for w in who: do(f'start {w} {w}')
    do(f'add {who[0]} 0 "# 1. One"')
    for k in range(start): do(f'add {who[0]} {k + 1} {shlex.quote(words(r) if k != 3 else "# 2. Two")}')
    do(f'pack {who[0]} all.cow')
    for w in who[1:]: do(f'join {w} all.cow')
    for k in range(n):
        w = r.choice(who); P = ref.Play(w); L = P.lines(); i = r.randint(1, len(L)); j = r.randint(0, len(L)); c = r.choices(*zip(*kinds.items()))[0]
        if c == 'add' or len(L) < 4: do(f'add {w} {j} {shlex.quote(words(r, short=True))}')
        elif c == 'change': do(f'change {w} {i} {shlex.quote(words(r, short=True))}')
        elif c == 'same': do(f'change {w} {i} "MOIRA: Well then."')
        elif c == 'cut': do(f'cut {w} {i}')
        elif c == 'move' and j != i and not P.w(L[i - 1]).startswith('# '): do(f'move {w} {i} {j}')
        elif c == 'scene':
            h = [q + 1 for q, l in enumerate(L) if P.w(l).startswith('# ')]
            if len(h) > 1: do(f'move {w} {h[-1]} 0')
        elif c == 'choose':
            b = [q + 1 for q, l in enumerate(L) if len(P.vs(l)) > 1]
            if b: do(f'choose {w} {r.choice(b)} b')
        elif c in ('undo', 'redo'):
            x = go(f'{c} {w}'); out.append(f'= {c} {w}')
        elif c == 'send': v = r.choice([x for x in who if x != w]); do(f'pack {v} {v}.cow'); do(f'join {w} {v}.cow', '=')
        if k % every == every - 1: out.append(f'= show {w}')
    for v in who: do(f'pack {v} {v}.cow')
    for w in who:
        for v in r.sample(who, len(who)):
            if v != w: do(f'join {w} {v}.cow')
    out += ['same ' + ' '.join(who), f'= show {who[0]}']; scene(name, '\n'.join(out)); fresh(*who)
    for f in os.listdir('.'):
        if f.endswith('.cow') and f[:-4] in who + ['all']: os.remove(f)


# s1
at('check_inputs/s1', 1); open('old.txt', 'w', encoding='utf-8').write('﻿# 1. Uig\r\n\r\n   MÒRAG: Chan eil.  \r\n(Silence: long.)\r\nJOHN THE POST: A parcel: for you.\r\nMr Macaulay: not a name in capitals.\r\n')
scene('first', '''
= start e eilidh
= show e
= add e 0 "# 1. The slip"
= add e 1 "MOIRA: Is it running?"
= add e 2 "CALUM: No."
= add e 1 "Rain."
= change e 3 "MOIRA: Is it running the day?"
= show e
= cut e 2
= add e 1 "MÒRAG: Chan eil, a ghràidh."
= show e
tool e/log.jsonl e
''')
scene('wrong', '''
. start e eilidh
. add e 0 "One."
= add e 1 ""
= add e 2 "Two."
= change e 0 "Two."
= change e 2 "Two."
= cut e 7
= start e eilidh
= show e
= show nowhere
''')
scene('after', '''
. start e eilidh
. add e 0 "One."
. add e 1 "Two."
. add e 2 "Three."
. cut e 2
. add e 1 "Between one and three, first."
. add e 1 "Between one and three, earlier."
. add e 3 "Behind the first."
. add e 0 "Top."
= show e
tool e/log.jsonl e
''')
scene('move', '''
. start e eilidh
. read e draft.txt
. move e 5 2
. move e 5 2
. move e 14 0
= show e
= show e --scene 1
= move e 1 3
= move e 3 3
tool e/log.jsonl e
'''); shutil.copy(DRAFT, 'draft.txt')
scene('read', '''
. start e eilidh
. add e 0 "Before."
. read e old.txt
= show e
. read e draft.txt
sum show e
= show e --scene 4
''')
scene('rewrite', '. start e eilidh\n' + '\n'.join(f'. add e {k} "Line {k + 1}."' for k in range(12)) + '\n' + '\n'.join(f'. change e {k * 5 % 12 + 1} "Again {k}."' for k in range(20)) + '\n. cut e 4\n. cut e 4\n. move e 9 1\n= show e\ntool e/log.jsonl e')
# s2
at('check_inputs/s2', 2); shutil.copy(DRAFT, 'draft.txt')
open('small.txt', 'w').write('Before the curtain. IAIN hums.\nIAIN: Ah.\n# 1. One\nANNA: First after the heading.\nANNA: Still me.\nIAIN: A very long line that nobody will ever learn by heart.\nANNA: Yes.\nShe hits IAIN with ANNABEL\'s umbrella.\nIAIN: Ow.\n# 2. Two\nANNABEL: My umbrella!\nANNA goes.\n# 3. Three\nBEN: Nobody is here.\n# 4. Four\nIAIN: I am.\nIain sits, ANNA.\nANNA: So am I.\n')
for n, t in (('moira', 'part e MOIRA'), ('minister', 'part e "THE MINISTER"'), ('cast', 'cast e')): scene(n, f'. start e eilidh\n. read e draft.txt\n= {t}')
scene('small', '. start e eilidh\n. read e small.txt\n= part e ANNA\n= part e IAIN\n= part e ANNABEL\n= part e Anna\n= part e JOHN')
scene('doubled', '. start e eilidh\n. read e small.txt\n= cast e\n. cut e 14\n. cut e 11\n. change e 13 "BEN: I am."\n= cast e')
# s3
K3 = dict(add=5, change=5, cut=2, move=3, send=3, choose=1, same=1, scene=.5)
at('samples/three', 3); begin('eilidh', others=('calum', 'ruaridh'))
for l in ('change eilidh 30 "THE MOTHER: The ferry is not running, a ghràidh."', 'add eilidh 35 "MOIRA: It was the last thing I said to you. On the phone. I said: next week."', 'cut eilidh 8', 'move eilidh 43 40',
          'change calum 30 "THE MOTHER: She is not running, the ferry."', 'change calum 8 "CALUM: The one with the engine."', 'add calum 13 "MOIRA: And I have a single."', 'add calum 45 "CALUM: Mind the bull."',
          'change ruaridh 35 "THE MOTHER: In March I could still hear you come up the stairs."', 'add ruaridh 35 "MOIRA: You never said."', 'move ruaridh 14 0', 'add ruaridh 45 "(The bull goes on board. He does not look back.)"'): x = go(l); assert not x, x
at('check_inputs/s3', 3)
scene('three', '''
. pack eilidh e.cow
. pack calum c.cow
. pack ruaridh r.cow
= join eilidh c.cow
= join eilidh r.cow
= join eilidh c.cow
= join calum r.cow
= join calum e.cow
. join ruaridh c.cow
. join ruaridh e.cow
same eilidh calum ruaridh
= show eilidh
tool eilidh/log.jsonl eilidh
. pack calum c2.cow
tool c2.cow eilidh
''')
for k, (s, n, w) in enumerate(((1, 60, ['anna', 'ben', 'cal']), (2, 70, ['mo', 'di', 'al']), (3, 90, ['x', 'y', 'z']), (4, 60, ['zed', 'amy', 'kay'])), 1): play(f'mix{k}', s, n, w, K3, every=15)
P = {}
begin('a', others=('b', 'c')); r = random.Random(5)
for k in range(1, 7):
    for w in 'abc': n = len(ref.Play(w).lines()); go(['add', w, str(r.randint(0, n)), words(r)]); go(['change', w, str(r.randint(1, n)), words(r)]); go(['pack', w, 'full']); t = open('full', encoding='utf-8').read().split('\n')[1:]; m = [l for l in t if l and json.loads(l[9:])['id'].startswith(w + ':')]; open(f'{w}{k}.cow', 'w', encoding='utf-8').write('cowright-pack 1\n' + '\n'.join(m[-2:] + ([] if k % 3 else m[:2])) + '\n')
    if k in (2, 4):
        for w in 'abc': go(['pack', w, 'p_' + w])
        for w in 'abc':
            for v in 'abc': v != w and go(['join', w, 'p_' + v])
go(['pack', 'a', 'first']); t = open('first', encoding='utf-8').read().split('\n'); n = 1 + sum(1 for _ in open(DRAFT) if _.strip()); open('draft1.cow', 'w', encoding='utf-8').write('\n'.join(t[:20]) + '\n'); open('draft2.cow', 'w', encoding='utf-8').write(t[0] + '\n' + '\n'.join(t[20:n]) + '\n')
fresh('a', 'b', 'c'); [os.remove(f) for f in ('full', 'first', 'p_a', 'p_b', 'p_c')]
parts = [f'{w}{k}.cow' for w in 'abc' for k in range(1, 7)] + ['draft1.cow', 'draft2.cow']
for k in (1, 2, 3):
    r.shuffle(parts); q = list(parts) + r.sample(parts, 4) if k > 1 else sorted(parts, reverse=True); z = []
    for i, f in enumerate(q): z.append(f'{"=" if k == 1 else "."} join n {f}'); i in (5, 12) and z.append('= show n')
    scene(f'pieces{k}', '. start n new\n' + '\n'.join(z) + '\n= show n\n. pack n n.cow\ntool n.cow n')
scene('both', '''
. start a anna
. start b ben
. add a 0 "One."
. add a 1 "Two."
. add a 2 "Three."
. pack a a.cow
. join b a.cow
. change a 1 "One, says Anna."
. change b 1 "One, says Ben."
. cut a 2
. change b 2 "Two, says Ben."
. cut a 2
. pack a a.cow
. pack b b.cow
. join a b.cow
. join b a.cow
same a b
= show a
. change a 1 "Both."
. change b 1 "Both."
. cut b 2
. pack b b.cow
. join a b.cow
= show a
= part a ANNA
''')
scene('cast', '. start a anna\n. start b ben\n. add a 0 "# 1"\n. add a 1 "ANNA: One two three."\n. pack a a.cow\n. join b a.cow\n. change b 2 "BEN: One."\n. change a 2 "ANNA: One two."\n. pack b b.cow\n. join a b.cow\n= show a\n= cast a\n= part a ANNA')
scene('choose', '''
. start a anna
. start b ben
. add a 0 "One."
. pack a a.cow
. join b a.cow
. change a 1 "Anna's one."
. change b 1 "Ben's one."
. change b 1 "Ben's better one."
. pack b b.cow
. join a b.cow
= show a
= choose a 1 c
. choose a 1 b
= show a
= choose a 1 a
. pack a a.cow
. join b a.cow
= show b
''')
# s4
at('samples/locked', 4); begin('eilidh', others=('calum',)); H = lambda w, k: ref.Play(w).lines().index(ref.Play(w).heads()[k - 1]) + 1
go('lock calum 3'); go('pack calum _c'); go('join eilidh _c'); os.remove('_c'); go('lock eilidh 1'); h = H('eilidh', 3)
for k, t in enumerate(['THE MOTHER: The ferry is not running. I heard it on the Gaelic news.', 'MOIRA: I know, Mam. I can see it from here. It is the size of a school.', 'THE MOTHER: You could have come at Christmas.']): go(['change', 'eilidh', str(h + 2 + k), t])
go(['add', 'eilidh', str(h + 6), 'MOIRA: You sent me a photograph of a chair.']); go(['add', 'eilidh', str(h + 6), 'THE MOTHER: It was a good chair.']); go(['cut', 'eilidh', str(h + 8)]); go(['move', 'eilidh', str(h + 9), str(h + 1)]); go(['change', 'eilidh', '4', 'CALUM: She is not.'])
go(['add', 'eilidh', str(h), 'The kettle, always the kettle.']); go(['move', 'eilidh', '20', str(h + 2)]); go(['change', 'eilidh', str(h), '# 3. The kitchen, 1998']); go(['change', 'eilidh', str(h + 2), 'THE MOTHER: It is not running. I rang them.'])
go(['change', 'calum', str(h + 2), 'THE MOTHER: Chan eil i a\' ruith, a ghràidh.']); go(['add', 'calum', str(h + 7), '(She laughs. MOIRA does not.)']); go(['lock', 'calum', '2']); assert open('eilidh/waiting.jsonl').read().count('\n') == 11
at('check_inputs/s4', 4); two = '. start a anna\n. start b ben\n. read a small.txt\n. pack a a.cow\n. join b a.cow\n'; shutil.copy(os.path.join(ROOT, 'check_inputs/s2/small.txt'), 'small.txt')
send = lambda x, y: f'. pack {x} {x}.cow\n= join {y} {x}.cow\n'
scene('lock', two + '= lock a 1\n= locks a\n= lock a 1\n= lock a 9\n= change a 4 "ANNA: Mine."\n' + send('a', 'b') + '= locks b\n= unlock b 1\n= change b 4 "ANNA: Theirs."\n= add b 8 "BEN: In."\n= add b 10 "BEN: Not in."\n= locks b\n= show b')
scene('two', two + '. add a 0 "Later."\n. lock a 2\n. lock b 2\n. lock b 4\n' + send('a', 'b') + send('b', 'a') + '= locks a\n= locks b\n= change a 13 "ANNABEL: Mine?"\n. unlock b 2\n' + send('b', 'a') + '= locks a')
scene('release', two + '. lock a 1\n. lock a 2\n' + send('a', 'b') + '= change b 5 "ANNA: Ben was here."\n= cut b 6\n= add b 11 "BEN: In two."\n= move b 14 3\n= locks b\n. change a 5 "ANNA: And Anna."\n. unlock a 1\n' + send('a', 'b') + '= show b\n= locks b\n. unlock a 2\n' + send('a', 'b') + send('b', 'a') + '= show a\nsame a b')
scene('before', two + '. change b 4 "ANNA: Before I knew."\n. lock a 1\n' + send('b', 'a') + '= show a --scene 1')
# s5
at('check_inputs/s5', 5); shutil.copy(DRAFT, 'draft.txt'); shutil.copy('../s2/small.txt', 'small.txt')
scene('night', two + '. change a 5 "ANNA: My nonsense."\n' + '\n'.join(f'. add b {k} "BEN: Night shift {k}."' for k in range(4, 12)) + '\n' + send('b', 'a') + '= undo a\n= show a\n= undo b\n= undo b\n' + send('b', 'a') + send('a', 'b') + 'same a b\n= show a')
scene('theirs', two + '. change a 4 "ANNA: Anna one."\n. add a 4 "ANNA: Anna new."\n. cut a 7\n. move a 9 1\n' + send('a', 'b') + '. change b 5 "ANNA: Ben one."\n. change b 6 "ANNA: Ben two."\n. move b 2 8\n. cut b 1\n' + send('b', 'a') + '= show a\n= undo a\n= undo a\n= undo a\n= undo a\n= undo a\n= show a\n' + send('a', 'b') + 'same a b')
scene('versions', two + '. change a 4 "ANNA: A."\n. change b 4 "ANNA: B."\n' + send('b', 'a') + '= show a --scene 1\n. change a 4 "ANNA: Both."\n. undo a\n= show a --scene 1\n. cut a 4\n= undo a\n= show a --scene 1\n. choose a 4 b\n= undo a\n' + send('a', 'b') + 'same a b\n= undo b\n= undo a\n= show b --scene 1')
scene('cut', two + '. cut a 5\n. cut a 5\n' + send('a', 'b') + '. cut b 4\n' + send('b', 'a') + '= undo a\n= undo a\n= undo b\n= show a\n. change a 4 "ANNA: X."\n' + send('a', 'b') + '. cut b 4\n' + send('b', 'a') + '= undo a\n= show a')
scene('many', '. start a anna\n. read a small.txt\n. start b ben\n' + send('a', 'b') + '. move a 12 2\n= show a\n. change b 13 "BEN: Is somebody here?"\n' + send('b', 'a') + '= undo a\n= show a\n. read a small.txt\n= undo a\n= undo a\n= show a\n= undo a')
for k, (s, n, w) in enumerate(((11, 70, ['anna', 'ben', 'cal']), (12, 80, ['mo', 'di', 'al']), (13, 110, ['x', 'y', 'z'])), 1): play(f'mix{k}', s, n, w, dict(K3, undo=7, send=4), every=20)
scene('redo', two + '= redo a\n. change a 4 "ANNA: A."\n. cut a 5\n= undo a\n= undo a\n= redo a\n= show a --scene 1\n= redo a\n= redo a\n= undo a\n' + '. change b 4 "ANNA: B."\n' + send('b', 'a') + '= redo a\n= undo a\n. add a 0 "New."\n= redo a\n= show a')
play('redo_mix', 15, 90, ['anna', 'ben'], dict(add=3, change=4, cut=2, move=2, undo=6, redo=5, send=1), every=15)
# s6
at('check_inputs/s6', 6); shutil.copy('../s2/small.txt', 'small.txt')
sg = two + '. start m morag\n. join m a.cow\n. suggest m 6 "IAIN: A line that somebody will learn." --why "breath, please"\n. suggest m 9 --cut\n. suggest m 4 "ANNA: Second, really."\n. suggest m 4 "ANNA: Or this."\n'
scene('suggest', sg + '= suggestions m\n= show m --scene 1\n= suggestions a\n' + send('m', 'a') + '= suggestions a\n= suggest a 40 "No."\n= cast a\n. move a 9 1\n. cut a 5\n= suggestions a')
scene('decide', sg + send('m', 'a') + send('m', 'b') + '. accept a 1\n. decline a 1\n. accept a 2\n= suggestions a\n= accept a 4\n= show a\n. decline b 1\n. accept b 2\n' + send('a', 'b') + send('b', 'a') + '= suggestions a\n= suggestions b\nsame a b\n= show a --scene 1')
scene('cutline', sg + send('m', 'a') + '. cut a 4\n= suggestions a\n. accept a 3\n= show a --scene 1\n. change a 6 "IAIN: Mine."\n. accept a 1\n= suggestions a\n= show a --scene 1')
scene('undo', sg + send('m', 'a') + '. accept a 1\n. decline a 1\n= suggestions a\n= undo a\n= undo a\n= suggestions a\n= show a --scene 1\n= undo m\n' + send('m', 'a') + '= suggestions a\n= redo a\n= suggestions a')
# s7
at('check_inputs/s7', 6); shutil.copy('../s2/small.txt', 'small.txt')
ref.ASOF = 4; begin('old', 'small.txt', ('friend',)); go('lock friend 1'); go('pack friend f.cow'); go('join old f.cow'); go('change old 5 "ANNA: I wait."'); go('add old 5 "ANNA: I wait too."'); go('cut old 8'); go('add old 5 "ANNA: And I."'); go('unlock friend 1'); go('lock friend 2'); go('change friend 5 "ANNA: I did not."'); go('pack friend f.cow')
shutil.copytree('old', 'killed', dirs_exist_ok=True); P = ref.Play('killed'); w = open('killed/waiting.jsonl', encoding='utf-8').read().split('\n')
for k in (1, 2): P.do(dict(json.loads(w[k - 1][9:]), waited=k))
P.save(); shutil.copytree('killed', 'killed2', dirs_exist_ok=True); P = ref.Play('killed2'); [P.do(dict(json.loads(w[k - 1][9:]), waited=k)) for k in (3, 4)]; P.pj['format'] = 2; P.save()
begin('newer', 'small.txt'); json.dump({'format': 7, 'me': 'newer'}, open('newer/project.json', 'w'))
scene('locked', '= show eilidh\nthere eilidh/waiting.jsonl\nsame eilidh eilidh\n. pack calum c.cow\n= join eilidh c.cow\n. pack eilidh e.cow\n. join calum e.cow\nsame eilidh calum\n= show calum --scene 3')
scene('gone', '= lock old 1\n= locks old\n= unlock old 1\n= change old 13 "BEN: Free."\n= show old')
scene('waited', '= show old\n= show old\nthere old/waiting.jsonl\n= join old f.cow\n= show old')
scene('killed', '= show killed\n= show killed2\nsame old killed killed2\nthere killed/waiting.jsonl\n= show killed')
scene('newer', '= show newer\n= add newer 0 "Top."\n= pack newer n.cow\nthere n.cow')
scene('oldpack', '. start n new\n= join n f.cow\n= show n --scene 1\n. change n 5 "ANNA: New here."\n. pack n n.cow\n. join friend n.cow\n. join old n.cow\n. join old f.cow\n. join n f.cow\n. pack old o.cow\n. join n o.cow\n. join friend o.cow\nsame n old friend')
scene('history', '. join old f.cow\n' + '\n'.join(f'= history old --line {k}' for k in (3, 5, 6, 7)) + '\n. move old 5 1\n= undo old\n= history old --line 5\n= history old --cut\n= history old --line 70')
scene('history_both', two + '. change a 4 "ANNA: A."\n. cut a 5\n. change b 4 "ANNA: B."\n. cut b 5\n. cut b 5\n' + send('b', 'a') + '= history a --line 4\n= history a --cut\n. undo a\n= history a --cut')
# s8
at('check_inputs/s8', 8); shutil.copy('../s2/small.txt', 'small.txt'); shutil.copy(DRAFT, 'draft.txt')
scene('moira', '. start e eilidh\n. read e draft.txt\n. start r ruaridh\n. pack e e.cow\n. join r e.cow\n= rename e MOIRA MÒRAG\n. add r 13 "MOIRA: Eleven new lines."\n. change r 4 "MOIRA: Not running."\n. suggest r 5 "MOIRA: Today?"\n. pack r r.cow\n= join e r.cow\n= show e\n= cast e\n= part e MÒRAG\n= part e MOIRA\n= suggestions e\n. add e 1 "MÒRAG: And one of mine."\n. pack e e.cow\n. join r e.cow\nsame e r\n. add r 2 "MÒRAG: Ruaridh has heard."\n. pack r r.cow\n. join e r.cow\n= undo e\n= undo e\n= cast e')
scene('again', two + '. rename a ANNA HANNAH\n. rename a HANNAH JOANNA\n. rename b ANNA ANNIKA\n' + send('b', 'a') + send('a', 'b') + 'same a b\n= cast a\n= rename a ANNA MOLLY\n= rename a JOANNA BEN\n= rename a JOANNA ANNA\n= cast a\n= rename a ANNA anna')
scene('two', two + '. rename a ANNA MOLLY\n. rename b BEN MOLLY\n' + send('b', 'a') + '= cast a\n= part a MOLLY\n. rename a ANNABEL ANNA\n= show a')
scene('undo', two + '. rename a ANNA MOLLY\n. rename a MOLLY HOLLY\n. change a 4 "HOLLY: First."\n= undo a\n= undo a\n= show a --scene 1\n= undo a\n= cast a\n. rename a ANNA POLLY\n. rename b IAIN EWAN\n. rename b ANNA DOLLY\n. rename b DOLLY LOLLY\n' + send('b', 'a') + '= undo a\n= cast a')
scene('mentions', '. start e eilidh\n. read e draft.txt\n. rename e MOIRA MÒRAG\n= mentions e MOIRA\n= mentions e mÒrag\n= mentions e bull\n= mentions e bul')
scene('history', two + '. change a 4 "ANNA: Hm."\n. rename a ANNA MOLLY\n. cut a 5\n= history a --line 4\n= history a --cut')
# s9: a year
def year(seed, folder, friend, n, may, jan):
    """written straight, command by command, as the program would"""
    r = random.Random(seed); fresh(folder, friend); go(['start', folder, 'eilidh'])
    P = ref.Play(folder); P.run = None; a = ''; L = []
    def put(**o): x = P.do(o); P.dirty(); return x['id']
    place = {}; ver = {}
    for s in range(1, 9):
        a = put(do='add', after=a, text=f'# {s}. ' + r.choice(A).capitalize()); L.append(a); place[a] = a; ver[a] = a
        for _ in range(45): a = put(do='add', after=a, text=words(r)); L.append(a); place[a] = a; ver[a] = a
    while P.st.n < n:
        q = int(min(max(r.gauss(P.st.n / n, .12), 0), .999) * len(L)); l = L[q]; k = r.random()
        if k < .84: t = words(r); c = put(do='change', line=l, over=[ver[l]], text=t if not l == L[0] else '# 1. The slip'); ver[l] = c
        elif k < .92 and len(L) < 900: x = put(do='add', after=place[l], text=words(r)); L.insert(q + 1, x); place[x] = x; ver[x] = x
        elif k < .97 and q > 2 and P.st.text[ver[l]][0] != '#': put(do='cut', line=l, over=[ver[l]]); L.pop(q); del place[l]
        elif 5 < q < len(L) - 5 and P.st.text[ver[l]][0] != '#': t = L[q - 3]; place[l] = put(do='move', line=l, after=place[t]); L.pop(q); L.insert(q - 2, l)
        if P.st.n == may:
            P.save(); go(['pack', folder, '_m']); go(['start', friend, friend]); go(['join', friend, '_m']); os.remove('_m')
    P.save()
    for _ in range(jan):
        n_ = len(ref.Play(friend).lines()); i = str(r.randint(2, n_)); go(r.choice([['add', friend, i, words(r, 'CALUM')], ['change', friend, i, words(r, 'CALUM')], ['cut', friend, i], ['move', friend, i, str(r.randint(1, n_))]]))
at('samples/year', 9); year(99, 'eilidh', 'calum', 9600, 3000, 40); go(['pack', 'calum', '_c']); t = open('_c', encoding='utf-8').read().split('\n'); open('calum.cow', 'w', encoding='utf-8').write(t[0] + '\n' + '\n'.join(x for x in t[1:] if '"id":"calum:' in x) + '\n'); os.remove('_c'); fresh('calum')
at('check_inputs/s9', 9); shutil.copy('../s2/small.txt', 'small.txt'); year(7, 'y2', 'fay', 1500, 500, 30)
D = ' --day 2027-02-12'
scene('kettle', f'cp eilidh full\n= tidy eilidh{D}\nerr show eilidh --scene 3 --stats\nsame eilidh full\nsize eilidh 700000\n' + '\n'.join(f'. add eilidh {k * 30 + 5} "MOIRA: After the cake, {k}."\n. change eilidh {k * 17 + 3} "CALUM: After the cake, {k}."' for k in range(10)) + '\nerr show eilidh --scene 2 --stats\n= tidy eilidh\nerr show eilidh --scene 2 --stats\nsize eilidh 700000')
scene('may', f'cp eilidh full\n. tidy eilidh{D}\n= join eilidh calum.cow\n. join full calum.cow\nsame eilidh full\nsum show eilidh\n= join eilidh calum.cow\n= tidy eilidh{D}\nsame eilidh full')
scene('fay', f'cp y2 full\ncp fay fay2\n. tidy y2{D}\n. pack fay f.cow\n. pack full full.cow\n= join y2 f.cow\n. join full f.cow\nsame y2 full\n= show y2 --scene 5\n. tidy y2{D}\n. join fay full.cow\nsame y2 full fay')
scene('lost', f'. rename y2 MOIRA MÒRAG\n. change y2 3 "MÒRAG: Tidy me."\n= tidy y2{D}\n= undo y2\n. change y2 3 "MÒRAG: Not tidy."\n= undo y2\n= show y2 --scene 1\n= undo y2\n= history y2 --line 3')
scene('open', two + '. change a 4 "ANNA: A."\n. change b 4 "ANNA: B."\n. cut b 5\n. suggest b 6 "IAIN: Short." --why breath\n. suggest b 7 --cut\n' + send('b', 'a') + f'. decline a 2\n. rename a ANNA MOLLY\n= tidy a{D}\n= show a\n= suggestions a\n. accept a 1\n. choose a 4 b\n. add b 4 "ANNA: Later."\n. change b 4 "ANNA: B again."\n' + send('b', 'a') + '= show a')
scene('wait', f'. start n new\n. join n part2.cow\n= show n\n. tidy n{D}\n= show n\n. join n part1.cow\n= show n'); begin('w', 'small.txt'); go('pack w w.cow'); t = open('w.cow', encoding='utf-8').read().split('\n'); open('part1.cow', 'w', encoding='utf-8').write('\n'.join(t[:9]) + '\n'); open('part2.cow', 'w', encoding='utf-8').write(t[0] + '\n' + '\n'.join(t[9:])); fresh('w'); os.remove('w.cow')
scene('pack', f'cp y2 full\n. tidy y2{D}\n. add y2 5 "CALUM: Since the cake."\n. add full 5 "CALUM: Not since."\n. pack y2 t.cow\n. start n new\n= join n t.cow\nsame n y2\n. join fay t.cow\n. pack fay f.cow\n= join y2 f.cow\nsame y2 fay\n. change n 4 "MOIRA: New here."\n= undo n\n. pack n n.cow\n. join y2 n.cow\n. join n f.cow\nsame y2 n fay')
scene('twotidy', f'. tidy fay{D}\n. tidy y2{D}\n. pack fay f.cow\n. pack y2 y.cow\n= join y2 f.cow\n= join fay y.cow\nsame y2 fay\n= join y2 f.cow\nsum show y2\nerr show fay --scene 1 --stats')
# s10: the van
def harm(src, dst, f):
    b = open(src, 'rb').read().split(b'\n'); f(b); open(dst, 'wb').write(b'\n'.join(b))
at('samples/van', 10); begin('eilidh', others=('calum',)); r = random.Random(3)
for k in range(16):
    n = len(ref.Play('eilidh').lines()); go(['change', 'eilidh', str(r.randint(2, n)), words(r)]); go(['add', 'eilidh', str(r.randint(2, n)), words(r)])
    if k == 4: go('pack eilidh _e'); go('join calum _e')
    if k % 3 == 0: go(['change', 'calum', str(r.randint(2, 40)), words(r, 'CALUM')])
go('pack calum calum.cow'); fresh('calum'); os.remove('_e')
def van(b): b[50] = b[50][:30] + b'\xff\xfe\x00' + b[50][33:]; del b[57:60]; b[-2] = b[-2][:41]; b.pop()
harm('eilidh/log.jsonl', 'eilidh/log.jsonl', van)
at('check_inputs/s10', 10); shutil.copy('../s2/small.txt', 'small.txt')
def base(n, me='anna', more=12, seed=1):
    begin(me, 'small.txt'); r = random.Random(seed)
    for k in range(more): m = len(ref.Play(me).lines()); go(['change' if k % 2 else 'add', me, str(r.randint(2, m)), words(r)])
    fresh(n); os.rename(me, n)
base('half'); go('pack half whole.cow'); harm('half/log.jsonl', 'half/log.jsonl', lambda b: (b.pop(), b.__setitem__(-1, b[-1][:-25])))
base('middle'); harm('middle/log.jsonl', 'middle/log.jsonl', lambda b: (b.__setitem__(4, b'\0' * 60), b.__setitem__(20, b[20].replace(b'a', b'e')), b.insert(9, b[8]), b.insert(12, b'12345678 {"id":"anna:99"}'), b.insert(13, b'what is this')))
base('gap'); harm('gap/log.jsonl', 'gap/log.jsonl', lambda b: b.__delitem__(slice(20, 23)))
harm('whole.cow', 'badpack.cow', lambda b: (b.__setitem__(3, b[3][:20]), b.__setitem__(25, b'\xff' * 30)))
scene('van', 'err show eilidh\n= join eilidh calum.cow\n= show eilidh\nthere eilidh/broken.txt\n. add eilidh 1 "MOIRA: We will make it."\n. change eilidh 1 "# 1. The slip, saturday"\n. pack eilidh e.cow\n. start n new\n. join n e.cow\nsame n eilidh\nerr show eilidh --scene 1')
scene('half', 'err show half\nthere half/broken.txt\n= add half 2 "ANNA: Going on."\nerr show half\nthere half/broken.txt\n= join half whole.cow\n. start n new\n. join n whole.cow\n. pack half h.cow\n. join n h.cow\nsame n half\n= show half')
scene('middle', 'err show middle\n. change middle 1 "Curtain."\nerr show middle\n= join middle whole.cow\n= show middle')
scene('gap', 'err show gap\n. add gap 1 "ANNA: New pen."\n. add gap 1 "ANNA: Same pen."\n= join gap whole.cow\n= show gap\n= undo gap\n= undo gap\n= undo gap\n= history gap --line 1')
scene('badpack', '. start n new\nerr join n badpack.cow\n= show n\nerr join n whole.cow\n= show n')
scene('twice', '. start n new\n. join n whole.cow\nerr join n liar.cow\n= show n'); t = open('whole.cow', encoding='utf-8').read().split('\n'); o = json.loads(t[-2][9:]); o['text'] = 'ANNA: I never wrote this.'; open('liar.cow', 'w', encoding='utf-8').write('cowright-pack 1\n' + ref.enc(o))
scene('tidied', '. start a anna\n. read a small.txt\n. start b ben\n. tidy a\n. add a 2 "ANNA: One."\n. add a 2 "ANNA: Two."\nshort a/log.jsonl 12\nerr show a --scene 1\n. add a 2 "ANNA: Three."\n= show a --scene 1\n. pack a a.cow\n= join b a.cow\nsame a b')
base('r1', more=10, seed=4); go('pack r1 r1.cow'); fresh('r2'); go('start r2 ben'); go('join r2 r1.cow'); go('add r2 3 "IAIN: From Ben."'); go('pack r2 ben.cow'); go('add r1 4 "ANNA: Only here."'); t = open('r1/log.jsonl', 'rb').read().split(b'\n'); open('r1/log.jsonl', 'wb').write(b'\n'.join([b'\0' * 40] + t[1:6] + [x[:30] for x in t[6:20]] + t[20:]))
scene('rescue', 'err show r1\n= rescue r1 ben.cow r1.cow\nerr show r1\n. add r1 1 "ANNA: Still here."\n. pack r1 x.cow\n= join r2 x.cow\nsame r1 r2\n= undo r1\n= undo r1')
for f in ('p', '_p'): os.path.exists(f) and os.remove(f)
