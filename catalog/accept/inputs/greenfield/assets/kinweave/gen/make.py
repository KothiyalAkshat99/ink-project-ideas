#!/usr/bin/env python3
"""kinweave data. `python3 -I gen/make.py [ROOT]` rewrites samples/family*, samples/dominique and check_inputs/ under ROOT (default: this card's
folder). Seeded, standard library only. docs/ and notes/ are written by hand."""
import os, random, sys, datetime, shutil
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def put(p, t):
    p = os.path.join(ROOT, p); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: f.write(t)


IMM = '''# The depot registers, Coromandel. The clerk of 1849 was careful, the one of 1851 was not.
record IMM-1849-104882
what: immigration register
place: Port Louis, depot
written: 11 jun 1849
told by: self
seen: archives at Moka, 2017
1: Ramasamy, man
1 born at: Tanjore
1 work: labourer, Belle Mare estate
1 father: 2
2: Veerappan, man

record IMM-1851-131207
what: immigration register
place: Port Louis, depot
written: 2 apr 1851
told by: clerk
1: Valliammah, woman
1 born at: Trichinopoly
1 spouse: 2
2: Ramsammy, man
'''
CIVIL = '''record PL-1866-031
what: birth act
place: Port Louis
written: 5 mar 1866
told by: parent
seen: civil status office, 2018
1: Veerapen Ramsamy, man
1 born: 3 mar 1866
1 born at: Port Louis, Camp des Malabars
1 father: 2
1 mother: 3
2: Ramsamy, man
2 work: carter
3: Valiamah, woman

record PL-1891-214
what: marriage act
place: Port Louis
written: 14 feb 1891
told by: self
seen: microfilm at Coromandel, 2019
1: Veerapen Ramsamy, man
1 born: 1864
1 spouse: 2
1 work: carter
2: Marie Louise Appadoo, woman
2 born: 2 may 1872
2 father: 3
2 mother: 4
3: Moutou Appadoo, man
4: Rosalie, woman

record PL-1893-077
what: birth act
place: Port Louis
written: 20 sep 1893
told by: parent
1: Soobramanien Ramasawmy, man
1 born: 18 sep 1893
1 born at: Port Louis, rue Bourbon
1 father: 2
1 mother: 3
2: Virapin Ramasawmy, man
3: Marie Louise Appadoo, woman

record FL-1921-009
what: death act
place: Flacq
written: 9 jan 1921
told by: child
seen: civil status office Flacq, 2020
1: Veerapen Ramasawmy, man
1 died: 8 jan 1921
1 died at: Flacq, Bel Air
1 born: 3 mar 1866
1 father: 2
2: Ramasawmy, man

record FL-1889-052
what: death act
place: Flacq
written: 30 nov 1889
told by: neighbour
1: Veerapen Ramsamy, man
1 died: 29 nov 1889
1 died at: Flacq, Belle Mare
1 born: about 1860
1 work: sirdar

record PL-1896-140
what: birth act
place: Port Louis
written: 3 aug 1896
told by: parent
1: Kaveri Ramasawmy, woman
1 born: 1 aug 1896
1 born at: Port Louis, rue Bourbon
1 father: 2
1 mother: 3
2: Veerapen Ramasawmy, man
3: Marie Louise Appadoo, woman
'''
HOME = '''# From the tin box in my father's wardrobe
record BOX-01
what: marriage act
place: Port Louis
written: 11 jun 1932
told by: self
1: Soobramanien Ramsamy, man
1 spouse: 2
1 born: 18 sep 1893
1 father: 3
2: Anjalay Pillay, woman
2 born: 1912
2 father: 4
3: Veerapen Ramsamy, man
4: Parassuramen Pillay, man

record PL-1936-118
what: birth act
place: Port Louis
written: 24 nov 1936
told by: parent
1: Savitri Ramsamy, woman
1 born: 21 nov 1936
1 born at: Port Louis, rue Bourbon
1 father: 2
1 mother: 3
2: Soobramanien Ramsamy, man
3: Anjalay Pillay, woman

record PL-1938-201
what: birth act
place: Port Louis
written: 2 dec 1938
told by: parent
1: Kistnasamy Ramsamy, man
1 born: 30 nov 1938
1 born at: Port Louis, rue Bourbon
1 father: 2
1 mother: 3
2: Soobramanien Ramsamy, man
3: Anjalay Pillay, woman

record BOX-02
what: letter
place: Flacq
written: 6 feb 1921
told by: child
voice: Soobramanien to his sister Kaveri
1: Veerapen, man
1 died: 9 jan 1921
1 work: carter, and he played the violin
2: Soobramanien, man
2 father: 1
3: Kaveri, woman
3 father: 1

record BOX-03
what: family story
told by: relative
voice: aunt Savitri, recorded 3 may 2019
1: Veerapen Ramsamy, man
1 father: 2
1 born: 1866
2: Ramsamy, man
2 born at: Pondichéry
3: Anjalay Pillay, woman
3 died: 1951
3 mother: 4
4: Sellamah, woman

record PL-1967-310
what: birth act
place: Port Louis
written: 12 jun 1967
told by: parent
1: Mireille Ramsamy, woman
1 born: 9 jun 1967
1 born at: Port Louis
1 father: 2
1 mother: 3
2: Kistnasamy Ramsamy, man
3: Claudette Labonté, woman
'''
CARDS = '''# Index cards from the genealogy club. Somebody copied them, somebody copied those again.
record CLUB-118
what: index card
told by: clerk
copied from: PL-1891-214
1: Veerapen Ramsamy, man
1 born: 1864
1 spouse: 2
2: Marie Louise Apadou, woman

record CLUB-119
what: index card
told by: clerk
copied from: CLUB-118
1: Veerapen Ramsamy, man
1 born: 1861

record CLUB-240
what: index card
told by: unknown
copied from: PL-1952-044
1: Anjalay Ramsamy, woman
1 died: 4 feb 1952
1 died at: Port Louis

record CLUB-241
what: index card
told by: unknown
copied from: PL-1952-044
1: Anjalay Ramsamy, woman
1 died: 4 feb 1952
1 died at: Curepipe
'''
OLD = '''# The oldest papers, rue de la Corderie and Plaine Verte
record IDF-AN6-019
what: birth act
place: Port Nord-Ouest
written: 14 nivôse an VI
told by: parent
1: Rosalie, woman
1 born: 12 nivôse an VI
1 mother: 2
2: Marie Zabeth, woman
2 work: seamstress

record IDF-1829-003
what: marriage act
place: Port Louis
written: 7 jul 1829
told by: self
1: Rosalie Zabeth, woman
1 born: about 1799
1 spouse: 2
2: Jean Appadoo, man

record IDF-1834-260
what: register of freed people
place: Port Louis
written: 1834
told by: clerk
1: Rosalie, woman
1 born: between an VII and an VIII

record PV-1307-11
what: marriage contract
place: Plaine Verte
written: 12 shawwal 1307 AH
told by: self
1: Goolam Hossen, man
1 born: 5 ramadan 1284 AH
1 spouse: 2
1 father: 3
2: Bibi Zeinab, woman
3: Ismael Hossen, man

record PV-1921-31
what: death act
place: Port Louis
written: 3 oct 1921
told by: child
1: Goolam Hossein, man
1 born: 30 dec 1867
1 died: 2 oct 1921

record PV-STORY
what: family story
told by: relative
voice: Nooreen, Goolam's great-granddaughter
1: Goolam Hossen, man
1 born: before ramadan 1284 AH
1 died: 29 muharram 1340 AH
'''
NAMES = '''# one name, one line; add what you know
Ramsamy = Ramasamy = Ramasawmy = Ramaswami   # ராமசாமி
Veerapen = Virapin = Veerappan
Appadoo = Apadou = Appadou
Valliammah = Valiamah
'''
JOIN1 = '''mireille-1 | same | PL-1866-031/1 | PL-1891-214/1 | same trade, same street, the age is off by two years as always
mireille-2 | same | PL-1891-214/1 | PL-1893-077/2 | same wife
mireille-3 | same | PL-1891-214/2 | PL-1893-077/3 | same husband
mireille-4 | same | PL-1866-031/1 | FL-1889-052/1 | the name, and he had land in Flacq
mireille-5 | same | PL-1866-031/1 | FL-1921-009/1 | birthday given by his son
mireille-6 | same | PL-1866-031/2 | IMM-1849-104882/1 | aunt Savitri says Belle Mare
mireille-7 | same | PL-1866-031/3 | IMM-1851-131207/1 | the spouse
mireille-8 | same | PL-1893-077/1 | BOX-01/1 | birthday
mireille-9 | same | BOX-01/3 | PL-1866-031/1 | father of Soobramanien
mireille-10 | same | BOX-01/1 | PL-1936-118/2 | my grandfather
mireille-11 | same | BOX-01/2 | PL-1936-118/3 | my grandmother
mireille-12 | same | PL-1936-118/2 | PL-1938-201/2 | my grandfather
mireille-13 | same | PL-1936-118/3 | PL-1938-201/3 | my grandmother
mireille-14 | same | PL-1896-140/2 | PL-1893-077/2 | same wife, same street
mireille-15 | same | PL-1896-140/3 | PL-1893-077/3 | same husband, same street
mireille-16 | same | BOX-02/1 | FL-1921-009/1 | he died that January
mireille-17 | same | BOX-02/2 | PL-1893-077/1 | his hand
mireille-18 | same | BOX-02/3 | PL-1896-140/1 | his sister
mireille-19 | same | BOX-03/1 | PL-1866-031/1 | aunt Savitri's grandfather
mireille-20 | same | BOX-03/2 | PL-1866-031/2 | his father
mireille-21 | same | BOX-03/3 | BOX-01/2 | her mother
mireille-22 | same | PL-1967-310/2 | PL-1938-201/1 | papa
mireille-23 | same | CLUB-118/1 | PL-1891-214/1 | copy of it
mireille-24 | same | CLUB-118/2 | PL-1891-214/2 | copy of it
mireille-25 | same | CLUB-119/1 | CLUB-118/1 | copy of it
mireille-26 | same | CLUB-240/1 | BOX-01/2 | grandmother under her husband's name
mireille-27 | same | CLUB-241/1 | CLUB-240/1 | the same card twice
mireille-28 | note | FL-1889-052/1 | the overseer gave him a silver watch, uncle Deva still has it
mireille-29 | note | FL-1921-009/1 | carried his violin to every wedding between Flacq and Bel Air
'''
OLDJOIN = '''same | IDF-AN6-019/1 | IDF-1829-003/1 | one Rosalie with a mother Zabeth
same | IDF-1834-260/1 | IDF-AN6-019/1 | the only Rosalie in rue de la Corderie
same | PL-1891-214/3 | IDF-1829-003/2 | no, this cannot be his father yet, only the same family
same | PV-1307-11/1 | PV-1921-31/1 | his daughter told the office
same | PV-STORY/1 | PV-1307-11/1 | Nooreen
'''
DOM = '''# Dominique's side, Saint-Denis de La Réunion
record RE-1899-410
what: birth act
place: Saint-Denis
written: 2 feb 1899
told by: parent
1: Louis Appadou, man
1 born: 30 jan 1899
1 born at: Saint-Denis
1 father: 2
2: Moutou Appadou, man

record RE-1925-088
what: birth act
place: Saint-Denis
written: 1 jul 1925
told by: parent
1: Paul Appadou, man
1 born: 29 jun 1925
1 father: 2
2: Louis Appadou, man

record RE-1950-017
what: birth act
place: Saint-Denis
written: 5 may 1950
told by: parent
1: Dominique Appadou, woman
1 born: 3 may 1950
1 father: 2
2: Paul Appadou, man

record PL-1891-214
what: marriage act
place: Port Louis
written: 14 feb 1891
told by: self
seen: photograph sent by the archives, 2021
1: Veerapen Ramsamy, man
1 born: 1866
1 spouse: 2
2: Marie Louise Appadou, woman
2 father: 3
2 born: 2 may 1870
3: Moutou Appadou, man

record FL-1889-052
what: death act
place: Flacq
written: 30 nov 1889
told by: neighbour
1: Veerapen Ramsamy, man
1 died: 29 nov 1889
1 died at: Flacq, Belle Mare
1 born: about 1860
1 work: sirdar

record RE-STORY-2
what: family story
told by: relative
voice: grandfather Louis, as Paul told it
1: Marie Louise, woman
1 father: 2
2: Moutou Appadou, man
3: Veerapen, man
3 spouse: 1
'''
DOMJ = '''dominique-1 | same | RE-1899-410/1 | RE-1925-088/2 | my grandfather
dominique-2 | same | RE-1925-088/1 | RE-1950-017/2 | my father
dominique-3 | same | RE-1899-410/2 | PL-1891-214/3 | he went to La Réunion after 1891
dominique-4 | differ | FL-1889-052/1 | PL-1891-214/1 | a dead man does not marry in 1891
dominique-5 | same | RE-STORY-2/2 | RE-1899-410/2 | Louis's father
dominique-6 | same | RE-STORY-2/1 | PL-1891-214/2 | his sister Marie Louise
dominique-7 | same | RE-STORY-2/3 | PL-1891-214/1 | her husband
dominique-8 | note | RE-1899-410/2 | sold his bullock cart for the passage
'''

GIV_M = 'Arnassalon Mootoosamy Sinnatambou Rajcoomar Goinsamy Tirvengadum Vythilingum Canagasabay Nagalingum Sooprayen Armoogum Kandasamy Perianen Latchoumanen'.split()
GIV_F = 'Amoy Sellamah Valliamma Govindamah Parvedee Meenatchee Letchmee Angelamah Pakiamah Savoumee Marday Tayammah'.split()
SUR = [['Veerasamy', 'Virasamy', 'Veerasawmy'], ['Chellapen', 'Chelapen', 'Sellapen'], ['Moonsamy', 'Moonesamy', 'Munsamy'], ['Pyneeandee', 'Payneeandee'], ['Curpen', 'Kuppan', 'Carpen'], ['Sinnapen', 'Chinnapen']]
PLA = ['Port Louis', 'Flacq', 'Pamplemousses', 'Curepipe', 'Mahébourg', 'Rivière du Rempart', 'Souillac', 'Moka']
MON = 'jan feb mar apr may jun jul aug sep oct nov dec'.split()


def make_family(seed, couples, gens, owner, pre, muddle=None):
    """A village of descent lines; every person gets a birth act, most a marriage and a death act, some index cards and stories.
    Returns (records text, decision bodies, truth: person -> mentions)."""
    R = random.Random(seed); recs = []; who = {}; people = []; n = [0]

    def rid(kind): n[0] += 1; return f'{pre}{kind}-{n[0]:03d}'
    def d2(o): d = datetime.date.fromordinal(o); return f'{d.day} {MON[d.month-1]} {d.year}'
    def fuzz(o, told):
        y = datetime.date.fromordinal(o).year; r = R.random()
        if muddle and r < 0.5: return muddle(R, o)
        if told == 'self' and r < 0.5: return d2(o)
        return str(y + R.choice([0, 0, 0, 1, -1, 2, -3])) if r < 0.8 else d2(o + R.choice([0, 1, 365, -365]))
    def person(sex, birth, fam, dad, mum):
        p = dict(i=len(people), sex=sex, given=R.choice(GIV_M if sex == 'man' else GIV_F), fam=fam, born=birth, died=birth + R.randint(45 * 365, 82 * 365), dad=dad, mum=mum, at=R.choice(PLA)); people.append(p); who[p['i']] = []; return p
    def nm(p): return f"{p['given']} {R.choice(SUR[p['fam']])}"
    def rec(what, told, written, ppl, facts, extra=''):
        i = rid({'birth act': 'B', 'marriage act': 'M', 'death act': 'D', 'index card': 'X', 'family story': 'S'}[what]); t = f'record {i}\nwhat: {what}\nwritten: {written}\ntold by: {told}\n{extra}'
        for k, p in enumerate(ppl, 1):
            who[p['i']].append(f'{i}/{k}'); t += f"{k}: {nm(p)}, {p['sex']}\n" + ''.join(f'{k} {f}: {v}\n' for kk, f, v in facts if kk == k)
        recs.append(t); return i
    def birth(p):
        ppl = [p] + [q for q in (p['dad'], p['mum']) if q]; f = [(1, 'born', d2(p['born'])), (1, 'born at', p['at'])]
        if p['dad']: f += [(1, 'father', '2'), (1, 'mother', '3')]
        return rec('birth act', 'parent', d2(p['born'] + 3), ppl, f)
    line = [(person('man', datetime.date(1835, 1, 1).toordinal() + R.randint(0, 2500), R.randrange(len(SUR)), None, None), person('woman', datetime.date(1840, 1, 1).toordinal() + R.randint(0, 2500), R.randrange(len(SUR)), None, None)) for _ in range(couples)]
    for g in range(gens):
        nxt = []
        for h, w in line:
            bh = birth(h); bw = birth(w) if R.random() < .8 else None; wed = max(h['born'], w['born']) + R.randint(19 * 365, 24 * 365)
            f = [(1, 'spouse', '2'), (1, 'born', fuzz(h['born'], 'self')), (2, 'born', fuzz(w['born'], 'self'))]; ppl = [h, w]
            if h['dad']: ppl.append(h['dad']); f.append((1, 'father', str(len(ppl))))
            m = rec('marriage act', 'self', d2(wed), ppl, f)
            for p in (h, w):
                if R.random() < .75:
                    t = R.choice(['child', 'neighbour', 'spouse']); ppl = [p]; f = [(1, 'died', d2(p['died'])), (1, 'died at', R.choice(PLA)), (1, 'born', fuzz(p['born'], t))]
                    dd = rec('death act', t, d2(p['died'] + 1), ppl, f)
                    if R.random() < .5: rec('index card', 'clerk', '1975', [p], [(1, 'died', d2(p['died'] + R.choice([0, 0, 30]))), (1, 'born', fuzz(p['born'], 'clerk'))], f'copied from: {dd}\n')
                if R.random() < .3: rec('family story', 'relative', '2001', [p], [(1, 'born', fuzz(p['born'], 'x')), (1, 'born at', R.choice([p['at'], p['at'], R.choice(PLA)]))])
            if R.random() < .4:
                c1 = rec('index card', 'clerk', '1975', [h, w], [(1, 'born', fuzz(h['born'], 'clerk')), (1, 'spouse', '2')], f'copied from: {m}\n')
                if R.random() < .6: rec('index card', 'clerk', '1988', [h], [(1, 'born', fuzz(h['born'], 'clerk'))], f'copied from: {c1}\n')
            if R.random() < .3:
                for _ in range(2): rec('index card', 'unknown', '1980', [w], [(1, 'died', d2(w['died']) if R.random() < .6 else str(datetime.date.fromordinal(w['died']).year + 1)), (1, 'died at', R.choice(PLA[:3]))], f'copied from: {pre}LOST-{w["i"]}\n')
            for k in range(R.randint(1, 3)):
                c = person(R.choice(['man', 'woman']), wed + 500 + k * R.randint(500, 900), h['fam'], h, w); nxt.append(c)
        R.shuffle(nxt); men = [p for p in nxt if p['sex'] == 'man']; wom = [p for p in nxt if p['sex'] == 'woman']; line = []
        for p in men:
            q = next((x for x in wom if x['dad'] is not p['dad']), None)
            if q: wom.remove(q)
            else: q = person('woman', p['born'] + R.randint(0, 900), R.randrange(len(SUR)), None, None)
            line.append((p, q))
        if g == gens - 1:
            for p in nxt: birth(p)
    dec = []
    for i, ms in who.items():
        o = ms[:]; R.shuffle(o)
        for k in range(1, len(o)): dec.append(f'same | {R.choice(o[:k])} | {o[k]} | same person')
    R.shuffle(dec)
    return recs, dec, {i: ms for i, ms in who.items()}, people


def lines(owner, bodies): return ''.join(f'{owner}-{i} | {b}\n' for i, b in enumerate(bodies, 1))


def calendars(R, o):
    """The same day written the way another office would have written it (sometimes wrongly by a year)."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import ref
    d = datetime.date.fromordinal(o); k = R.random()
    if k < .35:
        y = int((o + 1721425 - 1948440) / 354.367) + 1
        for yy in (y - 1, y, y + 1):
            for m in range(1, 13):
                a = ref.hij(yy, m, 1); b = ref.hij(yy, m + 1, 1) if m < 12 else ref.hij(yy + 1, 1, 1)
                if a <= o < b: h = (o - a + 1, ref.HIJ[m - 1], yy)
        return f'{h[0]} {h[1]} {h[2]} AH' if k < .2 else f'{h[1]} {h[2]} AH' if k < .3 else f'{h[2]+R.choice([0,1])} AH'
    if k < .6: return f'about {d.year + R.choice([-3,-2,0,0,1,2,3])}'
    if k < .7: return f'before {d.year + R.choice([-1,1,2])}'
    if k < .8: return f'after {d.year - R.choice([0,1,2])}'
    if k < .9: return f'between {d.year-1} and {MON[d.month-1]} {d.year}'
    return f'{MON[d.month-1]} {d.year + R.choice([0,0,1])}'


def family(path, owner, recs, bodies, per=12):
    put(f'{path}/family.txt', f'owner: {owner}\n')
    for k in range(0, len(recs), per): put(f'{path}/records/part-{k//per+1:02d}.txt', '\n'.join(recs[k:k + per]))
    if bodies: put(f'{path}/decisions.txt', lines(owner, bodies))


def main():
    for d in ('samples/family', 'samples/family-march', 'samples/oldest', 'samples/dominique', *['check_inputs/' + x for x in 'village calendars cannot leela anil named march-named season flacq s1 s4 s10'.split()]): shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    base = {'depot.txt': IMM, 'civil-status.txt': CIVIL, 'tin-box.txt': HOME}
    # s1: the papers only; from s3 her folder with the decisions she has taken so far
    put('samples/family/family.txt', 'owner: mireille\n')
    for f, t in base.items(): put(f'samples/family/records/{f}', t)
    put('samples/family-march/family.txt', 'owner: mireille\n'); put('samples/family-march/decisions.txt', JOIN1)
    for f, t in {**base, 'club-cards.txt': CARDS}.items(): put(f'samples/family-march/records/{f}', t)
    put('samples/oldest/family.txt', 'owner: mireille\n'); put('samples/oldest/records/oldest.txt', OLD)
    put('samples/oldest/decisions.txt', lines('mireille', [b for b in OLDJOIN.strip().split('\n') if 'PL-1891' not in b]))
    put('samples/dominique/family.txt', 'owner: dominique\n'); put('samples/dominique/records/reunion.txt', DOM); put('samples/dominique/decisions.txt', DOMJ)
    # check families
    recs, dec, who, ppl = make_family(411, 5, 3, 'anil', 'A'); family('check_inputs/village', 'anil', recs, dec)
    put('check_inputs/s1/broken/family.txt', 'owner: x\n'); put('check_inputs/s1/broken/records/a.txt', CIVIL.split('\n\n')[0] + '\n1 borne: 1866\n')
    R = random.Random(97); recs, dec, who, ppl = make_family(58, 5, 3, 'anil', 'C', calendars); family('check_inputs/calendars', 'anil', recs, dec)
    # cannot-be family: hand made
    put('check_inputs/cannot/family.txt', 'owner: anil\n')
    put('check_inputs/cannot/records/a.txt', '''record K1
what: birth act
told by: parent
1: Amoy Curpen, woman
1 born: 3 feb 1900
1 father: 2
1 mother: 3
2: Perianen Curpen, man
2 born: about 1890
2 died: mar 1899
3: Letchmee, woman
3 born: 1 jan 1888
3 died: 2 feb 1900

record K2
what: birth act
told by: parent
1: Sooprayen Curpen, man
1 born: rajab 1318 AH
1 father: 2
1 mother: 3
2: Goinsamy Curpen, man
2 born: 1880
2 died: 1 jan 1900
3: Tayammah, woman
3 born: 2 nov 1888

record K3
what: death act
told by: child
1: Marday Curpen, woman
1 born: after 1860
1 died: 3 brumaire an XII

record K4
what: family story
told by: relative
1: Kandasamy Curpen, man
1 born: about 1850
1 died: 1848
''')
    # two cousins: each has a part of one village, with different decisions and two different readings
    recs, dec, who, ppl = make_family(733, 5, 3, 'leela', 'V'); R = random.Random(5); ids = [r.split('\n')[0].split()[1] for r in recs]
    mine = set(ids[:int(len(ids) * .62)]); yours = set(ids[int(len(ids) * .4):]); both = sorted(mine & yours); of = {m: p for p, ms in who.items() for m in ms}
    def split(side, owner, seed):
        Q = random.Random(seed); body = []
        for p, ms in who.items():
            o = [m for m in ms if m.split('/')[0] in side]; Q.shuffle(o)
            for k in range(1, len(o)): body.append(f'same | {Q.choice(o[:k])} | {o[k]} | {owner} is sure')
        Q.shuffle(body); return body
    a, b = split(mine, 'leela', 1), split(yours, 'anil', 2)
    cand = [ms for p, ms in who.items() if len([m for m in ms if m.split('/')[0] in both]) >= 3]
    for ms in cand[:3]:                              # anil holds apart what leela has joined
        o = [m for m in ms if m.split('/')[0] in both]; b.insert(R.randrange(len(b)), f'differ | {o[0]} | {o[-1]} | not the same man')
    for x, y in ((0, 7), (3, 11), (20, 31)):          # and each joins two people who are not one
        ms = [m for m in of if m.split('/')[0] in mine]; a.insert(R.randrange(len(a)), f'same | {ms[x]} | {ms[y]} | I have a feeling')
        ms = [m for m in of if m.split('/')[0] in yours]; b.insert(R.randrange(len(b)), f'same | {ms[x+40]} | {ms[y+60]} | the name')
    def reading(t): return t.replace('told by: ', 'seen: my own photograph\ntold by: ', 1)
    two = set(both[::9]); ra = [r for r, i in zip(recs, ids) if i in mine]; rb = [reading(r) if i in two else r for r, i in zip(recs, ids) if i in yours]
    family('check_inputs/leela', 'leela', ra, clean(ra, a)); family('check_inputs/anil', 'anil', rb, clean(rb, b))
    # s8: names
    put('samples/names.txt', NAMES)
    shutil.copytree(os.path.join(ROOT, 'check_inputs/village'), os.path.join(ROOT, 'check_inputs/named'))
    shutil.copytree(os.path.join(ROOT, 'samples/family-march'), os.path.join(ROOT, 'check_inputs/march-named')); put('check_inputs/march-named/names.txt', NAMES)
    put('check_inputs/named/names.txt', ''.join(' = '.join(g) + '\n' for g in SUR) + 'Valliamma = Valiamah = Valliammah\n')


def clean(recs, bodies):
    """Drop the decisions the writer's own folder would have refused, so that each folder stands alone without quarrels."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import ref, tempfile
    out = []
    with tempfile.TemporaryDirectory() as t:
        os.makedirs(t + '/records'); open(t + '/family.txt', 'w').write('owner: z\n'); open(t + '/records/a.txt', 'w', encoding='utf-8').write('\n'.join(recs))
        F = ref.Family(t); n = 0
        for b in bodies:
            F.dec.append([f'z-{n+1}'] + b.split(' | ')); F.build()
            if F.quarrels: F.dec.pop()
            else: out.append(b); n += 1
    return out


def extra():
    """Files made with the reference model: date lists, the months-later folder, the quiz keys."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import ref, json
    R = random.Random(1805); o = []
    lo, hi = datetime.date(1792, 9, 22).toordinal(), datetime.date(1806, 9, 22).toordinal() - 1
    one = []
    for _ in range(30):
        y = R.randint(1, 14); m = R.choice(ref.REP); d = R.randint(1, 30); rom = [k for k, v in ref.ROM.items() if v == y][0].upper()
        one.append(R.choice([f'{d} {m} an {rom}', f'{d} {m} an {rom}', f'{m} an {rom}', f'an {rom}']))
    one += ['6 complémentaire an VII', '5 complémentaire an VI', '1 vendémiaire an XII', '10 Nivôse an XIV', 'complémentaire an III']
    for _ in range(45):
        y = R.randint(1180, 1345); m = R.randint(1, 12); L = (ref.hij(y, m + 1, 1) if m < 12 else ref.hij(y + 1, 1, 1)) - ref.hij(y, m, 1); d = R.choice([1, L, R.randint(1, L)])
        one.append(R.choice([f'{d} {ref.HIJ[m-1]} {y} AH', f'{d} {ref.HIJ[m-1]} {y} AH', f'{ref.HIJ[m-1]} {y} AH', f'{y} AH']))
    one += ['30 dhu al-hijja 1300 AH', '29 dhu al-hijja 1301 AH', 'feb 1900', 'feb 1904', '29 feb 1896', 'about 1864', 'before 3 mar 1866', 'after feb 1866', 'between 1864 and mar 1866', 'before an VI',
            'after ramadan 1284 AH', 'between an VI and 1801', 'dec 1899']
    good = []
    for t in one:
        try: ref.span(t); good.append(t)
        except ref.Stop: pass
    put('check_inputs/s4/dates.txt', '\n'.join(good) + '\n')
    pairs = []; spans = [(t, ref.span(t)) for t in good]
    near = [(a, b) for a, x in spans for b, y in spans if a != b and (abs(x[0] - y[1]) <= 400 or abs(y[0] - x[1]) <= 400 or (x[0] <= y[1] and y[0] <= x[1]))]
    R.shuffle(near); pairs = near[:70]
    for _ in range(40):                                  # the hard edge: one calendar's last day against another's next day
        t, (a, b) = R.choice(spans)
        if a <= ref.LO or b >= ref.HI: continue
        e = R.choice([a - 1, a, b, b + 1]); pairs.append((t, ref.day(e)) if R.random() < .5 else (ref.day(e), t))
    put('check_inputs/s4/pairs.txt', ''.join(f'{a}\t{b}\n' for a, b in pairs))
    # months later: an early wrong join in the village, then a long season of work on top of it
    src = os.path.join(ROOT, 'check_inputs/village'); dst = os.path.join(ROOT, 'check_inputs/season'); shutil.copytree(src, dst)
    F = ref.Family(src); body = [' | '.join(d[1:]) for d in F.dec]; ps = [p for p in F.people() if len(F.mentions(p)) >= 4 and F.sex(p) == 'man']
    a, b = next((x, y) for x in ps for y in ps[5:] if x != y and F.clash(F.find(x), F.find(y)) is None); ra = F.mentions(a); rb = F.mentions(b)
    other = [x for x in body if x.split(' | ')[1] not in ra + rb]; mine = [x for x in body if x.split(' | ')[1] in ra + rb]
    out = mine[:2] + [f'same | {ra[1]} | {rb[2]} | I was sure'] + other[:40] + mine[2:]
    for k, m in enumerate([ra[0], rb[0], ra[2], rb[1], ra[-1], rb[-1]]): out.insert(8 + 9 * k, f'note | {m} | memory {k + 1}')
    out += other[40:]; out.append(f'same | {rb[0]} | {ra[-1]} | once more, so it must be true'); out.append(f'trust | {ra[0].split("/")[0]} | 2')
    put('check_inputs/season/decisions.txt', lines('anil', out))
    shutil.copytree(os.path.join(ROOT, 'samples/family-march'), os.path.join(ROOT, 'check_inputs/flacq'))
    put('check_inputs/flacq/decisions.txt', JOIN1 + 'mireille-30 | trust | BOX-03 | 1\nmireille-31 | trust | PL-1891-214 | 9\nmireille-32 | trust | CLUB-240 | 8\n')
    put('check_inputs/s10/all-a.txt', 'a a a a a\na a a a a\n')
    os.environ['REF_ASOF'] = '10'; ref.ASOF = 10
    for f, n in (('village', 'village'), ('march-named', 'march')):
        F = ref.Family(os.path.join(ROOT, 'check_inputs', f)); q = ref.quiz(F, 1, 10, 2026, True); ps = F.people()
        put(f'check_inputs/s10/{n}-key.json', json.dumps({x[0]: dict(right=x[1], wrong=x[2]) for x in q}, ensure_ascii=False, indent=0) + '\n')


main()
extra()
