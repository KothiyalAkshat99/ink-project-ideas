#!/usr/bin/env python3
"""Rémi's program, as it was last year: it knows docs/PACKETS.md up to 1.4 and nothing else. usage: oldjam.py RECORDING OUT.wav"""
import struct, sys


def crc(b):
    c = 0xffff
    for x in b:
        c ^= x << 8
        for _ in range(8): c = (c << 1 ^ 0x1021 if c & 0x8000 else c << 1) & 0xffff
    return c


def mu(u): u = ~u & 255; t = (((u & 15) << 3) + 132 << (u >> 4 & 7)) - 132; return -t if u & 128 else t


b = open(sys.argv[1], 'rb').read(); i = 8; got = {}; n = bad = 0; hi = None
while i + 10 <= len(b):
    t, m = struct.unpack_from('>QH', b, i); p = b[i + 10:i + 10 + m]; i += 10 + m; n += 1; L = (p[6] << 8 | p[7]) if m >= 10 else 0
    if m < 10 + L or p[0] != 0x4a or p[1] != 1 or p[2] != 1 or L != 120 or crc(p[:128]) != (p[128] << 8 | p[129]): bad += 1; continue
    k = p[4] << 8 | p[5]
    if hi is None: hi, hn = 0, k
    q = hi + ((k - hn + 32768) & 65535) - 32768
    if q > hi: hi, hn = q, k
    got.setdefault(q, p[8:128])
s = b''.join(struct.pack('<120h', *([mu(c) for c in got[q]] if q in got else [0] * 120)) for q in range(min(got), hi + 1)) if got else b''
open(sys.argv[2], 'wb').write(b'RIFF' + struct.pack('<I', 36 + len(s)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, 1, 24000, 48000, 2, 16) + b'data' + struct.pack('<I', len(s)) + s)
print(f'Rémi hears {len(got)} blocks of {n} packets, {bad} not understood, {len(b)} bytes')
