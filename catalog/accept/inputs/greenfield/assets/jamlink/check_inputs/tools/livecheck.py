#!/usr/bin/env python3
"""Measures what `jam live` did. usage: livecheck.py RECORDING LOG WAV WHO   -> what docs/LIVE.md promises, one line each"""
import struct, sys, zlib


def crc(b):
    c = 0xffff
    for x in b:
        c ^= x << 8
        for _ in range(8): c = (c << 1 ^ 0x1021 if c & 0x8000 else c << 1) & 0xffff
    return c


def mu(u): u = ~u & 255; t = (((u & 15) << 3) + 132 << (u >> 4 & 7)) - 132; return -t if u & 128 else t


MU = [mu(u) for u in range(256)]


def main(rec, log, wav, who):
    b = open(rec, 'rb').read(); i = 8; own = {}; there = {}; hi = None; first = None
    while i + 10 <= len(b):
        t, n = struct.unpack_from('>QH', b, i); p = b[i + 10:i + 10 + n]; i += 10 + n
        if len(p) < n or n < 10 or p[0] != 0x4a or p[1] != 1 or p[3] != who or p[2] not in (1, 2): continue
        L = p[6] << 8 | p[7]
        if n < 10 + L or L != (120 if p[2] == 1 else 0) or crc(p[:8 + L]) != (p[8 + L] << 8 | p[9 + L]): continue
        num = p[4] << 8 | p[5]
        if hi is None: hi, hn, first = 0, num, t
        q = hi + ((num - hn + 32768) & 65535) - 32768
        if abs(q - hi) > 2000 or q in own: continue
        own[q] = t; there.setdefault(q, (t, p[8:8 + L]))
        if q > hi: hi, hn = q, num
        x = p[10 + L:]
        if len(x) == 125 and x[:3] == b'\x01\x00\x78' and crc(x[:-2]) == (x[-2] << 8 | x[-1]): there.setdefault(q - 1, (t, x[3:123]))
    base = min(t - 5000 * q for q, t in own.items()); w = []
    for k, l in enumerate(open(log).read().split('\n')[:-1]):
        a = l.split()
        if len(a) != 2 or a[0] != str(k): return print(f'log line {k + 1}: `{l}`')
        w.append(None if a[1] == '-' else int(a[1]))
    last = None; delay = []
    for k, q in enumerate(w):
        if q is None: continue
        T = first + 5000 * k
        if last is not None and q <= last: return print(f'tick {k}: {q} after {last}')
        if q not in there or there[q][0] > T: return print(f'tick {k}: {q} has not arrived yet')
        last = q; delay.append(T - 5000 * q - base)
    if not delay: return print('nothing was played')
    print('no block before it has arrived, none twice'); print('never more than 80 ms' if max(delay) <= 80000 else f'one block waited {max(delay) / 1000:.1f} ms')
    end = max(k for k, q in enumerate(w) if q is not None); lost = sum(q not in there for q in range(min(there), max(there) + 1)); holes = sum(q is None for q in w[:end]); skipped = len(there) - len(delay)
    bad = skipped + max(0, holes - lost); n = len(there); print('at most 10 of 100 are missing' if bad * 100 <= 10 * n else f'{skipped} not played and {holes} empty ticks with {lost} lost, of {n}')
    parts = {}
    for q, t in own.items(): parts.setdefault((t - first) // 10000000, []).append(t - 5000 * q - base)
    B = [sorted(v)[-(-len(v) * 99 // 100) - 1] for v in parts.values()]; B = sum(B) / len(B); m = sum(delay) / len(delay)
    print('the mean delay is near enough' if m <= B + 25000 else f'mean delay {m / 1000:.1f} ms, B is {B / 1000:.1f} ms')
    if '-v' in sys.argv: print(f'max {max(delay)} bad {bad / n:.4f} mean {m / 1000:.1f} B {B / 1000:.1f}')
    s = open(wav, 'rb').read()[44:]; s = struct.unpack(f'<{len(s) // 2}h', s)
    if len(s) != 120 * len(w): return print(f'the wav has {len(s)} samples for {len(w)} ticks')
    keep = [0] * 120; e = 0
    for k, q in enumerate(w):
        x = list(s[120 * k:120 * k + 120])
        if q is not None:
            body = there[q][1]; keep = [MU[c] for c in body] if body else [0] * 120; e = 0
            if x != keep: return print(f'tick {k}: the wav has something else than block {q}')
        else:
            e += 1; f = [(abs(v) >> e) * (1 if v > 0 else -1) if e < 4 else 0 for v in keep]
            if any(x) and x != f: return print(f'tick {k}: neither silence nor the block before it, fading')
    print('the wav is what the log says')


main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]))
