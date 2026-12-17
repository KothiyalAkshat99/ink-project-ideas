#!/usr/bin/env python3
"""Reference model of cowright: all ten sessions. REF_ASOF=N: the program as it is after session N. REF_WRONG: one deliberate mistake."""
import json, os, re, sys, zlib
ASOF = int(os.environ.get('REF_ASOF') or 10); WRONG = os.environ.get('REF_WRONG', ''); READ = 0; NOTE = []
SPK = re.compile(r"([A-ZÀ-ÖØ-Þ][A-ZÀ-ÖØ-Þ' ]*): ")


class Stop(Exception): pass


def person(i): return i.split(':')[0].split('.')[0]
def split(i): p, n = i.split(':'); return p, int(n)
def key(c, i): return c, split(i)[0]
def enc(o): j = json.dumps(o, ensure_ascii=False, separators=(',', ':')); return f'{zlib.crc32(j.encode()):08x} {j}\n'


def good(o):
    return isinstance(o, dict) and isinstance(o.get('id'), str) and re.fullmatch(r'[a-z]+(\.\d+)?:\d+', o['id']) and type(o.get('count')) is int and isinstance(o.get('do'), str)


def parse(b, name):
    """-> things, raw bad lines"""
    global READ
    o = []; bad = []
    for l in b.split(b'\n'):
        if not l.strip(b'\r'): continue
        try:
            t = l.decode(); c, j = t[:8], t[9:]; x = json.loads(j) if zlib.crc32(j.encode()) == int(c, 16) else None
            if not good(x): x = None
        except (ValueError, UnicodeDecodeError, RecursionError): x = None
        if x is None: bad.append(l); continue
        READ += 1; o.append(x)
    if bad and ASOF < 10: raise Stop(f'{name} is broken')
    if bad: NOTE.append(f'{name}: {len(bad)} line{"s" * (len(bad) > 1)} cannot be read')
    return o, bad


class State:
    """everything that was done, worked out; can be merged and written down without the things themselves"""
    def __init__(s): s.places = {}; s.vers = {}; s.lplaces = {}; s.seen = {}; s.dead = set(); s.text = {}; s.canon = {}; s.sug = {}; s.close = {}; s.undo = {}; s.ren = {}; s.locks = {}; s.unl = set(); s.vcount = {}; s.n = 0

    def has(s, i): p, n = split(i); return n in s.seen.get(p, ())

    def ready(s, o): return (not o.get('after') or o['after'] in s.places) and ('line' not in o or o['line'] in s.vers)

    def put(s, o):
        i, d = o['id'], o['do']; p, n = split(i); s.seen.setdefault(p, set()).add(n); s.n += 1
        if d == 'add': s.places[i] = (i, o['count'], o['after']); s.vers[i] = set(); s.lplaces[i] = [i]
        if d == 'move': s.places[i] = (o['line'], o['count'], o['after']); s.lplaces[o['line']].append(i)
        if d in ('add', 'change'): s.text[i] = o['text']; s.vcount[i] = o['count']; i in s.dead or s.vers[o.get('line', i)].add(i)
        if d in ('change', 'cut'):
            for v in o['over']: s.dead.add(v); s.vers[o['line']].discard(v)
            if WRONG == 'lww' and d == 'change': s.vers[o['line']] = {max(s.vers[o['line']], key=lambda v: key(s.vcount[v], v))}
            if WRONG == 'cutwins' and d == 'cut': s.vers[o['line']] = set()
        if 'again' in o: s.canon[i] = o['again']
        if d == 'suggest': s.sug[i] = {k: o[k] for k in ('line', 'text', 'cut', 'why', 'count') if k in o}
        if 'closes' in o: s.close.setdefault(o['closes'], set()).add(i)
        if 'undoes' in o: s.undo.setdefault(o['undoes'], set()).add(i)
        if d == 'rename': s.ren.setdefault(o['who'], []).append((o['count'], split(i)[0], o['to'], i))
        if d == 'lock': s.locks[i] = (o['scene'], o['count'])
        if d == 'unlock': s.unl.add(o['lock'])

    def undone(s, i): return any(not s.undone(u) for u in s.undo.get(i, ()))

    def c(s, v): return s.canon.get(v, v)

    def merge(s, t):
        n0 = sum(map(len, s.seen.values()))
        for l, v in t.vers.items():
            m = s.vers.get(l)
            if m is None: s.vers[l] = {x for x in v if x not in s.dead}; s.lplaces[l] = []
            else: s.vers[l] = {x for x in v | m if (x in v or not t.has(x)) and (x in m or not s.has(x)) and x not in s.dead and x not in t.dead}
        for l in s.vers:
            if l not in t.vers: s.vers[l] -= t.dead
        for i, p in t.places.items():
            if i not in s.places: s.places[i] = p; s.lplaces[p[0]].append(i)
        s.dead |= t.dead; s.text.update(t.text); s.vcount.update(t.vcount); s.canon.update(t.canon); s.sug.update(t.sug); s.locks.update(t.locks); s.unl |= t.unl
        for a, b in ((s.close, t.close), (s.undo, t.undo)):
            for k, v in b.items(): a.setdefault(k, set()).update(v)
        for k, v in t.ren.items(): s.ren[k] = sorted(set(s.ren.get(k, [])) | set(v))
        for p, x in t.seen.items(): s.seen.setdefault(p, set()).update(x)
        s.n = sum(map(len, s.seen.values()))

    def dump(s, day):
        """small: numbers for ids, no words of versions that are gone"""
        pens = sorted({split(i)[0] for i in s.places} | set(s.seen) | {split(i)[0] for i in s.dead}); ix = {p: k for k, p in enumerate(pens)}; R = lambda i: [ix[split(i)[0]], split(i)[1]] if i else [-1, 0]; live = {v for x in s.vers.values() for v in x}
        pl = [R(i) + [c] + R(a) + (R(l) if l != i else []) for i, (l, c, a) in s.places.items()]; runs = {}
        for p, x in s.seen.items():
            r = runs[p] = []
            for n in sorted(x):
                if r and r[-1][1] == n - 1: r[-1][1] = n
                else: r.append([n, n])
        cl = s.close; un = {}; q = [x for v in cl.values() for x in v]
        for x in q:
            if x in s.undo: un[x] = sorted(s.undo[x]); q += un[x]
        return json.dumps(dict(pens=pens, places=pl, seen=runs, vers={l: {v: [s.vcount[v], s.text[v]] + ([s.canon[v]] if v in s.canon else []) for v in sorted(x)} for l, x in s.vers.items() if x}, dead=sorted(v for v in s.dead if not s.has(v)), sug=s.sug, close={k: sorted(v) for k, v in cl.items()}, undo=un, ren={k: sorted(v) for k, v in s.ren.items()}, day=day, n=s.n), ensure_ascii=False, separators=(',', ':'))

    @staticmethod
    def load(t):
        j = json.loads(t); s = State(); U = lambda k, n: f'{j["pens"][k]}:{n}' if k >= 0 else ''
        for p in j['places']: i = U(p[0], p[1]); l = U(p[5], p[6]) if len(p) > 5 else i; s.places[i] = (l, p[2], U(p[3], p[4])); s.lplaces.setdefault(l, []).append(i); s.vers.setdefault(l, set())
        for l, x in j['vers'].items():
            for v, q in x.items(): s.vers[l].add(v); s.vcount[v] = q[0]; s.text[v] = q[1]; len(q) > 2 and s.canon.__setitem__(v, q[2])
        s.seen = {p: {n for a, b in r for n in range(a, b + 1)} for p, r in j['seen'].items()}; s.dead = set(j['dead']); s.sug = j['sug']; s.close = {k: set(v) for k, v in j['close'].items()}; s.undo = {k: set(v) for k, v in j['undo'].items()}; s.ren = {k: [tuple(x) for x in v] for k, v in j['ren'].items()}; s.n = j['n']; s.day = j['day']; return s


class Play:
    def __init__(s, d, rescue=False):
        s.d = d
        if not os.path.exists(d + '/project.json'): raise Stop(f'{d} is no play')
        s.pj = json.load(open(d + '/project.json')); s.me = s.pj['me']; s.base = None; s.ops = []; s.pend = []; s.new = []; s.bad = []; s.add_pack = None
        if s.pj['format'] > (2 if ASOF >= 7 else 1): raise Stop('this folder is from a newer cowright')
        if os.path.exists(d + '/base.json') and not rescue:
            try: c, t = open(d + '/base.json', encoding='utf-8').read().split('\n', 1); assert int(c, 16) == zlib.crc32(t.encode()); s.base = State.load(t)
            except (ValueError, AssertionError): raise Stop('what tidy wrote (base.json) is broken. rescue needs packs of the others, the newest ones')
        s.st = s.base or State(); s.day = getattr(s.base, 'day', None); s.before = s.base.n if s.base else 0; s.raw = {}
        ops, s.bad = parse(open(d + '/log.jsonl', 'rb').read(), 'log.jsonl') if os.path.exists(d + '/log.jsonl') else ([], [])
        s.take(ops, True); s.st.day = s.day
        if ASOF >= 10 and WRONG != 'pen' and not rescue:
            mine = s.numbers()
            if s.bad or len(mine) < max(mine, default=0): s.pen()
        if ASOF >= 7 and (s.pj['format'] == 1 or os.path.exists(d + '/waiting.jsonl')):
            f = d + '/waiting.jsonl'; s.pj['format'] = 2
            if os.path.exists(f) and WRONG != 'forget':
                done = {o.get('waited') for o in s.ops if person(o['id']) == person(s.me)} if WRONG != 'twice' else set()
                for k, l in enumerate(open(f, encoding='utf-8').read().split('\n'), 1):
                    if l.strip() and k not in done: s.do(dict(json.loads(l[9:]), waited=k))
            s.save(); os.path.exists(f) and os.remove(f)

    def numbers(s): return s.st.seen.get(s.me, set()) | {split(o['id'])[1] for o in s.pend if split(o['id'])[0] == s.me}

    def pen(s):
        p = person(s.me); k = [int((x.split('.') + ['1'])[1]) for x in list(s.st.seen) + [split(o['id'])[0] for o in s.pend] + [s.me] if x.split('.')[0] == p]; s.me = s.pj['me'] = f'{p}.{max(k) + 1}'

    def take(s, ops, own=False):
        """things from a log or a pack -> how many are new"""
        st = s.st; n = 0; have = {o['id'] for o in s.pend}
        for o in ops:
            i = o['id']
            if i in s.raw and ASOF >= 10 and s.raw[i] != o: NOTE.append(f'{i} is there twice, and not the same')
            if i in have: continue
            if st.has(i):
                if own and i not in s.raw: s.raw[i] = o; s.ops.append(o)
                continue
            n += 1; s.raw[i] = o; s.ops.append(o); have.add(i); s.pend.append(o)
        w = {}; ready = []
        def need(o): return next((x for x, ok in ((o.get('after'), st.places), (o.get('line'), st.vers)) if x and x not in ok), None)
        q = s.pend[::-1]; s.pend = []
        while q:
            o = q.pop(); x = need(o)
            if x and WRONG != 'drop': w.setdefault(x, []).append(o); continue
            if x: continue
            st.put(o); q += w.pop(o['id'], [])[::-1]
        s.pend = [o for v in w.values() for o in v]; s.dirty(); return n

    def dirty(s): s._seq = s._kids = None

    # what it looks like
    def seq(s):
        """places in order"""
        if s._seq is None:
            kids = {}
            for i, (_, c, a) in s.st.places.items(): kids.setdefault(a, []).append((-c, split(i)[0], i))
            o = []; st = [x[2] for x in sorted(kids.get('', []), reverse=True)]
            while st: i = st.pop(); o.append(i); st += [x[2] for x in sorted(kids.get(i, []), reverse=True)]
            win = {l: s.win(l) for l in s.st.vers}; s._seq = [(i, s.st.places[i][0]) for i in o if win[s.st.places[i][0]] == i]
        return s._seq

    def win(s, l): return max(s.st.lplaces[l], key=lambda i: key(s.st.places[i][1], i))

    def lines(s): return [l for _, l in s.seq() if s.st.vers[l]]

    def vs(s, l, raw=False):
        """versions, the same words together: [(first id, words, writers)]"""
        o = {}
        for v in sorted(s.st.vers[l], key=lambda v: key(s.st.vcount[v], v)): o.setdefault(s.st.text[v], []).append(v)
        return [(v[0], t if raw else s.shown(t), v) for t, v in o.items()]

    def w(s, l): return s.vs(l)[0][1]

    def names(s):
        return {r: max(v)[2] for r, v in s.st.ren.items()} if ASOF >= 8 else {}

    def shown(s, t):
        m = SPK.match(t); n = s.names().get(m[1]) if m else None; return n + t[len(m[1]):] if n else t

    def root(s, t):
        m = SPK.match(t); r = [k for k, v in s.names().items() if m and v == m[1]]
        if WRONG == 'letters': return t
        return sorted(r)[0] + t[len(m[1]):] if r else t

    def scene(s, line=None, place=None):
        """heading line id in whose scene a line or place stands"""
        cur = None
        if place is not None and place not in {i for i, _ in s.seq()}: line = s.st.places[place][0] if place else line       # an empty place: where its line is now
        if place == '': return None
        for i, l in s.seq():
            if s.st.vers[l] and s.w(l).startswith('# '): cur = l
            if l == line or i == place: return cur
        return cur

    def holder(s, h):
        a = sorted((c, split(i)[0], i) for i, (sc, c) in s.st.locks.items() if sc == h and i not in s.st.unl); return a[0] if a else None

    # doing
    def nextid(s):
        return f'{s.me}:{max(s.numbers(), default=0) + 1}'

    def do(s, o):
        i = s.nextid(); c = 1 + max([x['count'] for x in s.pend] + [s.top()]); o = dict(id=i, count=c, **o); s.new.append(o); s.ops.append(o); s.raw[i] = o
        if s.st.ready(o): s.st.put(o)
        else: s.pend.append(o)
        s._top = c; s.dirty(); return o

    def top(s):
        if not hasattr(s, '_top') or s._top is None: s._top = max([c for _, c, _ in s.st.places.values()] + [o['count'] for o in s.ops] + list(s.st.vcount.values()) + [x[0] for v in s.st.ren.values() for x in v], default=0)
        return s._top

    def many(s, os_):
        if ASOF >= 5 and len(os_) > 1: f = s.nextid(); os_ = [dict(o, **{'with': f}) for o in os_]
        return [s.do(o) for o in os_]

    def save(s, joined=()):
        d = s.d
        if s.bad:
            open(d + '/broken.txt', 'ab').write(b''.join(x + b'\n' for x in s.bad)); s.bad = []
            open(d + '/log.new', 'w', encoding='utf-8').write(''.join(enc(o) for o in s.ops)); os.replace(d + '/log.new', d + '/log.jsonl')
        else: open(d + '/log.jsonl', 'a', encoding='utf-8').write(''.join(enc(o) for o in list(joined) + [o for o in s.new if o not in joined]))
        json.dump(s.pj, open(d + '/project.json', 'w')); s.new = []

    def writebase(s, st): t = st.dump(s.day); open(s.d + '/base.new', 'w', encoding='utf-8').write(f'{zlib.crc32(t.encode()):08x}\n{t}'); os.replace(s.d + '/base.new', s.d + '/base.json')

    def edit(s, o, where):
        """do it, or let it wait for a lock; o: things, where: scenes"""
        if 4 <= ASOF < 7:
            for h in where:
                k = h and s.holder(h)
                if k and k[1] != s.me:
                    open(s.d + '/waiting.jsonl', 'a', encoding='utf-8').write(''.join(enc(x) for x in o)); return [f"scene {s.heads().index(h) + 1} is {k[1]}'s, this waits"]
        s.many(o); s.save(); return []

    def heads(s): return [l for l in s.lines() if s.w(l).startswith('# ')]

    def release(s):
        """after a join: what waited and may be done now"""
        f = s.d + '/waiting.jsonl'
        if not os.path.exists(f) or ASOF >= 7: return 0
        stay = []; n = 0
        for l in open(f, encoding='utf-8').read().split('\n'):
            if not l: continue
            o = json.loads(l[9:]); sc = {s.scene(line=o['line']) if 'line' in o else None, s.scene(place=o['after']) if 'after' in o else None}
            if any(h and s.holder(h) and s.holder(h)[1] != s.me for h in sc): stay.append(l)
            else: s.do(o); n += 1
        open(f, 'w', encoding='utf-8').write(''.join(x + '\n' for x in stay)) if stay else os.remove(f); return n

    # undo
    def mine(s): o = [o for o in s.ops if person(o['id']) == person(s.me)]; return sorted(o, key=lambda o: (o['count'], len(split(o['id'])[0]), o['id']))

    def standing(s, l, v): return next((x for x in s.st.vers[l] if s.st.c(x) == s.st.c(v)), None)

    def label(s, l, own=None):
        ln = s.lines()
        if l in ln: return f'line {ln.index(l) + 1}'
        return f'"{own if own is not None else s.last(l)}"'

    def last(s, l):
        c = [o for o in s.ops if o['do'] == 'cut' and o['line'] == l]; c = max(c, key=lambda o: key(o['count'], o['id'])); v = sorted((v for v in c['over'] if v in s.st.text), key=lambda v: key(s.st.vcount[v], v)); return s.shown(s.st.text[v[0]]) if v else '?'

    def cutter(s, l): c = [o for o in s.ops if o['do'] == 'cut' and o['line'] == l]; return person(max(c, key=lambda o: key(o['count'], o['id']))['id']) if c else 'somebody'

    def back(s, o, vs, over):
        r = []
        for v in sorted((v for v in vs if v in s.st.text), key=lambda v: key(s.st.vcount[v], v)): r.append(dict(do='change', line=o['line'], over=over, text=s.st.text[v], again=s.st.c(v))); over = []
        return r

    def invert(s, o):
        """-> things that take o back, what to say"""
        d = o['do']; st = s.st
        if d in ('add', 'change'):
            l = o.get('line', o['id']); v = s.standing(l, o['id']); lab = s.label(l, s.shown(o['text']))
            if WRONG == 'mineonly': v = next(iter(st.vers[l]), None)
            if not v: who = person(s.vs(l)[0][0]) if st.vers[l] else None; return [], f'{d} of "{s.shown(o["text"])}", but ' + (f'{who} has written something else since' if who else f'{s.cutter(l)} has cut it since')
            if d == 'change' and [x for x in o['over'] if x in st.text]: return s.back(o, o['over'], [v]), f'{d} of {lab}'
            return [dict(do='cut', line=l, over=[v])], f'{d} of {lab}'
        if d == 'cut':
            t = sorted((v for v in o['over'] if v in st.text), key=lambda v: key(st.vcount[v], v)); t = f'cut of "{s.shown(st.text[t[0]]) if t else "?"}"'
            return ([], t + ', but it is back already') if st.vers[o['line']] else (s.back(o, o['over'], []), t)
        if d == 'move':
            l = o['line']; w = s.win(l); lab = f'move of {s.label(l)}'
            if st.c(w) != st.c(o['id']): return [], f'{lab}, but {person(w)} has moved it since'
            p = max((i for i in st.lplaces[l] if key(st.places[i][1], i) < key(st.places[o['id']][1], o['id'])), key=lambda i: key(st.places[i][1], i)); return [dict(do='move', line=l, after=p, again=st.c(p))], lab
        if d == 'suggest': return [dict(do='decline', closes=o['id'])], f'suggestion for {s.label(o["line"])}'
        if d == 'decline': l = st.sug.get(o['closes'], {}).get('line'); return [], f'decline for {s.label(l) if l else "?"}'
        if d == 'rename':
            r = sorted(st.ren[o['who']]); w = r[-1]
            if st.c(w[3]) != st.c(o['id']): return [], f'rename of {o["who"]}, but {person(w[3])} has renamed since'
            b = [x for x in r if x[:2] < (o['count'], split(o['id'])[0])]; return [dict(do='rename', who=o['who'], to=b[-1][2] if b else o['who'], again=st.c(b[-1][3]) if b else o['id'] + '-')], f'rename of {o["who"]}'
        return [], 'nothing'

    def revert(s, grp):
        out = []; say = []; f = s.nextid()
        for o in grp[::-1]:
            t, x = s.invert(o); say.append(x)
            for y in t or [dict(do='nothing')]: out.append(s.do(dict(y, undoes=o['id'])))
        if len(out) > 1:
            for o in out: o['with'] = f
        s.save(); return say

    def undo(s):
        m = [o for o in s.mine() if 'undoes' not in o and o['do'] not in ('lock', 'unlock', 'nothing') and not s.st.undone(o['id'])]
        if WRONG == 'anyone': m = [o for o in s.ops if 'undoes' not in o and not s.st.undone(o['id'])]
        if not m: raise Stop('nothing to undo')
        g = [o for o in m if o.get('with') == m[-1]['with']] if 'with' in m[-1] else m[-1:]; say = s.revert(g); return [f'undone: {say[0] if len(g) == 1 else f"{len(g)} things"}']

    def redo(s):
        g = None
        for o in s.mine()[::-1]:
            if 'undoes' not in o and o['do'] not in ('lock', 'unlock'): break
            t = s.raw.get(o.get('undoes'))
            if t and 'undoes' not in t and not s.st.undone(o['id']): g = o; break
        if not g: raise Stop('nothing to redo')
        s.revert([o for o in s.mine() if o.get('with') == g['with']] if 'with' in g else [g]); return ['redone']

    def opens(s):
        """open suggestions in order"""
        at = {l: k for k, l in enumerate(s.lines())}; o = []
        for i, x in s.st.sug.items():
            if any(not s.st.undone(c) for c in s.st.close.get(i, ())): continue
            o.append((at.get(x['line'], 10**9), x['count'], split(i)[0], i))
        return [i for *_, i in sorted(o)]


def cue(t): w = t.split(); return '  ... ' + ' '.join(w[-4:])


def run(argv):
    o = {}; r = []; it = iter(argv)
    for a in it:
        if a in ('--cut', '--stats'): o[a[2:]] = 1
        elif a in ('--scene', '--line', '--why', '--day'): o[a[2:]] = next(it, '')
        else: r.append(a)
    if not r or r[0] == '--help': return ['usage: cowright start|add|show|... FOLDER (docs/)']
    c = r[0]; d = r[1].rstrip('/'); since = dict(part=2, cast=2, pack=3, join=3, choose=3, lock=4, unlock=4, locks=4, undo=5, redo=5, suggest=6, suggestions=6, accept=6, decline=6, history=7, rename=8, mentions=8, tidy=9, rescue=10)
    if ASOF < since.get(c, 1): raise Stop(f'unknown command {c}')
    if c in ('lock', 'unlock', 'locks') and ASOF >= 7: raise Stop(f'{c} is gone (docs/NOLOCKS.md)')
    if c == 'start':
        if os.path.exists(d + '/project.json'): raise Stop('there is a play already')
        if not re.fullmatch('[a-z]+', r[2]): raise Stop('small letters only')
        os.makedirs(d, exist_ok=True); json.dump({'format': 2 if ASOF >= 7 else 1, 'me': r[2]}, open(d + '/project.json', 'w')); open(d + '/log.jsonl', 'w'); return []
    P = Play(d, c == 'rescue'); st = P.st; L = P.lines()
    def at(x, zero=False):
        n = int(x) if re.fullmatch(r'\d+', x) else -1
        if not (0 if zero else 1) <= n <= len(L): raise Stop(f'there is no line {x}')
        return L[n - 1] if n else None
    place = lambda l: P.win(l) if l else ''
    over = lambda l: sorted(st.vers[l], key=lambda v: key(st.vcount[v], v))
    if c == 'add':
        l = at(r[2], True); t = r[3].strip()
        if not t or '\n' in t: raise Stop('a line has words')
        return P.edit([dict(do='add', after=place(l), text=P.root(t))], [P.scene(line=l) if l else None])
    if c == 'read':
        a = place(L[-1]) if L else ''; t = [x.strip() for x in open(r[2], encoding='utf-8-sig').read().split('\n') if x.strip()]; n = P.nextid(); p, k = split(n); return P.edit([dict(do='add', after=f'{p}:{k + i - 1}' if i else a, text=P.root(x)) for i, x in enumerate(t)], [P.scene(line=L[-1]) if L else None])
    if c in ('change', 'cut', 'choose'):
        l = at(r[2])
        if c == 'cut': return P.edit([dict(do='cut', line=l, over=over(l))], [P.scene(line=l)])
        if c == 'choose':
            v = P.vs(l, True); k = ord(r[3]) - 97 if len(r[3]) == 1 else -1
            if not 0 <= k < len(v) or len(v) < 2: raise Stop(f'there is no {r[2]}{r[3]}')
            t = v[k][1]
        else: t = P.root(r[3].strip())
        if not t or '\n' in t: raise Stop('a line has words')
        return P.edit([dict(do='change', line=l, over=over(l), text=t)], [P.scene(line=l)])
    if c == 'move':
        l, to = at(r[2]), at(r[3], True); k = int(r[2]) - 1; g = [l]
        if P.w(l).startswith('# '):
            while k + 1 < len(L) and not P.w(L[k + 1]).startswith('# '): k += 1; g.append(L[k])
        if to in g: raise Stop('not behind itself')
        n = P.nextid(); p, q = split(n); return P.edit([dict(do='move', line=x, after=f'{p}:{q + i - 1}' if i else place(to)) for i, x in enumerate(g)], [P.scene(line=l), P.scene(line=to) if to else None])
    if c == 'show':
        out = []; sc = 0
        for n, l in enumerate(L, 1):
            v = P.vs(l); sc += v[0][1].startswith('# ')
            if 'scene' in o and sc != int(o['scene']): continue
            out += [f'{n:4d}  {v[0][1]}'] if len(v) == 1 else [f'{n:4d}{chr(97 + k)} {t}  [{", ".join(sorted({person(x) for x in w}))}]' for k, (_, t, w) in enumerate(v)]
        if P.pend and ASOF >= 3: out += ['', f'{len(P.pend)} thing{"s" * (len(P.pend) != 1)} wait{"s" * (len(P.pend) == 1)} for something that is not here']
        return out
    if c in ('part', 'cast'):
        sc = []; sp = lambda t: (SPK.match(t) or [None, None])[1]
        for l in L:
            t = P.w(l)
            if t.startswith('# ') or not sc: sc.append([])
            sc[-1].append(t)
        if c == 'part':
            n = ' '.join(r[2:]); out = [n]; pat = re.compile(r'(?<!\w)' + re.escape(n) + r'(?!\w)'); dr = lambda t: not t.startswith('# ') and not sp(t) and pat.search(t)
            if not any(sp(t) == n for s_ in sc for t in s_): raise Stop(f'nobody is called {n}')
            for s_ in sc:
                if not any(sp(t) == n or dr(t) for t in s_): continue
                out += ['']
                for k, t in enumerate(s_):
                    if t.startswith('# '): out.append(t)
                    elif sp(t) == n:
                        if k and not s_[k - 1].startswith('# ') and sp(s_[k - 1]) != n: out.append(cue(s_[k - 1]))
                        out.append(t)
                    elif dr(t): out.append(t)
            return out
        ln = {}; num = 0
        for s_ in sc:
            num += s_[0].startswith('# ')
            for t in s_:
                if sp(t): q = ln.setdefault(sp(t), [0, 0, []]); q[0] += 1; q[1] += len(t[len(sp(t)) + 2:].split()); num in q[2] or q[2].append(num)
        order = sorted(ln, key=lambda n: (-ln[n][0], n)); pr = [f'one actor could be: {a} and {b}' for i, a in enumerate(order) for b in order[i + 1:] if not set(ln[a][2]) & set(ln[b][2])]
        return [f'{n}: {ln[n][0]} line{"s" * (ln[n][0] != 1)}, {ln[n][1]} word{"s" * (ln[n][1] != 1)}, scene{"s" * (len(ln[n][2]) != 1)} ' + ' '.join(map(str, ln[n][2])) for n in order] + [''] + (pr or ['nobody can be doubled'])
    if c == 'pack':
        t = 'cowright-pack 1\n'
        if P.base: t = 'cowright-pack 2\n' + enc_base(P)
        open(r[2], 'w', encoding='utf-8').write(t + ''.join(enc(x) for x in P.ops)); return []
    if c in ('join', 'rescue'):
        n0 = total(P); files = r[2:]; big = False; joined = []
        for f in files:
            h, _, b = open(f, 'rb').read().partition(b'\n')
            if h not in (b'cowright-pack 1', b'cowright-pack 2'): raise Stop(f'{f} is no pack')
            if h[-1:] == b'2':
                x, _, b = b.partition(b'\n')
                try: crc, _, j = x.decode().partition(' '); assert int(crc, 16) == zlib.crc32(j.encode()); B = State.load(j); ok = True
                except (ValueError, AssertionError): NOTE.append(f'{os.path.basename(f)}: 1 line cannot be read'); ok = False
                if ok: P.st.merge(B); big = True; P.pend = [q for q in P.pend if not P.st.has(q['id'])]; P.day = P.day or B.day; P._top = None; P.dirty()
            ops, _ = parse(b, os.path.basename(f)); k = len(P.ops); P.take(ops); joined += P.ops[k:]
        P._top = None; n = total(P) - n0
        if big or P.base: s2 = P.st; s2.n = sum(map(len, s2.seen.values())); P.writebase(s2)
        if c == 'rescue':
            P.pen(); big or (os.path.exists(d + '/base.json') and os.remove(d + '/base.json')); P.save(joined); return [f'rescued: {total(P)} things']
        done = P.release(); P.save(joined); return [f'{n} new' + (f', {done} waiting done' if done else '')]
    if c in ('lock', 'unlock'):
        H = P.heads(); k = int(r[2])
        if not 1 <= k <= len(H): raise Stop(f'there is no scene {k}')
        h = P.holder(H[k - 1])
        if c == 'lock':
            if h: raise Stop(f"scene {k} is {h[1]}'s")
            P.do(dict(do='lock', scene=H[k - 1]))
        else:
            if not h or h[1] != P.me: raise Stop(f'scene {k} is not yours')
            P.do(dict(do='unlock', lock=h[2]))
        P.save(); return []
    if c == 'locks':
        x = [f'{k}  {P.w(h)}  {P.holder(h)[1]}' for k, h in enumerate(P.heads(), 1) if P.holder(h)] or ['no scene is locked']; f = d + '/waiting.jsonl'; n = open(f).read().count('\n') if os.path.exists(f) else 0; return x + (['', f'{n} thing{"s" * (n != 1)} wait{"s" * (n == 1)}'] if n else [])
    if c == 'undo': return P.undo()
    if c == 'redo': return P.redo()
    if c == 'suggest':
        l = at(r[2]); x = dict(do='suggest', line=l, **({'cut': True} if 'cut' in o else {'text': P.root(r[3].strip())})); o.get('why') and x.update(why=o['why']); P.do(x); P.save(); return []
    if c == 'suggestions':
        x = []
        for k, i in enumerate(P.opens(), 1): q = st.sug[i]; x.append(f'{k}  ' + (f'line {L.index(q["line"]) + 1}' if q['line'] in L else 'line cut') + f', {person(i)}: ' + ('cut it' if q.get('cut') else P.shown(q['text']))); q.get('why') and x.append('     ' + q['why'])
        return x or ['no suggestions']
    if c in ('accept', 'decline'):
        q = P.opens(); k = int(r[2])
        if not 1 <= k <= len(q): raise Stop(f'there is no suggestion {k}')
        i = q[k - 1]; g = st.sug[i]; l = g['line']; P.do(dict(do='decline', closes=i) if c == 'decline' else dict(do='cut', line=l, over=over(l), closes=i) if g.get('cut') else dict(do='change', line=l, over=over(l), text=g['text'], closes=i)); P.save(); return []
    if c == 'history':
        srt = lambda x: sorted(x, key=lambda q: key(q['count'], q['id'])); first = [f'before {P.day}: {P.before} things'] if P.base else []
        if 'cut' in o:
            return [f'{P.last(l) if any(q["do"] == "cut" and q["line"] == l for q in P.ops) else "?"}  [cut by {P.cutter(l)}]' for _, l in P.seq() if not st.vers[l] and any(q['do'] == 'cut' and q['line'] == l for q in P.ops)]
        l = at(o['line']); x = []
        for q in srt(P.ops):
            p = person(q['id']); dd = q['do']
            if q['id'] == l: x.append(f'{p} wrote: {P.shown(q["text"])}')
            elif q.get('line') == l and dd in ('change', 'cut', 'move'): x.append(f'{p} ' + {'change': f'changed it: {P.shown(q.get("text", ""))}', 'cut': 'cut it', 'move': 'moved it'}[dd])
            elif dd == 'lock' and q['scene'] == l: x.append(f'{p} locked the scene (that was possible then)')
            elif dd == 'unlock' and st.locks.get(q['lock'], [0])[0] == l: x.append(f'{p} unlocked the scene')
        return first + x
    if c == 'rename':
        a, b = r[2], r[3]; nm = P.names(); roots = {m[1] for l in L for _, t, _ in P.vs(l, True) for m in [SPK.match(t)] if m} | set(nm); who = [x for x in roots if nm.get(x, x) == a]
        if not who: raise Stop(f'nobody is called {a}')
        if any(nm.get(x, x) == b for x in roots if x not in who) or not SPK.fullmatch(b + ': '): raise Stop(f'{b} is somebody else')
        P.many([dict(do='rename', who=x, to=b) for x in sorted(who)]); P.save(); return []
    if c == 'mentions':
        pat = re.compile(r'(?<!\w)' + re.escape(r[2]) + r'(?!\w)', re.I); x = []
        for n, l in enumerate(L, 1):
            for _, t, _ in P.vs(l):
                m = SPK.match(t)
                if pat.search(t[len(m[0]):] if m else t): x.append(f'{n:4d}  {P.w(l)}'); break
        return x or ['nowhere']
    if c == 'tidy':
        if WRONG == 'forgetful': P.st.places = {i: p for i, p in P.st.places.items() if P.win(p[0]) == i and P.st.vers[p[0]]}
        P.day = o.get('day') or __import__('datetime').date.today().isoformat(); st.n = sum(map(len, st.seen.values())); P.writebase(st); open(d + '/log.jsonl', 'w', encoding='utf-8').write(''.join(enc(x) for x in P.pend)); P.save(); return []
    raise Stop(f'unknown command {c}')


def enc_base(P):
    t = P.st.dump(P.day); return f'{zlib.crc32(t.encode()):08x} {t}\n'


def total(P): return sum(map(len, P.st.seen.values())) + len(P.pend)


if __name__ == '__main__':
    rc = 0
    try: sys.stdout.write(''.join(x + '\n' for x in run(sys.argv[1:])))
    except (Stop, OSError, IndexError, ValueError, UnicodeDecodeError) as e: NOTE.append(str(e) if isinstance(e, Stop) else f'cowright: {e!r}'); rc = 1
    sys.stdout.flush(); sys.stderr.write(''.join(x + '\n' for x in dict.fromkeys(NOTE)) + (f'things read: {READ}\n' if '--stats' in sys.argv else '')); sys.exit(rc)
