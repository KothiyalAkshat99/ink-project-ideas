"""The K-61's arithmetic a second time, straight from docs/service/ARITHMETIC.md with Python's whole numbers; make.py compares it with k61.cpp. A number is (sign, 12-digit integer, exponent)."""
from math import isqrt
Z = (1, 0, 0)
class E(Exception): pass
def norm(s, m, e):           # m * 10^(e-11), cut
    if not m: return Z
    while m >= 10 ** 12: m //= 10; e += 1
    while m < 10 ** 11: m *= 10; e -= 1
    if e > 99: raise E(1)
    return Z if e < -99 else (s, m, e)
def add(a, b):
    if not a[1]: return b
    if not b[1]: return a
    if a[2] < b[2]: a, b = b, a
    t = a[0] * a[1] * 10 + b[0] * (b[1] * 10 // 10 ** (a[2] - b[2])); return norm(1 if t > 0 else -1, abs(t), a[2] - 1)
def neg(a): return (-a[0], a[1], a[2]) if a[1] else a
def mul(a, b): return norm(a[0] * b[0], a[1] * b[1], a[2] + b[2] - 11)
def div(a, b):
    if not b[1]: raise E(0)
    return norm(a[0] * b[0], a[1] * 10 ** 13 // b[1], a[2] - b[2] - 2) if a[1] else Z
def sqrt(a):
    if a[0] < 0: raise E(0)
    if not a[1]: return Z
    e = a[2] - 11 - 20; m = a[1] * 10 ** 20
    if e % 2: m *= 10; e -= 1
    return norm(1, isqrt(m), e // 2 + 11)
L = [693147180559, 95310179804, 9950330853, 999500333, 99995000, 9999950, 999999]; LX = 2302585092994
def fx(v): return norm(1 if v >= 0 else -1, abs(v), -1)
def ln(a):
    if a[0] < 0 or not a[1]: raise E(0)
    p = a[1] * 10; s = 0
    for k in range(7):
        while p + p // 10 ** k <= 10 ** 13: p += p // 10 ** k; s += L[k]
    return fx(a[2] * LX + LX - s - (10 ** 13 - p) // 10)
def exp(a):
    k = a[2] + 1; v = a[1] * 10 ** k if k >= 0 else a[1] // 10 ** -k
    if v >= 230 * 10 ** 12:
        if a[0] > 0: raise E(1)
        return Z
    q, r = divmod(a[0] * v, LX); n = []
    for l in L: n.append(r // l); r %= l
    p = 10 ** 12 + r
    for k in range(6, -1, -1):
        for _ in range(n[k]): p += p // 10 ** k
    return norm(1, p, q - 1)
def power(y, x):
    if y[0] < 0: raise E(0)
    if not y[1]:
        if x[0] < 0 or not x[1]: raise E(0)
        return Z
    return exp(mul(x, ln(y)))
def text(a): d = str(a[1]).zfill(12); return f"{'-' if a[0] < 0 else ''}{d[0]}.{d[1:]}E{'-' if a[2] < 0 else ''}{abs(a[2]):02d}"
