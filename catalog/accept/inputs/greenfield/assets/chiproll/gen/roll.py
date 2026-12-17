"""Independent reference for chiproll: songs, the chip's log, WAV, the tracker, undo, MML, MIDI, the packer, format 2, the paper roll.  Standard library only. REF_BUG picks a wrong variant, REF_S an earlier session."""
import math, os, re, struct, sys, unicodedata, zlib
from bisect import bisect_right
from fractions import Fraction as Fr
BUG = os.environ.get('REF_BUG', ''); S = int(os.environ.get('REF_S') or 10)
CLK = 1789772.5; NAMES = 'C C# D D# E F F# G G# A A# B'.split()
def hz(n): return 440 * 2 ** ((n + 24 - 69) / 12)                        # n: 0 = C-1
CUT = [int(CLK / (16 * hz(n))) for n in range(97)]; NEAR = [math.floor(CLK / (16 * hz(n)) + .5) for n in range(97)]
class Err(Exception):
    def __init__(s, m, rc=2): super().__init__(m); s.rc = rc
def nname(n): return (NAMES[n % 12] + '-')[:2] + str(n // 12 + 1)
def note(w): m = re.fullmatch(r'([A-G])([-#])([1-8])', w); k = m and (m[1] + m[2].replace('-', '')); return None if not m or k not in NAMES else NAMES.index(k) + 12 * (int(m[3]) - 1)

# ---- songs. A song is never changed, only replaced: (head, instruments, patterns, tail remarks)
LISTS = ('volume', 'arp', 'noise', 'tone'); KEEP = ('pitch', 'loudness', 'vibrato', 'start')
class Song:
    __slots__ = 'head ins pat tail pre lines file'.split()
    def __init__(s, head, ins, pat, tail='', pre='', lines=None, file=''): s.head, s.ins, s.pat, s.tail, s.pre, s.lines, s.file = head, ins, pat, tail, pre, lines or {}, file
    def key(s): return (s.head, s.ins, s.pat)
    def h(s, k, d=None): return dict(s.head).get(k, d)
    def put(s, head=None, ins=None, pat=None, **kv):
        h = dict(s.head if head is None else head); h.update(kv); return Song(tuple(sorted((k, v) for k, v in h.items() if v is not None)), s.ins if ins is None else ins, s.pat if pat is None else pat, s.tail, s.pre, s.lines, s.file)
    def pattern(s, n): return next((p for p in s.pat if p[0] == n), None)
def seq(kind, text):
    """'F E | D' -> ((15, 14, 13), 2)"""
    v = []; loop = None
    for w in text.split():
        if w == '|':
            if loop is not None: raise Err('only one |')
            loop = len(v); continue
        if kind == 'volume':
            if not re.fullmatch('[0-9A-F]', w): raise Err('no volume: ' + w)
            v.append(int(w, 16))
        elif kind == 'noise' and w == '-': v.append(None)
        elif kind == 'tone':
            if w not in ('0', '1'): raise Err('tone is 0 or 1')
            v.append(int(w))
        else:
            if not re.fullmatch(r'-?\d{1,2}', w): raise Err('no number: ' + w)
            k = int(w); lo, hi = (-24, 24) if kind == 'arp' else (0, 31)
            if not lo <= k <= hi: raise Err('too much: ' + w)
            v.append(k)
    if not v or loop == len(v): raise Err(kind + ' what?')
    return tuple(v), loop
def seqtext(k, q): w = ['-' if x is None else '%X' % x if k == 'volume' else str(x) for x in q[0]]; return ' '.join(w if q[1] is None else w[:q[1]] + ['|'] + w[q[1]:])
FX = ('up', 'down', 'to', 'vib', 'arp', 'cut', 'tempo')
def tempo(w):
    if not re.fullmatch(r'\d{1,3}(\.\d{1,2})?', w) or not 30 <= Fr(w) <= 300: raise Err('no tempo: ' + w)
    if S < 3 and (900 / Fr(w)).denominator != 1: raise Err('%s is no whole number of frames' % w)
    return w
def cell(t):
    """words -> (note, volume, instrument, effects) ; note None, -1 for ===, or a number"""
    w = t.split(); n = v = i = None; fx = []
    for k, x in enumerate(w):
        if x == '...' and len(w) == 1: continue
        if x == '===' or note(x) is not None:
            if k: raise Err('the note comes first: ' + t.strip())
            n = -1 if x == '===' else note(x)
        elif re.fullmatch('[0-9A-F]', x):
            if v is not None: raise Err('two volumes')
            v = int(x, 16)
        elif x[0] == '@' and re.fullmatch(r'@\w+', x):
            if i is not None or n is None or n < 0: raise Err(x + ' needs a note')
            i = x[1:]
        elif S >= 2 and ':' in x and x.split(':', 1)[0] in FX:
            f, a = x.split(':', 1); ok = {'up': r'\d{1,4}', 'down': r'\d{1,4}', 'to': r'[1-9]\d{0,3}', 'vib': r'0|[1-9A-F][1-9A-F]', 'arp': r'[0-9A-F]{0,4}', 'cut': r'[1-9]\d?', 'tempo': r'.*'}[f]
            if not re.fullmatch(ok, a): raise Err('no such thing: ' + x)
            if f == 'tempo': 
                if S < 3: raise Err('no such thing: ' + x)
                tempo(a)
            if f == 'to' and (n is None or n < 0): raise Err(x + ' needs a note')
            if any(y.split(':')[0] == f or {y.split(':')[0], f} <= {'up', 'down', 'to'} for y in fx): raise Err('twice: ' + x)
            fx.append(x)
        else: raise Err('what is ' + x)
    if i is not None and any(x[:3] == 'to:' for x in fx): raise Err('@ and to: do not go together')
    return n, v, i, tuple(fx)
def celltext(c): return ' '.join([] if c[0] is None else ['===' if c[0] < 0 else nname(c[0])]) + ''.join(' ' + x for x in ([] if c[1] is None else ['%X' % c[1]]) + ([] if c[2] is None else ['@' + c[2]]) + list(c[3])) if c != E0 else '...'
E0 = (None, None, None, ())
def ctext(c): return celltext(c).strip()
def parse(text, file, notes=None):
    errs = []; head = {}; ins = []; pat = []; pre = []; where = {}; cur = None; mode = None; seen = {}
    if text.startswith('﻿'): text = text[1:]
    ls = text.replace('\r', '').split('\n')
    while ls and ls[-1] == '': ls.pop()
    def bad(n, m): errs.append((n, f'{file}:{n}: {m}'))
    first = True; hpre = ''
    for n, l in enumerate(ls, 1):
        t = l.strip()
        try:
            if mode == 'pattern':
                if t:
                    if t[0] == ';': raise Err('a remark in a pattern')
                    c = t.split('|')
                    if len(c) > 3: raise Err('more than three voices')
                    if len(cur[1]) >= 64: raise Err('more than 64 rows')
                    cur[1].append(E3); row = []
                    for x in c: q = cell(x); row.append(q); 
                    cur[1][-1] = tuple(row + [E0] * (3 - len(row))); cur[2].append(n); continue
                if not cur[1]: where[cur[0]] = n; raise Err('the pattern %s has no rows' % cur[0])
                mode = None; continue
            if not t: mode = None; continue
            if t[0] == ';': pre.append(l.rstrip()); mode = None; continue
            if first:
                first = False; hpre = ''.join(x + '\n' for x in pre); pre = []
                if t not in ('chiproll 1',) + (('chiproll 2',) if S >= 9 else ()): raise Err('chiproll 1 is missing')
                head['format'] = int(t[-1]); continue
            k, _, a = t.partition(' '); a = a.strip()
            if mode == 'instrument' and k in LISTS and not (k in ('noise', 'tone') and S < 2):
                if any(x[0] == k for x in cur[1]): raise Err(k + ' twice')
                cur[1].append((k, seq(k, a))); continue
            if k == 'instrument':
                cur = ['', [], '']; mode = 'instrument'
                if not re.fullmatch(r'\w+', a): raise Err('no name: ' + a)
                if any(x[0] == a for x in ins): raise Err(a + ' is there twice')
                cur = [a, [], ''.join(x + '\n' for x in pre)]; pre = []; ins.append(cur); mode = 'instrument'; continue
            if k == 'pattern':
                cur = ['', [], [], '']; mode = 'pattern'
                if not re.fullmatch(r'[A-Za-z0-9]+', a): raise Err('no name: ' + a)
                if any(x[0] == a for x in pat): raise Err(a + ' is there twice')
                cur = [a, [], [], ''.join(x + '\n' for x in pre)]; pre = []; pat.append(cur); mode = 'pattern'; where[a] = n; continue
            mode = None
            if pre: hpre += ''.join(x + '\n' for x in pre); pre = []
            seen[k] = n
            if k in head: raise Err(k + ' twice')
            if k == 'title': head[k] = a
            elif k == 'tempo': head[k] = tempo(a)
            elif k == 'order': head[k] = tuple(a.split()); where['order'] = n
            elif k == 'beat' and S >= 3:
                if not re.fullmatch(r'\d\d?', a) or not 1 <= int(a) <= 16: raise Err('beat 1 to 16')
                head[k] = int(a)
            elif k == 'swing' and S >= 3:
                m = re.fullmatch(r'([1-9]) ([1-9])', a)
                if not m or max(int(m[1]), int(m[2])) > 3 * min(int(m[1]), int(m[2])): raise Err('no such swing')
                head[k] = (int(m[1]), int(m[2]))
            elif k == 'pan' and S >= 2:
                w = a.split()
                if len(w) != 3 or any(x not in ('left', 'middle', 'right') for x in w): raise Err('pan wants left, middle or right for three voices')
                if S < 8: head[k] = tuple(w)
                elif BUG == 'keeppan': head[k] = tuple(w)
                elif notes is not None: notes.append(f'{file}:{n}: pan does nothing any more')
            elif k in KEEP and S >= 9 and head.get('format') == 2:
                if a not in {'pitch': ('cut',), 'loudness': ('cut',), 'vibrato': ('periods',), 'start': tuple('0123456789ABCDEF')}[k]: raise Err('what is ' + t)
                head[k] = a
            else: raise Err('what is ' + t)
        except Err as e:
            bad(n, str(e))
            if first is False and 'format' not in head: head['format'] = 1
    if mode == 'pattern' and not cur[1]: bad(len(ls), 'the pattern %s has no rows' % cur[0])
    if 'order' not in head or not head.get('order'): bad(where.get('order', 1), 'order is missing')
    else:
        x = [o for o in head['order'] if not any(o == q[0] for q in pat)]
        if x: bad(where['order'], 'there is no pattern ' + x[0])
    if 'tempo' not in head and 'tempo' not in seen: bad(1, 'tempo is missing')
    names = {x[0] for x in ins}
    for q in pat:
        for r, n in zip(q[1], q[2]):
            for c in r:
                if c[2] and c[2] not in names: bad(n, 'there is no instrument ' + c[2])
    if errs: d = {}; [d.setdefault(n, m) for n, m in errs]; raise Err('\n'.join(d[n] for n in sorted(d)))
    s = Song((), tuple((a, tuple(sorted(b, key=lambda x: LISTS.index(x[0]))), c) for a, b, c in ins), tuple((a, tuple(b), d) for a, b, _, d in pat), ''.join(x + '\n' for x in pre), hpre, where, file); return s.put(**head)
E3 = (E0, E0, E0)
def text(s):
    b = s.pre + f"chiproll {s.h('format') if BUG != 'forward' else 2}\n" + f"title {s.h('title', '')}".rstrip() + f"\ntempo {s.h('tempo')}\n"
    if s.h('beat', 4) != 4: b += f"beat {s.h('beat')}\n"
    if s.h('swing'): b += 'swing %d %d\n' % s.h('swing')
    if s.h('pan'): b += 'pan ' + ' '.join(s.h('pan')) + '\n'
    for k in KEEP:
        if s.h(k): b += f'{k} {s.h(k)}\n'
    b += 'order ' + ' '.join(s.h('order')) + '\n'; o = [b]
    for n, l, p in s.ins: o.append(p + f'instrument {n}\n' + ''.join(f'{k} {seqtext(k, q)}\n' for k, q in l))
    for n, r, p in s.pat: o.append(p + f'pattern {n}\n' + ''.join(' | '.join(ctext(c) for c in x) + '\n' for x in r))
    if s.tail: o.append(s.tail)
    return '\n'.join(o)
def rd(f):
    try: return open(f, 'rb').read()
    except OSError: raise Err(f + ': cannot read')
NOTES = []
def load(f):
    try: t = rd(f).decode('utf-8')
    except UnicodeDecodeError: raise Err(f + ':1: not UTF-8')
    return parse(t, f, NOTES)

# ---- time
def timeline(s):
    """[(exact time, pattern place, row, cells)], exact end"""
    t = Fr(0); sec = Fr(60) / Fr(s.h('tempo')) / s.h('beat', 4); sw = s.h('swing', (1, 1)); o = []; pd = {p[0]: p[1] for p in s.pat}
    for i, n in enumerate(s.h('order')):
        for r, c in enumerate(pd[n]):
            for x in c:
                for f in x[3]:
                    if f.startswith('tempo:'): sec = Fr(60) / Fr(f[6:]) / s.h('beat', 4)
            o.append((t, i, r, c)); d = sec * 2 * Fr(sw[r % 2], sum(sw))
            if BUG == 'drift': d = Fr(round(d * 60), 60)
            if BUG == 'float': d = Fr(round(float(d), 4))
            t += d
    return o, t
def at(q, s): v, l = q; return v[s] if s < len(v) else v[-1] if l is None else v[l + (s - l) % (len(v) - l)]

class Voice: pass
def player(s, rate, t0=Fr(0)):
    """yields for each frame from the one in which t0 lies the 11 registers (a list that is used again)"""
    f2 = s.h('format') == 2; P = CUT if not f2 or s.h('pitch') else NEAR; lcut = not f2 or s.h('loudness'); vper = not f2 or s.h('vibrato'); v0 = int(s.h('start') or 'C', 16) if f2 else 15
    rows, end = timeline(s); ins = {n: dict(l) for n, l, _ in s.ins}; R = [0] * 11; R[7] = 0xB8; V = []
    if BUG == 'newer': P = NEAR
    if BUG == 'round': lcut = False
    if BUG == 'vib2' and f2: vper = True
    for k in range(3): v = Voice(); v.on = False; v.vol = v0; v.ins = {}; v.n = 0; v.f0 = 0; v.o = 0; v.sl = 0; v.sf = 0; v.gl = 0; v.vib = None; v.arp = None; v.cut = None; V.append(v)
    st = lambda f: f * 60 // rate if BUG != 'steps' else f
    def off(v, f):
        d = st(f - v.sf)
        if v.gl: return max(0, v.o - v.gl * d) if v.o > 0 else min(0, v.o + v.gl * d)
        return v.o + v.sl * d
    starts = [int((t0 + x[0]) * rate) for x in rows] + [int((t0 + end) * rate)]
    for k, (_, _, _, cells) in enumerate(rows):
        F = starts[k]
        for i, c in enumerate(cells):
            v = V[i]; n, vol, inst, fx = c; fx = dict(x.split(':') for x in fx)
            if vol is not None: v.vol = vol
            if inst is not None: v.ins = ins[inst]
            if n == -1: v.on = False
            elif n is not None:
                if 'to' in fx and v.on: v.o = off(v, F) + P[v.n] - P[n]; v.n = n; v.sl = 0; v.sf = F; v.gl = int(fx['to'])
                else: v.on = True; v.n = n; v.f0 = F; v.o = v.sl = v.gl = 0; v.vib = v.arp = v.cut = None
            if 'up' in fx or 'down' in fx: v.o = off(v, F); v.gl = 0; v.sf = F; v.sl = -int(fx['up']) if 'up' in fx else int(fx['down'])
            if 'vib' in fx: v.vib = None if fx['vib'] == '0' else (int(fx['vib'][0], 16), int(fx['vib'][1], 16))
            if 'arp' in fx: v.arp = [int(x, 16) for x in fx['arp']] or None
            if 'cut' in fx: v.cut = (F, int(fx['cut']))
        for f in range(F, starts[k + 1]):
            nz = None
            for i, v in enumerate(V):
                if not v.on: R[8 + i] = 0; continue
                q = st(f - v.f0); a = v.arp[q % len(v.arp)] if v.arp else at(v.ins['arp'], q) if 'arp' in v.ins else 0; n = max(0, min(95, v.n + a)); p = P[n] + off(v, f)
                if v.vib:
                    d, w = v.vib; z = q % (4 * w); tr = z if z <= w else 2 * w - z if z <= 3 * w else z - 4 * w
                    if vper: p += (abs(d * tr) // w) * (1 if tr > 0 else -1)
                    else: x = Fr(d * (P[n] - P[n + 1]) * tr, 8 * w); p += int(x)
                p = max(1, min(4095, p)); R[2 * i] = p & 255; R[2 * i + 1] = p >> 8; x = v.vol * (at(v.ins['volume'], q) if 'volume' in v.ins else 15)
                R[8 + i] = 0 if v.cut and st(f - v.cut[0]) >= v.cut[1] else x // 15 if lcut else (2 * x + 15) // 30
                z = at(v.ins['noise'], q) if 'noise' in v.ins else None; tn = at(v.ins['tone'], q) if 'tone' in v.ins else 1
                R[7] = R[7] & ~(9 << i) | (0 if tn else 1 << i) | (8 << i if z is None else 0)
                if z is not None: nz = z
            if nz is not None: R[6] = nz
            yield R
HX = ['%02X' % i for i in range(256)]
def logtext(frames, rate, n0=0):
    o = [f'chiproll-log {rate}']; last = [-1] * 11; n = n0
    for R in frames:
        if R != last: o.append(str(n) + ''.join(f' R{i}={HX[R[i]]}' for i in range(11) if R[i] != last[i])); last = R[:]
        n += 1
    o.append(f'end {n}'); return '\n'.join(o) + '\n'
def readlog(t):
    ls = t.split('\n'); rate = int(ls[0].split()[1]); R = [0] * 11; out = []; fr = {}
    for l in ls[1:]:
        if l.startswith('end'): end = int(l.split()[1]); break
        w = l.split(); fr[int(w[0])] = [(int(x.split('=')[0][1:]), int(x.split('=')[1], 16)) for x in w[1:]]
    for f in range(end):
        for r, v in fr.get(f, ()): R[r] = v
        out.append(R[:])
    return rate, out
def clocktime(t): ms = int(t * 1000); return '%d:%02d.%03d' % (ms // 60000, ms // 1000 % 60, ms % 1000)
AMP = [0] + [8000 * 2 ** ((v - 15) / 2) for v in range(1, 16)]
def wav(s, rate, voices='ABC'):
    pan = s.h('pan'); ch = 2 if pan else 1; frames = [r[:] for r in player(s, rate)]; total = len(frames) * 44100 // rate; o = [0.0] * (total * ch); ph = [0.0] * 3; nph = 0.0; lf = 1; nb = 1; noise = []
    for f, R in enumerate(frames):
        a, b = f * 44100 // rate, (f + 1) * 44100 // rate
        if any(not R[7] >> 3 + i & 1 and R[8 + i] for i in range(3)):
            st = CLK / (16 * max(1, R[6])) / 44100; nl = []
            for _ in range(b - a):
                nph += st
                while nph >= 1: nph -= 1; bit = (lf ^ lf >> 3) & 1; lf = lf >> 1 | bit << 16; nb = lf & 1
                nl.append(nb)
        else: nl = None
        for i in range(3):
            am = AMP[R[8 + i]]; p = R[2 * i] | R[2 * i + 1] << 8; ton = not R[7] >> i & 1; noi = not R[7] >> 3 + i & 1
            if not am or 'ABC'[i] not in voices or (not ton and not noi) or (ton and not p and not noi): continue
            st = CLK / (16 * p) / 44100 if p else 0; x = ph[i]; w = pan[i] if pan else ''; ks = [0] if ch == 1 else [k for k in (0, 1) if w != ('right', 'left')[k]]
            for j in range(b - a):
                up = (not ton or x < .5) and (not noi or nl[j]); x += st
                if x >= 1: x %= 1
                q = am if up else -am
                for k in ks: o[(a + j) * ch + k] += q
            ph[i] = x
    d = b''.join(struct.pack('<h', int(v)) for v in o); return b'RIFF' + struct.pack('<I', 36 + len(d)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, ch, 44100, 88200 * ch, 2 * ch, 16) + b'data' + struct.pack('<I', len(d)) + d

# ---- the tracker
def wide(t): return sum(2 if unicodedata.east_asian_width(c) in 'WF' else 1 for c in t)
def fit(t, n):
    o = ''
    for c in t:
        if wide(o + c) > n: break
        o += c
    return o + ' ' * (n - wide(o))
LOW = {k: i for i, k in enumerate('zsxdcvgbhnjm')}; HIGH = {k: i + 12 for i, k in enumerate('q2w3er5t6y7u')}
class Tracker:
    def __init__(s, song, file): s.song = song; s.file = file; s.saved = song.key(); s.o = s.r = s.v = 0; s.oct = 4; s.undo = []; s.redo = []; s.msg = ''
    def rows(s): return s.song.pattern(s.song.h('order')[s.o])[1]
    def change(s, new, cur=None):
        before = (s.song, (s.o, s.r, s.v)); same = new.key() == s.song.key(); s.song = new
        if cur: s.r = cur
        s.clamp()
        if not same or BUG == 'emptystep': s.undo.append((before, (s.song, (s.o, s.r, s.v)), (s.word, before[0].h('order')[before[1][0]]))); s.redo = [] if BUG != 'keepredo' else s.redo
    def clamp(s): s.o = min(s.o, len(s.song.h('order')) - 1); s.r = min(s.r, len(s.rows()) - 1)
    def setrows(s, rows, name=None): n = name or s.song.h('order')[s.o]; return s.song.put(pat=tuple((a, tuple(rows), c) if a == n else (a, b, c) for a, b, c in s.song.pat))
    def setcell(s, c): rows = list(s.rows()); r = list(rows[s.r]); r[s.v] = c; rows[s.r] = tuple(r); return s.setrows(rows)
    def cell(s): return s.rows()[s.r][s.v]
    def down(s): s.r = min(s.r + 1, len(s.rows()) - 1)
    def enter(s, c): old = (s.o, s.r, s.v); s.change(s.setcell(c)); s.down(); s.undo and s.undo[-1][0][1] == old and s.undo[-1][1][0] is s.song and s.undo.__setitem__(-1, (s.undo[-1][0], (s.song, (s.o, s.r, s.v)), s.undo[-1][2]))
    def key(s, k):
        s.word = k
        if S < 5 and k in ('undo', 'redo'): raise Err('what is ' + k)
        if k[0] == ':': return s.command(k[1:])
        n = len(s.song.h('order'))
        if k == 'up': s.r = max(0, s.r - 1)
        elif k == 'down': s.down()
        elif k == 'left': s.v = max(0, s.v - 1)
        elif k == 'right': s.v = min(2, s.v + 1)
        elif k == 'pgup': s.o = max(0, s.o - 1); s.clamp()
        elif k == 'pgdn': s.o = min(n - 1, s.o + 1); s.clamp()
        elif k == '<': s.oct = max(1, s.oct - 1)
        elif k == '>': s.oct = min(7, s.oct + 1)
        elif k == '=': c = s.cell(); s.enter(tryc((-1, c[1], None, tuple(x for x in c[3] if x[:3] != 'to:'))))
        elif k == '.': s.enter(E0)
        elif k in LOW or k in HIGH: c = s.cell(); s.enter(tryc(((s.oct - 1) * 12 + (LOW.get(k) if k in LOW else HIGH[k]),) + c[1:]))
        elif k == 'undo':
            if s.undo: b, a, x = s.undo.pop(); s.redo.append((b, a, x)); s.song, (s.o, s.r, s.v) = s.mix(b); s.clamp() if BUG else None
        elif k == 'redo':
            if s.redo: b, a, x = s.redo.pop(); s.undo.append((b, a, x)); s.song, (s.o, s.r, s.v) = a
        else: raise Err('what is ' + k)
    def mix(s, b): return (b[0].put(ins=s.song.ins), b[1]) if BUG == 'noinst' else (b[0].put(order=s.song.h('order') if all(b[0].pattern(x) for x in s.song.h('order')) else b[0].h('order')), b[1]) if BUG == 'noorder' else b if BUG != 'nocursor' else (b[0], (s.o, s.r, s.v))
    def command(s, t):
        k, _, a = t.partition(' '); a = a.strip(); w = a.split(); c = s.cell(); so = s.song; names = [p[0] for p in so.pat]; here = so.h('order')[s.o]
        if k == 'save': f = os.path.join(os.path.dirname(s.file), a) if a else s.file; open(f, 'w', encoding='utf-8', newline='').write(text(so)); s.saved = so.key(); return
        if k == 'history' and S >= 5:
            h = s.undo + s.redo[::-1]; open(os.path.join(os.path.dirname(s.file), a), 'w', encoding='utf-8').write(''.join(f"{'>' if n == len(s.undo) else ' '} {n:4}  {fit(x[0], 24)} {x[1]} {b[1][1]:02d} {'ABC'[b[1][2]]}\n" for n, (b, _, x) in enumerate(h, 1))); return
        if k == 'back' and S >= 5:
            (a.isdigit() and int(a) <= len(s.undo) + len(s.redo)) or no('there is no step ' + a)
            while len(s.undo) > int(a): s.key('undo')
            while len(s.undo) < int(a): s.key('redo')
            return
        if k == 'screen': open(os.path.join(os.path.dirname(s.file), a), 'w', encoding='utf-8').write(s.screen()); return
        if k == 'volume': s.change(s.setcell(tryc((c[0], int(a, 16) if hexd(a) else None, c[2], c[3])))) if not a or hexd(a) else no('no volume: ' + a)
        elif k == 'sound':
            if a and not any(i[0] == a for i in so.ins): no('there is no instrument ' + a)
            s.change(s.setcell(tryc((c[0], c[1], a or None, c[3]))))
        elif k == 'fx': s.change(s.setcell(tryc((c[0], c[1], c[2], tuple(w)))))
        elif k == 'insert':
            r = list(s.rows()); len(r) < 64 or no('64 rows are the most'); r.insert(s.r, E3); s.change(s.setrows(r))
        elif k == 'delete':
            r = list(s.rows()); len(r) > 1 or no('it is the last row'); del r[s.r]; s.change(s.setrows(r))
        elif k == 'shift':
            re.fullmatch(r'-?\d{1,2}', a) or no('how far?'); d = int(a); o = []
            for r in s.rows():
                q = list(r); n = q[s.v][0]
                if n is not None and n >= 0: 0 <= n + d <= 95 or no('too far'); q[s.v] = (n + d,) + q[s.v][1:]
                o.append(tuple(q))
            s.change(s.setrows(o))
        elif k == 'new': (len(w) == 2 and re.fullmatch('[A-Za-z0-9]+', w[0]) and w[0] not in names and w[1].isdigit() and 1 <= int(w[1]) <= 64) or no('cannot make that'); s.change(so.put(pat=so.pat + ((w[0], (E3,) * int(w[1]), ''),)))
        elif k == 'copy': (len(w) == 2 and w[0] in names and re.fullmatch('[A-Za-z0-9]+', w[1]) and w[1] not in names) or no('cannot copy that'); s.change(so.put(pat=so.pat + ((w[1], so.pattern(w[0])[1], ''),)))
        elif k == 'drop':
            a in names or no('there is no ' + a); o = tuple(x for x in so.h('order') if x != a); o or no('nothing would be left'); s.change(so.put(pat=tuple(p for p in so.pat if p[0] != a), order=o))
        elif k == 'order': (w and all(x in names for x in w)) or no('there is no such pattern'); s.change(so.put(order=tuple(w)))
        elif k == 'tempo': s.change(so.put(tempo=tempo(a)))
        elif k == 'title': s.change(so.put(title=a))
        elif k == 'instrument':
            (len(w) >= 2 and re.fullmatch(r'\w+', w[0]) and w[1] in LISTS) or no('instrument NAME LIST values'); q = seq(w[1], ' '.join(w[2:])) if len(w) > 2 else None
            if not any(i[0] == w[0] for i in so.ins): so = so.put(ins=so.ins + ((w[0], (), ''),))
            s.change(so.put(ins=tuple((n, tuple(sorted([x for x in l if x[0] != w[1]] + ([(w[1], q)] if q else []), key=lambda x: LISTS.index(x[0]))) if n == w[0] else l, p) for n, l, p in so.ins)))
        elif k != 'quit': no('what is :' + k)
    def screen(s):
        so = s.song; o = so.h('order'); rows = s.rows(); L = [fit(so.h('title', ''), 40) + f"{o[s.o]}  row {s.r:02d} of {len(rows):02d}  voice {'ABC'[s.v]}" + ('  *' if so.key() != s.saved else ''), ' '.join(f'[{x}]' if i == s.o else x for i, x in enumerate(o)), '']; b = s.r // 16 * 16
        for r in range(b, b + 16): L.append('' if r >= len(rows) else ('>' if r == s.r else ' ') + f'{r:02d} ' + ''.join(('[' if (r, v) == (s.r, s.v) else ' ') + fit(ctext(c), 20) + (']' if (r, v) == (s.r, s.v) else ' ') for v, c in enumerate(rows[r])))
        return '\n'.join(x.rstrip() for x in L) + '\n'
def hexd(a): return re.fullmatch('[0-9A-F]', a)
def no(m): raise Err(m)
def tryc(c): return cell(ctext(c)) if c != E0 and ctext(c) else E0

# ---- uncle's MML
def mml(f):
    src = rd(f).decode('utf-8').replace('\r', ''); errs = []; notes = []; var = {}; V = [dict(o=4, l=Fr(1), v=8) for _ in range(3)]; ev = [[], [], []]; t = Fr(0); tem = 120; tempos = []; title = None
    def play(n, i, s, base):
        nonlocal tem
        z = re.sub(r'\s', '', s).upper(); v = V[i]; t = base; k = 0
        while k < len(z):
            m = re.compile(r'([CDEFGAB])([#+-]?)(\d*)(\.*)|(R)(\d*)(\.*)|([OLTVSM])(\d+)|([<>])').match(z, k)
            if not m: raise Err('what is ' + z[k:k + 6])
            if m[1] or m[5]:
                g, d = (m[3], m[4]) if m[1] else (m[6], m[7])
                if g and not 1 <= int(g) <= 64: raise Err('no such length ' + g)
                q = Fr(4, int(g)) if g else v['l']; q *= 2 - Fr(1, 2 ** len(d))
                if m[1]:
                    p = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[m[1]] + (m[2] in ('#', '+') and m[2] != '') - (m[2] == '-') + 12 * (v['o'] - 1)
                    if not 0 <= p <= 95: raise Err('too high or too low')
                    ev[i].append((t, t + q, p, v['v']))
                t += q
            elif m[10]: v['o'] += 1 if m[10] == '>' else -1; 1 <= v['o'] <= 8 or no('octave 1 to 8')
            else:
                c, x = m[8], int(m[9])
                if c == 'O': 1 <= x <= 8 or no('octave 1 to 8'); v['o'] = x
                elif c == 'L': 1 <= x <= 64 or no('no such length'); v['l'] = Fr(4, x)
                elif c == 'V': x <= 15 or no('volume 0 to 15'); v['v'] = x
                elif c == 'T': (i == 0 and k == 0 and 32 <= x <= 255) or no('T only at the beginning of the first voice, 32 to 255'); tempos.append((base, x))
                else: notes.append(f'{f}:{n}: skipped {c}{x}')
            k = m.end()
        return t
    for n, l in enumerate(src.split('\n'), 1):
        if not l.strip(): continue
        try:
            m = re.match(r'\s*\d+\s*(.*?)\s*$', l) or no('a line needs a number'); c = m[1]
            if c[:1] == "'" or c[:3].upper() == 'REM': r = c[1:] if c[:1] == "'" else c[3:]; title = title or r.strip(); continue
            a = re.fullmatch(r'([A-Za-z]\d?)\$\s*=\s*"([^"]*)"?', c)
            if a: var[a[1].upper()] = a[2]; continue
            if c[:4].upper() == 'PLAY':
                ps = re.findall(r'"[^"]*"?|[A-Za-z]\d?\$|[+,]|\S', c[4:]); parts = ['']; want = True
                for x in ps:
                    if x == ',': parts.append(''); want = True
                    elif x == '+': want = True
                    elif x[0] == '"': parts[-1] += x.strip('"'); want = False
                    elif x[-1] == '$': x[:-1].upper() in var or no('there is no ' + x); parts[-1] += var[x[:-1].upper()]
                    else: raise Err('what is ' + x)
                len(parts) <= 3 or no('three voices'); t = max(play(n, i, p, t) for i, p in enumerate(parts)); continue
            notes.append(f'{f}:{n}: skipped')
        except Err as e: errs.append(f'{f}:{n}: {e}')
    if errs: raise Err('\n'.join(errs))
    ts = {t} | {x for e in ev for a in e for x in a[:2]} | {a for a, _ in tempos}; beat = math.lcm(*[x.denominator for x in ts])
    if beat > 16: raise Err(f'{f}:1: this needs {beat} rows in a beat')
    n = int(t * beat); g = [[[None, None, None, []] for _ in range(3)] for _ in range(n)]
    for i, e in enumerate(ev):
        last = None
        for a, b, p, v in e:
            if last and last[1] == a and last[2] == p:
                if v != last[3]: g[int(a * beat)][i][1] = v
            else: g[int(a * beat)][i][:2] = [p, v]
            if b < t: g[int(b * beat)][i][0] = -1
            last = (a, b, p, v)
        for a, b, p, v in e:
            c = g[int(a * beat)][i]
            if c[0] == -1: c[0] = None
    first = 120
    for a, x in tempos:
        if a == 0: first = x
        else: g[int(a * beat)][0][3] = [f'tempo:{x}']
    if not n: raise Err(f + ':1: there is no music in it')
    pats = [tuple(tuple((c[0], c[1], None, tuple(c[3])) for c in r) for r in g[k:k + 4 * beat if 4 * beat <= 64 else k + 64]) for k in range(0, n, 4 * beat)]; nm = {}; order = []
    for q in pats: nm.setdefault(q, 'P%d' % (len(nm) + 1)); order.append(nm[q])
    return Song((), (), tuple((b, a, '') for a, b in nm.items())).put(format=1, title=title or os.path.splitext(os.path.basename(f))[0], tempo=str(first), beat=beat, order=tuple(order)), notes
def midi(s):
    rows, end = timeline(s); sw = s.h('swing', (1, 1)); b = s.h('beat', 4); tk = []; x = Fr(0)
    for _, _, r, _ in rows: tk.append(x); x += Fr(480, b) * 2 * Fr(sw[r % 2], sum(sw))
    tk.append(x); tk = [int(v) for v in tk]
    def vl(n): o = [n & 127]; n >>= 7; return bytes(([] if not n else [128 | n >> 7] * (n > 127) + [128 | n & 127]) + o) if n < 1 << 14 else bytes([128 | n >> 14, 128 | n >> 7 & 127, 128 | n & 127] + o)
    def trk(ev): o = b''; l = 0; return b'MTrk' + (lambda d: struct.pack('>I', len(d)) + d)(b''.join(vl(a - p) + m for (a, m), p in zip(ev, [0] + [e[0] for e in ev])) + vl(tk[-1] - (ev[-1][0] if ev else 0)) + b'\xff\x2f\0')
    tn = s.h('title', '').encode(); te = lambda v: b'\xff\x51\x03' + (60000000 / Fr(v)).__floor__().to_bytes(3, 'big'); t0 = [(0, b'\xff\x03' + vl(len(tn)) + tn), (0, te(s.h('tempo')))]; T = [[], [], []]; on = [None] * 3; vol = [int(s.h('start') or 'C', 16) if s.h('format') == 2 else 15] * 3
    for k, (_, _, _, c) in enumerate(rows):
        for i, q in enumerate(c):
            for f in q[3]:
                if f[:6] == 'tempo:': t0.append((tk[k], te(f[6:])))
            if q[1] is not None: vol[i] = q[1]
            if q[0] is None: continue
            if on[i] is not None: T[i].append((tk[k], bytes((0x80 | i, on[i], 0)))); on[i] = None
            if q[0] >= 0: on[i] = q[0] + 24; T[i].append((tk[k], bytes((0x90 | i, on[i], vol[i] * 8 + 7))))
    for i in range(3):
        if on[i] is not None: T[i].append((tk[-1], bytes((0x80 | i, on[i], 0))))
    return b'MThd' + struct.pack('>IHHH', 6, 1, 4, 480) + trk(t0) + b''.join(map(trk, T))

# ---- packing
def tokens(frames):
    """commands for the player, one list of bytes each"""
    o = []; last = [0] * 11; wait = 0
    def flush():
        nonlocal wait
        while wait: k = min(64, wait); o.append(bytes([k - 1])); wait -= k
    for R in frames:
        if R != last or not o and not wait:
            d = [r for r in range(11) if R[r] != last[r]]
            if d: flush()
            for r in d: o.append(bytes([0x50 | r]) if R[r] == last[r] + 1 else bytes([0x60 | r]) if R[r] == last[r] - 1 else bytes([0x40 | r, R[r]]))
            last = R[:]
        wait += 1
    flush(); return o
def pack(frames, rate):
    T = tokens(frames); plain = 2 + sum(map(len, tokens_plain(frames)))
    out = bytearray([rate]); em = []; pos = {0: 0}; ids = {}; N = [ids.setdefault(t, len(ids)) for t in T]; idx = {}; i = 0; off = [1]; dep = []; start = {}   # em: emitted commands as (first token, end token); start: token -> emitted index
    while i < len(N):
        best = (0, None)
        if BUG != 'norepeat':
            for e in idx.get(tuple(N[i:i + 2]), ()):
                a = em[e][0]; k = e; d = 0; sv = 0; size = 0; good = None
                while k < len(em):
                    s0, s1 = em[k]; L = s1 - s0
                    if N[s0:s1] != N[i + s0 - a:i + s1 - a] or i + s1 - a > len(N) or s1 > i: break
                    size += off[k + 1] - off[k]; d = max(d, dep[k])
                    if size > 130 or d >= (4 if BUG != 'flat' else 1): break
                    k += 1
                    if size >= 4: good = (s1 - a, e, size, d + 1)
                if good:
                    gain = sum(len(T[x]) for x in range(i, i + good[0])) - 3
                    if gain > best[0]: best = (gain, good)
        if best[1]: n, e, size, d = best[1]; c = bytes([0x80 + size - 3]) + struct.pack('>H', off[e]); dep.append(d)
        else: n = 1; c = T[i]; dep.append(0)
        em.append((i, i + n)); out += c; off.append(len(out)); i += n
        if len(em) >= 1:
            # register starts: every emitted command whose next two tokens are known
            for e in (len(em) - 1, len(em) - 2):
                if e >= 0 and e not in start and em[e][0] + 2 <= len(N): start[e] = 1; idx.setdefault(tuple(N[em[e][0]:em[e][0] + 2]), []).append(e)
    out.append(0x7F)
    if len(out) > 65535: raise Err('too long')
    return bytes(out), plain
def tokens_plain(frames):
    last = [0] * 11; o = []; w = 0
    for R in frames:
        d = [r for r in range(11) if R[r] != last[r]]
        if d: o += [b'x'] * ((w + 63) // 64); w = 0
        o += [b'xx'] * len(d); last = R[:]; w += 1
    return o + [b'x'] * ((w + 63) // 64)
def unpack(b):
    R = [0] * 11; out = []
    def run(p, end, depth):
        while True:
            if end is not None and p >= end:
                if p > end: raise Err(f'byte {p}: the piece ends inside a command')
                return
            if p >= len(b): raise Err(f'byte {p}: behind the end')
            c = b[p]
            if c < 64: out.extend([R[:]] * (c + 1)); p += 1
            elif c >> 4 == 4 and c & 15 < 11 and p + 1 < len(b): R[c & 15] = b[p + 1]; p += 2
            elif c >> 4 in (5, 6) and c & 15 < 11: R[c & 15] = R[c & 15] + (1 if c >> 4 == 5 else -1) & 255; p += 1
            elif c >= 128 and p + 2 < len(b):
                if depth >= 4: raise Err(f'byte {p}: too deep')
                run(b[p + 1] << 8 | b[p + 2], (b[p + 1] << 8 | b[p + 2]) + c - 125, depth + 1); p += 3
            elif c == 0x7F and end is None: 
                if p != len(b) - 1: raise Err(f'byte {p}: something behind the end')
                return
            else: raise Err(f'byte {p}: not allowed')
    if not b or b[0] not in (50, 60): raise Err('byte 0: 50 or 60')
    run(1, None, 0); return b[0], out

# ---- the paper roll
COL = ((0xE0, 0x45, 0x2B), (0x2B, 0x6F, 0xE0), (0xF0, 0xB4, 0x00))
def roll(s):
    rows, _ = timeline(s); on = [None] * 3; g = []
    for _, _, _, c in rows:
        for i in range(3):
            if c[i][0] is not None: on[i] = None if c[i][0] < 0 else c[i][0]
        g.append(on[:])
    al = [n for r in g for n in r if n is not None]; hi, lo = (max(al) + 2, min(al) - 2) if al else (2, -2); H = hi - lo + 1; px = []
    for y in range(H):
        n = hi - y; line = []
        for x, r in enumerate(g):
            k = next((i for i in range(3) if r[i] == n), None); line.append(COL[k] if k is not None else (250, 246, 236) if n % 12 not in (1, 3, 6, 8, 10) else (240, 234, 220))
        px.append(line)
    raw = b''.join(b''.join(b'\0' + b''.join(bytes(c) * 8 if y % 8 not in (0, 7) else bytes(v * 4 // 5 for v in c) * 8 for c in l) for y in range(8)) for l in px); ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    return b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', len(g) * 8, H * 8, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b'')
def playlist(f, rate):
    t = Fr(0); pause = Fr(2); songs = []; errs = []
    for n, l in enumerate(rd(f).decode('utf-8').split('\n'), 1):
        l = l.strip()
        if not l or l[0] == ';': continue
        if l.split()[0] == 'pause':
            m = re.fullmatch(r'pause (\d+(\.\d{1,3})?)', l)
            if m: pause = Fr(m[1])
            else: errs.append(f'{f}:{n}: no pause')
            continue
        p = os.path.join(os.path.dirname(f), l)
        if not os.path.exists(p): errs.append(f'{f}:{n}: {l} is not there'); continue
        songs.append((load(p), pause))
    if errs: raise Err('\n'.join(errs))
    out = []; last = None
    for k, (s, _) in enumerate(songs):
        if k:
            t += songs[k][1]; last = last[:]; last[8:] = [0, 0, 0]
            while len(out) < int(t * rate): out.append(last)
        for R in player(s, rate, t): last = R[:]; out.append(last)
        t += timeline(s)[1]
    return out

def main(a):
    o = {}; i = 0; pos = []
    while i < len(a):
        if a[i] == '-o' or a[i].startswith('--'):
            if i + 1 >= len(a): raise Err(a[i] + ' what?')
            o[a[i].lstrip('-')] = a[i + 1]; i += 2
        else: pos.append(a[i]); i += 1
    if not pos: raise Err('commands: log wav time edit import midi pack unpack upgrade roll set')
    c, f = pos[0], (pos + [''])[1]; rate = int(o.get('rate', 60))
    if rate not in (50, 60) or (rate == 50 and S < 3): raise Err('--rate 50 or 60')
    def put(b):
        if 'o' in o: open(o['o'], 'wb').write(b if isinstance(b, bytes) else b.encode())
        else: sys.stdout.buffer.write(b if isinstance(b, bytes) else b.encode())
    if c == 'log': put(logtext(player(load(f), rate), rate))
    elif c == 'wav': put(wav(load(f), rate, o.get('voice', 'ABC')))
    elif c == 'time':
        s = load(f); rows, end = timeline(s); put(''.join(f"{i + 1} {s.h('order')[i]} {int(t * rate)} {clocktime(t)}\n" for t, i, r, _ in rows if r == 0) + f'end {int(end * rate)} {clocktime(end)}\n')
    elif c == 'edit':
        s = load(f); t = Tracker(s, f)
        for l in rd(o['keys']).decode().split('\n'):
            l = l.strip()
            if not l or l[0] == ';': continue
            if l == ':quit': break
            try: t.key(l)
            except Err as e: t.msg = str(e)
    elif c == 'import': s, n = mml(f); NOTES.extend(n); put(text(s))
    elif c == 'midi': put(midi(load(f)))
    elif c == 'pack':
        if f.endswith('.log'): rate, fr = readlog(rd(f).decode())
        else: fr = [r[:] for r in player(load(f), rate)]
        if BUG == 'lossy': fr = [fr[i - i % 2] for i in range(len(fr))]
        b, plain = pack(fr, rate); q = unpack(b)[1]; assert q == fr
        if 'limit' in o and len(b) > int(o['limit']): print(f'log {plain} bytes, packed {len(b)}'); raise Err('it does not fit', 3)
        open(o['o'], 'wb').write(b); print(f'log {plain} bytes, packed {len(b)}')
    elif c == 'unpack': r, fr = unpack(rd(f)); put(logtext(fr, r))
    elif c == 'upgrade':
        s = load(f); old = [logtext(player(s, r), r) for r in (50, 60)]; n = s.put(format=2, pitch='cut', loudness='cut', vibrato='periods', start='F')
        for k in KEEP:
            q = n.put(**{k: None})
            if BUG != 'keepall' and [logtext(player(q, r), r) for r in (50, 60)] == old: n = q
        put(text(n))
    elif c == 'roll': put(roll(load(f)))
    elif c == 'set': put(logtext(playlist(f, rate), rate))
    else: raise Err('what is ' + c)
if __name__ == '__main__':
    try: main(sys.argv[1:]); rc = 0
    except Err as e: sys.stderr.write(str(e) + '\n'); rc = e.rc
    sys.stdout.flush(); sys.stderr.write(''.join(x + '\n' for x in NOTES)); sys.exit(rc)
