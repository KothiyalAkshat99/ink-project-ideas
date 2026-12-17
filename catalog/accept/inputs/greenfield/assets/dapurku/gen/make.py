#!/usr/bin/env python3
"""dapurku data. `python3 -I gen/make.py [ROOT]` rewrites samples/ (not docs, notes) and check_inputs/ (not tools/). Seeded, standard library only."""
import json, os, random, shutil, sys
from datetime import date, timedelta
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import ref


def put(p, t):
    p = os.path.join(ROOT, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)


def j(l): return '\n'.join(l) + '\n'


# name, unit, days, pieces per purchase, price, stall, sold by
T = [l.split() for l in '''kangkung ikat 2 2 5000 sayur 1
bayam ikat 2 2 4000 sayur 1
tauge ons 2 3 2000 sayur 1
tomat buah 6 6 1500 sayur 1
cabai ons 7 2 6000 sayur 1/2
bawang-merah kg 30 1 40000 sayur 1/4
bawang-putih kg 60 1/2 38000 sayur 1/4
serai batang 10 4 1000 sayur 1
daun-ubi ikat 3 2 4000 sayur 1
labu-siam buah 8 3 3000 sayur 1
terong buah 5 4 2500 sayur 1
pare buah 4 2 5000 sayur 1
petai papan 5 2 8000 sayur 1
pepaya buah 4 1 12000 sayur 1
tahu buah 3 8 1000 tahu-tempe 2
tempe papan 4 2 6000 tahu-tempe 1
ayam ekor 2 1 60000 ayam 1/2
telur butir 14 10 2500 ayam 1
ikan-mas ekor 1 2 25000 ikan 1
udang ons 1 4 9000 ikan 1
teri ons 60 2 12000 ikan 1/2
sapi kg 2 1/2 130000 daging 1/4
santan liter 2 1 18000 kering 1/2
beras kg 365 5 14000 kering 1
mie bungkus 180 5 4000 kering 1
gula kg 365 1 16000 kering 1/2
terasi bungkus 200 1 5000 kering 1
kemiri ons 120 1 7000 kering 1/2'''.split('\n')]
I = {t[0]: t for t in T}
SAT = '''# what my hand and my spoon hold. Weighed, on a Sunday.
bawang-merah: 1 siung = 8 g
bawang-merah: 1 genggam = 5 siung
bawang-putih: 1 siung = 5 g
bawang-putih: 1 bonggol = 10 siung
kangkung: 1 ikat = 3 genggam
bayam: 1 ikat = 4 genggam
tauge: 1 genggam = 45 g
cabai: 1 buah = 9 g
beras: 1 gelas = 240 g
gula: 1 sdm = 12 g
teri: 1 sdm = 7 g
teri: 1 genggam = 4 sdm
terasi: 1 bungkus = 12 sdt
kemiri: 1 butir = 4 g
santan: 1 bungkus = 65 ml
ayam: 1 ekor = 8 potong
tempe: 1 papan = 12 iris
'''
REC = {'tumis-kangkung': 'untuk 5 cepat|kangkung 2 ikat|bawang-merah 5 siung|bawang-putih 3 siung|cabai 4 buah|terasi 1/2 sdt', 'telur-balado': 'untuk 5|telur 5 butir|cabai 1 ons|bawang-merah 2 genggam|tomat 2 buah',
 'sayur-bening': 'untuk 4 cepat|bayam 2 ikat|bawang-merah 3 siung|gula 1 sdt', 'soto-ayam': 'untuk 6|ayam 1 ekor|tauge 2 genggam|serai 2 batang|bawang-putih 1 bonggol|kemiri 5 butir', 'tahu-telur': 'untuk 4 cepat|tahu 4 buah|telur 3 butir|tauge 1 ons|cabai 3 buah',
 'arsik': 'untuk 6|ikan-mas 2 ekor|serai 3 batang|bawang-merah 1 ons|cabai 1 ons|kemiri 8 butir', 'gulai-daun-ubi': 'untuk 5|daun-ubi 2 ikat|santan 1/2 liter|teri 1 genggam|cabai 5 buah', 'pare-teri': 'untuk 3 cepat|pare 2 buah|teri 3 sdm|bawang-putih 4 siung',
 'orek-tempe': 'untuk 5 cepat|tempe 1 papan|cabai 5 buah|gula 2 sdm|bawang-merah 4 siung', 'udang-petai': 'untuk 4|udang 4 ons|petai 2 papan|cabai 1 ons|tomat 1 buah', 'rendang': 'untuk 8|sapi 1 kg|santan 2 liter|cabai 2 ons|serai 3 batang|bawang-merah 2 ons', 'mie-tek-tek': 'untuk 4 cepat|mie 3 bungkus|telur 2 butir|tomat 1 buah|bawang-putih 2 siung',
 'nasi-goreng': 'untuk 5 cepat|beras 2 gelas|telur 3 butir|bawang-merah 1 genggam|terasi 1 sdt', 'lodeh': 'untuk 6|labu-siam 2 buah|terong 2 buah|santan 1 liter|tempe 6 iris', 'terong-balado': 'untuk 4 cepat|terong 3 buah|cabai 1 ons|tomat 2 buah', 'kolak-pepaya': 'untuk 5|pepaya 1 buah|santan 1/2 liter|gula 5 sdm',
 'tahu-isi': 'untuk 5 cepat|tahu 6 buah|tauge 1 ons|bawang-putih 2 siung', 'bening-labu': 'untuk 4 cepat|labu-siam 1 buah|bawang-merah 4 siung', 'telur-dadar': 'untuk 5 cepat|telur 5 butir|bawang-merah 3 siung', 'urap': 'untuk 6|bayam 2 ikat|tauge 1 ons|kemiri 3 butir'}


def home_only(text, R=None):
    """the same recipe in the units of bahan.txt (check kitchens of sessions without satuan.txt)"""
    return text


def bahan(names): return j(['# what | counted in | lasts'] + [f'{n} | {I[n][1]} | tahan {I[n][2]} hari' for n in names])


def fr(x): return ref.frac(F(x))


def rnd_log(R, names, start, days, n, units=None, dirty=.12):
    """a believable log: buys, uses, throws; some uses exceed what is there"""
    have = {x: F(0) for x in names}; o = []
    for k in range(n):
        d = start + timedelta(R.randint(0, days)); x = R.choice(names); q = R.random(); u = I[x][1]
        big = R.choice([1, 1, 2, 3]) * F(I[x][3]); pick = lambda: (big, u)
        small = big * F(R.randint(1, 5), R.choice([3, 4, 5, 6]))
        if q < .42: o.append((d, f'beli {x} {fr(big)} {u}'))
        elif q < .92:
            if units and units.get(x): v, per = R.choice(units[x]); o.append((d, f'pakai {x} {fr(F(max(1, round(small * per * 2)), 2))} {v}'))
            else: o.append((d, f'pakai {x} {fr(small)} {u}'))
        else: o.append((d, f'buang {x} {fr(min(small, big))} {u}'))
    if R.random() < 2: R.shuffle(o)
    return [f'{d} {l}' for d, l in sorted(o, key=lambda z: (z[0].isocalendar()[1], R.random()))]


def dishes(R, names, n, quick=0):
    o = {}; A = 'tumis pepes gulai sambal sayur oseng sop asam pindang kari semur acar'.split()
    while len(o) < n:
        c = R.sample(names, R.choice([2, 3, 3, 4])); nm = f'{R.choice(A)}-{c[0]}'
        if nm in o: continue
        o[nm] = [f'untuk 5' + (' cepat' if R.random() < quick else '')] + [f'{x} {fr(F(I[x][3]) * F(R.randint(1, 4), 4))} {I[x][1]}' for x in c]
    return o


def kitchen(p, names, log, rec={}, extra={}):
    put(p + '/bahan.txt', bahan(names)); put(p + '/catatan.txt', j(log))
    for k, v in rec.items(): put(f'{p}/resep/{k}.txt', j(v if isinstance(v, list) else v.split('|')))
    for k, v in extra.items(): put(f'{p}/{k}', v)


def main():
    for d in ['samples/' + x for x in 'rumah kotor dari-ucok dasar butet'.split()] + ['check_inputs/' + x for x in 's1 s2 s3 s4 s5 s6 s7 s8 s9 s10'.split()]: shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    ALL = [t[0] for t in T]; D = date(2026, 12, 14)
    LOG = '''# since Monday. standing.
2026-12-13 beli beras 5 kg
2026-12-13 beli kangkung 3 ikat
2026-12-13 beli tahu 8 buah
2026-12-13 beli pepaya 1 buah
2026-12-13 beli telur 10 butir
2026-12-13 beli bawang-merah 1/2 kg
2026-12-13 beli bawang-putih 1/4 kg
2026-12-13 beli cabai 2 ons
2026-12-13 beli gula 1 kg
2026-12-13 beli terasi 1 bungkus
2026-12-13 beli teri 1 ons
2026-12-13 beli kemiri 1 ons
2026-12-14 pakai kangkung 1 1/2 ikat
2026-12-14 pakai telur 3 butir
2026-12-14 pakai beras 1/2 kg
2026-12-15 pakai beras 0,5 kg
2026-12-15 beli tomat 4 buah
2026-12-15 beli mie 5 bungkus
2026-12-15 pakai tahu 4 buah
2026-12-16 beli kangkung 2 ikat
2026-12-16 beli tempe 2 papan
2026-12-16 beli serai 3 batang
2026-12-16 beli santan 1 liter
2026-12-16 buang tahu 2 buah
# did I throw away the kangkung from Sunday? yes. half.
2026-12-16 buang kangkung 1/2 ikat
2026-12-16 pakai beras 1/2 kg
2026-12-15 pakai telur 2 butir
'''
    put('samples/rumah/bahan.txt', bahan(ALL)); put('samples/rumah/catatan.txt', LOG); put('samples/rumah/satuan.txt', SAT)
    for k, v in REC.items(): put(f'samples/rumah/resep/{k}.txt', j(v.split('|')))
    lap = j(['# what | stall | smallest they sell'] + [f'{t[0]} | {t[5]} | {t[6]} {t[1]}' for t in sorted(T, key=lambda t: ['sayur', 'tahu-tempe', 'ayam', 'ikan', 'daging', 'kering'].index(t[5])) if t[0] != 'pepaya']); har = j([f'{t[0]} {t[4]} {t[1]}' for t in T])
    put('samples/rumah/lapak.txt', lap); put('samples/rumah/harga.txt', har); put('samples/rumah/minggu.txt', 'jumat libur\n')
    atu = '''# never
alergi dimas udang
terasi berisi udang
sambal-jadi berisi terasi
puasa 2027-02-08 sampai 2027-03-09
tamu 2027-02-13 pak-wayan tidak sapi
tamu 2027-02-14 ci-lien tidak ayam sapi ikan-mas udang teri telur
'''
    put('samples/rumah/aturan.txt', atu)
    R = random.Random(4301)
    # s1
    for k in (1, 2): kitchen(f'check_inputs/s1/k{k}', R.sample(ALL, 14), []); nm = [l.split(' | ')[0] for l in open(os.path.join(ROOT, f'check_inputs/s1/k{k}/bahan.txt')) if '|' in l and '#' not in l]; put(f'check_inputs/s1/k{k}/catatan.txt', j(rnd_log(R, nm, D, 16, 60 + 80 * k)))
    S = ['kangkung', 'telur', 'beras', 'tomat']
    for n, bad in (('unit', '2026-12-15 pakai kangkung 200 g'), ('unknown', '2026-12-15 beli kangkun 2 ikat'), ('point', '2026-12-15 beli beras 2.5 kg')): kitchen(f'check_inputs/s1/{n}', S, ['2026-12-14 beli kangkung 2 ikat', '', '# hm', bad, '2026-12-16 beli telur 4 butir'])
    kitchen('check_inputs/s1/small', S, ['2026-12-14 beli kangkung 2 ikat', '2026-12-16 beli kangkung 1 ikat', '2026-12-14 beli tomat 5 buah', '2026-12-17 buang kangkung 1 ikat', '2026-12-20 buang tomat 1/3 buah', '2027-01-02 buang tomat 1 buah'])
    # s2: units of bahan.txt only, two recipes that cannot be counted
    nm = R.sample(ALL, 18); rc = dishes(R, nm, 22); bad = sorted(rc)[4]; rc[bad].append(f'{nm[0]} 3 jumput'); bad = sorted(rc)[11]; rc[bad].append('garam 1 sdt')
    buys = [f'2026-12-{R.randint(13, 16)} beli {x} {fr(F(I[x][3]) * R.choice([1, 2]))} {I[x][1]}' for x in nm if R.random() < .85]
    kitchen('check_inputs/s2/k', nm, buys, rc)
    w = sorted(rc); stars = [f'2026-12-16 nilai {R.choice(w)} {R.choice([1, 1, 2, 3, 4, 5, 5])} oleh {R.choice(["dimas", "rina", "ucok", "opung"])}' for _ in range(60)]
    kitchen('check_inputs/s2/stars', nm, buys + stars, rc)
    # s3
    U = {'kangkung': [('genggam', 3)], 'bayam': [('genggam', 4)], 'tauge': [('genggam', F(100, 45)), ('g', 100)], 'cabai': [('buah', F(100, 9)), ('g', 100)], 'bawang-merah': [('siung', 125), ('genggam', 25), ('ons', 10)], 'bawang-putih': [('siung', 200), ('bonggol', 20)], 'beras': [('gelas', F(1000, 240)), ('ons', 10)], 'gula': [('sdm', F(1000, 12)), ('sdt', 250)], 'teri': [('sdm', F(100, 7)), ('genggam', F(100, 28))], 'terasi': [('sdt', 12), ('sdm', 4)], 'kemiri': [('butir', 25)], 'santan': [('gelas', 4), ('bungkus', F(1000, 65)), ('sdm', F(1000, 15))], 'ayam': [('potong', 8)], 'tempe': [('iris', 12)]}
    nm = list(U) + ['telur', 'tomat', 'serai']
    for k in (1, 2, 3): kitchen(f'check_inputs/s3/k{k}', nm, rnd_log(R, nm, D, 20, 130 * k, U), extra={'satuan.txt': SAT if k < 3 else j(list(reversed(SAT.strip().split('\n')[1:])))})
    ex = ['2026-12-14 beli kangkung 1 ikat'] + ['2026-12-15 pakai kangkung 1 genggam'] * 3 + ['2026-12-14 beli bawang-merah 1 ons'] + ['2026-12-15 pakai bawang-merah 1 siung'] * 12 + ['2026-12-16 pakai bawang-merah 4 g', '2026-12-14 beli santan 1 liter'] + ['2026-12-15 pakai santan 1/3 gelas'] * 12 + ['2026-12-14 beli gula 1/2 kg'] + ['2026-12-15 pakai gula 2/3 sdm'] * 62 + ['2026-12-16 pakai gula 1 sdt', '2026-12-14 beli beras 1 kg', '2026-12-15 pakai beras 1/7 kg', '2026-12-14 beli ayam 1 ekor', '2026-12-15 pakai ayam 9 potong']
    kitchen('check_inputs/s3/empty', nm, ex, {'telur-manis': 'untuk 3|telur 2 butir|gula 1 sdm|santan 1 gelas', 'nasi': 'untuk 5|beras 2 gelas', 'ayam-santan': 'untuk 7|ayam 4 potong|santan 1/2 gelas|bawang-merah 3 siung'}, {'satuan.txt': SAT})
    kitchen('check_inputs/s3/circle', nm, ['2026-12-14 beli telur 1 papan-telur'], extra={'satuan.txt': 'telur: 1 papan-telur = 3 rak\ntelur: 1 rak = 1/3 papan-telur\n'})
    kitchen('check_inputs/s3/looked', nm, ['2026-12-12 beli tomat 4 buah', '2026-12-15 beli tomat 4 buah', '2026-12-16 sisa tomat 5 1/2 buah', '2026-12-14 beli bawang-merah 1 ons', '2026-12-16 sisa bawang-merah 4 genggam', '2026-12-16 sisa cabai 7 buah', '2026-12-14 beli telur 10 butir', '2026-12-16 sisa telur 0 butir', '2026-12-16 beli telur 2 butir', '2026-12-13 beli beras 1 kg', '2026-12-16 sisa beras 3 gelas', '2026-12-17 pakai beras 3 gelas'], extra={'satuan.txt': SAT})
    # s4
    put('check_inputs/s4/x', ''); os.remove(os.path.join(ROOT, 'check_inputs/s4/x'))
    lg = LOG.strip().split('\n'); kitchen('check_inputs/s4/plain', ALL, lg, {k: REC[k] for k in ('arsik', 'soto-ayam', 'lodeh', 'sayur-bening', 'nasi-goreng')}, {'satuan.txt': SAT}); kitchen('check_inputs/s4/stalls', ALL, lg, REC, {'satuan.txt': SAT, 'lapak.txt': lap})
    nm = [t[0] for t in T]; rc = dishes(R, nm, 24); kitchen('check_inputs/s4/big', nm, lg[:6], rc, {'lapak.txt': lap, 'satuan.txt': SAT}); put('check_inputs/s4/big-dishes.txt', ','.join(sorted(rc)[k] + (f':{3 + k}' if k % 3 == 0 else '') for k in range(0, 24, 2)) + '\n')
    # s5: weeks with a known best; s9: weeks with rules
    per = [t[0] for t in T if int(t[2]) <= 8]; keys = {}; k = 0; sd = 0
    while k < 4:
        sd += 1; Q = random.Random(7000 + sd); rc = dishes(Q, per + ['telur', 'mie'], 30); st = date(2026, 12, 21)
        lg = [f'{st - timedelta(Q.randint(0, max(0, int(I[x][2]) - 2)))} beli {x} {fr(F(I[x][3]) * F(Q.choice([2, 3, 4, 6]), 2))} {I[x][1]}' for x in Q.sample(per, 13)]
        fx = {'harga.txt': har, **({'minggu.txt': f'jumat libur\nminggu {sorted(rc)[7]}\n'} if k >= 2 else {})}
        shutil.rmtree(os.path.join(ROOT, 'check_inputs/s5/w'), ignore_errors=True); kitchen('check_inputs/s5/w', per + ['telur', 'mie'], lg, rc, fx); h = ref.Home(os.path.join(ROOT, 'check_inputs/s5/w'))
        sl, best, w, c, g, lost, pr = ref.plan(h, st)
        if not (best and w > 3000 and 2000 < c < 34000): continue
        ref.WRONG = 'greedy'; gw = ref.plan(h, st)[2]; ref.WRONG = ''
        if gw is not None and gw <= w: continue
        k += 1; os.rename(os.path.join(ROOT, 'check_inputs/s5/w'), os.path.join(ROOT, f'check_inputs/s5/week{k}')); keys[f'week{k}'] = str(w); print('week', k, sd, float(w), gw and float(gw), c)
    put('check_inputs/s5/best.json', json.dumps(keys, indent=0) + '\n'); shutil.rmtree(os.path.join(ROOT, 'check_inputs/s5/w'), ignore_errors=True)
    yes = no = 0; sd = 0; keys = {}; st = date(2027, 2, 8)
    while yes < 7 or no < 4:
        sd += 1; Q = random.Random(9100 + sd); nm = [t[0] for t in T] + ['sambal-jadi', 'bumbu-opung', 'kerupuk']; I.update({x: [x, 'bungkus', '90', '1', '3000', 'kering', '1'] for x in nm[-3:]}); rc = dishes(Q, nm, Q.choice([13, 15, 17]), .42)
        lg = [f'2027-02-07 beli {x} {fr(F(I[x][3]))} {I[x][1]}' for x in Q.sample(per, 8)]
        rl = ['terasi berisi udang', 'sambal-jadi berisi terasi', 'bumbu-opung berisi sambal-jadi', 'kerupuk berisi ' + Q.choice(['udang', 'teri']), 'alergi dimas udang', f'puasa {st + timedelta(Q.choice([-5, 0, 0, 2]))} sampai {st + timedelta(Q.choice([3, 20, 20]))}']
        for _ in range(Q.choice([1, 2, 3])): rl.append(f'tamu {st + timedelta(Q.randint(0, 6))} {Q.choice(["pak-wayan tidak sapi", "ci-lien tidak ayam sapi ikan-mas udang teri telur", "opung tidak pare cabai santan", "bu-ani tidak telur", "keponakan tidak kangkung bayam tauge tomat cabai bawang-merah bawang-putih tahu telur ikan-mas"])}')
        fx = {'harga.txt': har, 'aturan.txt': j(Q.sample(rl, len(rl)))}
        if Q.random() < .4: fx['minggu.txt'] = 'jumat libur\n'
        shutil.rmtree(os.path.join(ROOT, 'check_inputs/s9/w'), ignore_errors=True); kitchen('check_inputs/s9/w', nm, lg, rc, fx); h = ref.Home(os.path.join(ROOT, 'check_inputs/s9/w')); sl = ref.slots(h, st); ok = ref.match(sl)
        tight = sorted(len(a) for _, _, a in sl)
        if ok and (yes >= 7 or tight[0] > 4) or not ok and (no >= 4 or no < 2 and tight[0]): continue
        if ok: yes += 1
        else: no += 1
        n = f'ram{yes + no:02d}'; os.rename(os.path.join(ROOT, 'check_inputs/s9/w'), os.path.join(ROOT, f'check_inputs/s9/{n}')); keys[n] = 'yes' if ok else 'no'
    put('check_inputs/s9/possible.json', json.dumps(keys, indent=0) + '\n'); shutil.rmtree(os.path.join(ROOT, 'check_inputs/s9/w'), ignore_errors=True)
    # s6
    w = list(REC); kitchen('check_inputs/s6/stars', ALL, LOG.strip().split('\n') + ['2026-12-17 nilai orek-tempe 1 oleh dimas', '2026-12-17 nilai orek-tempe 5 oleh rina', '2026-12-17 nilai nasi-goreng 1 oleh rina', '2026-12-18 nilai nasi-goreng 4 oleh rina', '2026-12-18 nilai tumis-kangkung 2 oleh opung', '2026-12-18 nilai mie-tek-tek 1 oleh opung', '2026-12-18 nilai mie-tek-tek 1 oleh dimas', '2026-12-18 nilai tahu-telur 3 oleh dimas', '2026-12-18 nilai tahu-telur 1 oleh dimas'], REC, {'satuan.txt': SAT})
    kitchen('check_inputs/s6/words', ALL, open(os.path.join(ROOT, 'check_inputs/s6/stars/catatan.txt')).read().strip().split('\n') + ['2026-12-19 mau-lagi dimas mie-tek-tek', '2026-12-19 tidak-mau rina orek-tempe', '2026-12-19 tidak-mau rina telur-balado', '2026-12-20 mau-lagi rina orek-tempe'], {k: REC[k] for k in ('orek-tempe', 'nasi-goreng', 'tumis-kangkung', 'mie-tek-tek', 'tahu-telur', 'telur-balado', 'urap', 'pare-teri')}, {'satuan.txt': SAT})
    # s7: three phones with one past
    old = LOG.strip().split('\n'); ph = {}; dd = date(2026, 12, 27)
    for p, n in (('siti', 34), ('ucok', 41), ('butet', 19)):
        l = rnd_log(R, nm2 := ['kangkung', 'bayam', 'tahu', 'telur', 'beras', 'cabai', 'tomat', 'bawang-merah'], dd, 5, n, U); o = []
        for k, x in enumerate(l, 1):
            a, b = x.split(' ', 1); q = R.random()
            if q > .9: b = f'sisa {(z := b.split(" ")[1])} {R.randint(0, 4)} {I[z][1]}'
            o.append(f'{a}' + (f' {R.randint(6, 20):02d}:{R.choice(["05", "20", "48"])}' if R.random() < .4 else '') + f' {b} @{p}-{k}')
        ph[p] = o
    ex = {'satuan.txt': SAT}
    for p in ph: kitchen(f'check_inputs/s7/{p}', ALL, old + ph[p], extra={**ex, 'hp.txt': p + '\n'})
    kitchen('check_inputs/s7/ucok-twice', ALL, old + ph['ucok'] + ph['siti'][:12] + ph['ucok'][5:20], extra={**ex, 'hp.txt': 'ucok\n'})
    uc = ['2026-12-27 06:10 beli beras 5 kg @ucok-1', '2026-12-27 06:20 beli ikan-mas 2 ekor @ucok-2', '2026-12-27 06:25 beli ketumbar 1 ons @ucok-3', '2026-12-27 18:00 pakai beras 3 gelas @ucok-4']
    put('samples/rumah/hp.txt', 'siti\n'); kitchen('samples/dari-ucok/rumah', ALL + [], old + [l for l in uc if 'ketumbar' not in l], extra={**ex, 'hp.txt': 'ucok\n'})
    # s8
    u = ph['ucok'][:]; mess = old[:20] + ['2026-12-27 beli ber'] + [l + '\r' for l in u[:14]] + ['?? ;;@@ucok', '2026-13-40 beli beras 1 kg @ucok-60', '2026-12-28 beli gurame 2 ekor @ucok-61', u[3], u[3]] + u[14:28] + ['2026-12-30 beli telur 10 butir @ucok-12', '2026-12-30 pakai telur 4 butir @ucok-13'] + [f'1970-01-0{1 + k // 4} {x} @ucok-{62 + k}' for k, x in enumerate(['beli bayam 3 ikat', 'beli tahu 10 buah', 'pakai bayam 2 genggam', 'pakai tahu 3 buah', 'beli kangkung 4 ikat', 'pakai kangkung 1 ikat'])] + ['2026-12-31 pakai tel']
    kitchen('check_inputs/s8/mess', ALL, mess, extra={**ex, 'hp.txt': 'ucok\n'}); kitchen('samples/kotor/rumah', ALL, mess, extra={**ex, 'hp.txt': 'ucok\n'})
    kitchen('check_inputs/s8/siti', ALL, old[:20] + ph['siti'], extra={**ex, 'hp.txt': 'siti\n'}); kitchen('check_inputs/s8/shifted', ALL, mess[:-1] + ['2027-01-01 geser ucok 62 sampai 67 20814 hari @ucok-70', '2027-01-01 geser ucok 1 sampai 3 -2 hari @ucok-71'], extra={**ex, 'hp.txt': 'ucok\n'}); kitchen('check_inputs/s8/fine', ALL, old + ph['siti'], extra={**ex, 'hp.txt': 'siti\n'})
    # s10
    for top in ('samples', 'check_inputs/s10'):
        put(f'{top}/dasar/bahan.txt', bahan(ALL)); put(f'{top}/dasar/satuan.txt', SAT); put(f'{top}/dasar/lapak.txt', lap); put(f'{top}/dasar/harga.txt', har)
        for k, v in REC.items(): put(f'{top}/dasar/resep/{k}.txt', j(v.split('|')))
        b = f'{top}/butet'; put(b + '/dasar.txt', '../dasar\n'); put(b + '/bahan.txt', 'santan | bungkus | tahan 90 hari\nhapus petai\nkaluhur | ikat | tahan 3 hari\n'); put(b + '/satuan.txt', 'kangkung: 1 ikat = 3/2 genggam\nkaluhur: 1 ikat = 5 genggam\n'); put(b + '/lapak.txt', 'santan | kedai-uni | 1 bungkus\nkaluhur | sayur | 1 ikat\n')
        put(b + '/resep/udang-petai.txt', 'hapus\n'); put(b + '/resep/arsik.txt', 'untuk 6|ikan-mas 2 ekor|serai 2 batang|santan 2 bungkus|cabai 3 ons'.replace('|', '\n') + '\n'); put(b + '/resep/anyang.txt', 'untuk 4\nkaluhur 8 genggam\nbawang-merah 1 genggam\n')
        put(b + '/catatan.txt', j(['2027-03-12 beli kangkung 2 ikat', '2027-03-12 beli santan 7 bungkus', '2027-03-12 beli kaluhur 2 ikat', '2027-03-12 beli bawang-merah 1/4 kg', '2027-03-12 beli bawang-putih 1/4 kg', '2027-03-12 beli cabai 3 ons', '2027-03-12 beli terasi 1 bungkus', '2027-03-12 beli ikan-mas 2 ekor', '2027-03-12 beli serai 5 batang', '2027-03-12 pakai santan 1 gelas', '2027-03-12 pakai kangkung 1 genggam']))
    put('check_inputs/s10/siti/dasar.txt', '../dasar\n'); put('check_inputs/s10/siti/catatan.txt', LOG); put('check_inputs/s10/siti/minggu.txt', 'jumat libur\n'); put('check_inputs/s10/siti/aturan.txt', atu)
    kitchen('check_inputs/s10/alone', ALL, LOG.strip().split('\n'), {k: REC[k] for k in ('orek-tempe', 'nasi-goreng', 'tumis-kangkung', 'sayur-bening', 'lodeh', 'arsik')}, {'satuan.txt': SAT, 'lapak.txt': lap, 'harga.txt': har, 'minggu.txt': 'jumat libur\n', 'aturan.txt': atu})


main()
