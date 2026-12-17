"""Regenerates the generated samples, check inputs and all truth of talalang.  python3 -I gen/make.py   (from this folder, standard library)"""
import os, sys, random, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import talamodel as T
from fractions import Fraction as F
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def p(x): q = os.path.join(A, x); os.makedirs(os.path.dirname(q), exist_ok=True); return q
def w(x, s): open(p(x), 'w', encoding='utf-8', newline='').write(s)
HEADT = 'taal teental 4+4+4+4 marks X 2 0 3\n'
THEKA = 'dha dhin dhin dha | dha dhin dhin dha | dha tin tin na | na dhin dhin dha'
# ---- the test kit: very short clicks so that the beginning of every stroke can be found in the sound
TICK = '# every bol is a click of 6 ms, easy to find in a wave file\n' + ''.join(f'bol {b}\n  partial {f} 0.5 6\n' for b, f in zip('dha dhin na tin ta ti te ge ke ki ra kat tu dhe ধা ধিন না তিন তা তে গে কে'.split(), range(1500, 4000, 100)))
w('check_inputs/kits/tick.kit', TICK)
KIT = 'kit ../kits/tick.kit\n'
# ---- s1
w('check_inputs/s1/teental-tick.tala', HEADT + 'tempo 137.5\n' + KIT + 'play ' + THEKA + '\n')
w('check_inputs/s1/dadra.tala', 'taal dadra 3+3 marks X 0\ntempo 151\n' + KIT + 'play dha dhin na |\n   dha [tin na] -   # the last matra is empty\n')
w('check_inputs/s1/short-line.tala', HEADT + 'tempo 90\n' + KIT + 'play dha - [ti te ti] na ge\n')
w('check_inputs/s1/badbar.tala', 'taal rupak 3+2+2 marks 0 2 3\ntempo 110\n' + KIT + 'play tin tin na dhin | na | dhin na\n')
# ---- s2
w('check_inputs/s2/kaida-tick.tala', HEADT + 'tempo 88\n' + KIT + 'layer theka level 0.5: ' + THEKA + '\nlayer right level 0.8:\n   [dha dha] [ti te]*2 dha! - na? - ge | - tu na\nlayer five level 0.25: ge - - ke -\n')
w('check_inputs/s2/human.tala', HEADT + 'tempo 60\n' + KIT + 'human 8 seed 3\nlayer theka: dha - dhin - | na - - -\n')
w('check_inputs/s2/twice.tala', HEADT + 'tempo 60\n' + KIT + 'layer a: dha\nlayer a: na\n')
w('check_inputs/s2/twice-level.tala', HEADT + 'tempo 60\nkit ../kits/tone.kit\nlayer a level 0.5: dha - - -\n')
w('check_inputs/kits/tone.kit', 'bol dha\n  partial 1000 0.5 800\n')
# ---- s3
w('check_inputs/s3/all.tala', HEADT + 'tempo 100\n' + KIT + '''let a = {dha ti te}:2 (na tin)*2 [ge - [ti ra]]
let মুখ = ধা! [ধিন না] তে গে?
let b = rev(a) khali(dha dhin dhe ge na মুখ)
layer one level 0.7: a ge | double(a) b
layer two: tihai([dha ti] dha, 3/2) {মুখ ti}:3/2
layer three level 0.33: double(rev({dha - ge ti na}:4/3)*3) -*2 {[ti te] dha}:5/7
''')
bad = {  # name: (text after the 3 header lines, line, column)
 'unknown-bol': ('play dha dhin dah na\n', 4, 15), 'unknown-in-let': ('let a = dha ti\nlet b = a (na b)\nplay a b\n', 5, 15),
 'used-above': ('play dha mukhra\nlet mukhra = dha\n', 4, 10), 'never-closed': ('play dha (ti [te na\nlayer x: dha\n', 4, 14),
 'stray-close': ('layer r level 0.5: dha [ti te] na ) ge\n', 4, 35), 'wrong-close': ('layer r: {dha ti]:2\n', 4, 17),
 'empty': ('play dha [ ] na\n', 4, 10), 'star-zero': ('play [ti te]*0 na\n', 4, 14), 'star-word': ('play na*dha\n', 4, 9),
 'no-spread': ('layer r: dha {ti te na} ge\n', 4, 14), 'comma': ('play rev(dha ti, 2)\n', 4, 16), 'tihai-gap': ('layer t: na tihai(dha ti) na\n', 4, 13),
 'name-is-bol': ('let ge = dha\nplay ge\n', 4, 5), 'name-twice': ('let a = dha\nlet  a = na\nplay a\n', 5, 6),
 'bar-place': ('layer r: dha dhin na | ti\n', 4, 22), 'bar-inside': ('play dha dhin (dhin | dha)\n', 4, 21), 'first-word': ('play dha\nlayre x: na\n', 5, 1),
 'nothing': ('layer left level 0.5:   # later\nplay dha\n', 4, 1), 'bangla': ('let মুখড়া = ধা ধিন\nplay মুখড়া ধা ধিনা na\n', 5, 16),
 'second-line': ('layer r:\n   dha ti te\n   dha ta na [ta kha]\n', 6, 18), 'layer-twice': ('layer a: dha\nlayer  a: na\n', 5, 8)}
for n, (t, l, c) in bad.items():
    bd = 'bad-functions' if n in ('comma', 'tihai-gap') else 'bad'
    w(f'check_inputs/s3/{bd}/{n}.tala', HEADT + 'tempo 100\n' + KIT.replace('../', '../../') + t)
    try: T.load(p(f'check_inputs/s3/{bd}/{n}.tala')); raise SystemExit(f'{n}: accepted')
    except T.TalaError as e: (e.line, e.col) == (l, c) or sys.exit(f'{n}: {e}')
FN = ('comma', 'tihai-gap')
w('truth/s3_errors.csv', 'file,line,column\n' + ''.join(f'{n},{l},{c}\n' for n, (_, l, c) in sorted(bad.items()) if n not in FN))
w('truth/s3_errors_functions.csv', 'file,line,column\n' + ''.join(f'{n},{l},{c}\n' for n, (_, l, c) in sorted(bad.items()) if n in FN))
w('check_inputs/s3/plain.tala', HEADT + 'tempo 100\n' + KIT + '''let a = {dha ti te}:2 (na tin)*2 [ge - [ti ra]]
let মুখ = ধা! [ধিন না] তে গে?
layer one level 0.7: a ge | (a মুখ)*2
layer two: {মুখ ti}:3/2 -*3 (dha - [na na])*2
layer three level 0.33: {[ti te] dha}:5/7 {{ti te ti}:2 dha}:5/3
''')

# ---- s4
PADMA = 'layer theka level 0.5: ' + THEKA + '\nlayer three level 0.6: {ge ge ge}:16\nlayer seven level 0.5: {ti te ti te ti te na}:16\n'
w('check_inputs/s4/padma-tick.tala', HEADT + 'tempo 73\n' + KIT + PADMA)
w('check_inputs/s4/steps-tick.tala', HEADT + 'tempo 137.5 from cycle 201\ntempo 73\ntempo 91 from cycle 41\n' + KIT + PADMA)
w('check_inputs/s4/ring.tala', HEADT + 'tempo 66\nkit ../../samples/kits/tanpura.kit\nlayer strings: pa - - sa - - SA -\n')
# ---- s5
w('check_inputs/s5/sheet.tala', 'taal jhaptal 2+3+2+3 marks X 2 0 3\ntempo 84.5\n' + KIT + 'let m = {dha ti te}:2\nlayer theka: dha na | dhin dhin na | tin na | dhin dhin na\nlayer lead: m - [dha! - ti] [ti ra ki ta] | - dha [- na]\n')
# ---- s6: many drums, short clicks
def drums(n, seed, kit, minutes_tempo):
    r = random.Random(seed); out = HEADT + f'tempo {minutes_tempo}\n' + kit
    for k in range(n):
        ln = r.choice([16, 16, 32, 48, 64, 7, 5]); items = []; left = ln
        while left:
            x = r.random()
            if x < (.90 if n > 100 else .55): items.append('-'); left -= 1
            elif x < .97 or left < 2: items.append(r.choice(['ge', 'ke', 'dha', 'na', 'ta', 'tin']) + r.choice(['', '', '!', '?'])); left -= 1
            else: items.append('{' + ' '.join(r.choice(['ti', 'te', 'ra']) for _ in range(3)) + '}:2'); left -= 2
        if all(i == '-' for i in items): items[0] = 'ge'
        out += f'layer dhak{k + 1} level {r.choice(["0.04", "0.05", "0.06", "0.08"])}: ' + ' '.join(items) + '\n'
    return out
w('samples/pieces/pandal/dhunuchi.tala', '# 40 dhaks for the dhunuchi naach, each one a little different\n' + drums(40, 7, 'kit ../../kits/practice.kit\n', 132))
w('check_inputs/s6/three-hundred.tala', drums(300, 11, KIT, 132))
t = drums(300, 11, KIT, 132).split('\n'); w('check_inputs/s6/three-hundred-one.tala', '\n'.join(t[:3]) + '\n' + ''.join(x.replace('level ' + x.split()[3], 'level ' + ('1:' if k < 6 else '0:')) + '\n' for k, x in enumerate(t[3:]) if x))
# ---- s7
r = random.Random(2026); lean = {1: -2.5, 3: 11.0, 5: 0.02, 7: 9.5, 9: -6.0, 11: 14.0, 12: 3.35, 15: 8.0}
rows = ['matra,ms']
for c in range(24):
    for m in range(1, 17):
        rows.append(f'{m},{lean.get(m, 0) + r.gauss(0, 2.2):.1f}')
w('samples/riyaz/taps-2026-12-07.csv', '\n'.join(rows) + '\n')
w('check_inputs/s7/taps-small.csv', 'matra,ms\n2,1.0\n1,-3.0\n2,1.5\n1,-3.5\n16,0.1\n16,-0.1\n4,0.2\n4,0.1\n9,0.0\n9,0.1\n3,12\n')
w('check_inputs/s7/lean.tala', HEADT + 'tempo 88\n' + KIT + 'lean 3 +12ms\nlean 1 -7.5ms\nlean 11 +4ms\nlayer theka: ' + THEKA + '\nlayer right: [ti te]*4 dha - na?\n')
w('samples/pieces/kaida/kaida-feel.tala', open(p('samples/pieces/kaida/delhi-kaida.tala'), encoding='utf-8').read().replace('tempo 88\n', 'tempo 88\nhuman 8 seed 3\n').replace('# the first kaida', '# with feel: the first kaida'))
# ---- s8
def live(d, kit, files, script):
    for n, t in files.items(): w(f'{d}/{n}', t.replace('KIT\n', kit))
    w(f'{d}/edits.txt', script)
B = HEADT + 'tempo 120\nKIT\n'; TH = 'layer theka level 0.5: ' + THEKA + '\n'; SEV = 'layer seven level 0.4: ti - te na - te ti\n'
RT = 'layer right level 0.8: [dha ti] te dha - ta\n'
live('samples/live/adda', 'kit ../../kits/practice.kit\n', {'start.tala': B + TH + RT, 'v2.tala': B + TH + 'layer right level 0.8: [dha ti] te dha - [ta ta]\n', 'v3.tala': B + TH + 'layer right level 0.8: [dha ti te dha\n'}, '# when, which file\n0:10.5 v2.tala\n0:21 v3.tala\n')
live('check_inputs/s8/a', 'kit ../../kits/tick.kit\n', {
 'start.tala': B + TH + RT + SEV,
 'v2.tala': B + '# the theka is spelled another way now, it plays the same\nlet bharo = dha dhin dhin dha\n' + 'layer theka level 0.5: bharo*2 | dha tin tin na | na dhin dhin dha\n' + 'layer right level 0.8: [dha ti] te {dha ta ta}:2 ge\n' + SEV,
 'v3.tala': B + TH + 'layer right level 0.8: [dha ti] te dah\n' + SEV,
 'v4.tala': B + SEV + 'layer bell level 0.3: na - -\n' + TH,
 'v5.tala': B + SEV + 'layer bell level 0.6: na - -\n' + TH}, '# edits\n0:09.25 v2.tala\n\n0:17 v3.tala\n0:24 v4.tala   # exactly on sam\n0:33.5 v5.tala\n')
live('check_inputs/s8/lets', 'kit ../../kits/tick.kit\n', {
 'start.tala': B + 'let x = dha ti\nlet y = na na tin\n' + ''.join(f'layer l{k} level 0.2: {"x" if k % 10 == 0 else "y"} {"ge " * (k % 5 + 1)}\n' for k in range(1, 41)),
 'v2.tala': B + 'let x = dha te\nlet y = na na tin\n' + ''.join(f'layer l{k} level 0.2: {"x" if k % 10 == 0 else "y"} {"ge " * (k % 5 + 1)}\n' for k in range(1, 41))}, '0:03 v2.tala\n')
live('check_inputs/s8/seam', 'kit ../../../samples/kits/tanpura.kit\n', {
 'start.tala': B + 'layer strings level 0.8: pa - - sa - - SA\nlayer other level 0.5: sa - - - -\n',
 'v2.tala': B + '# only spelled another way\nlet low = - - SA\nlayer other level 0.50: sa (- -)*2\nlayer strings level 0.8: pa - - sa low\n'}, '0:02.5 v2.tala\n0:09 v2.tala\n')
# ---- s9: a file typed on somebody else's machine
clean = 'taal teental 4+4+4+4 marks X 2 0 3\ntempo 104\nkit KITPATH\nlet আড়া = ধা তে গে\nlet ঘোরা = {না তিন তা}:2 [ধিন না]\nlayer dayan level 0.7: আড়া - | ঘোরা না\nlayer bayan level 0.6: গে - - কে\n'
mess = clean.replace('ড়া =', 'ড়া =').replace('| ঘোরা না', '| ঘোরা না').replace('গে - - কে', 'গে - -\u200c কে').replace('layer dayan level 0.7: আড়া', 'layer dayan level 0.7: আড়\u200dা')
def messy(kit): 
    t = mess.replace('KITPATH', kit); a, b = '\u09a1\u09bc', '\u09dc'
    i = t.find(a) if a in t else t.find(b); t = t.replace(b, a); j = t.find(a); t = t[:j] + b + t[j + 2:]        # first time one character, later two
    t = t.replace('\u09cb', '\u09c7\u09be'); j = t.find('\u09c7\u09be'); t = t[:j] + '\u09cb' + t[j + 2:]
    return '\ufeff' + t.replace('\n', '\r\n')
BK = ''.join(f'bol {b}\n  partial {f} 0.30 {m}\n' for b, f, m in [('ধা', 220, 300), ('তে', 900, 40), ('গে', 120, 420), ('না', 554, 150), ('তিন', 277, 360), ('তা', 560, 120), ('ধিন', 180, 380), ('কে', 1400, 20)])
w('samples/from-dhaka/mahbub.kit', '\ufeff' + BK.replace('\n', '\r\n')); w('samples/from-dhaka/mahbub-jugalbandi.tala', messy('mahbub.kit'))
w('check_inputs/s9/mess.tala', messy('../kits/tick.kit')); w('check_inputs/s9/clean.tala', clean.replace('KITPATH', '../kits/tick.kit'))
P9 = HEADT + 'tempo 100\n' + KIT
w('check_inputs/s9/million.tala', P9 + 'play dha ti*1000000000 na\n'); w('check_inputs/s9/million2.tala', P9 + 'let a = [dha ti]*300\nlet b = a*100\nplay na b*2 dha\n')
w('check_inputs/s9/deep.tala', P9 + 'play dha ' + '(' * 70 + 'ti' + ')' * 70 + '\n'); w('check_inputs/s9/deeper.tala', P9 + 'play dha ' + '[' * 200000 + 'ti\n')
w('check_inputs/s9/deep-ok.tala', P9 + 'play dha ' + '(' * 60 + 'ti' + ')' * 60 + ' na -\n'); w('check_inputs/s9/edge.tala', P9 + 'let a = [dha ti]*250\nplay (a*2)*100\n')
w('check_inputs/s9/junk.tala', P9 + 'play dha \x00\x01 na\n')
# ---- s10
w('samples/pieces/saraswati/saraswati.tala', HEADT + 'tempo 108\nkit ../../kits/practice.kit\nkit ../../kits/tanpura.kit\nlet uthan = [dha ti] [dha ge] [ti na] [ke na]\nlayer theka level 0.5: ' + THEKA + '\nlayer right level 0.8: uthan | khali(uthan) | uthan | [ti ra ki ta]*3 dha!\nlayer tanpura level 0.35: pa - - - sa - - - sa - - - SA - - -\n')
w('check_inputs/s10/rupak.tala', 'taal rupak 3+2+2 marks 0 2 3\ntempo 100\n' + KIT + 'play tin tin na | dhin na | dhin na\n')
w('check_inputs/s10/stems.tala', HEADT + 'tempo 140\nkit ../../samples/kits/practice.kit\nlayer theka level 0.3: ' + THEKA + '\nlayer right level 0.4: [dha ti]*3 na!\nlayer three level 0.2: {tin tu ge}:16\n')

# ================================================================ truth
def st(name, f, c0, n, **k): w('truth/' + name, T.csv(T.strokes(T.load(p(f)), c0, n, **k)))
st('s1_teental.csv', 'samples/thekas/teental.tala', 1, 2); st('s1_teental_tick.csv', 'check_inputs/s1/teental-tick.tala', 1, 3); st('s1_dadra.csv', 'check_inputs/s1/dadra.tala', 1, 4)
st('s1_ektal.csv', 'samples/thekas/ektal.tala', 1, 1); st('s1_short.csv', 'check_inputs/s1/short-line.tala', 1, 2)
st('s2_kaida.csv', 'samples/pieces/kaida/delhi-kaida.tala', 1, 2); st('s2_tick.csv', 'check_inputs/s2/kaida-tick.tala', 1, 3); st('s2_only.csv', 'check_inputs/s2/kaida-tick.tala', 1, 2, only=['right', 'five']); st('s2_mute.csv', 'check_inputs/s2/kaida-tick.tala', 1, 2, mute=['right'])
P = T.load(p('check_inputs/s2/human.tala')); P.human = None; w('truth/s2_grid.csv', T.csv(T.strokes(P, 1, 2)))
st('s3_plain.csv', 'check_inputs/s3/plain.tala', 1, 3); st('s3_all.csv', 'check_inputs/s3/all.tala', 1, 3); st('s3_mukhra.csv', 'samples/pieces/language/mukhra.tala', 1, 2)
st('s4_padma_700.csv', 'check_inputs/s4/padma-tick.tala', 270, 2); st('s4_steps.csv', 'check_inputs/s4/steps-tick.tala', 480, 1)
def win(name, f, a, b):
    Q = T.load(p(f)); c = 1
    while T.cycle_start(Q, c + 1) < a: c += 1
    d = c
    while T.cycle_start(Q, d) < b: d += 1
    w('truth/' + name, T.csv(T.strokes(Q, c, d - c)))
win('s4_window.csv', 'check_inputs/s4/padma-tick.tala', 3540, 3600); win('s4_window_steps.csv', 'check_inputs/s4/steps-tick.tala', 3540, 3600)
Q = T.load(p('check_inputs/s4/steps-tick.tala')); w('truth/s4_where.txt', ''.join(T.where(Q, T.parse_time(t)) for t in ('0:00', '8:57.534', '41:13.250', '1:00:00')))
Q = T.load(p('check_inputs/s5/sheet.tala')); w('truth/s5_lead.txt', T.sheet(Q, 'lead', 1, 4, {})); w('truth/s5_theka.txt', T.sheet(Q, 'theka', 1, 3, {}))
names = dict(l.split('\t') for l in open(p('samples/docs/sheet/bangla.txt'), encoding='utf-8').read().splitlines()[1:])
Q = T.load(p('samples/thekas/ektal.tala')); w('truth/s5_ektal_bangla.txt', T.sheet(Q, 'play', 1, 2, names))
Q = T.load(p('samples/thekas/teental.tala')); w('truth/s5_teental.txt', T.sheet(Q, 'play', 1, 2, {}))
win('s6_one.csv', 'check_inputs/s6/three-hundred-one.tala', 1170, 1180)
w('truth/s6_one.csv', ''.join(l + '\n' for l in open(p('truth/s6_one.csv')).read().splitlines() if ',0.00,' not in l))
def ring(name, f, a, b, ms=6):
    Q = T.load(p(f)); c = 1
    while T.cycle_start(Q, c + 1) < a: c += 1
    d = c
    while T.cycle_start(Q, d) < b: d += 1
    rows = T.strokes(Q, c, d - c); lo, hi = a * 48000, b * 48000
    w('truth/' + name, f'{sum(lo <= r[5] < hi for r in rows)} {sum(lo - ms * 48 < r[5] < hi for r in rows)} {-(-(hi - lo) // 256)}\n')
ring('s6_whole_counts.txt', 'check_inputs/s6/three-hundred.tala', 0, 600); ring('s6_late_counts.txt', 'check_inputs/s6/three-hundred.tala', 3540, 3560)
st('s7_lean.csv', 'check_inputs/s7/lean.tala', 1, 3)
def leans(f):
    by = {}; o = ''
    for l in open(p(f)).read().splitlines()[1:]: m, x = l.split(','); by.setdefault(int(m), []).append(F(x))
    for m in sorted(by):
        x = sum(by[m]) / len(by[m]); q = T.math.floor(abs(x) * 10 + F(1, 2))
        if q: o += f'lean {m} {"-" if x < 0 else "+"}{q // 10}.{q % 10}ms\n'
    return o
w('truth/s7_taps.txt', leans('samples/riyaz/taps-2026-12-07.csv')); w('truth/s7_taps_small.txt', leans('check_inputs/s7/taps-small.csv'))
def lv(d, end, name):
    ed = [(T.parse_time(l.split()[0]), l.split()[0], p(f'{d}/' + l.split()[1]), l.split()[1]) for l in open(p(f'{d}/edits.txt')).read().splitlines() if l.split('#')[0].strip()]
    L = T.Live(p(f'{d}/start.tala'), ed); w(f'truth/{name}.csv', T.csv(L.strokes(F(end)))); w(f'truth/{name}.log', '\n'.join(L.log) + '\n')
lv('check_inputs/s8/a', 50, 's8_a'); lv('samples/live/adda', 30, 's8_adda'); lv('check_inputs/s8/lets', 8, 's8_lets')
st('s9_clean.csv', 'check_inputs/s9/clean.tala', 1, 3); st('s9_deep_ok.csv', 'check_inputs/s9/deep-ok.tala', 1, 1)
def th(f, phrase):
    Q = T.load(p(f)); R = T.Parser('phrase', phrase, Q); R.bars = []; pat = T.cat(R.seq('', 0))
    return ''.join(f'cycles {cy} start {T.fmt_m(s)} gap {T.fmt_w(g)} length {T.fmt_w(t)}\n' for cy, t, g, s in T.tihais(Q, pat))
w('truth/s10_teental.txt', th('samples/pieces/saraswati/saraswati.tala', '[dha ti] [dha ge] [ti na] dha')); w('truth/s10_rupak.txt', th('check_inputs/s10/rupak.tala', 'dha ti {na ge dha}:2 -'))

# the stroke lists that the sound is listened for (read by check_inputs/tools/wavtool.py)
for f in ['s1_dadra.csv', 's1_short.csv', 's1_teental_tick.csv', 's2_grid.csv', 's2_tick.csv', 's4_window.csv', 's4_window_steps.csv', 's6_one.csv', 's7_lean.csv']: w('check_inputs/heard/' + f, open(p('truth/' + f), encoding='utf-8').read())
