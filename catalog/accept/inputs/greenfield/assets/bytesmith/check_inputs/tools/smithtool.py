"""Looks at what bytesmith made, without asking bytesmith.
   run FILE [KEYS]                 the screen of the Maritsa
   banks FILE N LIVE DEAD          runs it; at most N banks, the sign =NAME= of each needed .farproc once in the file, none of the others
   map MAP FILE LINES              is the map true? LINES: FILE:LINE kind name bytes(?? where an address is) places of long branches
   squeeze OLD NEW LIMIT KEYS      NEW leaves OLD's bytes in their place, starts it, and the screen is the same
   tape WAV FILE                   reads the tape again"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import m8
def rd(f): return open(f, "rb").read()
def screen(b, keys="", n=3000000):
    try: t, why = m8.Machine(b, keys).run(n)
    except m8.End as e: t, why = "", str(e)
    return t + ("" if not why else "[%s]\n" % why)


def banks(f, n, live, dead):
    b = rd(f); o = screen(b)
    if b[:2] != b"MB": return o + "no .m8b\n"
    if b[6] > int(n): o += "%d banks, %s allowed\n" % (b[6], n)
    for s in live.split(","):
        c = b.count(b"=" + s.upper().encode() + b"=")
        if c != 1: o += "%s is in it %d times\n" % (s, c)
    for s in dead.split(","):
        if s and b"=" + s.upper().encode() + b"=" in b: o += "%s is in it\n" % s
    return o


def parts(b):
    """area -> (first address, bytes)"""
    n = b[4] | b[5] << 8; at = b[2] | b[3] << 8
    if b[:2] == b"M8": return {"main": (at, b[6:6 + n])}
    return {"main": (at, b[7:7 + n]), **{"bank%d" % i: (0xA000, b[7 + n + 8192 * i:7 + n + 8192 * (i + 1)]) for i in range(b[6])}}


def maps(text, f, lines):
    P = parts(rd(f)); want = {}; bad = []; order = list(P)
    for l in open(lines, encoding="utf-8").read().splitlines(): w, k, n, x, lg = l.split("\t"); want[w] = (k, n, x, [] if lg == "-" else [int(q) for q in lg.split(",")])
    rows = []; totals = {}
    for l in text.splitlines():
        m = re.fullmatch(r"(main|bank\d+) ([0-9A-F]{4})-([0-9A-F]{4}) (code|data|stub|free) (\S+) (\S+)((?: \+3 long -?\d+)*)", l)
        if m: rows.append((m[1], int(m[2], 16), int(m[3], 16), m[4], m[5], m[6], [int(x) for x in re.findall(r"long (-?\d+)", m[7])])); continue
        m = re.fullmatch(r"total (main|bank\d+) code (\d+) data (\d+) stub (\d+) free (\d+)", l)
        if m: totals[m[1]] = tuple(int(m[i]) for i in (2, 3, 4, 5)); continue
        return "not a line of the map: " + l[:80]
    if [order.index(r[0]) if r[0] in order else 99 for r in rows] != sorted(order.index(r[0]) if r[0] in order else 99 for r in rows): return "the parts are not in their order"
    for a, (at, b) in P.items():
        pos = at; sums = dict(code=0, data=0, stub=0, free=0)
        for r in rows:
            if r[0] != a: continue
            if r[1] != pos or r[2] < r[1]: bad.append("%s: after $%04X comes $%04X" % (a, pos - 1, r[1]))
            x = b[r[1] - at:r[2] + 1 - at]; pos = r[2] + 1; sums[r[3]] += len(x)
            if r[3] == "free":
                if any(x) or a == "main": bad.append("%s %04X is not free" % (a, r[1]))
            elif r[3] == "stub":
                if a != "main": bad.append("a stub in " + a)
                if len(x) > 80: bad.append("a stub of %d bytes" % len(x))
            else:
                if r[4] not in want: bad.append("what is %s at %s %04X" % (r[4], a, r[1])); continue
                k, n, h, lg = want.pop(r[4]); got = x.hex().upper()
                if len(h) != len(got) or any(p != "?" and p != q for p, q in zip(h, got)): bad.append("%s has other bytes than those at %s %04X" % (r[4], a, r[1]))
                if (k, n) != (r[3], r[5]): bad.append("%s is %s %s, not %s %s" % (r[4], k, n, r[3], r[5]))
                d = [(x[q + 3] | x[q + 4] << 8) - (r[1] + q + 2) for q in lg if q + 4 < len(x)]
                if d != r[6]: bad.append("%s: long %s, not %s" % (r[4], d, r[6]))
        if pos != at + len(b): bad.append("%s ends at $%04X, not $%04X" % (a, at + len(b) - 1, pos - 1))
        if totals.get(a) != tuple(sums[k] for k in ("code", "data", "stub", "free")): bad.append("the sums of " + a)
    bad += ["%s is missing" % x for x in want]; return "; ".join(bad[:8]) or "ok"


def squeeze(old, new, limit, keys):
    a, b = rd(old), rd(new); at = a[2] | a[3] << 8; code = a[6:]
    if len(b) > int(limit): return "%d bytes, %s allowed" % (len(b), limit)
    if a == b: return "ok" if int(limit) >= len(a) else "it is the old file"
    try:
        m = m8.Machine(b, keys)
        while m.steps < 30000000:
            if m.pc == at and m.steps and bytes(m.m[at:at + len(code)]) == code: break
            m.step()
        else: return "the old program never starts"
        if m.s != 0xFD or m.m[0x1FE:0x200] != b"\xfe\xff": return "the stack is another one"
        if m.out: return "it prints something before"
    except m8.End as e: return "while unpacking: %s" % (e or "the end")
    t, why = m.run(m.steps + 3000000); return "ok" if (t, why) == m8.Machine(a, keys).run(3000000) else "the screen is another one: " + why


def tape(wav, f):
    b = rd(wav); fmt = b.index(b"fmt ") + 8; i = b.index(b"data"); d = b[i + 8:i + 8 + int.from_bytes(b[i + 4:i + 8], "little")]
    if (int.from_bytes(b[fmt + 2:fmt + 4], "little"), int.from_bytes(b[fmt + 4:fmt + 8], "little"), int.from_bytes(b[fmt + 14:fmt + 16], "little")) != (1, 19200, 8): return "not mono, 19200, 8 bits"
    if len(d) % 16: return "half a bit"
    bits = []
    for k in range(0, len(d), 16):
        s = [x - 128 for x in d[k:k + 16]]; e = [sum(s[j] * (1 if j % q < q // 2 else -1) for j in range(16)) for q in (8, 16)]; bits.append(1 if abs(e[0]) > abs(e[1]) else 0)
        if max(map(abs, s)) < 20: return "too quiet"
    if bits[:2400] != [1] * 2400 or 0 not in bits: return "the beginning"
    i = 2400; o = bytearray()
    if bits[i]: return "more than 2400 bits before the first byte"
    while i < len(bits) and not bits[i]: o.append(sum(v << k for k, v in enumerate(bits[i + 1:i + 9]))); i += 9; ok = bits[i:i + 1] == [1]; i += 1
    if bits[i:] != [1] * len(bits[i:]) or len(bits) - i < 99: return "the end"
    x = 0
    for c in o: x ^= c
    return "ok" if bytes(o[:-1]) == rd(f) and x == 0 else "other bytes"


if __name__ == "__main__":
    c, a = sys.argv[1], sys.argv[2:]
    r = screen(rd(a[0]), *a[1:]) if c == "run" else banks(*a) if c == "banks" else maps(sys.stdin.read(), *a) if c == "map" else squeeze(*a) if c == "squeeze" else tape(*a); sys.stdout.buffer.write((r if r.endswith("\n") else r + "\n").encode())
