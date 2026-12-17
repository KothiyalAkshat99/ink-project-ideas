#!/usr/bin/env python3
"""usage: bendcheck.py make OUT.wav SECONDS   a long saw whose every sample tells where it is
bendcheck.py check IN.wav OUT.wav RATE    each sample of OUT against docs/CLOCKS.md 5.1"""
import array, struct, sys
from fractions import Fraction


def wav(p): a = array.array('h'); b = open(p, 'rb').read(); a.frombytes(b[44:]); return a


if sys.argv[1] == 'make':
    n = int(sys.argv[3]) * 24000; a = array.array('h', ((k * 7919) % 30011 - 15005 if k & 1 else (k * 31) % 29989 - 14994 for k in range(n)))
    open(sys.argv[2], 'wb').write(b'RIFF' + struct.pack('<I', 36 + 2 * n) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, 1, 24000, 48000, 2, 16) + b'data' + struct.pack('<I', 2 * n) + a.tobytes())
else:
    x, y = wav(sys.argv[2]), wav(sys.argv[3]); S = 10**9 + int(Fraction(sys.argv[4]) * 1000); D = 10**9; n = (len(x) - 1) * D // S + 1; x.append(0)
    if len(y) != n: print(f'{len(y)} samples, {n} are right'); sys.exit()
    for k in range(n):
        i, q = divmod(k * S, D)
        if y[k] != x[i] + ((x[i + 1] - x[i]) * q * 2 + D) // (2 * D): print(f'sample {k} is {y[k]}, right is {x[i] + ((x[i + 1] - x[i]) * q * 2 + D) // (2 * D)}'); sys.exit()
    print(f'{n} samples, all right')
