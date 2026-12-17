#!/usr/bin/env python3
"""fairshare data. `python3 -I gen/make.py [ROOT]` rewrites samples/ (not docs, notes) and check_inputs/ (not tools/). Seeded, standard library only."""
import os, random, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import ref
T = '''piano|salon|Piano, black, out of tune;khati|salon|ხატი, grandmother's;samovar|kitchen|Samovar, brass;carpet|salon|Carpet, red, from Kakheti;clock|salon|Clock that stands;lamp|study|Lamp, green glass;books|study|Books, about 900;desk|study|Desk with two keys;chest|bedroom|Chest with linen;icon2|bedroom|Small icon, silver;mirror|hall|Mirror, one corner gone;kvevri|cellar|Kvevri, 800 litres, whole;dishes|kitchen|Dishes for 24, with gold;sewing|bedroom|Sewing machine, works;
radio|kitchen|Radio from 1961;chairs|salon|Six chairs;table|salon|Table for twelve;painting|salon|Painting, the bridge in fog;album|study|Photo albums, seven;letters|study|Letters, one box;watch|bedroom|Watch, grandfather's;ring|bedroom|Ring with a blue stone;tools|cellar|Tools, in their chest;press|cellar|Wine press;jugs|cellar|Nine jugs;gramophone|salon|Gramophone, with 40 records;coat|hall|Sheepskin coat;bicycle|yard|Bicycle, blue;stove|kitchen|Iron stove;copper|kitchen|Copper pots;
bed|bedroom|Bed, walnut;shelf|study|Shelf to the ceiling;typewriter|study|Typewriter, Georgian letters;chess|study|Chess, one bishop new;globe|study|Globe from 1938;rug|bedroom|Small rug;curtains|salon|Curtains, velvet;fridge|kitchen|Fridge;oven|kitchen|Oven, gas;tv|salon|Television;camera|study|Camera in a leather case;violin|salon|Violin without strings;ladder|yard|Ladder;bench|yard|Bench under the mulberry;barrel|cellar|Oak barrel;scales|kitchen|Scales with weights;vase|hall|Vase, Chinese they say;umbrella|hall|Umbrella stand;dagger|salon|ხანჯალი, not sharp;horn|salon|Drinking horns, five;
map|hall|Map of Tbilisi, 1913;trunk|hall|Trunk from Batumi;quilt|bedroom|Quilt;icebox|yard|Icebox;swing|yard|Swing;saddle|yard|Saddle;loom|cellar|Loom;candles|salon|Candlesticks, two;cradle|bedroom|Cradle;fan|kitchen|Fan'''.replace('\n', '').split(';')
CH = 'bathroom|-|Bathroom, all of it;dishes|-|Dishes in the evening;bins|-|Bins, also glass;plants|-|Plants;floor|-|Kitchen floor;stairs|-|Stairs, our turn;shopping|-|Shopping for all;windows|-|Windows;fridge|-|Fridge, throw away old things;balcony|-|Balcony and pigeons;bills|-|Bills, and ask for the money'.split(';')
PE = 'Nino Giorgi Luka Maia Tamar Davit Keti Salome'.split()


def put(p, t): p = os.path.join(ROOT, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)


def points(R, common, zero=.15, spread=.8):
    w = [0 if R.random() < zero else c * R.uniform(1 - spread, 1 + spread) for c in common]; s = sum(w) or 1; q = [int(1000 * x / s) for x in w]; q[max(range(len(q)), key=lambda i: q[i])] += 1000 - sum(q); return q


def estate(p, seed, n, m, title='The flat in Sololaki', extra='', chores=False, names=None, zero=.15, spread=.8, mess=None, where='wishes', first=None):
    R = random.Random(seed); pool = CH if chores else T; things = pool[:m] if first is None else [x for x in pool if x.split('|')[0] in first]; P = names or PE[:n]; ids = [t.split('|')[0] for t in things]; common = [R.random() ** 2 + .08 for _ in things]
    put(p + '/estate.txt', f'title: {title}\npeople: {", ".join(P)}\n{extra}things:\n' + ''.join('  ' + ' | '.join(t.split('|')) + '\n' for t in things)); out = {}
    for x in P:
        q = points(R, common, zero, spread); out[x] = dict(zip(ids, q)); put(f'{p}/{where}/{x.lower()}.txt', messy(R, things, q, mess) if mess else ''.join(f'{i} {v}\n' for i, v in zip(ids, q) if v))
    return ids, P, out


def messy(R, things, q, style):
    """the same wishes as people write them"""
    k = R.choice([.987, 1.24, .1, 1, .5]); o = []; sep = R.choice([' ', ': ', ' = ', '\t', '; ', ' - ']); rows = [(t.split('|'), v) for t, v in zip(things, q) if v]; R.shuffle(rows)
    for (i, _, d), v in rows:
        x = v * k; n = f'{x:.1f}' if k != 1 else str(v); n = n.replace('.', R.choice([',', '.'])); w = R.choice([i, i.upper(), i.capitalize(), d]) if style != 'short' else i
        o.append(f'{w}{sep}{n}{R.choice(["", "", "", " points", "%" if k == .1 else ""])}{R.choice(["", "", "", " # if possible", " (please)"])}')
        if R.random() < .08: o.append(R.choice(['', '# mum liked it', o[-1]]))
    return ('﻿' if R.random() < .4 else '') + R.choice(['\n', '\r\n']).join(o) + '\n'


def run(*a): ref.ASOF = 10; return ref.run([str(x) for x in a])


def save(p, sh): put(p + '/split.txt', ''.join(f'{n}: {", ".join(x) or "nothing"}\n' for n, x in sh))


def saved(p, how='turns', seed=0):
    """a split.txt in the folder: from turns, from split, or by chance"""
    ref.ASOF = 10; E = ref.Estate(os.path.join(ROOT, p)); R = random.Random(seed)
    sh = ref.shares(E.V, ref.turns(E.V, E.bad)) if how == 'turns' else ref.improve(E.V) if how == 'split' else None
    if sh is None: sh = [[] for _ in E.people]; [sh[R.randrange(len(sh))].append(g) for g in range(len(E.groups))]
    save(p, [(n, [x for g in sorted(s) for x in E.groups[g]]) for n, s in zip(E.people, sh)])


def main():
    for d in ['samples/' + x for x in 'sololaki forms home kakheti vake sealed'.split()] + ['check_inputs/' + x for x in 's1 s2 s3 s4 s5 s6 s7 s8 s9 s10'.split()]: shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    C = 'check_inputs/'
    estate('samples/sololaki', 1, 3, 14); saved('samples/sololaki'); estate(C + 's1/five', 2, 5, 23, 'The house in Vani'); saved(C + 's1/five', 'chance', 2); estate(C + 's1/few', 3, 4, 3); estate(C + 's1/will', 4, 3, 16, extra='will: khati Nino\nwill: watch Luka\nwill: piano Nino\n'); saved(C + 's1/will'); estate(C + 's1/same', 5, 3, 12, spread=0, zero=0)
    for n, f in (('missing', lambda t: t.replace(', lamp', '', 1).replace('lamp, ', '', 1).replace(': lamp\n', ': nothing\n')), ('twice', lambda t: t.replace('Giorgi: ', 'Giorgi: lamp, ', 1).replace('Luka: ', 'Luka: lamp, ', 1))): shutil.copytree(os.path.join(ROOT, 'samples/sololaki'), os.path.join(ROOT, C + 's1/' + n)); t = open(os.path.join(ROOT, C + f's1/{n}/split.txt')).read(); put(C + f's1/{n}/split.txt', f(t))
    estate('samples/forms', 11, 3, 14, mess='all'); estate(C + 's2/mess', 12, 5, 30, mess='all'); estate(C + 's2/mess2', 13, 6, 42, mess='short'); estate(C + 's2/odd', 14, 4, 12); put(C + 's2/odd/wishes/nino.txt', 'piano 1\nlamp 1\nsamovar 1\n'); put(C + 's2/odd/wishes/giorgi.txt', 'Books, about 900: 1 800\nclock\t1 200,50\ndesk 0\n'); put(C + 's2/odd/wishes/luka.txt', ''); os.remove(os.path.join(ROOT, C + 's2/odd/wishes/maia.txt'))
    estate(C + 's2/wrong', 15, 3, 14); put(C + 's2/wrong/wishes/nino.txt', 'lamp 100\npiano 180\n\npinao 180\nsamovar 140\nkhatti 3\nsamovar: 150\nthe boat 5\n'); put(C + 's2/wrong/wishes/luka.txt', 'piano 100\npiano 100,0\nclock -5\nclok = 7\nsome words\nrdo 5\n')
    for k, (n, m, z, s) in enumerate(((3, 14, .15, .8), (4, 22, .3, .95), (6, 60, .2, .9), (5, 9, .4, .9), (2, 15, 0, .5), (4, 30, 0, .15)), 1): estate(C + f's3/e{k}', 30 + k, n, m, zero=z, spread=s)
    estate(C + 's3/mess', 37, 4, 20, mess='all'); estate(C + 's3/together', 38, 4, 26, extra='together: table, chairs\ntogether: press, jugs, kvevri\nwill: jugs Maia\nwill: khati Luka\n'); estate(C + 's3/three', 39, 3, 18, extra='together: piano, dishes, clock\n')
    estate(C + 's4/a', 41, 3, 14, extra='lari: 2.50\n'); saved(C + 's4/a', 'split'); estate(C + 's4/b', 42, 5, 23, extra='lari: 0.37\n'); saved(C + 's4/b', 'chance', 3); estate(C + 's4/same', 43, 2, 2, extra='lari: 3\n'); [put(C + f's4/same/wishes/{x}.txt', 'piano 500\nkhati 500\n') for x in ('nino', 'giorgi')]; save(C + 's4/same', [('Nino', ['piano']), ('Giorgi', ['khati'])])
    shutil.copytree(os.path.join(ROOT, C + 's4/b'), os.path.join(ROOT, C + 's4/paid')); ref.ASOF = 5; pay = [l.split() for l in ref.run(['level', os.path.join(ROOT, C + 's4/b')]) if ' pays ' in l and 'lari' not in l]; put(C + 's4/paid/paid.txt', f'2026-03-02 {pay[0][0]} {pay[0][2]} {pay[0][3]}\n2026-03-05 {pay[1][0]} {pay[1][2]} 1.00\n2026-03-06 {pay[-1][0]} {pay[-1][2]} 50.00\n'); shutil.copytree(os.path.join(ROOT, C + 's4/b'), os.path.join(ROOT, C + 's4/all')); put(C + 's4/all/paid.txt', ''.join(f'2026-03-02 {a} {b} {x}\n' for a, _, b, x in pay))
    # sealed
    for p, sd, m in (('samples/', 50, 14), (C + 's5/', 51, 16)): estate(p + 'sealed', sd, 3, m, extra='sealed: yes\n', mess='all', where='home'); [shutil.move(os.path.join(ROOT, p + f'sealed/home/{n}.txt'), os.path.join(ROOT, p + f'{n}-home.txt' if p[0] == 'c' else 'samples/sealed/../home-' + n + '.txt')) for n in ('nino', 'giorgi', 'luka')]; shutil.rmtree(os.path.join(ROOT, p + 'sealed/home'))
    for n in ('nino', 'giorgi', 'luka'): os.makedirs(os.path.join(ROOT, 'samples/home'), exist_ok=True); shutil.move(os.path.join(ROOT, f'samples/home-{n}.txt'), os.path.join(ROOT, f'samples/home/{n}.txt'))
    S = C + 's5/'; put(S + 'other-home.txt', 'samovar 600\npiano 400\n'); put(S + 'wrong-home.txt', 'samovar 600\npinao 400\n'); ALL = ''.join(f'. seal sealed {n} {n}-home.txt\n' for n in ('nino', 'giorgi', 'luka')); OP = ''.join(f'. open sealed {n} {n}-home.txt.key\n' for n in ('nino', 'giorgi', 'luka'))
    put(S + 'peek.scene', ALL + 'tool sealed nino-home.txt.key giorgi-home.txt.key luka-home.txt.key\n= turns sealed\n= wishes sealed\n'); put(S + 'same.scene', 'cp sealed sealed2\ncp nino-home.txt again-home.txt\n. seal sealed nino nino-home.txt\n. seal sealed2 nino again-home.txt\ndiffer sealed/sealed/nino.txt sealed2/sealed/nino.txt\ndiffer nino-home.txt.key again-home.txt.key\n')
    put(S + 'order.scene', '. seal sealed nino nino-home.txt\n= open sealed nino nino-home.txt.key\n= split sealed\n= seal sealed nino other-home.txt\n= seal sealed giorgi wrong-home.txt\n. seal sealed giorgi giorgi-home.txt\n. seal sealed luka luka-home.txt\n= open sealed luka luka-home.txt.key\n= split sealed\n= seals sealed\n'); put(S + 'change.scene', ALL + 'put giorgi-home.txt.key samovar 600\n= open sealed giorgi giorgi-home.txt.key\n= open sealed giorgi nino-home.txt.key\n. open sealed nino nino-home.txt.key\n. open sealed luka luka-home.txt.key\n= turns sealed\n'); put(S + 'late.scene', ALL + OP + '. turns sealed\nput sealed/opened/giorgi.key samovar 600\n= turns sealed\n')
    put(S + 'use.scene', ALL + OP + '= turns sealed\n= wishes sealed --of giorgi\n= seals sealed\nls sealed/sealed\nls sealed/opened\n'); put(S + 'table.scene', 'mkdir sealed/wishes\ncp giorgi-home.txt sealed/wishes/giorgi.txt\n= seal sealed nino nino-home.txt\n= turns sealed\n= seals sealed\n'); put(S + 'closed.scene', ALL + '. open sealed nino nino-home.txt.key\n. open sealed giorgi giorgi-home.txt.key\n= turns sealed\nline sealed/estate.txt closed: luka\n= seals sealed\n= turns sealed\n= wishes sealed --of luka\n'); put(S + 'never.scene', '. seal sealed nino nino-home.txt\n. seal sealed giorgi giorgi-home.txt\nline sealed/estate.txt closed: luka\n. open sealed nino nino-home.txt.key\n. open sealed giorgi giorgi-home.txt.key\n= turns sealed\n= seals sealed\n')
    # no money
    for k, how in enumerate(('split', 'turns', 'chance'), 1):
        estate(C + f's6/g{k}', 60 + k, 3 + k // 2, 18, extra='lari: 2.50\n'); saved(C + f's6/g{k}', how, k); E = ref.Estate(os.path.join(ROOT, C + f's6/g{k}')); raw = E.split()[1]; R = random.Random(k); g = []
        for q in range(k):
            i = R.choice([i for i in range(len(raw)) if raw[i]]); x = R.choice(raw[i]); j = R.choice([j for j in range(len(raw)) if j != i]); raw[i].remove(x); raw[j].append(x); g.append(f'{x} {E.people[i]} {E.people[j]}\n')
        put(C + f's6/g{k}/gifts.txt', ''.join(g))
    put(C + 's6/g1/paid.txt', '2026-03-02 Giorgi Nino 125.00\n2026-03-09 Luka Nino 45.00\n'); shutil.copytree(os.path.join(ROOT, C + 's6/g1'), os.path.join(ROOT, C + 's6/wrong')); i = ref.Estate(os.path.join(ROOT, C + 's6/g1')).split()[1]; put(C + 's6/wrong/gifts.txt', f'{i[0][0]} Luka Nino\n')
    # best
    estate('samples/kakheti', 71, 4, 30, 'The house in Kakheti', names=['Maia', 'Davit', 'Tamar', 'Luka'])
    for k, (n, m, z, s) in enumerate(((3, 12, .1, .8), (4, 16, .1, .8), (3, 30, .1, .9), (4, 24, .1, .8), (4, 30, .1, .8), (4, 13, 0, .3)), 1): estate(C + f's7/b{k}', 71 + k, n, m, zero=z, spread=s, extra='together: table, chairs\nwill: khati Luka\n' if k == 4 else '')
    # chores
    estate('samples/vake', 81, 5, 11, 'The flat in Vake', 'kind: chores\n', True, ['Salome', 'Dato', 'Keti', 'Irakli', 'Ana'], 0, .6); saved('samples/vake')
    for k, (n, m) in enumerate(((3, 9), (4, 11), (2, 6)), 1): estate(C + f's8/c{k}', 81 + k, n, m, 'The flat in Vake', 'kind: chores\n', True, ['Salome', 'Dato', 'Keti', 'Irakli'][:n], .05, .7); saved(C + f's8/c{k}', 'chance' if k == 2 else 'turns', k)
    put(C + 's8/c2/gifts.txt', ''.join(f'{x} Salome Dato\n' for x in ref.Estate(os.path.join(ROOT, C + 's8/c2')).split()[1][0][:1])); estate(C + 's8/kind', 85, 2, 4, extra='kind: both\n')
    # letters: pairs of estates with the same split and the same person's wishes, the others' wishes are different
    for k, (n, m, how, ch) in enumerate(((3, 14, 'split', 0), (4, 20, 'chance', 0), (3, 11, 'chance', 1), (5, 9, 'turns', 0)), 1):
        for v in 'ab':
            estate(C + f's9/{v}{k}', (90 if v == 'a' else 190) + k, n, m, extra=('kind: chores\n' if ch else '') + ('will: piano Giorgi\nwill: samovar Nino\n' if k == 2 else ''), chores=bool(ch))
        saved(C + f's9/a{k}', how, k); [shutil.copy(os.path.join(ROOT, C + f's9/a{k}/{f}'), os.path.join(ROOT, C + f's9/b{k}/{f}')) for f in ('split.txt', 'wishes/nino.txt')]
    put(C + 's9/b1/wishes/giorgi.txt', 'what is this\npinao 5\n'); put(C + 's9/b1/wishes/luka.txt', '')
    # paper
    for k, (n, m, how) in enumerate(((3, 14, 'split'), (5, 46, 'turns'), (6, 60, 'chance'), (4, 5, 'turns')), 1): estate(C + f's10/p{k}', 110 + k, n, m, extra='will: khati Giorgi\nwill: clock Nino\n' if k in (1, 4) else ''); saved(C + f's10/p{k}', how, k)


main()
