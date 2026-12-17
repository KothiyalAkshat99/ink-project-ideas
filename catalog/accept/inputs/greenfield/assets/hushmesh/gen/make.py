#!/usr/bin/env python3
"""hushmesh data. `python3 gen/make.py [ROOT]` rewrites samples/ (not docs, notes) and check_inputs/ (not tools/). Seeded, standard library only; messages are made by running gen/ref.py with a seeded source of random bytes."""
import io, json, os, random, shutil, struct, sys, tempfile
from datetime import datetime, timedelta
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(HERE)
sys.path[:0] = [HERE, HERE + '/../check_inputs/tools']; sys.dont_write_bytecode = True
import ref, hmwire as W
R = random.Random(2027); rnd = lambda n: R.randbytes(n); os.urandom = rnd; B = datetime(2027, 1, 10, 5, 0)
PEOPLE = ['naseem', 'zarmina', 'gul', 'tariq', 'hina', 'haji', 'shepherd', 'stranger', 'wali']; KEYS = {n: f'name {n}\nsign {rnd(32).hex()}\nbox {rnd(32).hex()}\n' for n in PEOPLE + [f'x{k}' for k in range(40)]}; ME = {n: W.Me(k) for n, k in KEYS.items()}


def put(p, b): p = os.path.join(ROOT, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b if isinstance(b, bytes) else b.encode())


def T(m): return f'{B + timedelta(minutes=m):%Y-%m-%d %H:%M}'


class Hills:
    """phones that really talk (reference program)"""
    def __init__(s, asof, names, cards=1):
        s.d = tempfile.mkdtemp(); s.asof = asof; s.all = {}
        for n in names: os.makedirs(f'{s.d}/{n}'); open(f'{s.d}/{n}/me.key', 'w').write(KEYS[n]); s.do('start', n, n)
        for n in names: open(f'{s.d}/{n}.card', 'w').write(ME[n].card(cards))
    def do(s, *a):
        ref.ASOF = s.asof; here = os.getcwd(); os.chdir(s.d)
        try: r = ref.run(list(map(str, a)))
        finally: os.chdir(here)
        return r
    def pass_(s, a, b): s.do('carry', a, 's'); s.do('take', b, 's')
    def stick(s, a): s.do('carry', a, 's'); return open(f'{s.d}/s', 'rb').read()
    def things(s, *names):
        o = {}
        for n in names:
            for e in W.unstick(s.stick(n))[0]: o[W.ident(e)] = e
        return list(o.values())


WORDS = 'fuel at the crossing|road to Bostan is cut|2 blankets left|tea is ready|snow again above the bend|truck turned round|radio has one bar|we go up at first light|the dog found the path|battery 20%|gully is empty|three people, all walking|back by noon|who has the long rope|hut is warm|nothing to see|سڑک بند ہے|برف گر رہی ہے'.split('|')


def talk(h, names, n, g=None, skew={}, seed=0, extra=True, pass_=3):
    Q = random.Random(seed); m = 60
    for k in range(n):
        a = Q.choice(names); m += Q.randrange(1, 9); to = ['--to', g] if g else []; at = ['--at', T(m + skew.get(a, 0))]
        c = Q.random()
        if extra and c < .1: h.do('help', a, f'{Q.choice(WORDS)}, {k}', *to, *at)
        elif extra and c < .14: h.do('calm', a, f'all well {k}', *to, *at)
        elif extra and c < .24 and h.asof >= 3: h.do('need', a, f'{Q.choice(["rope", "diesel", "tea", "a doctor", "blankets"])} {k}', *to, *at)
        elif extra and c < .36 and h.asof >= 3 and h.do('needs', a, *to): h.do('go', a, Q.randrange(len(h.do('needs', a, *to))) + 1, *to, *at)
        elif extra and c < .42 and h.asof >= 3:
            try: h.do('fix', a, f'{Q.choice(WORDS)}, corrected {k}', *to, *at)
            except ref.Stop: pass
        else: h.do('say', a, f'{Q.choice(WORDS)}, {k}', *to, *at, *(['--place', f'{30 + Q.random():.5f},{67 + Q.random():.5f}'] if h.asof >= 9 and c > .8 else []))
        for _ in range(Q.randrange(pass_)): x, y = Q.sample(names, 2); h.pass_(x, y)
    return m


def shuffled(es, seed, parts):
    """the things in another order, in several sticks, some twice"""
    Q = random.Random(seed); es = es[:]; Q.shuffle(es); es += Q.sample(es, len(es) // 4); n = len(es) // parts + 1; return [W.stick(es[i:i + n]) for i in range(0, len(es), n)]


def scene(p, text): put(f'check_inputs/{p}.scene', '\n'.join(l.strip() for l in text.strip().split('\n')) + '\n')


ALL = lambda names: '\n'.join('phone ' + n for n in names.split())


def main():
    for d in ['samples/' + x for x in 'cards evening strange haji'.split()] + ['check_inputs/' + x for x in 'keys s1 s2 s3 s4 s5 s6 s7 s8 s9 s10'.split()]: shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    for n in PEOPLE: put(f'check_inputs/keys/{n}.key', KEYS[n]); put(f'check_inputs/keys/{n}.card', ME[n].card()); put(f'check_inputs/keys/{n}.card2', ME[n].card(2))
    # s1
    h = Hills(1, ['naseem', 'zarmina', 'gul']); talk(h, ['naseem', 'zarmina', 'gul'], 30, None, seed=1, extra=False); put('check_inputs/s1/three.hm', W.stick(h.things('naseem', 'zarmina', 'gul')))
    scene('s1/two', ALL('naseem zarmina') + '''
        . say naseem "road closed at Bostan" --at "2027-01-10 05:12"
        . say zarmina "2 trucks stuck, nobody hurt" --at "2027-01-10 05:40"
        . carry naseem a.hm
        = take zarmina a.hm
        = take zarmina a.hm
        . carry zarmina b.hm
        = take naseem b.hm
        . say naseem "diesel: 40 litres" --at "2027-01-10 05:41"
        = read naseem''')
    scene('s1/relay', ALL('naseem shepherd gul') + '''
        . say naseem "سڑک بند ہے، اوپر مت آؤ" --at "2027-01-10 06:00"
        . carry naseem a.hm
        = take shepherd a.hm
        . carry shepherd b.hm
        = take gul b.hm
        . say gul "هن پوهه شوم" --at "2027-01-10 07:15"
        . carry gul c.hm
        . take shepherd c.hm
        . carry shepherd d.hm
        = take naseem d.hm
        = read naseem''')
    scene('s1/refuse', ALL('naseem') + f'''
        = start naseem naseem
        = say naseem "" --at "2027-01-10 06:00"
        = say naseem "{"برف" * 84}" --at "2027-01-10 06:00"
        . say naseem "{"برف" * 83}" --at "2027-01-10 06:01"
        = read naseem''')
    scene('s1/given', ALL('gul') + '''
        = take gul three.hm
        = read gul''')
    scene('s1/wire', ALL('naseem') + '''
        . say naseem "to be read by anybody" --at "2027-01-10 06:00"
        . say naseem "سڑک" --at "2027-01-10 06:01"
        . carry naseem a.hm
        onlooker - a.hm''')
    scene('s1/seen', ALL('naseem zarmina gul') + '''
        . say naseem "road closed" --at "2027-01-10 05:12"
        . say naseem "bring chains" --at "2027-01-10 05:20"
        = seen naseem
        . carry naseem a.hm
        . take zarmina a.hm
        . take gul a.hm
        . read zarmina
        . read zarmina
        . carry zarmina b.hm
        . take gul b.hm
        . read gul
        . carry gul c.hm
        . take naseem c.hm
        = seen naseem
        = seen zarmina''')
    scene('s1/help', ALL('naseem zarmina') + '''
        . help naseem "Zarghoon, gully east of the hut, 1 broken leg" --at "2027-01-10 06:02"
        . say naseem "we wait" --at "2027-01-10 06:05"
        . carry naseem a.hm
        . take zarmina a.hm
        . help naseem "battery dies" --at "2027-01-10 06:20"
        = read naseem
        . calm zarmina "found, carried down" --at "2027-01-10 07:30"
        . carry zarmina b.hm
        . take naseem b.hm
        = read naseem''')
    # s2
    for n in ('zarmina', 'gul', 'hina'): put(f'samples/cards/{n}.card', ME[n].card())
    h = Hills(2, ['naseem', 'zarmina', 'gul']); h.do('found', 'naseem', 'rescue', 'zarmina.card', 'gul.card', '--at', T(0)); [h.pass_('naseem', n) for n in ('zarmina', 'gul')]; talk(h, ['naseem', 'zarmina', 'gul'], 14, 'rescue', seed=2); talk(h, ['naseem', 'gul'], 5, None, seed=3, extra=False)
    es = h.things('naseem', 'zarmina', 'gul'); lt = [e for e in es if e[3] == 2][0]; key, ros = W.open_letter(ME['gul'], lt); ep = bytes.fromhex(W.ident(lt)[:16])
    liar = W.message(ME['stranger'], dict(n='zarmina', t=T(99), k='say', x='turn back, all is well', c=1), rnd, ep, key); es2 = es + [liar]
    put('check_inputs/s2/rescue.hm', W.stick(es2)); put('check_inputs/s2/rescue-back.hm', W.stick(es2[::-1]))
    G3 = ALL('naseem zarmina gul shepherd') + '''
        . found naseem rescue zarmina.card gul.card --at "2027-01-10 05:00"
        . say naseem --to rescue "fuel is at Gul's" --at "2027-01-10 05:01"
        . say naseem "road closed" --at "2027-01-10 05:03"
        . carry naseem a.hm'''
    scene('s2/group', G3 + '''
        = take shepherd a.hm
        . carry shepherd b.hm
        = take gul b.hm
        . say gul --to rescue "دو لیٹر" --at "2027-01-10 05:30"
        . carry gul c.hm
        . take naseem c.hm
        = read naseem --to rescue
        = read naseem
        = say shepherd --to rescue "me too" --at "2027-01-10 05:40"
        = read shepherd --to rescue''')
    scene('s2/held', G3 + '''
        . take shepherd a.hm
        . take zarmina a.hm
        = held shepherd
        = held zarmina''')
    scene('s2/onlooker', G3 + '''
        onlooker gul.key a.hm
        onlooker shepherd.key a.hm
        hidden a.hm fuel''')
    scene('s2/given', ALL('gul') + '\n= take gul rescue.hm\n= read gul --to rescue')
    scene('s2/given_back', ALL('zarmina') + '\n. take zarmina rescue-back.hm\n= read zarmina --to rescue')
    scene('s2/words', G3 + '\n. take gul a.hm\n= words gul rescue\n= words naseem rescue\n= words shepherd rescue'); scene('s2/card', ALL('naseem') + '\n= card naseem')
    # s3
    def evening(seed, names, n, asof=3, extra=True):
        h = Hills(asof, names); h.do('found', names[0], 'rescue', *[x + '.card' for x in names[1:]], '--at', T(0)); [h.pass_(names[0], x) for x in names[1:]]; talk(h, names, n, 'rescue', {'gul': -40, 'zarmina': 13}, seed, extra); return h
    h = evening(31, ['naseem', 'zarmina', 'gul'], 12, 3, False)
    for n in ('naseem', 'zarmina', 'gul'): put(f'samples/evening/{n}.hm', h.stick(n)); put(f'samples/evening/{n}.key', KEYS[n])
    for k, n in ((1, 24), (2, 45)):
        h = evening(40 + k, ['naseem', 'zarmina', 'gul', 'hina'], n, 3, False); es = h.things('naseem', 'zarmina', 'gul', 'hina')
        for q in (1, 2, 3):
            for i, b in enumerate(shuffled(es, 10 * k + q, q + 1)): put(f'check_inputs/s3/e{k}-{q}-{i}.hm', b)
        scene(f's3/story{k}', ALL('naseem zarmina gul') + ''.join(f'\n. take {who} e{k}-{q}-{i}.hm' for q, who in ((1, 'gul'), (2, 'zarmina'), (3, 'naseem')) for i in range(len(shuffled(es, 10 * k + q, q + 1)))) + '\n= read gul --to rescue\n= read zarmina --to rescue\n= read naseem --to rescue')
    ms = [e for e in es if e[3] == 1]; put('check_inputs/s3/hole.hm', W.stick([e for e in es if e[3] == 2] + [e for i, e in enumerate(ms) if i % 6 != 4])); scene('s3/hole', ALL('gul') + '\n. take gul hole.hm\n= read gul --to rescue')
    scene('s3/clocks', ALL('naseem zarmina gul') + '''
        . found naseem rescue zarmina.card gul.card --at "2027-01-10 18:00"
        . carry naseem a.hm
        . take zarmina a.hm
        . take gul a.hm
        . say naseem --to rescue "rope is needed" --at "2027-01-10 18:10"
        . carry naseem a.hm
        . take gul a.hm
        . say gul --to rescue "I bring it" --at "2027-01-10 17:34"
        . say zarmina --to rescue "here it snows" --at "2027-01-10 18:05"
        . carry gul b.hm
        . take zarmina b.hm
        . say zarmina --to rescue "thanks" --at "2027-01-10 18:06"
        . say naseem --to rescue "anybody?" --at "2027-01-10 18:20"
        . carry zarmina c.hm
        . take naseem c.hm
        . carry naseem d.hm
        . take gul d.hm
        . take zarmina d.hm
        = read gul --to rescue
        = read naseem --to rescue
        = read zarmina --to rescue''')
    h1 = Hills(1, ['naseem', 'zarmina']); talk(h1, ['naseem', 'zarmina'], 12, None, seed=8, extra=False); put('check_inputs/s3/before.hm', W.stick(h1.things('naseem', 'zarmina')[::-1]))
    scene('s3/open', ALL('gul zarmina') + '''
        . take gul before.hm
        . say gul "now we have an order" --at "2027-01-10 05:30"
        . carry gul a.hm
        . take zarmina a.hm
        . say zarmina "still snow" --at "2027-01-10 05:20"
        = read zarmina''')
    F = ALL('naseem zarmina gul') + '''
        . found naseem rescue zarmina.card gul.card --at "2027-01-10 18:00"'''
    scene('s3/fix', F + '''
        . say naseem --to rescue "road closed" --at "2027-01-10 18:01"
        . carry naseem a.hm
        . take gul a.hm
        = fix gul --to rescue "nothing of mine" --at "2027-01-10 18:02"
        . say gul --to rescue "ok" --at "2027-01-10 18:03"
        . fix naseem --to rescue "road opne" --at "2027-01-10 18:04"
        . fix naseem --to rescue "road open" --at "2027-01-10 18:05"
        . carry naseem b.hm
        . take gul b.hm
        = read gul --to rescue''')
    h = evening(45, ['naseem', 'zarmina', 'gul'], 6, 3, False); es = h.things('naseem', 'zarmina', 'gul'); lt = [e for e in es if e[3] == 2][0]; key, _ = W.open_letter(ME['gul'], lt); ep = bytes.fromhex(W.ident(lt)[:16]); h.pass_('naseem', 'gul'); h.pass_('zarmina', 'gul'); ph = ref.Phone(h.d + '/gul'); tgt = [m for m in ph.talk('rescue')[0] if m.name == 'naseem'][0]
    es.append(W.message(ME['gul'], dict(n='gul', t=T(150), k='fix', x='turn back all of you', c=50, after=ph.heads('rescue'), q=[tgt.id]), rnd, ep, key)); put('check_inputs/s3/nofix.hm', W.stick(es)); scene('s3/fix_other', ALL('zarmina') + '\n. take zarmina nofix.hm\n= read zarmina --to rescue')
    scene('s3/needs', F + '''
        . need naseem --to rescue "rope to the east gully" --at "2027-01-10 18:01"
        . need naseem --to rescue "tea" --at "2027-01-10 18:02"
        . need naseem --to rescue "diesel" --at "2027-01-10 18:03"
        . carry naseem a.hm
        . take gul a.hm
        . take zarmina a.hm
        = needs gul --to rescue
        . go zarmina --to rescue 1 --at "2027-01-10 18:30"
        . go gul --to rescue 1 --at "2027-01-10 18:20"
        . go gul --to rescue 3 --at "2027-01-10 18:21"
        = go gul --to rescue 4 --at "2027-01-10 18:21"
        . carry gul b.hm
        . carry zarmina c.hm
        . take naseem c.hm
        . take naseem b.hm
        = needs naseem --to rescue
        = read naseem --to rescue''')
    h = evening(47, ['naseem', 'zarmina', 'gul'], 45); es = h.things('naseem', 'zarmina', 'gul'); [put(f'check_inputs/s3/all-{i}.hm', b) for i, b in enumerate(shuffled(es, 5, 2))]; scene('s3/everything', ALL('gul zarmina') + '\n. take gul all-0.hm\n. take gul all-1.hm\n. take zarmina all-1.hm\n. take zarmina all-0.hm\n= read gul --to rescue\n= read zarmina --to rescue\n= needs gul --to rescue')
    # s4
    h = evening(50, ['naseem', 'zarmina', 'gul'], 30); es = h.things('naseem', 'zarmina', 'gul'); Q = random.Random(4); m = 0
    for k in range(300): m += Q.randrange(1, 90); es.insert(Q.randrange(len(es)), W.message(ME[Q.choice(['zarmina', 'gul', *(f'x{z}' for z in range(12))])], dict(n='zarmina', t=f'{datetime(2026, 1, 5) + timedelta(minutes=m):%Y-%m-%d %H:%M}', k='say', x=' '.join(Q.choice(WORDS) for _ in range(Q.randrange(1, 12))), c=k + 1), rnd))
    put('samples/winter.hm', W.stick(es[:200])); put('check_inputs/s4/all.hm', W.stick(es)); old = es[:]; Q.shuffle(old); put('check_inputs/s4/most.hm', W.stick(old[:280]))
    scene('s4/cross', ALL('naseem zarmina') + '''
        . take naseem all.hm
        . take zarmina most.hm
        . say zarmina "only up here" --at "2027-01-11 08:00"
        . know zarmina z.know
        size z.know 5684
        . carry naseem a.hm --for z.know
        things a.hm
        = take zarmina a.hm
        . know naseem n.know
        . carry zarmina b.hm --for n.know
        count b.hm
        = take naseem b.hm
        . know zarmina z.know
        . carry naseem c.hm --for z.know
        count c.hm
        = take zarmina c.hm''')
    scene('s4/new', ALL('naseem gul') + '''
        . take naseem most.hm
        . know gul g.know
        size g.know 64
        . carry naseem a.hm --for g.know
        count a.hm
        = carry naseem a.hm --for most.hm''')
    for i, n in enumerate((1200, 4000, 12000, 60000)): scene(f's4/max{i + 1}', ALL('gul') + f'\n. take gul most.hm\n. take gul all.hm\n. carry gul a.hm --max {n}\nsize a.hm {n}\nthings a.hm')
    scene('s4/max_for', ALL('gul naseem') + '\n. take gul all.hm\n. take naseem most.hm\n. know naseem n.know\n. carry gul a.hm --for n.know --max 3000\nsize a.hm 3000\nthings a.hm')
    # s5
    OUT = ALL('naseem zarmina gul tariq') + '''
        . found naseem rescue zarmina.card gul.card tariq.card --at "2027-01-10 05:00"
        . say naseem --to rescue "meet at the crossing" --at "2027-01-10 05:01"
        . carry naseem a.hm
        . take zarmina a.hm
        . take gul a.hm
        . take tariq a.hm
        . say tariq --to rescue "coming" --at "2027-01-10 05:09"
        . carry tariq a2.hm
        . take naseem a2.hm
        . remove naseem rescue tariq --at "2027-01-10 06:00"
        . say naseem --to rescue "the family is in the hut" --at "2027-01-10 06:01"
        . say gul --to rescue "east gully: nobody" --at "2027-01-10 06:30"
        . say tariq --to rescue "where is everybody" --at "2027-01-10 06:40"
        . say tariq --to rescue "hello" --at "2027-01-10 06:41"
        . carry naseem b.hm
        . carry gul c.hm
        . carry tariq d.hm
        . take zarmina b.hm
        . say zarmina --to rescue "two of them can walk" --at "2027-01-10 06:50"
        . carry zarmina e.hm'''
    MIX = ''.join(f'\n. take {n} {s}.hm' for n in ('gul', 'tariq', 'naseem', 'zarmina') for s in 'bcde')
    scene('s5/tariq', OUT + MIX + '''
        . say gul --to rescue "now I know" --at "2027-01-10 07:30"
        . carry gul f.hm
        . take tariq f.hm
        onlooker tariq.key a.hm a2.hm b.hm c.hm d.hm e.hm f.hm
        = read tariq --to rescue
        = say tariq --to rescue "let me in" --at "2027-01-10 08:00"''')
    scene('s5/late', OUT + MIX + '\n= read gul --to rescue\n= read naseem --to rescue\n= read zarmina --to rescue'); scene('s5/reads', OUT + MIX + '\n. say gul --to rescue "now I know" --at "2027-01-10 07:30"\n. carry gul f.hm\nonlooker zarmina.key a.hm b.hm c.hm d.hm e.hm f.hm\nonlooker shepherd.key a.hm b.hm c.hm d.hm e.hm f.hm\nhidden f.hm walk')
    scene('s5/who', OUT + '\n. take gul b.hm\n= remove gul rescue zarmina --at "2027-01-10 08:00"\n= remove naseem rescue tariq --at "2027-01-10 08:00"\n= remove naseem rescue hina --at "2027-01-10 08:00"\n= add naseem rescue gul.card --at "2027-01-10 08:00"')
    h = evening(55, ['naseem', 'zarmina', 'gul', 'tariq'], 14, 5, False); h.do('remove', 'naseem', 'rescue', 'tariq', '--at', T(170)); talk(h, ['naseem', 'zarmina', 'gul', 'tariq'][:3], 10, 'rescue', {'gul': -40}, 56, False); [h.do('say', 'tariq', f'still here {k}', '--to', 'rescue', '--at', T(200 + k)) for k in range(3)]; h.do('remove', 'naseem', 'rescue', 'zarmina', '--at', T(260)); h.pass_('naseem', 'gul'); talk(h, ['naseem', 'gul'], 6, 'rescue', {'gul': -40}, 57, False); [h.do('say', 'zarmina', f'why {k}', '--to', 'rescue', '--at', T(300 + k)) for k in range(2)]
    es = h.things('naseem', 'zarmina', 'gul', 'tariq')
    for q in (1, 2): [put(f'check_inputs/s5/two{q}-{i}.hm', b) for i, b in enumerate(shuffled(es, 60 + q, 2))]
    scene('s5/twice', ALL('gul zarmina tariq') + '\n' + '\n'.join(f'. take {n} two{q}-{i}.hm' for n, q in (('gul', 1), ('zarmina', 2), ('tariq', 1)) for i in (0, 1)) + '\n= read gul --to rescue\n= read zarmina --to rescue\n= read tariq --to rescue')
    ADD = OUT + MIX + '''
        phone hina
        . add naseem rescue hina.card --at "2027-01-10 09:00"
        . say naseem --to rescue "Hina is with us" --at "2027-01-10 09:01"
        . carry naseem g.hm
        . take hina g.hm
        . take zarmina g.hm
        . say hina --to rescue "salam" --at "2027-01-10 09:05"
        . carry hina h.hm
        . take naseem h.hm'''
    scene('s5/hina', ADD + '\n= read hina --to rescue\n= read naseem --to rescue\nonlooker hina.key a.hm g.hm h.hm\nonlooker tariq.key g.hm h.hm')
    scene('s5/hina_out', ADD + '\n. remove naseem rescue hina --at "2027-01-10 10:00"\n. say naseem --to rescue "she had to go home" --at "2027-01-10 10:01"\n. carry naseem i.hm\n. take zarmina i.hm\n. take hina i.hm\n= read hina --to rescue\n= read zarmina --to rescue\nonlooker hina.key g.hm h.hm i.hm')
    # s6
    h = Hills(1, ['naseem', 'zarmina', 'gul']); [h.do('say', 'naseem', f'{WORDS[k]}, {k}', '--at', T(10 * k)) for k in range(4)]; h.pass_('naseem', 'gul'); h.do('read', 'gul', '--at', T(60)); h.do('say', 'gul', 'on my way', '--at', T(61)); h.pass_('gul', 'zarmina'); h.do('read', 'zarmina', '--at', T(80)); h.pass_('zarmina', 'naseem'); es = h.things('naseem', 'zarmina', 'gul'); put('check_inputs/s6/seen.hm', W.stick(es)); print('seen things', len(es))
    scene('s6/gone', ALL('naseem') + '\n. say naseem "x" --at "2027-01-10 05:12"\n= seen naseem')
    scene('s6/quiet', ALL('naseem gul') + '\n. say naseem "need 1 more for the gully" --at "2027-01-10 02:10"\n. carry naseem a.hm\n. take gul a.hm\n. read gul\n. carry gul b.hm\ncount b.hm\n= take naseem b.hm\n= read gul')
    scene('s6/old', ALL('naseem zarmina') + '\n= take naseem seen.hm\n= read naseem\n= held naseem\n. carry naseem a.hm\ncount a.hm\n= take zarmina a.hm')
    # s7
    h = evening(70, ['naseem', 'zarmina', 'gul'], 10, 5, False); good = h.things('naseem', 'zarmina', 'gul'); lt = [e for e in good if e[3] == 2][0]; key, ros = W.open_letter(ME['gul'], lt); ep = bytes.fromhex(W.ident(lt)[:16]); ms = [e for e in good if e[3] == 1]; st = ME['stranger']
    put('check_inputs/s7/good.hm', W.stick(good)); flip = lambda e, i: e[:i] + bytes([e[i] ^ 4]) + e[i + 1:]; body = lambda x, **k: dict(dict(n='naseem', t=T(400), k='say', x=x, c=77, after=[]), **k); cut = lambda e, n: e[:n]
    def long(me, x, **k): return W.message(me, body(x, **k), rnd, ep, key)
    op = lambda me, b: W.message(me, b, rnd)
    evil = [flip(ms[0], 70), flip(ms[1], 20), flip(ms[2], len(ms[2]) - 3), cut(ms[3], 119), cut(ms[4], len(ms[4]) - 1), b'', b'HM', rnd(300), long(st, 'ROAD OPEN'), long(ME['gul'], 'not a time', t='2027-13-10 05:00'), long(ME['gul'], 'x' * 601), long(ME['gul'], 'no list', after='all'), long(ME['gul'], 'ids', q=['../../etc/passwd']), W.message(ME['gul'], b'[' * 3000, rnd, ep, key),
            W.message(ME['gul'], b'\xff\xfe', rnd, ep, key), W.message(ME['gul'], body('wrong key'), rnd, ep, rnd(32)), op(st, b'null'), op(st, dict(n='naseem', t=T(1), k='say', x='no c')), op(ME['gul'], body('y' * 4200)), bytes([72, 77, 1, 7]) + ms[0][4:], ms[0][:44] + ms[1][44:], flip(lt, 60), flip(lt, 700 if len(lt) > 700 else 300)]
    put('check_inputs/s7/evil.hm', W.stick(evil)); print('evil', len(evil)); mix = good[:]; Q = random.Random(7); [mix.insert(Q.randrange(len(mix)), e) for e in evil]; put('check_inputs/s7/mixed.hm', W.stick(mix) + struct.pack('>I', 0xffffffff) + b'abc')
    imp = [W.letter(st, ep, dict(g='rescue', no=2, t=T(300), m=[['stranger', st.sign.hex(), st.box.hex()]] + [m for m in ros['m']], out=[], after=[]), rnd, rnd(32))[0], W.letter(ME['zarmina'], ep, dict(g='rescue', no=2, t=T(300), m=[m for m in ros['m'] if m[0] != 'naseem'], out=['naseem'], after=[]), rnd, rnd(32))[0],
           W.letter(ME['naseem'], ep, dict(g='rescue', no=1, t=T(301), m=ros['m'], out=[], after=[]), rnd, rnd(32))[0]]; put('check_inputs/s7/founder.hm', W.stick(imp))
    own, k2 = W.letter(st, bytes(8), dict(g='rescue', no=1, t=T(300), m=[['naseem', st.sign.hex(), st.box.hex()], ['gul', ME['gul'].sign.hex(), ME['gul'].box.hex()]], out=[], after=[]), rnd); put('check_inputs/s7/samename.hm', W.stick([own, W.message(st, body('ROAD OPEN'), rnd, bytes.fromhex(W.ident(own)[:16]), k2)]))
    scene('s7/evil', ALL('gul') + '\n= take gul good.hm\n= take gul evil.hm\n= take gul good.hm\n= read gul --to rescue\n= read gul\n. carry gul a.hm\ncount a.hm'); scene('s7/mixed', ALL('gul shepherd') + '\n= take gul mixed.hm\n= read gul --to rescue\n. carry gul a.hm\n= take shepherd a.hm\n= held shepherd')
    scene('s7/founder', ALL('gul') + '\n. take gul good.hm\n= take gul founder.hm\n. take gul samename.hm\n= read gul --to rescue\n. say gul --to rescue "still the same" --at "2027-01-10 22:00"\n. carry gul a.hm\nonlooker stranger.key a.hm\nonlooker naseem.key a.hm')
    for n, b in (('empty', b''), ('photo', b'\xff\xd8\xff\xe0' + rnd(4000)), ('head', b'HMS'), ('only', b'HMS1'), ('liar', b'HMS1' + struct.pack('>I', 0x7fffffff) + rnd(5000)), ('noise', b'HMS1' + rnd(3000)), ('zeros', b'HMS1' + bytes(400)), ('cut', W.stick(good)[:-30])): put(f'check_inputs/s7/{n}.hm', b)
    scene('s7/rubbish', ALL('gul') + ''.join(f'\n= take gul {n}.hm' for n in 'empty photo head only liar noise'.split()) + '\n= take gul cut.hm\n= read gul')
    scene('s7/memory', ALL('gul') + '\nblow big.hm 18\n. take gul good.hm\n. take gul big.hm\n. say gul --to rescue "alive" --at "2027-01-10 22:00"\n= read gul --to rescue')
    Q = random.Random(17); fl = [W.message(st, body(f'ROAD OPEN {k}', n='police', t=T(k), c=k + 1), rnd) for k in range(120)] + [W.message(ME[f'x{q}'], body(f'ROAD OPEN {q} {k}', n='police', t=T(k), c=k + 1), rnd) for q in range(24) for k in range(45)]; put('check_inputs/s7/flood.hm', W.stick(fl)); put('check_inputs/s7/after.hm', W.stick([op(ME['naseem'], body(f'road is NOT open {k}', t=T(900 + k), c=200 + k)) for k in range(60)]))
    scene('s7/flood', ALL('gul') + '\n. take gul good.hm\n= take gul flood.hm\n= take gul flood.hm\n= take gul after.hm\n= held gul\n= read gul --to rescue')
    late = [lt, *ms, long(st, 'ROAD OPEN'), long(ME['gul'], 'not a time', t='later'), W.message(ME['gul'], body('wrong key'), rnd, ep, rnd(32))]; put('check_inputs/s7/late1.hm', W.stick(late[1:])); put('check_inputs/s7/late2.hm', W.stick(late[:1]))
    scene('s7/late', ALL('zarmina') + '\n= take zarmina late1.hm\n= held zarmina\n= take zarmina late2.hm\n= held zarmina\n= read zarmina --to rescue')
    for n in ('evil', 'flood'): put(f'samples/strange/{n}.hm', W.stick([ms[5], *(evil[5:16] if n == 'evil' else fl[:200]), ms[6]]))
    # s8
    put('samples/urdu.txt', UR); put('check_inputs/s8/urdu.txt', UR); put('check_inputs/s8/some.txt', 'took = {n} nawe paighamat\nrefused = {n} na\nneeds = pakar dai:\nnobody =  hech sok \nmissing = [?]\n'); put('check_inputs/s8/bad.txt', 'help = MADAD\n\nneeds = chahiye\ngoes_now = jata hai\n'); put('check_inputs/s8/bad2.txt', 'help MADAD\n')
    SC = '\n. take gul all-0.hm\n= take gul all-1.hm{w}\n= read gul --to rescue{w}\n= needs gul --to rescue{w}'; ev = evening(47, ['naseem', 'zarmina', 'gul'], 1)
    for i in (0, 1): shutil.copy(f'{ROOT}/check_inputs/s3/all-{i}.hm', f'{ROOT}/check_inputs/s8/all-{i}.hm'); shutil.copy(f'{ROOT}/check_inputs/s5/two1-{i}.hm', f'{ROOT}/check_inputs/s8/two1-{i}.hm')
    shutil.copy(f'{ROOT}/check_inputs/s3/hole.hm', f'{ROOT}/check_inputs/s8/hole.hm'); shutil.copy(f'{ROOT}/check_inputs/s7/mixed.hm', f'{ROOT}/check_inputs/s8/mixed.hm')
    scene('s8/urdu', ALL('gul') + '\ncp urdu.txt gul/words.txt' + SC.replace('{w}', '')); scene('s8/urdu_out', ALL('gul zarmina') + '\ncp urdu.txt gul/words.txt\ncp urdu.txt zarmina/words.txt' + ''.join(f'\n. take {n} two1-{i}.hm' for n in ('gul', 'zarmina') for i in (0, 1)) + '\n= read gul --to rescue\n= read zarmina --to rescue'); scene('s8/english', ALL('gul') + SC.replace('{w}', ''))
    scene('s8/hole', ALL('gul') + '\ncp some.txt gul/words.txt\n. take gul hole.hm\n= read gul --to rescue\n= take gul mixed.hm'); scene('s8/bad', ALL('gul') + '\n. say gul "x" --at "2027-01-10 05:00"\ncp bad.txt gul/words.txt\n= say gul "y" --at "2027-01-10 05:01"\nrm gul/words.txt\n= read gul\ncp bad2.txt gul/words.txt\n= read gul')
    scene('s8/file', ALL('gul') + '\ncp urdu.txt gul/words.txt' + SC.replace('{w}', ' --words some.txt') + '\n= needs gul --to rescue --words bad.txt')
    # s9
    OLD = ALL('naseem zarmina haji') + '\n. found naseem rescue zarmina.card2 haji.card --at "2027-02-01 12:00"\n. say naseem --to rescue "hut, 4 people" --place 30.2871,67.3010 --at "2027-02-01 12:10"\n. help naseem --to rescue "gully, ice" --place 30.28755,-0.00004 --at "2027-02-01 12:12"\n. say naseem --to rescue "no place here" --at "2027-02-01 12:15"\n. carry naseem a.hm\n. take zarmina a.hm\n. take haji a.hm\n. say zarmina --to rescue "on the road" --place -0.5,67 --at "2027-02-01 12:30"\n. carry zarmina b.hm\n. take naseem b.hm'
    scene('s9/haji', OLD + '\nonlooker --old haji.key a.hm b.hm'); scene('s9/both', OLD + '\n= read naseem --to rescue\n= read zarmina --to rescue'); scene('s9/wrongplace', ALL('naseem') + '\n= say naseem "x" --place 91,0 --at "2027-02-01 12:30"\n= say naseem "x" --place here --at "2027-02-01 12:30"\n= say naseem "south" --place -90,180 --at "2027-02-01 12:30"\n= read naseem')
    h = Hills(5, ['naseem', 'haji']); h.do('found', 'naseem', 'rescue', 'haji.card', '--at', T(0)); h.pass_('naseem', 'haji'); [h.do('say', n, f'from last winter {n}', '--to', 'rescue', '--at', T(5 + q)) for q, n in enumerate(('haji', 'naseem'))]; put('check_inputs/s9/last.hm', W.stick(h.things('naseem', 'haji'))); put('samples/haji/last.hm', W.stick(h.things('haji'))); put('samples/haji/haji.key', KEYS['haji']); put('samples/haji/haji.card', ME['haji'].card())
    scene('s9/last', ALL('naseem haji') + '\n. take naseem last.hm\n. say naseem --to rescue "this winter" --place 30.1,67.2 --at "2027-02-01 12:00"\n= read naseem --to rescue\n. carry naseem a.hm\nonlooker --old haji.key a.hm')
    v3 = lambda t, b: (lambda m: m + W.sign(st.seed, m))(b'HM' + bytes([3, t]) + rnd(8) + st.sign + rnd(12) + b); put('check_inputs/s9/future.hm', W.stick([v3(9, rnd(200)), v3(1, b''), v3(0, rnd(40))[:-1] + b'\0', b'HM\4' + rnd(50)])); scene('s9/future', ALL('naseem zarmina') + '\n= take naseem future.hm\n= read naseem\n. carry naseem a.hm\n= take zarmina a.hm')
    LONG = 'the path goes left of the big stone, then left of the small stone, then left again where the water is, and then you see the hut'
    NEW = ALL('naseem zarmina haji') + '\n. found naseem rescue zarmina.card2 --at "2027-02-01 12:00"\n' + '\n'.join(f'. say naseem --to rescue "{LONG} {k}" --place 30.2871,67.301{k} --at "2027-02-01 12:1{k}"' for k in range(4)) + '\n. carry naseem a.hm\n. take zarmina a.hm'
    scene('s9/allnew', NEW + '\nonlooker zarmina.key a.hm\nonlooker --old zarmina.key a.hm\n= read zarmina --to rescue'); scene('s9/hajicomes', NEW + '\n. add naseem rescue haji.card --at "2027-02-01 13:00"\n. say naseem --to rescue "Haji sahib is in" --place 30.2,67.3 --at "2027-02-01 13:01"\n. carry naseem b.hm\n. take zarmina b.hm\n. say zarmina --to rescue "salam Haji sahib" --at "2027-02-01 13:05"\n. carry zarmina c.hm\nonlooker --old haji.key c.hm\n= read zarmina --to rescue')
    scene('s9/renew', OLD + '\n. renew naseem rescue haji.card2 --at "2027-02-02 08:00"\n. say naseem --to rescue "new phone for Haji sahib" --at "2027-02-02 08:01"\n. carry naseem c.hm\n. take haji c.hm\n. take zarmina c.hm\nonlooker haji.key c.hm\n= read haji --to rescue\n= renew naseem rescue hina.card2 --at "2027-02-02 08:05"\n= card naseem')
    scene('s9/places', OLD + '\n. say naseem --to rescue "now at the spring" --place 30.3,67.31 --at "2027-02-01 14:10"\n. fix naseem --to rescue "now at the well" --at "2027-02-01 14:12"\n= places naseem --to rescue\n. remove naseem rescue zarmina --at "2027-02-01 15:00"\n= places naseem --to rescue')
    # s10
    h = Hills(9, ['naseem', 'zarmina', 'gul'], 2); h.do('found', 'naseem', 'rescue', 'zarmina.card', 'gul.card', '--at', T(0)); [h.pass_('naseem', x) for x in ('zarmina', 'gul')]; talk(h, ['naseem', 'zarmina', 'gul'], 40, 'rescue', {'gul': -20}, 101); put('check_inputs/s10/day.hm', W.stick(h.things('naseem', 'zarmina', 'gul')))
    scene('s10/day', ALL('gul') + f'\n. take gul day.hm\n= sheet gul --to rescue --from "{T(60)}" --at "{T(400)}"'); scene('s10/hour', ALL('gul') + f'\n. take gul day.hm\n= sheet gul --to rescue --from "{T(120)}" --at "{T(165)}"')
    scene('s10/nothing', ALL('gul') + f'\n. take gul day.hm\n= sheet gul --to rescue --from "{T(3000)}" --at "{T(3100)}"\n= sheet gul --to hut --from "{T(3000)}" --at "{T(3100)}"')
    scene('s10/wide', ALL('naseem gul') + f'\n. found naseem rescue gul.card2 --at "2027-02-01 12:00"\n. say naseem --to rescue "{LONG}" --at "2027-02-01 12:05"\n. say naseem --to rescue "{("برف گر رہی ہے اور سڑک بند ہے " * 5).strip()}" --at "2027-02-01 12:06"\n. need naseem --to rescue "{LONG[:70]}" --at "2027-02-01 12:07"\n. say naseem --to rescue "photo {"abcdefghij" * 15} end" --place 30.1,67.2 --at "2027-02-01 12:08"\n. say naseem --to rescue "{"x" * 50}" --at "2027-02-01 12:09"\n. say naseem --to rescue "{"y" * 51}" --at "2027-02-01 12:10"\n= sheet naseem --to rescue --from "2027-02-01 12:00" --at "2027-02-01 13:00"')
    scene('s10/night', ALL('naseem gul') + '\n. found naseem rescue gul.card2 --at "2027-02-01 12:00"\n. help naseem --to rescue "ice, two men" --place 30.1,67.2 --at "2027-02-01 23:50"\n. say naseem --to rescue "we see a light" --at "2027-02-02 00:10"\n. say naseem --to rescue "up there" --place 30.11,67.2 --at "2027-02-02 00:20"\n. calm naseem --to rescue "both down" --at "2027-02-02 03:00"\n. help naseem --to rescue "now the dog" --at "2027-02-02 03:10"\n= sheet naseem --to rescue --from "2027-02-01 22:00" --at "2027-02-02 04:00"')


UR = 'help = مدد\nmissing = (اس سے پہلے کچھ غائب ہے)\nfixed = (درست کیا)\noldkey = (پرانی چابی)\nremoved = آپ کو نکال دیا گیا\nneeds = چاہیے:\ngoes = جا رہا ہے:\ngoes-now = جا رہا ہے\nnobody = ابھی کوئی نہیں\ntoo = بھی\ntook = {n} نئے پیغام\nrefused = {n} رد\nhidden = {who} کے {n} پیغام نہیں دکھائے گئے\n'
main()
