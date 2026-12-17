"""Makes stitchwise's check inputs and truth with the reference model.  python3 -I gen/make.py"""
import os, sys, re, io, shutil
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(H); sys.path.insert(0, H); sys.path.insert(0, A + '/check_inputs/tools'); sys.dont_write_bytecode = True
import knitmodel as K, knittool as T
p = lambda f: os.path.join(A, f)
def w(f, t, raw=False):
    os.makedirs(os.path.dirname(p(f)), exist_ok=True); open(p(f), 'wb').write(t if raw else t.encode())
for d in ('s1', 's3', 's4', 's5', 's6', 's7', 's8', 's9', 's10', 'lists', 'words'): shutil.rmtree(p('check_inputs/' + d), ignore_errors=True)
shutil.rmtree(p('truth'), ignore_errors=True)
ST = 'samples/stitches/taller.st'; S1 = open(p(ST)).read(); E2 = open(p('samples/docs/editions/edition2.txt')).read()
w('check_inputs/s9/taller.st', S1 + '\n' + E2); ST2 = 'check_inputs/s9/taller.st'
PT = 'samples/patterns/'; CI = 'check_inputs/'
def pat(f, st=ST, asof=10, size=None, sizes=None): K.AS_OF = asof; return K.Pattern(p(f), p(st), size, K.read_sizes(p(sizes))[size] if size else {})
def knit(name, *a, **k): t = K.worklist(pat(*a, **k)); w(f'check_inputs/lists/{name}.txt', t); w(f'truth/{name}.txt', t)
def hd(n, body, kind='round'): return f'pattern {n}\nworked {kind}\n' + body
# stitch dictionary as CSV for the checks' reader
d = K.load_stitches(p(ST)); w('check_inputs/words/edition1.csv', 'stitch,uses,makes,symbol,back,en,es\n' + ''.join(f'{n},{e["uses"]},{e["makes"]},{e["symbol"]},{e["back"]},{e["en"]},{e["es"]}\n' for n, e in d.items()))
# s1
w(CI + 's1/flat.punto', hd('Muestra', 'cast on 20\nrow: k2, [p2, [k, p] x2] x2, k to end   # inner brackets\n3 rows: p to end\nrow: [k2tog] x10\nrow: k1, [yo, k] to end\nbind off\n', 'flat'))
w(CI + 's1/short.punto', hd('Corto', 'cast on 30\n4 rows: k to end\nrow: k28\nbind off\n')); w(CI + 's1/long.punto', hd('Largo', 'cast on 30\n2 rows: k to end\nrow: [k4, k2tog] x5\nrow: [k2, p2] x7\nbind off\n')); w(CI + 's1/uneven.punto', hd('Desigual', 'cast on 31\n2 rows: p to end\nrow: [k2, p2] to end\n'))
w(CI + 's1/other.st', 'k uses=1 makes=1 symbol=. back=p en=knit es=derecho\np uses=1 makes=1 symbol=- back=k en=purl es=revés\nc2 uses=2 makes=2 symbol=X back=c2 en=cross_two es=cruzar_dos\nk2x uses=3 makes=2 symbol=% back=k2x en=odd_one es=raro\n')
w(CI + 's1/other.punto', hd('Cruces', 'cast on 24\nrow: [c2, k2, p] to last 4, c2, c2\nrow: c2 x3, k2x x2, k2, p10\n'.replace('to last 4, c2, c2', 'x4, c2 x2'))); 
for n, f, st in (('gorro', PT + 'first/gorro.punto', ST), ('chullo', PT + 'first/chullo.punto', ST), ('s1_flat', CI + 's1/flat.punto', ST), ('s1_other', CI + 's1/other.punto', CI + 's1/other.st')): knit(n, f, st)
def total(f, **k): P = pat(f, **k); return f'rows {len(P.rows)}, widest {max([P.cast] + [r[3] for r in P.rows])}, stitches {sum(len(r[4]) for r in P.rows)}\n'
w('truth/s1_total.txt', total(PT + 'first/gorro.punto')); w('truth/s1_total_chullo.txt', total(PT + 'first/chullo.punto'))
# s2
w('truth/s2_chullo.txt', K.chart(pat(PT + 'first/chullo.punto'), 1, 99)); w('truth/s2_gorro.txt', K.chart(pat(PT + 'first/gorro.punto'), 19, 52))
w(CI + 's2/growing.punto', hd('Crece', 'cast on 4\nrow: [yo, k] to end\nrow: k to end\nrow: [k, p, yo] to end\nrow: [k2tog] to end\nrow: [kdd, k] x1, k2\n')); w('truth/s2_growing.txt', K.chart(pat(CI + 's2/growing.punto'), 1, 99))
w(CI + 's2/course.punto', hd('Sabado', 'pad p\ncast on 22\n2 rows: [k2, p2] x5\nrow: k to end\nrow: [k2tog, k] x6\nbind off\n')); knit('s2_course', CI + 's2/course.punto', asof=2)
# s3
w(CI + 's3/words.punto', hd('Palabras', '''let par = k2tog, yo
let zig = par x2, k1
let zag = [p, zig] x2, p2
cast on 51
3 times {
  row: zag, zag, zag, k x9
  2 times {
    row: zig to last 1, p
    2 rows: k to last 11, [p, k] to last 1, yo, k2tog x0
  }
  row: p to end
}
bind off
'''.replace(', yo, k2tog x0', ', k')))
w(CI + 's3/shadow.st', S1 + 'ko uses=2 makes=2 symbol=K back=ko en=ko es=ko\n'); w(CI + 's3/shadow.punto', hd('Nombres', 'let k20 = k2tog, yo\nlet k2t = p3\nlet ya = k20 x2, k2t, ko\ncast on 30\nrow: ya to last 3, k3\nrow: k20, k2, k15, ko4, k2t\nrow: k2tog3, ko x3, k20, k to end\n'))
for n, f, st in (('s3_words', CI + 's3/words.punto', ST), ('s3_shadow', CI + 's3/shadow.punto', CI + 's3/shadow.st'), ('onda', PT + 'motifs/chullo-onda.punto', ST)): knit(n, f, st)
w(CI + 's3/motivos.punto', open(p(PT + 'motifs/motivos.punto')).read()); w(CI + 's3/uses.punto', hd('Prestado', 'use onda from motivos.punto\nuse rombo from motivos.punto\nuse trenza from motivos.punto\nlet hueco = p2\ncast on 60\n4 rows: [onda, trenza, k2] x3, rombo, hueco\n'.replace('rombo, hueco', 'rombo, hueco, k1')))
M = dict(unknown='cast on 12\nrow: k2, kn3, p to end\n', comma='cast on 12\nrow: k2, p2 k2, p to end\n', bracket='cast on 12\nrow: k2, [p2, [k1, p1] x2, k to end\n', zero='cast on 12\nrow: k2, [p2] x0, k to end\n', taken='let onda = k2, p2\n  let onda = p2\ncast on 12\n', stitchname='let yo = k2, p2\ncast on 12\n',
 closing='cast on 12\nrow: k to end\n}\n', open='cast on 12\n2 times {\n  row: k to end\n  2 times {\n  row: p to end\n}\n', toomany='cast on 12\nrow: k to end\nrow: k4, [p2, k2tog] x3, k\n', inname='let onda = k1, yo, k2tog, k\ncast on 14\nrow: k to end\n  row: p1, onda, onda, p1, onda, k\n',
 third='cast on 30\n4 times {\n  row: [k1, p1] to end\n  row: k2tog x7, k to end\n}\n', toend='cast on 31\nrow: k1, [k2, p2] to last 3, k3\n', tolast='cast on 9\nrow: k7, [p] to last 3, k3\n', left='cast on 12\n2 rows: k to end\n   row: k4, p4\n', word='cast on 12\nrows: k to end\nthen: k\n'.replace('rows: k to end\nthen: k', 'row: k to end\nrepeat all that'), nocast='# nothing\n  row: k3\n', shrinking='cast on 16\n5 times {\n  row: [k2tog] to end\n}\n')
tab = ['name,line,column,row']
for n, b in sorted(M.items()):
    f = f'check_inputs/s3/bad/{n}.punto'; w(f, hd(n, b))
    try: pat(f); print('accepted?', n)
    except K.KnitError as e: tab.append(f'{n},{e.line},{e.col},{e.row or ""}'); EX = str(e)
w('truth/s3_mistakes.csv', '\n'.join(tab) + '\n')
knit('s3_uses', CI + 's3/uses.punto')
# s4: office files
for n, b in (('gorro', hd('Gorro liso', 'cast on 80\n10 rows: [k2, p2] to end\n20 rows: k to end\nrow: [k6, k2tog] to end\nbind off')), ('bufanda', hd('Bufanda', '\tcast on 25\n10 times {\n\trow:\tk3, [p, k] to last 2, p2\n\trow:\tp2, k to end\n}\nbind off\n', 'flat'))): w(f'samples/patterns/office/{n}.punto', '﻿' + b.replace('\n', '\r\n'))
w('samples/patterns/office/guantes.punto', hd('Guantes', 'cast on 40  \n3 times {  \n  row: [k, p] to end\t\n  row: k to end\n} \nbind off\n').replace('\n', '\r\n')); w('samples/patterns/office/vincha.punto', '﻿' + hd('Vincha', 'cast on 18\n\n6 rows: [k, p2] to end\n\nbind off\n'))
w(CI + 's4/wrong.punto', '﻿' + hd('Mal', 'cast on 20\n\trow:\tk4, [p, k] x3, kk2\n').replace('\n', '\r\n')); w(CI + 's4/first.punto', '﻿costura\r\ncast on 3\r\n')
for n in ('gorro', 'bufanda', 'guantes', 'vincha'): knit('office_' + n, f'samples/patterns/office/{n}.punto')
knit('scarf', PT + 'scarf/bufanda.punto'); w('truth/s4_scarf_chart.txt', K.chart(pat(PT + 'scarf/bufanda.punto'), 1, 99))
w(CI + 's4/lean.punto', hd('Inclinado', 'cast on 24\nrow: [ssk, k2, yo, p2] x4\nrow: p2tog, yo, ssp, yo, pfb, p8, pdd, yo, yo, k8\nrow: kdd, yo, kfb, k to end\nrow: k3, k2tog, yo, ssk, yo, pfb, p to end\n', 'flat')); w('truth/s4_lean_chart.txt', K.chart(pat(CI + 's4/lean.punto'), 1, 99)); knit('s4_lean', CI + 's4/lean.punto')
# s5
Z = PT + 'sizes/tallas.csv'; C = PT + 'sizes/chullo-tallas.punto'
def allsizes(name, f, z):
    t = ''
    for n in K.read_sizes(p(z)): t += f'== {n}\n' + K.worklist(pat(f, size=n, sizes=z))
    w(f'truth/{name}.txt', t)
allsizes('s5_chullo', C, Z)
w(CI + 's5/measures.csv', 'size;chest;sleeve;edge\r\nA;49,5;10,0;1,5\r\nB;50;12,5;2\r\nC;77,3;31,1;3,7\r\nD;3;2;0,4\r\nE;104,5;43,3;5\r\nF;20;37,3;3\r\n')
w(CI + 's5/vest.punto', hd('Chaleco', '''gauge 22 stitches 30 rows
cast on fit(chest, 4, 2)
fitrows(edge, 2) rows: [k2, p2] to last 2, k2
fitrows(sleeve / 2, 10, 3) rows: p to end
fitrows(sleeve / 3 - 0.1, 2) rows: [k, p] to end
row: k1, dec (stitches / 2 - 2) evenly
row: dec 1 evenly
row: k to last 2, p2
bind off
''', 'flat')); allsizes('s5_vest', CI + 's5/vest.punto', CI + 's5/measures.csv')
w(CI + 's5/even.punto', hd('Parejo', 'cast on 101\nrow: dec 7 evenly\nrow: p3, dec 13 evenly\nrow: [k, p] to last 46, dec (stitches / 3 - 9) evenly\nbind off\n'.replace('to last 46', 'x10').replace('stitches / 3 - 9', '2 * (3 + 4)')))
knit('s5_even', CI + 's5/even.punto')
w(CI + 's5/half.punto', hd('Mitad', 'cast on 24\nrow: k to end\n  (stitches / 10) rows: k to end\n')); w(CI + 's5/toomany.punto', hd('Demasiado', 'cast on 20\nrow: k3, dec 9 evenly\n'))
def sizes(f, z): return ''.join(f'{n}: cast on {P.cast}, {len(P.rows)} rows, widest {max([P.cast] + [r[3] for r in P.rows])}, at the end {P.end}\n' for n in K.read_sizes(p(z)) for P in [pat(f, size=n, sizes=z)])
w('truth/s5_sizes.txt', sizes(C, Z)); w('truth/s5_vest_sizes.txt', sizes(CI + 's5/vest.punto', CI + 's5/measures.csv'))
# s6
def gone(name, f, **k):
    try: pat(f, **k); print('accepted?', f)
    except K.KnitError as e: w(f'truth/{name}.txt', '\n'.join(['%d:%d' % (e.line, e.col)] + e.args[0].split('\n')[1:]) + '\n')
w(CI + 's6/loops.punto', hd('Vueltas', 'cast on 10\n  pad p\n2 times {\n  row: k8\n  row: [k2tog, k] x3\n  row: k to end\n}\nbind off\n', 'flat')); w(CI + 's6/never.punto', hd('Nunca', 'pad k\ncast on 10\n3 rows: k to end\nbind off\n'))
w(CI + 's6/sized.punto', hd('Con tallas', 'pad k\ncast on fit(head - 4, 4)\n2 rows: [k2, p2] to end\nrow: [k6, p3] x7\nrow: k to end\nbind off\n'))
for n, f in (('s6_sorata', PT + 'hats/sorata.punto'), ('s6_curso', PT + 'hats/curso.punto'), ('s6_loops', CI + 's6/loops.punto'), ('s6_never', CI + 's6/never.punto')): gone(n, f)
gone('s6_sized_S', CI + 's6/sized.punto', size='S', sizes=Z)
w('check_inputs/s6/sorata-fixed.punto', hd('Chullo Sorata', 'cast on 96\n20 rows: [k2, p2] to end\n8 rows: k to end\nrow: [k6, k2tog] to end\nrow: [k5, k2tog] to end\nrow: [k4, k2tog] x12\nbind off\n')); knit('s6_fixed', CI + 's6/sorata-fixed.punto')
# s7: leaflets by other hands
def hand(name, f, lang, style):
    P = pat(f, asof=7); t = K.leaflet(P, lang)
    if style == 'flat':      # no brackets at all
        K.short, keep = (lambda o: (K.runs(o), 1)), K.short; t = K.leaflet(P, lang); K.short = keep
    w(f'check_inputs/s7/{name}.txt', t); return t
hand('gorro_es', PT + 'first/gorro.punto', 'es', ''); hand('scarf_en', PT + 'scarf/bufanda.punto', 'en', 'flat'); hand('lean_es', CI + 's4/lean.punto', 'es', 'flat')
w(CI + 's7/nested_en.txt', 'Cast on 26 stitches.\nRow 1 (right side): [knit, [purl, knit 2] 3 times, knit 2 together, yarn over, knit] 2 times. 26 stitches.\nRow 2 (right side): knit 2 together, [[knit, purl] 2 times, knit 2] 4 times. 25 stitches.\nBind off all stitches.\n')
t = open(p(CI + 's7/nested_en.txt')).read(); w('truth/s7_nested.txt', T.worklist(T.leaflet(t, d)))
t = K.leaflet(pat(C, asof=7, size='M', sizes=Z), 'es'); L = t.splitlines()
i = next(i for i, l in enumerate(L) if l.startswith('Vuelta 52')); w(CI + 's7/m_ok.txt', t); L2 = L[:]; L2[i] = re.sub(r'\[(\w+), ', r'[2 \1, ', L2[i]); w(CI + 's7/m_row.txt', '\n'.join(L2) + '\n'); L3 = L[:]; L3[0] = 'Montar 120 puntos.'; w(CI + 's7/m_cast.txt', '\n'.join(L3) + '\n'); L4 = L[:]; L4[20] = re.sub(r'\d+ puntos\.$', '107 puntos.', L4[20]); w(CI + 's7/m_count.txt', '\n'.join(L4) + '\n'); w(CI + 's7/m_off.txt', '\n'.join(L[:-1]) + '\n')
print('touched', L2[i][:80], '|', L4[20][:80])
for z in ('S', 'XXL'): P = pat(C, size=z, sizes=Z); w(f'check_inputs/lists/chullo_{z}.txt', K.worklist(P))
w(f'check_inputs/lists/chullo_M.txt', K.worklist(pat(C, size='M', sizes=Z)))
# s8
w(CI + 's8/yoke.punto', hd('Canesú', 'cast on 80\n30 rows: k to end\n6 times {\n  row: [k3, p1, [yo, k2tog] x3, k2, [k, p] x2] to end\n  row: k to end\n  3 rows: [p, k] to end\n}\n2 rows: p to end\n30 rows: k to end\nbind off\n'))
w(CI + 's8/stripes.punto', hd('Franjas', 'cast on 60\n25 times {\n  2 rows: k to end\n  row: p to end\n  row: [k, p] to end\n  row: [p, k] to end\n  row: k to end\n}\nbind off\n', 'flat'))
for n, f in (('manta', 'samples/docs/short/manta.punto'), ('yoke', CI + 's8/yoke.punto'), ('stripes', CI + 's8/stripes.punto')): knit(n, f)
w(CI + 's8/hand_es.txt', 'Montar 12 puntos.\nVuelta 1 (derecho): [derecho, revés] 6 veces. 12 puntos.\nVueltas 2 a 4: igual.\nVuelta 5 (derecho): 12 derecho. 12 puntos.\nVuelta 6 (derecho): [lazada, dos juntos al derecho] 6 veces. 12 puntos.\nVueltas 7 a 12: repetir vueltas 5 a 6.\nVueltas 13 a 15: igual.\nVueltas 16 a 23: repetir vueltas 12 a 15.\nCerrar todos los puntos.\n')
w('truth/s8_hand.txt', T.worklist(T.leaflet(open(p(CI + 's8/hand_es.txt')).read(), d)))
for n, f in (('manta', 'samples/docs/short/manta.punto'), ('gorro', PT + 'first/gorro.punto'), ('onda', PT + 'motifs/chullo-onda.punto'), ('yoke', CI + 's8/yoke.punto'), ('stripes', CI + 's8/stripes.punto')): print(n, [len(K.leaflet(pat(f, asof=a), l)) for a in (7, 10) for l in ('en', 'es')])
t = K.leaflet(pat('samples/docs/short/manta.punto'), 'es'); w(CI + 's8/manta_ok.txt', t); w(CI + 's8/manta_wrong.txt', re.sub(r'Vueltas 13 a (\d+)', lambda m: f'Vueltas 13 a {int(m[1]) - 4}', t))
# s9
E = PT + 'editions/'
for n in ('raglan', 'manga'): knit('s9_' + n, E + n + '.punto', ST2)
w(CI + 's9/old-cable.punto', hd('Trenza vieja', 'let c6 = k3, p3\nlet c62 = c6, inc, kfb\ncast on 56\nrow: c6 x8, k8\nrow: c62 x8\nrow: c6 to last 2, inc, k2\n'.replace('c6 to last 2, inc, k2', 'k to end'))); knit('s9_cable', CI + 's9/old-cable.punto', ST2)
w(CI + 's9/hojas.punto', open(p(E + 'hojas.punto')).read()); w(CI + 's9/nuevos.punto', 'stitches 2\nlet corona = inc, c6, ssk\n')
w(CI + 's9/back.punto', hd('Mezcla', 'stitches 1\nuse corona from nuevos.punto\nuse boton from hojas.punto\ncast on 45\nrow: corona x5\nrow: kfb x2, boton, inc, k to last 9, corona\nrow: inc, k to end\nbind off\n')); knit('s9_back', CI + 's9/back.punto', ST2)
w(CI + 's9/third.st', S1 + '\n' + E2 + '\nedition 3\ninc uses=1 makes=3 symbol=# back=inc en=double_increase es=aumento_doble\nkfb uses=1 makes=2 symbol=Y back=kfb en=bar es=barra\n'); knit('s9_third', E + 'manga.punto', CI + 's9/third.st')
w(CI + 's9/gone.punto', hd('Nuevo', 'stitches 2\ncast on 10\nrow: k to end\nrow: kfb, k to end\n'))
def changes(f, st):
    P = pat(f, st); new = K.load_stitches(p(st), 10**6); s = {x[0].split('@')[0]: x[1] for r in P.rows for x in r[4]}; g = lambda e: f'uses {e["uses"]} makes {e["makes"]}'
    return ''.join(f'{n}: {g(e)} -> ' + (g(new[n]) if n in new else 'gone') + '\n' for n, e in sorted(s.items()) if n not in new or (e['uses'], e['makes']) != (new[n]['uses'], new[n]['makes']))
w('truth/s9_changes.txt', changes(E + 'raglan.punto', ST2)); print(changes(E + 'raglan.punto', ST2), changes(PT + 'first/chullo.punto', ST2) == '')
# s10
G = PT + 'aguayo/'; knit('llamas', G + 'chullo-llamas.punto', ST2); P = pat(G + 'chullo-llamas.punto', ST2); w('truth/s10_llamas_chart.txt', K.chart(P, 8, 25)); w('truth/s10_floats.txt', K.floats(P, 5)); w('truth/s10_floats3.txt', K.floats(P, 3))
w(CI + 's10/bird.txt', 'AACCCCCA\nABCCCCCA\nABBBACCC\nAAAAAAAB\nCCCCCCCC\n'); w(CI + 's10/bird.punto', hd('Pájaro', 'cast on 24\nrow: k to end\ncolours bird.txt\nrow: p to end\nbind off\n', 'flat')); knit('s10_bird', CI + 's10/bird.punto'); P = pat(CI + 's10/bird.punto'); w('truth/s10_bird_chart.txt', K.chart(P, 1, 99)); w('truth/s10_bird_floats.txt', K.floats(P, 4))
w(CI + 's10/narrow.punto', hd('Angosto', 'cast on 30\nrow: k to end\n  colours bird.txt\n'))
L = K.leaflet(pat(PT + 'first/gorro.punto'), 'es', True).splitlines(); w('truth/s10_next.txt', '\n'.join(f'{L[i]}\n{len(L) - i - 1} to go' for i in (0, 1, 2, 1, 2, 3)) + '\n')
L = K.leaflet(pat(C, size='BEBE', sizes=Z), 'en', True).splitlines(); w('truth/s10_next_end.txt', f'{L[-1]}\n0 to go\nfinished\n')
