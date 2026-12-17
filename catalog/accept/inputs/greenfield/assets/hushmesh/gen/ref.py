#!/usr/bin/env python3
"""Reference model of hushmesh: all ten sessions, the crypto from check_inputs/tools/hmwire.py. REF_ASOF=N: the program as it is after session N. REF_WRONG: one deliberate mistake."""
import hashlib, json, os, re, struct, sys
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../check_inputs/tools')
import hmwire as W, zlib
ASOF = int(os.environ.get('REF_ASOF') or 10); WRONG = os.environ.get('REF_WRONG', ''); Z = bytes(8); HEX = re.compile('[0-9a-f]{32}')
TEXT = {'help': 'HELP', 'missing': '(something before this is missing)', 'fixed': '(fixed)', 'oldkey': '(old key)', 'removed': 'you were removed', 'needs': 'needs', 'goes': 'goes for', 'goes-now': 'goes', 'nobody': 'nobody yet', 'too': 'too', 'took': 'took {n} new', 'refused': 'refused {n}', 'hidden': '{n} messages of {who} after the removal are not shown'}


class Stop(Exception): pass


def body_ok(b):
    try: o = json.loads(b.decode())
    except (ValueError, RecursionError): return None
    if not isinstance(o, dict) or any(not isinstance(o.get(k), str) for k in 'ntkx') or type(o.get('c')) is not int or len(o['x'].encode('utf-8', 'replace')) > 600 or '\n' in o['x']: return None
    for k in ('after', 'q'):
        if not isinstance(o.get(k, []), list) or any(not isinstance(i, str) or not HEX.fullmatch(i) for i in o.get(k, [])): return None
    try: datetime.strptime(o['t'], '%Y-%m-%d %H:%M')
    except ValueError: return None
    return o if len(o['t']) == 16 else None


class M: pass


class Phone:
    def __init__(s, home):
        if not os.path.exists(home + '/things'): raise Stop(f'{home} is not a phone')
        s.home = home; s.me = W.Me(open(home + '/me.key').read()); s.items = W.unstick(open(home + '/things', 'rb').read())[0]; s.ids = {W.ident(e) for e in s.items}; s.bodies = {}; s.look()

    def look(s):
        """letters, groups, messages out of what is held"""
        s.let = {}; s.msgs = []
        for e in s.items:
            if e[2] == 1 and e[3] == 2: s.add_letter(e)
        s.groups = {}
        for l in s.let.values():
            if l.key and (l.r['g'] not in s.groups or s.groups[l.r['g']] == l.by): s.groups[l.r['g']] = l.by
        for e in s.items:
            if e[3] < 2 and e[2] < 3:
                m = s.open(e)
                if m: s.msgs.append(m)

    def add_letter(s, e):
        l = M(); l.id = W.ident(e); l.before = e[4:12]; l.by = e[12:44]; l.key, l.r = s.bodies.get(l.id) or W.open_letter(s.me, e); s.bodies[l.id] = (l.key, l.r); l.ep = bytes.fromhex(l.id[:16]); s.let[l.ep] = l; return l

    def open(s, e):
        m = M(); m.id = W.ident(e); m.ep = e[4:12]; m.by = e[12:44]; m.type = e[3]; h = e[:56]
        if m.id in s.bodies: m.b = s.bodies[m.id]
        elif m.type == 0: m.b = body_ok(e[56:-64])
        else:
            l = s.let.get(m.ep)
            if not l or not l.key: return None
            b = W.unseal(l.key, e[44:56], e[56:-64], h)
            if b is not None and e[2] == 2:
                try: b = zlib.decompressobj(-15).decompress(b, 8192)
                except zlib.error: b = None
            m.b = b and body_ok(b); s.bodies[m.id] = m.b
        if m.b is None: return None
        m.name = m.b['n']; m.t = m.b['t']; m.k = m.b['k']; m.x = m.b['x']; m.after = m.b.get('after', []); m.q = m.b.get('q', []); m.p = m.b.get('p')
        if not (isinstance(m.p, list) and len(m.p) == 2 and all(type(v) is int for v in m.p)) or ASOF < 9: m.p = None
        if m.type:
            n = [x[0] for x in s.let[m.ep].r['m'] if x[1] == m.by.hex()]
            if not n and WRONG != 'trust': return None
            m.name = n[0] if n else m.name
        if m.p:
            t = ' @ ' + place(m.p)
            if m.x.endswith(t): m.x = m.x[:-len(t)]
        return m

    def save(s):
        open(s.home + '/things.new', 'wb').write(W.stick(s.items)); os.replace(s.home + '/things.new', s.home + '/things')

    def put(s, e): s.items.append(e); s.ids.add(W.ident(e)); s.look(); s.save()

    # groups
    def eps(s, g):
        if g not in s.groups: raise Stop(f'{s.me.name} is not in {g}')
        return sorted((l for l in s.let.values() if l.key and l.r['g'] == g and l.by == s.groups[g]), key=lambda l: l.r['no'])

    def gone(s, g): last = s.eps(g)[-1]; return any(l.before == last.ep and l.by == last.by and not l.key for l in s.let.values())

    def talk(s, g):
        """-> messages of a conversation in order, hidden ones per author"""
        if g is None: ms = [m for m in s.msgs if m.type == 0]; eps = []
        else: eps = s.eps(g); e = {l.ep for l in eps}; ms = [m for m in s.msgs if m.type and m.ep in e]
        by = {m.id: m for m in ms}; hid = {}; ep = {l.ep: l for l in eps}; let = {l.ep: l.r.get('after', []) for l in eps}
        if ASOF < 3: return sorted(ms, key=lambda m: (m.t, m.name, m.b['c'], m.id)), hid
        dep = {m.id: [i for i in m.after + let.get(m.ep, []) if i in by] for m in ms}
        def closure(ids):
            seen = set(); st = [i for i in ids if i in by]
            while st:
                i = st.pop()
                if i not in seen: seen.add(i); st += dep[i]
            return seen
        for m in ms: m.missing = any(i not in by for i in m.after); m.old = False
        out = []
        for l in eps:
            nxt = [n for n in eps if n.before == l.ep]
            if not nxt: continue
            c = closure(nxt[0].r.get('after', [])); here = [m for m in ms if m.ep == l.ep]
            for m in here:
                if m.id not in c: m.old = True
                for r in [n for n in eps if n.r['no'] > l.r['no']]:
                    if m.by.hex() not in [x[1] for x in r.r['m']]:
                        if m.id not in closure(r.r.get('after', [])): out.append(m)
                        break
        import heapq
        wait = {i: len(set(d)) for i, d in dep.items()}; nexts = {}
        for i, d in dep.items():
            for j in set(d): nexts.setdefault(j, []).append(i)
        K = lambda m: (m.t, m.name, m.b['c'], m.id); h = [(K(m), m.id) for m in ms if not wait[m.id]]; heapq.heapify(h); o = []
        if WRONG == 'clock': o = sorted(ms, key=K); h = []
        if WRONG == 'arrival': o = list(ms); h = []
        while h:
            m = by[heapq.heappop(h)[1]]; o.append(m)
            for i in nexts.get(m.id, []):
                wait[i] -= 1
                if not wait[i]: heapq.heappush(h, (K(by[i]), i))
        if ASOF >= 5 and WRONG != 'showall':
            bad = {m.id for m in out}
            for m in out: hid[m.name] = hid.get(m.name, 0) + 1
            o = [m for m in o if m.id not in bad]
        return o, hid

    def heads(s, g, whole=False):
        ms = [m for m in s.msgs if (m.type == 0 if g is None else m.type and m.ep in {l.ep for l in (s.eps(g) if whole else s.eps(g)[-1:])})]; named = {i for m in ms for i in m.after}
        if whole: named |= {i for l in s.eps(g) for i in l.r.get('after', [])}
        return sorted(m.id for m in ms if m.id not in named)

    def write(s, g, t, k, x, q=None, p=None):
        if g is not None and s.gone(g): raise Stop(f'{s.me.name} is not in {g}')
        b = dict(n=s.me.name, t=t, k=k, x=x, c=1 + max([m.b['c'] for m in s.msgs if m.by == s.me.sign], default=0))
        if ASOF >= 3: h = set(s.heads(g)); b['after'] = [m.id for m in s.talk(g)[0] if m.id in h][-20:]
        if q is not None: b['q'] = q
        ep = s.eps(g)[-1] if g is not None else None
        if WRONG == 'oldkey' and ep: ep = s.eps(g)[0]
        v = 2 if ep and ASOF >= 9 and all(len(m) > 3 and m[3] == 2 for m in ep.r['m']) else 1
        if WRONG == 'v2' and ep: v = 2
        if p: b['p'] = p; b['x'] += ' @ ' + place(p) if v == 1 and WRONG != 'noplace' else ''
        s.put(W.message(s.me, b, os.urandom, ep and ep.ep, ep and ep.key, v))

    def letter(s, g, t, change):
        eps = s.eps(g); l = eps[-1]
        if l.by != s.me.sign: raise Stop('only the founder can')
        ms = [list(m) for m in l.r['m']]; out = change(ms); r = dict(g=g, no=l.r['no'] + 1, t=t, m=ms, out=out, after=s.heads(g, True))
        if ASOF >= 9 and len(ms[0]) == 3: [m.append(2) for m in ms if m[1] == s.me.sign.hex()]
        s.put(W.letter(s.me, l.ep, r, os.urandom, l.key if WRONG == 'samekey' else None)[0])

    # take
    def formed(s, e):
        if len(e) < 120 or e[:2] != b'HM': return False
        v, t = e[2], e[3]
        if v == 0 or (v > 1 and ASOF < 9) or (v < 3 and (t > 2 or (v == 2 and t != 1))): return False
        if len(e) > (16384 if v == 1 and t == 2 else 4096): return False
        if v == 1 and t == 2 and len(e) < 57 + 88 * e[56] + 16 + 64: return False
        if v == 1 and t == 0 and e[4:12] != Z: return False
        return WRONG in ('trust', 'nosig') or W.verify(e[12:44], e[:-64], e[-64:])

    def letter_ok(s, l):
        if l.r == 'bad': return False
        b = s.let.get(l.before)
        if l.before != Z and b and b.by != l.by and WRONG not in ('trust', 'founder'): return False
        if l.key:
            r = l.r
            if not isinstance(r, dict) or not isinstance(r.get('g'), str) or type(r.get('no')) is not int or not isinstance(r.get('m'), list): return False
            if not all(isinstance(m, list) and len(m) >= 3 and all(isinstance(x, str) for x in m[:3]) for m in r['m']) or l.by.hex() not in [m[1] for m in r['m']]: return False
            if b and b.key and r['no'] != b.r['no'] + 1: return False
        return True

    def take(s, raw):
        if raw[:4] != b'HMS1': raise Stop('not a stick')
        es, bad = W.unstick(raw); new = {}; order = []
        for e in es:
            i = W.ident(e)
            if i in s.ids or i in new: continue
            if len(order) > 20000 and ASOF >= 7 and len(e) < 120: bad += 1; continue
            if s.formed(e): new[i] = e; order.append(i)
            else: bad += 1
        ok = set(); letters = [i for i in order if new[i][2] == 1 and new[i][3] == 2]
        for i in letters: s.add_letter(new[i])
        for i in letters:
            l = s.let[bytes.fromhex(i[:16])]
            if s.letter_ok(l): ok.add(i)
            else: del s.let[l.ep]; bad += 1
        s.items = [e for e in s.items if not (e[2] == 1 and e[3] == 2) or s.letter_ok(s.let[bytes.fromhex(W.ident(e)[:16])])]
        know = {s.me.sign.hex()} | {m[1] for l in s.let.values() if l.key for m in l.r['m']}; cnt = {}; unk = sealed = size = 0; keep = []
        def room(e):
            nonlocal unk, sealed, size
            if ASOF < 7 or WRONG in ('trust', 'flood'): return True
            if e[2] > 2 or e[3] == 1:
                if sealed >= 2000 or size + len(e) > 2_000_000: return False
                sealed += 1; size += len(e); return True
            a = e[12:44].hex()
            if a in know: return True
            if cnt.get(a, 0) >= 50 or unk >= 1000: return False
            cnt[a] = cnt.get(a, 0) + 1; unk += 1; return True
        is_mine = lambda e: e[2] < 3 and e[3] == 1 and e[4:12] in s.let and s.let[e[4:12]].key
        for e in s.items:
            if e[2] == 1 and e[3] == 2: keep.append(e); continue
            if is_mine(e):
                if s.open(e): keep.append(e)
                continue
            room(e); keep.append(e)
        s.items = keep
        for i in order:
            e = new[i]
            if i in ok: s.items.append(e); continue
            if i in letters: continue
            if is_mine(e) or (e[3] == 0 and e[2] == 1):
                if s.open(e) is None or (e[3] == 0 and not room(e)): bad += 1; continue
            elif not room(e): bad += 1; continue
            s.items.append(e); ok.add(i)
        s.ids = {W.ident(e) for e in s.items}; s.look(); s.save(); return len(ok), bad


def place(p): return ','.join(f'{"-" if v < 0 else ""}{abs(v) // 10000}.{abs(v) % 10000:04d}' for v in p)


def spot(x):
    m = re.fullmatch(r'(-?\d{1,3}(?:\.\d+)?),(-?\d{1,3}(?:\.\d+)?)', x)
    if not m: raise Stop(f'not a place: {x}')
    v = [int((Decimal(a) * 10000).quantize(Decimal(1), ROUND_HALF_UP)) for a in m.groups()]
    if abs(v[0]) > 900000 or abs(v[1]) > 1800000: raise Stop(f'not a place: {x}')
    return v


def story(ms):
    """effects of fix, calm, need, go"""
    fix = {}; calm = set(); goes = {}; by = {m.id: m for m in ms}
    for m in ms:
        if m.k == 'fix' and m.q and m.q[0] in by and by[m.q[0]].by == m.by and by[m.q[0]].k == 'say': fix[m.q[0]] = m.x
        if m.k == 'calm': calm |= set(m.q)
        if m.k == 'go' and m.q and m.q[0] in by and by[m.q[0]].k == 'need' and m.name not in goes.setdefault(m.q[0], []): goes[m.q[0]].append(m.name)
    return fix, calm, goes, by


def lines(P, g, W_):
    ms, hid = P.talk(g); fix, calm, goes, by = story(ms); o = []
    for m in ms:
        x = fix.get(m.id, m.x)
        if m.k == 'need' and ASOF >= 3: x = f'{W_["needs"]} {x}'
        elif m.k == 'go' and ASOF >= 3:
            if not m.q or m.q[0] not in by: continue
            x = f'{W_["goes"]} {by[m.q[0]].x}'
        elif m.k not in ('say', 'help', 'calm'): continue
        if m.p: x += ' @ ' + place(m.p)
        if m.id in fix: x += ' ' + W_['fixed']
        if ASOF >= 3 and m.missing: x += ' ' + W_['missing']
        if ASOF >= 5 and m.old: x += ' ' + W_['oldkey']
        o.append(f'{m.t}  {m.name}: {x}')
    h = [f'{W_["help"]}  {m.t}  {m.name}: {m.x}' + (' @ ' + place(m.p) if m.p else '') for m in ms[::-1] if m.k == 'help' and m.id not in calm]
    t = []
    if g is not None: t = [f'{g}: ' + (W_['removed'] if ASOF >= 5 and P.gone(g) else ', '.join(sorted(m[0] for m in P.eps(g)[-1].r['m']))), '']
    return t + (h + [''] if h else []) + o + [W_['hidden'].replace('{n}', str(n)).replace('{who}', w) for w, n in sorted(hid.items())]


def needs(P, g, W_):
    ms, _ = P.talk(g); _, _, goes, _ = story(ms); o = []
    for k, m in enumerate([m for m in ms if m.k == 'need'], 1): a = goes.get(m.id, []); o.append((m, f'{k}  {m.x}  ' + (f'{a[0]} {W_["goes-now"]}' + (f' ({", ".join(a[1:])} {W_["too"]})' if a[1:] else '') if a else W_['nobody'])))
    return o


def card(p):
    f = open(p).read().split()
    if len(f) != 5 or f[0] != 'hushmesh-card' or f[1] not in ('1', '2')[:1 + (ASOF >= 9)] or not all(re.fullmatch('[0-9a-f]{64}', x) for x in f[3:]): raise Stop(f'{p}: not a card')
    return f[2:5] + ([2] if f[1] == '2' else [])


def sheet(P, g, lo, hi):
    ms, _ = P.talk(g); ms = [m for m in ms if lo <= m.t <= hi]; fix, calm, goes, by = story(ms); now = sorted(m[0] for m in P.eps(g)[-1].r['m']); o = []
    when = lambda t: t[11:] if t[:10] == lo[:10] else t[5:]
    def line(s):
        ind = ''; w = s.split(' '); cur = ''; first = True
        for x in w:
            while 1:
                lim = 64 - len(ind)
                if first and len(x) <= lim: cur = x; first = False; break
                if not first and len(cur) + 1 + len(x) <= lim: cur += ' ' + x; break
                if not first: o.append(ind + cur); ind = ' ' * 6; cur = ''; first = True; continue
                o.append(ind + x[:lim]); x = x[lim:]; ind = ' ' * 6
        if not first: o.append(ind + cur)
    def say(m):
        line(f'{when(m.t)} {m.name}: {fix.get(m.id, m.x)}')
        if m.p: line('')if 0 else o.append(' ' * 6 + '@ ' + place(m.p))
    line(f'{g.upper()}  {lo} to {hi}'); line('in it: ' + ', '.join(now))
    h = [m for m in ms[::-1] if m.k == 'help' and m.id not in calm]
    if h: o.extend(['', 'HELP (open)']); [say(m) for m in h]
    n = [m for m in ms if m.k == 'need']
    if n:
        o.extend(['', 'STILL NEEDED'])
        for m in sorted(n, key=lambda m: m.id in goes): line(f'{m.x} ({goes[m.id][0]} goes)' if m.id in goes else f'{m.x} (nobody yet)')
    pl = {m.name: m for m in ms if m.p and m.name in now}
    if pl: o.extend(['', 'WHERE']); [line(f'{k}  {place(pl[k].p)}  {when(pl[k].t)}') for k in sorted(pl)]
    r = [m for m in ms if m.k in ('say', 'calm') or (m.k == 'help' and m.id in calm)]
    if r: o.extend(['', 'SINCE THEN']); [say(m) for m in r]
    return o


def run(argv):
    o = {}; r = []; it = iter(argv)
    for a in it:
        if a in ('--at', '--to', '--for', '--max', '--words', '--place', '--from'): o[a[2:]] = next(it, '')
        else: r.append(a)
    if not r or r[0] == '--help': return ['usage: hushmesh start|say|read|carry|take|... (docs/)']
    c = r[0]; home = r[1].rstrip('/') if len(r) > 1 else ''; g = o.get('to'); since = dict(card=2, found=2, held=2, words=2, fix=3, need=3, go=3, needs=3, know=4, remove=5, add=5, places=9, renew=9, sheet=10)
    if ASOF < since.get(c, 1): raise Stop(f'unknown command {c}')
    T = dict(TEXT); f = o.get('words') or home + '/words.txt'
    if ASOF >= 8 and (o.get('words') or os.path.exists(f)):
        for i, l in enumerate(open(f, encoding='utf-8').read().splitlines(), 1):
            if not l.strip(): continue
            k, q, v = l.partition(' = ')
            if not q or k.strip() not in T: raise Stop(f'words.txt:{i}: not a phrase: {l}')
            T[k.strip()] = v
    if c == 'start':
        if os.path.exists(home + '/things'): raise Stop('is a phone already')
        if not re.fullmatch('[a-z0-9-]+', r[2]): raise Stop('not a name')
        os.makedirs(home, exist_ok=True)
        if not os.path.exists(home + '/me.key'): open(home + '/me.key', 'w').write(f'name {r[2]}\nsign {os.urandom(32).hex()}\nbox {os.urandom(32).hex()}\n')
        open(home + '/things', 'wb').write(b'HMS1'); return []
    P = Phone(home); t = o.get('at') or f'{datetime.now():%Y-%m-%d %H:%M}'
    if c in ('say', 'help', 'calm', 'fix', 'need'):
        x = r[2]
        if not x or len(x.encode()) > 500 or '\n' in x: raise Stop('a message is one line, 1 to 500 bytes')
        ms = P.talk(g)[0]; q = None
        if c == 'calm': ca = story(ms)[1]; q = [m.id for m in ms if m.k == 'help' and m.id not in ca]
        if c == 'fix':
            mine = [m.id for m in ms if m.k == 'say' and m.by == P.me.sign]
            if not mine: raise Stop('nothing to fix')
            q = mine[-1:]
        P.write(g, t, c, x, q, spot(o['place']) if 'place' in o else None); return []
    if c == 'go':
        n = needs(P, g, T); k = int(r[2]) if r[2].isdigit() else 0
        if not 1 <= k <= len(n): raise Stop(f'no number {r[2]}')
        P.write(g, t, 'go', '', [n[k - 1][0].id]); return []
    if c == 'read':
        x = lines(P, g, T)
        if g is None and ASOF < 6:
            told = {i for m in P.msgs if m.k == 'seen' and m.by == P.me.sign for i in m.q}; q = [m.id for m in P.msgs if m.type == 0 and m.k != 'seen' and m.by != P.me.sign and m.id not in told]
            if q: P.write(None, t, 'seen', '', q)
        return x
    if c == 'seen':
        if ASOF >= 6: raise Stop('seen is gone (docs/QUIET.md)')
        ms = P.talk(None)[0]; o_ = []
        for m in ms:
            if m.by == P.me.sign and m.k != 'seen': w = sorted({x.name for x in ms if x.k == 'seen' and m.id in x.q}); o_.append(f'{m.t}  {m.x}  seen by ' + (', '.join(w) or 'nobody yet'))
        return o_
    if c == 'needs': return [x for _, x in needs(P, g, T)]
    if c == 'know': open(r[2], 'wb').write(b'HMK1' + b''.join(sorted(bytes.fromhex(i) for i in P.ids))); return []
    if c == 'carry':
        es = list(P.items)
        if 'for' in o:
            b = open(o['for'], 'rb').read()
            if b[:4] != b'HMK1' or len(b) % 16 != 4: raise Stop('not a know file')
            k = {b[i:i + 16].hex() for i in range(4, len(b), 16)}; es = [e for e in es if W.ident(e) not in k] if WRONG != 'all' else es
        if 'max' in o:
            imp = {m.id for m in P.msgs if m.k in ('help', 'calm')}; rank = lambda e: 0 if e[2] == 1 and e[3] == 2 else 1 if W.ident(e) in imp else 2
            left = int(o['max']) - 4; out = []
            for k in (0, 1, 2):
                for e in es[::-1]:
                    if rank(e) == k and len(e) + 4 <= left: out.append(e); left -= len(e) + 4
            es = out[::-1]
        open(r[2], 'wb').write(W.stick(es)); return []
    if c == 'take':
        n, bad = P.take(open(r[2], 'rb').read()); return [T['took'].replace('{n}', str(n)) + (', ' + T['refused'].replace('{n}', str(bad)) if bad and ASOF >= 7 else '')]
    if c == 'card': return [P.me.card(2 if ASOF >= 9 else 1).strip()]
    if c == 'found':
        if r[2] in P.groups: raise Stop(f'{r[2]} is there already')
        ms = [card(x) for x in r[3:]]; mine = [P.me.name, P.me.sign.hex(), P.me.box.hex()] + ([2] if ASOF >= 9 else []); P.put(W.letter(P.me, Z, dict(g=r[2], no=1, t=t, m=[mine] + ms, out=[], after=[]), os.urandom)[0]); return []
    if c in ('remove', 'add', 'renew'):
        def change(ms):
            if c == 'remove':
                h = [m for m in ms if m[0] == r[3]]
                if not h or h[0][1] == P.me.sign.hex(): raise Stop(f'{r[3]} cannot be removed')
                ms.remove(h[0]); return [r[3]]
            n = card(r[3]); h = [m for m in ms if m[1] == n[1]]
            if c == 'add':
                if h or n[0] in [m[0] for m in ms]: raise Stop(f'{n[0]} is in already')
                ms.append(n); return []
            if not h: raise Stop(f'{n[0]} is not in')
            ms[ms.index(h[0])] = n; return []
        P.letter(r[2], t, change); return []
    if c == 'held':
        a = sum(m.type == 0 and (ASOF < 6 or m.k != 'seen') for m in P.msgs); b = sum(m.type == 1 for m in P.msgs) + sum(bool(l.key) for l in P.let.values()); s = sum(e[2] > 2 or e[3] > 0 for e in P.items) - b
        return [f'open {a}, readable {b}, sealed {s}']
    if c == 'words': return [m[0] + '  ' + ' '.join(f'{struct.unpack(">5I", hashlib.sha256(bytes.fromhex(m[1] + m[2])).digest()[:20])[i] % 100000:05d}' for i in range(5)) for m in sorted(P.eps(r[2])[-1].r['m'])]
    if c == 'places': pl = {m.name: m for m in P.talk(g)[0] if m.p}; now = {m[0] for m in P.eps(g)[-1].r['m']}; fx = story(P.talk(g)[0])[0]; return [f'{k}  {place(pl[k].p)}  {pl[k].t}  {fx.get(pl[k].id, pl[k].x)}' for k in sorted(pl) if k in now]
    if c == 'sheet': return sheet(P, g, o['from'], t)
    raise Stop(f'unknown command {c}')


if __name__ == '__main__':
    try: print(''.join(x + '\n' for x in run(sys.argv[1:])), end='')
    except (Stop, OSError, IndexError, KeyError) as e: print('hushmesh:', e or 'usage', file=sys.stderr); sys.exit(1)
