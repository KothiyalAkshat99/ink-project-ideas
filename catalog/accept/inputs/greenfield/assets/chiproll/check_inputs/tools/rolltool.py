"""Judges files that chiproll wrote.  python3 -I rolltool.py wav|midi|pack|png ...   (standard library only)"""
import hashlib, math, re, struct, sys, zlib


def wav(b):
    if b[:4] != b"RIFF" or b[8:12] != b"WAVE": return None
    p = 12; fmt = data = None
    while p + 8 <= len(b):
        n = struct.unpack("<I", b[p + 4:p + 8])[0]
        if b[p:p + 4] == b"fmt ": fmt = struct.unpack("<HHIIHH", b[p + 8:p + 24])
        if b[p:p + 4] == b"data": data = b[p + 8:p + 8 + n]
        p += 8 + n + n % 2
    if not fmt or data is None or fmt[5] != 16: return None
    v = struct.unpack("<%dh" % (len(data) // 2), data[:len(data) // 2 * 2]); return fmt[2], [v[c::fmt[1]] for c in range(fmt[1])]


def measure(x):
    """(loudness, rising crossings in a second, how many different lengths between them)"""
    if not x: return 0, 0, 0
    m = sum(x) / len(x); d = [v - m for v in x]; rms = math.sqrt(sum(v * v for v in d) / len(d))
    if rms < 30: return 0, 0, 0
    up = False; at = []
    for i, v in enumerate(d):
        if v > rms * .4 and not up: up = True; at.append(i)
        elif v < -rms * .4: up = False
    gaps = {b - a for a, b in zip(at, at[1:])}; return rms, ((len(at) - 1) / (at[-1] - at[0]) * 44100 if len(at) > 1 else 0), len(gaps)


def judge_wav(f, what):
    w = wav(open(f, "rb").read())
    if not w: return "no 16-bit WAV file"
    rate, ch = w; bad = []
    if rate != 44100: return "%d samples in a second" % rate
    def seg(c, a, b): return measure(ch[c][int(a * 44100) + 400:int(b * 44100) - 400])
    def is_(name, got, want): 
        if abs(got / want - 1) > .02: bad.append("%s: %.1f Hz, not %.1f" % (name, got, want))
    A4, C6, C3 = (1789772.5 / 16 / p for p in (254, 106, 855))
    if what in ("tones", "voice"):
        if len(ch) != 1 or len(ch[0]) != 88200: return "%d channels with %d samples" % (len(ch), len(ch[0]))
        s = [seg(0, i / 4, i / 4 + .25) for i in range(8)]
        if what == "voice":                       # only B: rows 2, 3, 4 and 6
            for i in (0, 1, 5, 7): s[i][0] and bad.append("row %d is not silent" % i)
            for i in (2, 3, 4, 6): is_("row %d" % i, s[i][1], C6)
            if not bad and abs(s[6][0] / s[2][0] - 1) > .03: bad.append("alone it has another loudness")
        else:
            for i in (1, 7): s[i][0] and bad.append("row %d is not silent" % i)
            for i, h in ((0, A4), (2, C6), (3, C6), (4, C6), (5, C3)): is_("row %d" % i, s[i][1], h)
            if not bad:
                for a, b, want in ((2, 3, 2), (2, 4, 8), (0, 2, 1), (5, 2, 1)):
                    q = s[a][0] / s[b][0]
                    if not .9 * want < q < 1.1 * want: bad.append("row %d is %.2f times as loud as row %d, not %d" % (a, q, b, want))
                one = max(ch[0][1000:10000]) - min(ch[0][1000:10000])
                if not 10000 < one < 22000: bad.append("one voice goes over %d of 65536" % one)
                if max(map(abs, ch[0])) > 32700: bad.append("it clips")
                if not 1.5 < s[6][0] / s[2][0] < 2: bad.append("three voices are %.2f times one" % (s[6][0] / s[2][0]))
    elif what == "hiss":
        s = [seg(0, i / 4, i / 4 + .25) for i in range(4)]
        if not 400 < s[0][1] < 1500 or s[0][2] < 6: bad.append("row 0 is no noise of period 31")
        if not s[2][0] > 1.15 * s[0][0]: bad.append("noise and tone together are no louder than the noise")
        is_("row 3", s[3][1], A4)
    elif what in ("pan", "mono"):
        n = len(ch); s = [[seg(c, i / 4, i / 4 + .25)[0] for c in range(n)] for i in range(4)] if what == "pan" else [[seg(c, i / 4 + .25, i / 4 + .5)[0] for c in range(n)] for i in range(3)]
        if n == 1:
            if min(s[i][0] for i in range(3)) < .9 * max(s[i][0] for i in range(3)): bad.append("a voice is quieter than another")
            return "; ".join(bad) or "mono, fine"
        if n != 2: return "%d channels" % n
        full = max(map(max, s)); want = [(1, 0), (1, 1), (0, 1), (0, 0)]
        for i in range(4):
            for c in (0, 1):
                if abs(s[i][c] / full - want[i][c]) > .05: bad.append("row %d, %s: %.2f" % (i, ("left", "right")[c], s[i][c] / full))
        return "; ".join(bad) or "stereo, fine"
    return "; ".join(bad[:5]) or "fine"


def midi(f):
    b = open(f, "rb").read(); o = []
    if b[:4] != b"MThd": return "no MIDI file"
    kind, n, div = struct.unpack(">HHH", b[8:14]); o.append("type %d, %d tracks, %d ticks" % (kind, n, div)); p = 8 + struct.unpack(">I", b[4:8])[0]
    for t in range(n):
        if b[p:p + 4] != b"MTrk": return "track %d is missing" % t
        e = p + 8 + struct.unpack(">I", b[p + 4:p + 8])[0]; p += 8; at = 0; st = 0; on = {}; ev = []; done = False
        def vl():
            nonlocal p
            v = 0
            while True:
                c = b[p]; p += 1; v = v << 7 | c & 127
                if c < 128: return v
        while p < e:
            at += vl()
            if b[p] & 128: st = b[p]; p += 1
            if st == 0xFF:
                m = b[p]; p += 1; l = vl(); d = b[p:p + l]; p += l
                if m == 0x51: ev.append((at, 0, "%d tempo %.2f" % (at, 6e7 / int.from_bytes(d, "big"))))
                elif m == 3 and t == 0: ev.append((at, 0, "title " + d.decode("utf-8", "replace")))
                elif m == 0x2F: done = True
                continue
            if st >= 0xF0: l = vl(); p += l; continue
            k = st >> 4; x = b[p]; p += 1; y = 0
            if k not in (12, 13): y = b[p]; p += 1
            if k == 9 and y: 
                if x in on: ev.append((at, 2, "%d: %d is begun twice" % (at, x)))
                on[x] = (at, y)
            elif k in (8, 9) and x in on: a, v = on.pop(x); ev.append((a, 1, "%d-%d channel %d key %d velocity %d" % (a, at, (st & 15) + 1, x, v)))
        if not done: ev.append((at, 9, "no end of track"))
        if on: ev.append((at, 9, "never ended: %s" % sorted(on)))
        o.append("track %d" % t); o += [x[2] for x in sorted(ev)]; p = e
    return "\n".join(o)


def unpack(b):
    """Kota's player, as his page has it; returns (rate, frames)"""
    if not b or b[0] not in (50, 60): raise ValueError("byte 0 is neither 50 nor 60")
    reg = [0] * 11; out = []; st = [[1, None]]
    while True:
        p, e = st[-1]
        if e is not None and p >= e:
            if p > e: raise ValueError("a piece ends inside a command, byte %d" % e)
            st.pop(); continue
        if p >= len(b): raise ValueError("no end")
        c = b[p]; r = c & 15
        if len(out) > 400000: raise ValueError("it does not stop")
        if c < 0x40: out += [tuple(reg)] * (c + 1); st[-1][0] += 1
        elif 0x40 <= c < 0x4B: reg[r] = b[p + 1]; st[-1][0] += 2
        elif 0x50 <= c < 0x5B: reg[r] = (reg[r] + 1) % 256; st[-1][0] += 1
        elif 0x60 <= c < 0x6B: reg[r] = (reg[r] - 1) % 256; st[-1][0] += 1
        elif c == 0x7F and e is None: break
        elif c >= 0x80:
            if len(st) > 4: raise ValueError("pieces five deep at byte %d" % p)
            a = b[p + 1] * 256 + b[p + 2]; st[-1][0] += 3; st.append([a, a + c - 0x7D])
            if a + c - 0x7D > len(b): raise ValueError("a piece behind the end")
        else: raise ValueError("byte %d is %02X" % (p, c))
    return b[0], out


def log(rate, fr):
    o = ["chiproll-log %d" % rate]; last = None
    for n, f in enumerate(fr):
        if f != last: o.append("%d%s" % (n, "".join(" R%d=%02X" % (i, v) for i, v in enumerate(f) if last is None or v != last[i]))); last = f
    return "\n".join(o + ["end %d" % len(fr)]) + "\n"


def pack(f, limit, want):
    """want: a log, or the two lines that stand for a long one"""
    b = open(f, "rb").read()
    try: t = log(*unpack(b))
    except (ValueError, IndexError) as e: return "Kota's player stops: %s" % e
    w = open(want, encoding="utf-8").read(); d = "%d lines\n%s\n" % (len(t.splitlines()), hashlib.sha256(t.encode()).hexdigest())
    if w not in (t, d): return "it plays something else"
    return "fine" if len(b) <= int(limit) else "%d bytes are too many" % len(b)


def png(f):
    b = open(f, "rb").read(); p = 8; z = b""
    if b[:8] != b"\x89PNG\r\n\x1a\n": return None
    while p < len(b):
        n = struct.unpack(">I", b[p:p + 4])[0]; t = b[p + 4:p + 8]; d = b[p + 8:p + 8 + n]
        if zlib.crc32(t + d) != struct.unpack(">I", b[p + 8 + n:p + 12 + n])[0]: return None
        if t == b"IHDR": w, h, dep, col, _, _, lace = struct.unpack(">IIBBBBB", d)
        if t == b"IDAT": z += d
        p += 12 + n
    if (dep, col, lace) != (8, 2, 0): return None
    raw = zlib.decompress(z); s = w * 3; old = bytearray(s); rows = []
    for y in range(h):
        k = raw[y * (s + 1)]; r = bytearray(raw[y * (s + 1) + 1:(y + 1) * (s + 1)])
        if k == 1:
            for i in range(3, s): r[i] = r[i] + r[i - 3] & 255
        elif k == 2:
            for i in range(s): r[i] = r[i] + old[i] & 255
        elif k:
            for i in range(s):
                a = r[i - 3] if i > 2 else 0; u = old[i]; c = old[i - 3] if i > 2 else 0
                if k == 3: r[i] = r[i] + (a + u) // 2 & 255
                else: e = a + u - c; pa, pb, pc = abs(e - a), abs(e - u), abs(e - c); r[i] = r[i] + (a if pa <= pb and pa <= pc else u if pb <= pc else c) & 255
        rows.append(r); old = r
    return w, h, rows


def roll(f, song):
    """reads the song on its own: only notes, === and the order matter"""
    t = open(song, encoding="utf-8").read().splitlines(); order = next(l for l in t if l.startswith("order ")).split()[1:]; pat = {}; cur = None
    for l in t:
        if l.startswith("pattern "): cur = pat[l.split()[1]] = []
        elif not l.strip(): cur = None
        elif cur is not None: cur.append([(c.split() or ["..."])[0] for c in (l.split("|") + ["", ""])[:3]])
    N = "C- C# D- D# E- F- F# G- G# A- A# B-".split(); on = [None] * 3; g = []
    for o in order:
        for r in pat[o]:
            for i, c in enumerate(r):
                if c == "===": on[i] = None
                elif c[:2] in N and c[2:].isdigit(): on[i] = N.index(c[:2]) + 12 * int(c[2:])
            g.append(on[:])
    al = [n for r in g for n in r if n is not None]; hi, lo = max(al) + 2, min(al) - 2; im = png(f)
    if not im: return "no PNG with 8-bit RGB"
    w, h, px = im
    if (w, h) != (len(g) * 8, (hi - lo + 1) * 8): return "%d by %d, not %d by %d" % (w, h, len(g) * 8, (hi - lo + 1) * 8)
    col = [bytes.fromhex(c) for c in ("E0452B", "2B6FE0", "F0B400")]; bad = []
    for x, r in enumerate(g):
        for y in range(hi - lo + 1):
            k = next((i for i in range(3) if r[i] == hi - y), None); s = {bytes(px[y * 8 + b][(x * 8 + a) * 3:(x * 8 + a) * 3 + 3]) for a in range(2, 6) for b in range(2, 6)}
            if (k is not None and s != {col[k]}) or (k is None and s & set(col)): bad.append("row %d, %s%d: %s" % (x, N[(hi - y) % 12], (hi - y) // 12, "another colour" if k is not None else "a note that is not there"))
    return "; ".join(bad[:4]) or "fine"


if __name__ == "__main__":
    a = sys.argv[1:]; sys.stdout.reconfigure(encoding="utf-8")
    try: print({"wav": judge_wav, "midi": midi, "pack": pack, "png": roll}[a[0]](*a[1:]))
    except FileNotFoundError: print("there is no file")
