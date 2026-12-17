"""python3 mkdata.py OUTDIR : writes the generated samples (rules/, library/, letters other than lesedi.txt), check_inputs/ and truth/."""
import sys, os, random, subprocess, json, tempfile, shutil, re, hashlib
import dotref as D
O = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, 'dotref.py'); SRC = os.path.join(HERE, '..', 'samples'); TMP = tempfile.mkdtemp()
def wr(p, t):
    p = os.path.join(O, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)
def rd(p): return open(os.path.join(O, p), encoding='utf-8', newline='').read()
def ref(*a, stage=10): return subprocess.run([sys.executable, '-I', REF, *a], capture_output=True, text=True, env=dict(os.environ, REF_STAGE=str(stage), REF_BUG='', DOT_ROOT=SRC), cwd=O)
def truth(name, *a, stage=10, err=False):
    r = ref(*a, stage=stage); assert r.returncode == 0, r.stderr; wr('truth/' + name, r.stderr if err else r.stdout)
def emb(name, f, *a, stage=10):
    r = ref('emboss', f, '--out', TMP + '/e', *a, stage=stage); assert r.returncode == 0, r.stderr
    if name: wr('truth/' + name, open(TMP + '/e', encoding='utf-8').read())
    return r
L = 'samples/letters/lesedi.txt'
if not os.path.exists(os.path.join(O, L)): wr(L, open(os.path.join(SRC, 'letters/lesedi.txt'), encoding='utf-8').read())
# --- s1
wr('check_inputs/s1/signs.txt', '''"Yes," she said ("maybe"), 'no' – never. A/B & C; D: 50% of 1,000,000?

BWs and SADC, USB-C, 3.5 3,5 3. 4, 5b 5B 5k 10am 2026-03-02 [sic] #7 a@b * 12 = 8 + 4 ... wait… 30°

Ê ê Ô ô Š š ŠŠ tshwarêlô   many     blanks
and a line end in the middle of it
''')
truth('s1_lesedi.txt', 'braille', L); truth('s1_signs.txt', 'braille', 'check_inputs/s1/signs.txt'); truth('s1_dots.txt', 'braille', L, '--dots')
# --- long texts
POOL = {'Money': ['Every member pays P{a} on the first day of the month, in cash or by phone.', 'A member who pays after the {d}th pays P{b} more.', 'The treasurer writes every payment into the book while the member is still standing there.',
 'Nobody borrows more than {c} times what he or she has paid in.', 'A loan is paid back within {m} months, with {p}% for every month.', 'The box has three locks, and three different people have the keys.', 'Money that nobody has asked for by 15 December is shared out like everything else.'],
 'Meetings': ['We meet on the first Saturday of the month at {h}:30 under the big morula tree.', 'Whoever comes later than {h}:45 pays P5 and makes the tea.', 'The meeting begins with a prayer and ends with the tea.', 'A telephone that rings during the meeting costs P10.', 'We decide by raising hands; members who cannot see the hands are told the number, not the names.',
 '{tn: Re simolola ka thapêlô re bo re wetsa ka tee.}', 'The secretary reads the minutes of the last meeting aloud, all of them, even the quarrel.'],
 'Members': ['There are never more than {n} of us.', 'A new member is brought by an old one, and the old one answers for the first year.', 'A member who leaves gets back what was paid in, without the interest.', 'Husbands and wives are two members, or one, but not one and a half.', 'A member may send a daughter or a son with the money, but not with the vote.', 'Children of members may listen; they often understand the interest better than we do.'],
 'Funerals': ['When somebody in the house of a member dies, the club pays P{f} within two days.', 'Every member brings firewood or comes to cook; nobody brings excuses.', 'For a funeral outside the district the club also pays for one bus.', '{tn: Motho ke motho ka batho.} This is the reason for this chapter, and for the others too.', 'The money for funerals is kept apart, in the blue tin, and is never lent.'],
 'Fines': ['Fines are paid at once, or they double.', 'Shouting costs P20, shouting at the treasurer P40.', 'A fine can be forgiven only by the whole meeting.', 'The chairperson pays the same fines as everybody else, and this has already happened.', 'Whatever comes in through fines buys chairs.'],
 'Lending': ['Loans are given in the order in which people asked, not in the order of their voices.', 'The borrower says what the money is for, but nobody laughs.', 'Whoever still owes something cannot borrow again.', 'If a borrower falls ill, the months stand still.', 'A goat is not a security; we have tried it.']}
def sent(r, t): return re.sub(r'\{([a-z])\}', lambda m: str({'a': r.choice((100, 150, 200)), 'b': r.choice((10, 25)), 'c': r.choice((2, 3)), 'd': r.choice((5, 7)), 'm': r.choice((3, 6)), 'p': r.choice((5, 10)), 'h': r.choice((2, 14)), 'n': r.choice((18, 24, 30)), 'f': r.choice((2500, 3000))}[m[1]]), t)
SUB = ['What we pay', 'When somebody is late', 'Who keeps the book', 'In the rainy season', 'Questions people ask', 'What happened last year', 'If we do not agree', 'For those who live in town', 'How this is counted', 'What the old members remember', 'Until the next meeting', 'The exceptions']
def rules_text(seed, chapters, subs, paras, refs=True):
    r = random.Random(seed); out = ['# Rules of the Motshelo of Ward Nine']; keys = list(POOL); n = 0
    out.append('Agreed under the tree on 1 February 2026 by everybody who was there, and by Rra Thebe on the telephone.')
    for c in range(chapters):
        k = keys[c % len(keys)]; t = k if c < len(keys) else f'{k}, part {c // len(keys) + 1}'; out.append('# ' + t); out.append(' '.join(sent(r, x) for x in r.sample(POOL[k], 3)))
        for q in range(subs):
            n += 1; out.append(f'## {SUB[n % len(SUB)]} ({n})')
            for p in range(paras): out.append(' '.join(sent(r, x) for x in r.sample(POOL[r.choice(keys)], r.randint(2, 4))) + (f' More about this under [[see {r.choice(keys[:min(chapters, 6)])}]].' if refs and r.random() < .2 else ''))
            if r.random() < .3: out += ['* ' + sent(r, x) for x in r.sample(POOL[k], 3)]
    return '\n\n'.join(out) + '\n'
wr('samples/rules/motshelo.txt', rules_text(5, 6, 2, 2)); wr('check_inputs/s4/big.txt', rules_text(6, 12, 5, 3)); MOT = 'samples/rules/motshelo.txt'; BIG = 'check_inputs/s4/big.txt'
wr('check_inputs/s1/heads.txt', rules_text(7, 5, 3, 1, refs=False).replace('# Fines', '---\n\n# Fines').replace('# Rules of the Motshelo of Ward Nine', '# Rules of the Motshelo of Ward Nine, with everything that was added to them since the year 2019'))
emb('s1_heads.brf', 'check_inputs/s1/heads.txt'); emb('s1_narrow.brf', 'check_inputs/s1/heads.txt', '--cells', '28', '--lines', '18'); emb('s1_lesedi.brf', L)
# --- s2
def tidy(t):
    bl, _ = D.blocks(t.replace('{tn: ', '').replace('}', '')); return '\n\n'.join({'h1': '# ', 'h2': '## ', 'p': ''}[k] + x for k, x in bl if k != 'break') + '\n'
plain = re.sub(r'(?m)^\* .*\n\n?', '', rd('check_inputs/s1/heads.txt')); wr('check_inputs/s2/plain.txt', plain); r = emb(None, 'check_inputs/s2/plain.txt'); wr('check_inputs/s2/rules.brf', open(TMP + '/e', encoding='utf-8').read())
def curl(t): return re.sub(r'(^|(?<=[ (]))"', '“', t, flags=re.M).replace('"', '”').replace("'", '’').replace('–', '–')
wr('truth/s2_rules.txt', tidy(curl(plain)));
emb(None, L); wr('samples/letters/lesedi.brf', open(TMP + '/e', encoding='utf-8').read()); wr('truth/s2_lesedi.txt', tidy(curl(rd(L))))
for f in ('check_inputs/s2/rules.brf', 'samples/letters/lesedi.brf'):
    got = ref('read', f).stdout; w = rd('truth/s2_rules.txt' if 'rules' in f else 'truth/s2_lesedi.txt'); assert got == w, [(a, b) for a, b in zip(got.split('\n'), w.split('\n')) if a != b][:2]
# old code books
BOOKS = {'kgalagadi-nights': ('# Kgalagadi nights', ['Kabelo went to the window and listened. The wind had turned into something with teeth.', 'By morning the sand stood up to the door. "We walk to Seronga," said Thapelo, "or we wait for rain." Nobody laughed (it was June).',
   'They walked by night and slept by day. To the left there was nothing; to the right there was more of it. What did they talk about? Goats – mostly goats. Into the third night they carried 12 litres of water, and by the fourth they were down to 3.',
   'An old woman came by. She looked into the bucket, then into their faces. "You are walking to Lobatse," she said. "Seronga is behind you."', 'So they turned round. It took them 9 days. Neo, who tells this story, always stops here and waits to be asked.']),
 'school-song': ('# The song of the school', ['We came by bus, by cart, by foot, to learn to read with our hands.', 'Into the dark we carried six small lamps, and to the end we count them: one, two, three, four, five, six!', 'Mochudi, Mochudi, who said that the night is empty?']),
 'recipes': ('# Recipes of the hostel', ['To 2 cups of meal add 4 cups of water. Stir to the left. By the time your arm hurts it is ready.', 'Seswaa: meat, salt, water, patience (5 hours). Pound it into threads. Onalenna says to add nothing else; Othusitse says to add pepper. They still talk to each other.'])}
def old(t): # print -> old code words
    out = []; ws = t.split(' '); i = 0
    def cell(w):
        o = '';
        for j, c in enumerate(w):
            if c.isdigit(): o += ('' if j and (w[j - 1].isdigit()) else '#') + D.DIG[c]
            elif c.isalpha(): o += c.lower()
            else: o += {'“': '8', '”': '0', '(': '7', ')': '7', ',': '1', ';': '2', ':': '3', '.': '4', '!': '6', '?': '8', '’': "'", '-': '-', '–': '--'}[c]
        return o
    while i < len(ws):
        w = ws[i]; k = w.lower()
        if k in ('to', 'into', 'by') and i + 1 < len(ws) and (ws[i + 1][0].isalnum()) and ws[i + 1].lower() not in ('to', 'into', 'by'): out.append({'to': '6', 'into': '96', 'by': '0'}[k] + cell(ws[i + 1])); i += 2
        else: out.append(cell(w)); i += 1
    return ' '.join(out)
def oldbook(title, paras, times=1):
    ls = [' ' * ((32 - len(l)) // 2) + l for l in D.wrap(old(title[2:]), 26, 0, 0)] + ['']
    for p in paras * times: ls += D.wrap(old(curl(p)), 32, 2, 0)
    o = ''
    for n in range(0, len(ls), 24): o += '\n'.join([D.num(n // 24 + 1).rjust(32)] + ls[n:n + 24] + [''] * (24 - len(ls[n:n + 24]))) + '\n\f'
    return o
for n, (t, ps) in BOOKS.items(): wr(f'samples/library/{n}.brf', oldbook(t, ps))
truth('s2_old_nights.txt', 'read', 'samples/library/kgalagadi-nights.brf', '--code', 'old', stage=2); t, ps = BOOKS['recipes']; wr('check_inputs/s2/recipes-long.brf', oldbook(t, ps + BOOKS['school-song'][1], 3)); truth('s2_old_recipes.txt', 'read', 'check_inputs/s2/recipes-long.brf', '--code', 'old', stage=2)
# --- s3
SH = '''The children were enough for this bus, but it was not his. Which people still like the knowledge of others?

It's in. Be in time, be good, and be enough! He was. She can't; they'll; it'd; we've. "That's it," said b. A letter b is not but, and c isn't can.

Bread and bears in the hothouse: a short-haired warthog had been beaten by a pineapple. Nothing ends as it began. Better bells, beds, best beer, wretched potholes, Breathe!

{tn: Dumela rra. Ke a go rata, mo go tletseng se se kwa godimo.} Go and have a rest, said Thapelo to Shashe and Mma Neo in Tonota. THE END. This AND That.

Conceal the disc, dispute the concert, disdain the cone. Offer, egg, rabbit, accept, sea, idea, eat, add, ebb. 4th 22nd 5th-floor WhatsApp iPhone. With/without, out-of-date, so-and-so, you-know-who.

Do you shall? Us, very quite rather. Every just from more. {tn: Motshelo {en: the club} wa rona} as {en: and} ever. Singing, ring, ingot, thing, finger. Southern shepherds whistle. (in) in-law "was" his.
'''
wr('check_inputs/s3/mixed.txt', SH); truth('s3_mixed.txt', 'braille', 'check_inputs/s3/mixed.txt', '--contracted', stage=3); wr('check_inputs/s3/setswana.txt', '@lang tn\n\nGo lebogwa Modimo. Motse o go tloga ka se, fa go ne go le bothata. {en: This is the point where the language changes.} Re ya go bona šakwe le tshêlêtê.\n')
truth('s3_setswana.txt', 'braille', 'check_inputs/s3/setswana.txt', '--contracted', stage=3); truth('s3_lesedi.txt', 'braille', L, '--contracted', stage=3); truth('s3_plain.txt', 'braille', 'check_inputs/s3/mixed.txt', stage=3); emb('s3_motshelo.brf', 'check_inputs/s1/heads.txt', '--contracted')
# --- s4
emb('s4_heads.brf', 'check_inputs/s1/heads.txt', '--contents'); nr = re.sub(r' More about this under \[\[see [^\]]*\]\]\.', '', rd(BIG)); wr('check_inputs/s4/noref.txt', nr); emb('s4_noref.brf', 'check_inputs/s4/noref.txt', '--contents'); emb('s4_motshelo.brf', MOT, '--contents'); emb('s4_big.brf', BIG, '--contents'); emb('s4_big_con.brf', BIG, '--contents', '--contracted', '--cells', '32')
# --- s5
wr('samples/maths/homework.txt', '''# Homework, Form 4

Solve $x^2 + 3/4 = 2b$ for $b$, and then $2x - 5 = 11$.

The area of a circle is $π r^2$; with $r = 3.5$ it is about $38.5$ (why not exactly?).

Pythagoras: $√{a^2 + b^2} = c$. Water is $H_2 O$.
''')
MA = ['x^2+1', '{a + b}/{2c}', '{-b + √{b^2 - 4a c}}/{2a}', '2^{n+1} - 2^n = 2^n', 'v = u + a t', 'E_k = 1/2 m v^2', '√{x^2 + y^2} ≤ x + y', '1/2/x', '{1/2}/{3/4}', 'a/{b/c}', '(a+b)^2 = a^2 + 2a b + b^2', 'x_1^2 + x_2^2', '3.5 × 10^6', '-b', 'x^{1/2} = √x', 'y = {3x + 2}/5', 'α + β ≥ 90', 'Δ = b^2 - 4a c', '6 ÷ 2 · 3 ≠ 1', '2^{-1} = 1/2', '{x^2}^3', 'c_{a b}', '7a + 7j - 7k', '√{√16}', 'π ≈ 22/7', '5(x - 1)', '{a + {b}} + c']
wr('check_inputs/s5/formulas.txt', '\n\n'.join(f'${m}$' for m in MA) + '\n'); wr('truth/s5_tidy.txt', '\n\n'.join(f'${D.norm_math(m)}$' for m in MA) + '\n')
MT = '''# Exam

## Question 1

Find $x$ if $2x + 3/5 = 4b$, where $b < 2$. Show that $(a + b)^2 - (a - b)^2 = 4a b$, and say why ("because" is not enough).

## Question 2

A goat on a rope of $r = 7.5$ metres eats $π r^2 ÷ 2$; how much is that? Is it more than $80$? A second goat has {-TWO-} metres more ($r + 2$).

The long one: ${x^2 + 2x + 1}/{x + 1} = x + 1 ≥ {y^2 - 1}/{y - 1} - y = 1 > √{z^2 + 4z + 4} - z - 2$ for all positive numbers.
'''.replace('{-TWO-}', '2')
wr('check_inputs/s5/exam.txt', MT); truth('s5_formulas.txt', 'braille', 'check_inputs/s5/formulas.txt'); truth('s5_homework.txt', 'braille', 'samples/maths/homework.txt'); emb('s5_exam.brf', 'check_inputs/s5/exam.txt'); wr('check_inputs/s5/exam.brf', rd('truth/s5_exam.brf'))
bl, _ = D.blocks(MT); wr('truth/s5_exam.txt', '\n\n'.join({'h1': '# ', 'h2': '## ', 'p': ''}[k] + re.sub(r'\$([^$]+)\$', lambda m: '$' + D.norm_math(m[1]) + '$', curl(x)) for k, x in bl) + '\n')
got = ref('read', 'check_inputs/s5/exam.brf').stdout; assert got == rd('truth/s5_exam.txt'), (got, rd('truth/s5_exam.txt'))
emb(None, 'check_inputs/s5/formulas.txt'); wr('check_inputs/s5/formulas.brf', open(TMP + '/e', encoding='utf-8').read()); assert ref('read', 'check_inputs/s5/formulas.brf').stdout == rd('truth/s5_tidy.txt')
truth('s5_exam_con.txt', 'braille', 'check_inputs/s5/exam.txt', '--contracted')
# --- s6
AF = '''# Riaan's own short writing, not the official code!
lang af
letter ë ^e
letter ê @e
letter ï ^i
word die !
word en &
word nie n
word van v
word wat w
word is z
start ge 7
start ver 5
part oe \\
part ie +
part sk %
part aa 1
middle ee 2
middle oo 3
'''
wr('samples/tables/af.tbl', AF); wr('check_inputs/s6/af.txt', 'Hallo {af: en sê vir die mense wat nie van die skool is nie: gesels, geëet, verskoon, Skaap, aandete, weer, boom, ge. v, b en n. Hoekom? Reën! Thapelo is hier.} and the rest is for the English.\n')
truth('s6_af.txt', 'braille', 'check_inputs/s6/af.txt', '--contracted', '--table', 'samples/tables/af.tbl'); truth('s6_af_plain.txt', 'braille', 'check_inputs/s6/af.txt', '--table', 'samples/tables/af.tbl')
wr('check_inputs/s6/kck.tbl', '# Kalanga, as my neighbour would like it\nlang kc\nletter ẑ ^z\nword ne n\nword ku k\nstart dzi #z\npart ng ]\npart sh %\nmiddle aa 1\n'); wr('check_inputs/s6/two.txt', '@lang kc\n\nNe ku dzimba: ngoma, shango, maapa, ẑina, k ne b. {af: Die skaap} {en: and the goat}.\n'); truth('s6_two.txt', 'braille', 'check_inputs/s6/two.txt', '--contracted', '--table', 'samples/tables/af.tbl', '--table', 'check_inputs/s6/kck.tbl')
# --- s7
big = rd(BIG).split('\n\n'); E = {}
def ed(name, f): b = list(big); f(b); E[name] = b; wr(f'check_inputs/s7/{name}.txt', '\n\n'.join(b))
ix = [i for i, b in enumerate(big) if not b.startswith(('#', '*')) and '[[' not in b]
ed('word', lambda b: b.__setitem__(ix[60], b[ix[60]].replace(' the ', ' a ', 1)))
ed('funerals', lambda b: b.__setitem__(ix[90], b[ix[90]] + ' For a funeral in the holidays the club pays for two buses, because the first one will be full of aunts.' * 4))
ed('cut', lambda b: b.__delitem__(slice(ix[100], ix[100] + 9)))
ed('title', lambda b: b.__setitem__(b.index('# Fines'), '# Fines and how to avoid them, and what happens when somebody could not'))
res = {}
for k in E:
    w = TMP + '/w' + k; a = ref('emboss', BIG, '--out', TMP + '/o', '--contents', '--work', w, '--stats'); x = ref('emboss', f'check_inputs/s7/{k}.txt', '--out', TMP + '/o', '--contents', '--work', w, '--stats'); wr(f'truth/s7_{k}_said.txt', x.stdout)
    full = open(TMP + '/o', encoding='utf-8').read(); emb(None, f'check_inputs/s7/{k}.txt', '--contents'); assert full == open(TMP + '/e', encoding='utf-8').read(); wr(f'truth/s7_{k}_sha.txt', hashlib.sha256(full.encode()).hexdigest() + '\n'); res[k] = (a.stderr.strip(), x.stderr.strip(), x.stdout.strip())
w = TMP + '/wn'; ref('emboss', BIG, '--out', TMP + '/o', '--contents', '--work', w); x = ref('emboss', BIG, '--out', TMP + '/o', '--contents', '--work', w, '--stats'); res['same'] = (x.stderr.strip(), x.stdout.strip()); print(json.dumps(res, indent=1))
truth('s7_first_said.txt', 'emboss', MOT, '--out', TMP + '/o', '--contents', '--work', TMP + '/wf')
# --- s8
Z = '​'
PH = f'''﻿# Minutes{Z} of the 7th meeting

 Present: Onalenna, Neo, René, Thebe­, and Se{Z}ñor Díaz from the bank \U0001F600. It began at 14:30 – late… «again», said Neo′s aunt.

• tea → P5
• chairs: 12× P45 = P540 (or €30)
▪\tthe blue tin \U0001F512️

Read it here: https://example.org/ward-nine/minutes/2026/march/first-saturday/with-everything-that-was-said-and-some-things-that-were-not.html before Friday.

We co‑opted Mma Kgosi. „Nice“, she said. Temperature: 38°. 5− 3 = 2.
'''
wr('samples/letters/minutes-phone.txt', PH.replace('\n', '\r\n')); PH2 = 'Dear all⁠ \U0001F44B\U0001F3FE,\n\n• naïve café\n◦ ünder\n\nabcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyz is the alphabet twice, and ' + 'ha' * 60 + '! is a laugh.\n\n# ' + 'Supercalifragilisticexpialidociousness-and-more-of-it' + '\n\n你好 ½ done $x^2$ √9\n'
wr('check_inputs/s8/more.txt', PH2)
for k, f in (('phone', 'samples/letters/minutes-phone.txt'), ('more', 'check_inputs/s8/more.txt')):
    r = emb(f's8_{k}.brf', f); wr(f'truth/s8_{k}_said.txt', r.stderr.replace(f, 'FILE'))
# --- s9
t, ps = BOOKS['recipes']; bad = oldbook(t, ps + BOOKS['kgalagadi-nights'][1], 2); k = bad.index('patience'); bad = bad[:k] + 'pati^nce' + bad[k + 8:]; k = bad.rindex('goats'); bad = bad[:k] + 'go@ts' + bad[k + 5:]
wr('check_inputs/s9/old/recipes.brf', bad); wr('check_inputs/s9/old/school-song.brf', rd('samples/library/school-song.brf')); wr('check_inputs/s9/old/letter-2019.brf', rd('samples/letters/lesedi.brf')); wr('check_inputs/s9/old/readme.txt', 'these are the old ones\n'); wr('check_inputs/s9/old/nights.brf', oldbook(*BOOKS['kgalagadi-nights'], 3))
wr('samples/library/letter-2019.brf', rd('samples/letters/lesedi.brf')); wr('samples/library/readme.txt', 'Tapes 1-40 are in the garage.\n')
for k, d in (('check', 'check_inputs/s9/old'), ('shelf', 'samples/library')):
    r = ref('library', d, '--out', TMP + '/n' + k, '--report', TMP + '/r'); assert r.returncode == 0, r.stderr; wr(f'truth/s9_{k}_report.txt', open(TMP + '/r', encoding='utf-8').read())
for f in ('recipes.txt', 'recipes.brf', 'nights.txt', 'school-song.brf', 'letter-2019.brf'): wr('truth/s9_' + f, open(TMP + '/ncheck/' + f, encoding='utf-8').read())
# --- s10
wr('samples/drawings/triangle.txt', '# a right triangle for Lesedi\nsize 40 20\nline 6 50 70 50\nline 6 50 6 8\nline 6 8 70 50\nlabel 0 9 3 m\nlabel 16 18 5 m\n')
wr('check_inputs/s10/map.txt', 'size 40 24\nline 0 36 79 36\nline 20 0 30 71\nline 79 2 41 71\nbox 34 6 16 14\ncircle 62 54 13\nlabel 18 4 shop\nlabel 2 11 Mochudi road\nlabel 28 17 tree\n'); wr('check_inputs/s10/clip.txt', 'size 12 6\ncircle 12 9 14\nline -10 -5 40 22\nbox 2 2 3 3\n')
shutil.rmtree(TMP)
