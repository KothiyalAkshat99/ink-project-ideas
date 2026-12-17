"""python3 mkdata.py OUTDIR : writes samples/{roots,rules,texts,words,pages}, check_inputs/ and truth/ under OUTDIR (docs and notes are hand-written)."""
import sys, os, random, subprocess, hashlib, json
import sozref as S, mkroots
import tempfile
O = os.path.abspath(sys.argv[1]); TMP = tempfile.mkdtemp(); HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, 'sozref.py')
def wr(p, t):
    p = os.path.join(O, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)
R = S.parse(S.NOUNS)
os.makedirs(O + '/samples/roots', exist_ok=True); mkroots.write(O + '/samples/roots'); wr('samples/rules/nouns.rules', S.NOUNS)
D = S.Sozdik(S.read_roots(O + '/samples/roots/nouns.txt'), R); H = dict(D.roots)
def F(root, *tags): return next(x for x, t in D.forms(root, H[root]) if t == tags)
def ref(*a, stage=10, cwd=None):
    r = subprocess.run([sys.executable, '-I', REF, *a], capture_output=True, text=True, cwd=cwd or O + '/samples', env=dict(os.environ, REF_STAGE=str(stage), REF_BUG='')); return r
def truth(name, *a, stage=10, err=False):
    r = ref(*a, stage=stage); assert r.returncode == 0 or err, r.stderr; wr('truth/' + name, r.stdout if not err else r.stderr); return r
# --- phrases: owner in the genitive + thing with +P3 (+case)
OWN = 'тоо көл бала ат үй мектеп жылдыз айыл жайлоо комуз күн кыз өзөн терек кыштак түлкү бүркүт эне ата дос кой төө дарыя шаар казан ырчы булак'.split()
THG = 'баш суу сүрөт добуш жол кар ыр көз көлөкө эшик терезе китеп канат жүрөк түс сөз тамак түн чырак оюу көпүрө жомок белек нан кулак жазуу короо сыр'.split()
def phrase(r):
    o, t = r.choice(OWN), r.choice(THG); a = F(o, *((('PL',) if r.random() < .4 else ()) + ('GEN',)))
    b = F(t, *((('PL',) if r.random() < .25 else ()) + ('P3',) + ((r.choice(('LOC', 'ABL', 'ACC', 'DAT')),) if r.random() < .5 else ()))); return a, b
def text(seed, n, per=4, breaks=()):
    r = random.Random(seed); out = []; k = 0
    for ln in range(n):
        ws = []
        for _ in range(per):
            a, b = phrase(r); ws.append(a + ' ' + b)
        l = (', '.join(ws) + r.choice(('.', '.', '!', '...'))); l = l[0].upper() + l[1:]; out.append(l)
    return out
def spoil(r, w):
    k = r.randrange(5)
    if k == 0: return w.translate(str.maketrans('өүң', 'оун')) if set(w) & set('өүң') else w[:-1] + 'шш'
    i = r.randrange(1, len(w) - 1)
    return w[:i] + w[i + 1:] if k == 1 else w[:i] + w[i + 1] + w[i] + w[i + 2:] if k == 2 else w + 'дар' if k == 3 else w[:i] + r.choice('аеорлт') + w[i:]
def spoiled(lines, seed, p):
    r = random.Random(seed); out = []
    for l in lines:
        ws = l.split(' ')
        for i, w in enumerate(ws):
            c = w.rstrip('.,!'); tail = w[len(c):]
            if len(c) > 4 and r.random() < p: ws[i] = spoil(r, c) + tail
        out.append(' '.join(ws))
    return out
t1 = text(1, 14); t1.insert(5, 'Той-тойдо 12 кой, 3 төө; «Манастын» комузу, XX — эмес!'); t1.insert(9, '')
wr('samples/texts/kaada.txt', '\n'.join(spoiled(t1, 2, .12)) + '\n')
t2 = spoiled(text(3, 40, 5), 4, .1); wr('check_inputs/s2/wall.txt', '\n'.join(t2) + '\n')
# a text typed on a Russian keyboard
t3 = [l.translate(str.maketrans('өүң', 'оун')) for l in text(5, 12)]; t3[3] += ' Кушдар учту.'; wr('check_inputs/s2/russian-keyboard.txt', '\n'.join(t3) + '\n')
t4 = text(6, 10); t4[2] = 'Нарындын суусу, Кочкорго жолубуз, Бегимайдын комузу, боорсогум.'; t4[6] = 'Озгочонун сөзү, өзгөчөгө белек, озгочо кыз, Канымгүлдүн үйүндө.'; wr('check_inputs/s2/names.txt', '\n'.join(t4) + '\n')
WL = '# words of the weekly in Naryn\nНарын\tthe town\nКочкор\nБегимай\tname\nбоорсок\tfried bread\n~озгочо\n~комур\tcoal\nинтернет!\n~кол\n~тунку\n'
wr('samples/words/naryn-weekly.txt', WL.lower().replace('нарын\t', 'Нарын\t').replace('# words of the weekly in naryn', '# words of the weekly in Naryn'))
wr('check_inputs/s2/words.txt', 'нарын\tthe town\n# people\nбегимай\nканымгүл\nкочкор\nбоорсок\tfried bread\n~озгочо\n')
wr('check_inputs/s6/old-words.txt', '# my list\nнарын\n~озгочо\n~кол\n~комур\nинтернет!\tnet\n~оруу\n~туш\n')
# --- s1
fr = random.Random(11); A1 = []; A2 = []
PS = S.paths(R); one = [p for p in PS if not any(t[0] in 'P' and t != 'PL' for t, _ in p)]; two = [p for p in PS if p not in one]
for i in range(46):
    w, h = fr.choice(D.roots); A1.append(F(w, *[t for t, _ in fr.choice(one)])); w, h = fr.choice(D.roots); A2.append(F(w, *[t for t, _ in fr.choice(two)]))
# part 1 words must have the same answer with and without possessives: keep those whose readings use no owner
OWNT = {'P1SG', 'P2SG', 'P2POL', 'P3', 'P1PL', 'P2PL'}
def plain(w): return not any(set(t) & OWNT for _, t in D.analyse(w))
A1 = [w for w in dict.fromkeys(A1) if plain(w)][:34] + ['кушдар', 'китептар', 'достар', 'көлдо', 'токойлордон', 'шаарлар', 'Үйлөрдүн', 'жылдызга', 'аткана']
A2 = list(dict.fromkeys(A2))[:40] + 'тилим айымда атын боюңуз уюбуз банкым банкыбыздан факты китебимен жүрөкүм баласынан балама токум чайың'.split()
wr('truth/s1_words.json', json.dumps({'plain': ' '.join(A1), 'owned': ' '.join(A2)}, ensure_ascii=False, indent=1) + '\n')
truth('s1_plain.txt', 'analyse', *A1); truth('s1_owned.txt', 'analyse', *A2)
# --- s2
truth('s2_kaada.txt', 'check', 'texts/kaada.txt'); truth('s2_wall.txt', 'check', '../check_inputs/s2/wall.txt')
truth('s2_loose.txt', 'check', '../check_inputs/s2/russian-keyboard.txt', '--loose', stage=2); truth('s2_strict.txt', 'check', '../check_inputs/s2/russian-keyboard.txt', stage=2)
truth('s2_names_old.txt', 'check', '../check_inputs/s2/names.txt', '--words', '../check_inputs/s2/words.txt', stage=2); truth('s2_names_new.txt', 'check', '../check_inputs/s2/names.txt', '--words', '../check_inputs/s2/words.txt')
# --- s3 rule files nobody has seen
VERB = '''# verbs, first try
letters vowel = а о у ы я ё ю э е ө ү и
letters loud = б в г д ж з л м н ң р й
letters quiet = к п с т ф х ц ч ш щ   # the rest
form A by vowel : а у ы я ю -> а | о ё -> о | е э и -> е | ө ү -> ө
form Y by vowel : а ы я -> ы | о у ё ю -> у | е э и -> и | ө ү -> ү
form B by letter : {vowel} {loud} -> б | {quiet} -> п
form D by letter : {vowel} {loud} -> д | {quiet} -> т
soften п -> б before {vowel}

slot NOT : none | NEG "BA"
slot TIME : PAST "DY" | IF "сA" | WISH "(A)йY" after NEG | WISH "(A)йYн"
slot WHO : none | I "м" | YOU "ң" | WE "к" | YOUP "ңYз" | THEY "шты" after PAST
order NOT TIME WHO
'''
VR = 'кел бар ал бер жаз айт оку көр тур жат чык кир күл сүй уч ич ырда ойно иште сура кара жүр отур ач сат тап бил бол кал кет тут кач так чап жап өп сез эз'.split()
wr('check_inputs/s3/verbs.rules', VERB); wr('check_inputs/s3/verbs.txt', '\n'.join(VR) + '\n')
VRu = S.parse(VERB); assert not VRu.errors, VRu.errors
VD = S.Sozdik([(w, False, '') for w in VR], VRu); r = random.Random(12); VW = []
for i in range(40): w = r.choice(VR); VW.append(r.choice(VD.forms(w, False))[0])
VW = list(dict.fromkeys(VW)) + ['келди', 'келбедик', 'чыкпаңыз', 'өппөсөм', 'тап', 'табайын', 'алма', 'ойнобойу', 'барды']
wr('truth/s3_words.json', json.dumps({'verbs': ' '.join(VW), 'both': 'алды тап ат аттым күлдү күлү жазды жазбыз балага барбаса сатты келди'}, ensure_ascii=False, indent=1) + '\n')
V = ['--roots', '../check_inputs/s3/verbs.txt', '--rules', '../check_inputs/s3/verbs.rules']; N = ['--roots', 'roots/nouns.txt', '--rules', 'rules/nouns.rules']
truth('s3_verbs.txt', 'analyse', *VW, *V); truth('s3_both.txt', 'analyse', *'алды тап ат аттым күлдү күлү жазды жазбыз балага барбаса сатты келди'.split(), *N, *V)
# a changed copy of her own file: plural with another vowel rule and a fourth owner
N2 = S.NOUNS.replace('slot NUMBER : none | PL "LAр"', 'slot NUMBER : none | PL "LAр" | FEW "чA"').replace('| P2PL "(Y)ңAр"', '| P2PL "(Y)ңAр" | P2PLPOL "(Y)ңYздAр"')
wr('check_inputs/s3/nouns2.rules', N2); W2 = 'балаңыздар үйчөм китепчелеримде китепчебизден достуңуздарга балачаңыздарды кыздарыңыздардан үйлөр'.split(); truth('s3_nouns2.txt', 'analyse', *W2, '--roots', 'roots/nouns.txt', '--rules', '../check_inputs/s3/nouns2.rules'); wr('truth/s3_words2.txt', ' '.join(W2) + '\n')
BAD1 = '''# nouns, typed on the bus
letters vowel = а о у ы я ё ю э е ө ү и
letters voiced = б в г д ж з л м н ң
letters voiceless = к п с т ф х ц ч ш щ
leters soft = е и
form A by vowel : а у ы я ю -> а | о ё -> о | е э и -> е | ө ү у -> ө
form Y by vowel : а ы я -> ы | о у ё ю -> у | е э и -> и | ө ү -> ү
form L by letter : {vowel} р й -> л | {voicd} -> д | {voiceless} -> т
form D by letter : {vowel} {voiced} р й -> д | {voiceless} т -> т
form A by letter : а -> а

soften п -> б before {vowel}
slot NUMBER : none | PL "LAр
slot OWNER : none | P1SG "(Y)м" | P3 "(с)Y" | P1SG "(Y)бYз"
slot CASE : none | GEN "NYн" | LOC "DA" | LOC "нDA" after P4
order NUMBER OWNER KASE
'''
BAD2 = '''letters vowel = а о у ы е ө ү и
letters vowel = э
form A by vowel а у ы -> а
form K by leter : {vowel} -> г
form Y by vowel : а -> ы | о у -> у | е и ->
\tslot NUMBER : none | PL "лAр" after
soften к г before {vowel}
write й у ю -> ю
slot CASE none
slot OWNER : none | p1sg "м"
slot CASE : DAT "гA" | DAT "нA" after PL P3 # P3 is not there yet
order NUMBER CASE
order OWNER
'''
wr('check_inputs/s3/bus.rules', BAD1); wr('check_inputs/s3/night.rules', BAD2)
pos = {k: [(l, c) for l, c, _ in S.parse(t).errors] for k, t in (('bus', BAD1), ('night', BAD2))}
for k, t in (('bus', BAD1), ('night', BAD2)): print(k, S.parse(t).errors)
wr('truth/s3_positions.json', json.dumps(pos) + '\n')
# --- s4
for w, n in (('жүрөк', 'jurok'), ('ат', 'at'), ('бой', 'boi'), ('банк', 'bank'), ('кыш', 'kysh')): truth(f's4_{n}.txt', 'table', w, *N)
# --- s5
SW = 'тоолрдо мектептербзден жылдызтар жүрөкүм китепперден көпүрөөдөн кулкунум айылднын сүрөтүмдээ жалбыракктар ъъъъъъъ төшөкө'.split()
keep = []
for w in SW:
    a, _ = S.suggest(D, w, kb=True); b, _ = S.suggest(D, w, kb=False)
    if [x for x, _ in a] == [x for x, _ in b]: keep.append(w)
KBW = 'озгочо жылдызын куттуу коздорундо тундуктон кулкулор комурдо онор'.split()
wr('truth/s5_words.json', json.dumps({'plain': ' '.join(keep), 'kb': ' '.join(KBW)}, ensure_ascii=False) + '\n'); print('s5 plain', keep)
truth('s5_plain.txt', 'suggest', *keep); truth('s5_kb.txt', 'suggest', *KBW)
# --- s6
truth('s6_out.txt', 'words', '../check_inputs/s6/old-words.txt', '--out', TMP + '/w.txt'); wr('truth/s6_list.txt', open(TMP + '/w.txt', encoding='utf-8').read())
wr('samples/texts/front-page.txt', 'Озгочо күн, озгочо кыз!\nНарындын көлүндө кундун нуру.\nКыздардын комузу, кол суусу, онордун жолу.\n'); truth('s6_front.txt', 'check', 'texts/front-page.txt', '--words', 'words/naryn-weekly.txt')
# --- s7
r = random.Random(21); lat = []; ara = []
for i in range(40):
    w, h = r.choice(D.roots); x = r.choice(D.forms(w, h))[0]; (lat if i % 2 else ara).append((S.to_latin if i % 2 else S.to_arabic)(x))
ara += ['تىش', 'تىل', 'ئاتتار', 'قىشتاقتا', 'كۉنگۅ', 'كۉنعۅ', 'بالىق', 'سىر']; lat += ['tiş', 'tьş', 'kyn', 'cyrɵk', 'boju', 'xat']
wr('truth/s7_words.json', json.dumps({'arabic': ' '.join(ara), 'latin': ' '.join(lat)}, ensure_ascii=False, indent=1) + '\n'); truth('s7_arabic.txt', 'analyse', *ara); truth('s7_latin.txt', 'analyse', *lat)
wr('samples/texts/mugalim-1932.txt', '\n'.join(' '.join(S.to_latin(w.lower()) for w in l.replace(',', '').rstrip('.!').split()) + '.' for l in text(31, 6, 3)) + '\n')
al = [' '.join(S.to_arabic(w.lower()) for w in l.replace(',', '').rstrip('.!').split()) + '.' for l in text(32, 12, 3)]; al[4] = al[4].replace(' ', ' قۇشدار ', 1); wr('check_inputs/s7/kizilsu.txt', '\n'.join(al) + '\n'); truth('s7_page.txt', 'check', '../check_inputs/s7/kizilsu.txt')
WW = 'жүрөгүмдө балыктар тиш китебиңиз кыштакта боюм ыр күзгү кагдай'.split(); wr('truth/s7_write.txt', ' '.join(WW) + '\n'); truth('s7_to_arabic.txt', 'write', *WW, '--to', 'arabic'); truth('s7_to_latin.txt', 'write', *WW, '--to', 'latin'); BK = ['تىش', 'قىزدار', 'cyrɵgymdɵ']; truth('s7_to_cyr.txt', 'write', *BK, '--to', 'cyrillic'); wr('truth/s7_back.txt', ' '.join(BK) + '\n')
# --- s8 scanned pages
LK = {v: k for k, v in S.LOOK.items() if v not in 'уУ'}; LK['у'] = 'y'
def scan(lines, seed):
    r = random.Random(seed); out = []
    for l in lines:
        ws = l.split(' ')
        for i, w in enumerate(ws):
            if r.random() < .3: w = ''.join(LK[c] if c in LK and r.random() < .5 else c for c in w)
            w = ''.join('й' if c == 'й' and r.random() < .6 else c for c in w)
            if r.random() < .08 and len(w) > 5: k = 1 + r.randrange(len(w) - 4); w = w[:k] + '­' + w[k:]
            if r.random() < .08: k = next((j for j, c in enumerate(w) if c in S.VOW), None); w = w if k is None else w[:k + 1] + '́' + w[k + 1:]
            ws[i] = w
        out.append(ws)
    flat = [w for l in out for w in l]; lines = []; cur = ''
    for w in flat:
        c = w.rstrip('.,!')
        if len(cur) + len(w) > 46 and cur:
            if len(c) > 7 and r.random() < .6 and len(c) == len(w): k = 4; k += c[k] in '̆́­'; lines.append(cur + ' ' + w[:k] + r.choice('-­')); cur = w[k:]; continue
            lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    return '﻿' + '\r\n'.join(lines + [cur]) + '\r\n'
import re
clean = lambda s: re.sub('[­]{2,}', '­', s)
wr('samples/pages/kochkor-07.txt', clean(scan(spoiled(text(41, 9), 42, .06), 43))); wr('check_inputs/s8/kochkor-12.txt', clean(scan(spoiled(text(44, 22), 45, .08), 46)))
truth('s8_07.txt', 'check', 'pages/kochkor-07.txt'); truth('s8_12.txt', 'check', '../check_inputs/s8/kochkor-12.txt')
# --- s9
RU = S.NOUNS
wr('check_inputs/s9/loc.rules', RU.replace('LOC "DA"', 'LOC "DAгY"')); wr('check_inputs/s9/soft.rules', RU.replace('soften к -> г before {vowel}\n', 'soften к -> ғ before {vowel}\n').replace('ғ', 'г').replace('soften к -> г before {vowel}\n', ''))
wr('check_inputs/s9/tidy.rules', '# tidied up, nothing else\n\n' + RU.replace('letters voiced = б в г д ж з л м н ң', 'letters voiced = ң н м л з ж д г в б   # the other way round').replace(' | ', '  |  '))
ro = open(O + '/samples/roots/office.txt', encoding='utf-8').read().split('\n'); ro = [x for x in ro if x != 'бука']; ro[900:900] = ['желмогуз']; ro[40:40] = ['интернет!', 'китепкана']; wr('check_inputs/s9/office2.txt', '\n'.join(ro))
small = [w for w, h in D.roots if w in 'бак бой жол китеп көл ток тоо эшик'.split()]; wr('check_inputs/s9/eight.txt', '\n'.join(w + ('!' if H[w] else '') for w in small) + '\n')
T = TMP; meas = {}
def b(tag, roots, rules, cache, out): x = ref('build', '--roots', roots, '--rules', rules, '--cache', T + '/' + cache, '--out', T + '/' + out, '--stats', '--changes'); meas[tag] = x.stderr.strip(); return x.stdout
of = 'roots/office.txt'; ru = 'rules/nouns.rules'; C9 = '../check_inputs/s9/'
sh = lambda f: hashlib.sha256(open(T + '/' + f, 'rb').read()).hexdigest()
b('clean', of, ru, 'c0', 'a'); H9 = {'clean': sh('a')}
for k, (a, e) in {'loc': (of, C9 + 'loc.rules'), 'soft': (of, C9 + 'soft.rules'), 'tidy': (of, C9 + 'tidy.rules'), 'roots': (C9 + 'office2.txt', ru)}.items():
    subprocess.run(['rm', '-rf', T + '/c1']); subprocess.run(['cp', '-r', T + '/c0', T + '/c1']); subprocess.run(['cp', T + '/a', T + '/b']); ch = b(k, a, e, 'c1', 'b'); H9[k] = sh('b'); b('x', a, e, 'c9' + k, 'c'); assert sh('c') == H9[k]
    if k == 'roots': wr('truth/s9_changes.txt', ch)
for k, v in H9.items(): wr(f'truth/s9_sha_{k}.txt', v + '\n')
b('eight', C9 + 'eight.txt', ru, 'c8', 'e'); wr('truth/s9_eight.txt', open(T + '/e', encoding='utf-8').read()); print(meas)
# --- s10
wr('samples/games/bus.txt', 'тоо\nкитеп\nмектеп\nпияз\n.\n')
truth('s10_rhyme.txt', 'rhyme', 'тоок'); truth('s10_rhyme2.txt', 'rhyme', 'жүрөк')
import shutil; shutil.rmtree(TMP)
