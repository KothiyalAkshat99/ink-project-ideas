#!/usr/bin/env python3
"""Own reference ECC200 DataMatrix encoder/decoder (square symbols 10x10 .. 44x44, ASCII encodation, GS1 FNC1).
QA-side reference for the enrichment fixtures (dm_grids/, forced --size). Stdlib only.
Cross-checked against ppf-datamatrix 0.2 for the plain strings by gen/ref2d_enrich.py."""

# size: (data codewords, ecc codewords, data-region size, regions per side)   -- single RS block up to 44x44
SIZES = {10: (3, 5, 8, 1), 12: (5, 7, 10, 1), 14: (8, 10, 12, 1), 16: (12, 12, 14, 1), 18: (18, 14, 16, 1),
         20: (22, 18, 18, 1), 22: (30, 20, 20, 1), 24: (36, 24, 22, 1), 26: (44, 28, 24, 1),
         32: (62, 36, 14, 2), 36: (86, 42, 16, 2), 40: (114, 48, 18, 2), 44: (144, 56, 20, 2)}
FNC1 = "\x1d"

# ---------------------------------------------------------------- GF(256), poly 301
EXP = [0] * 512
LOG = [0] * 256
_x = 1
for _i in range(255):
    EXP[_i] = _x
    LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 301
for _i in range(255, 512):
    EXP[_i] = EXP[_i - 255]


def gmul(a, b):
    return 0 if a == 0 or b == 0 else EXP[LOG[a] + LOG[b]]


def gdiv(a, b):
    if b == 0:
        raise ZeroDivisionError
    return 0 if a == 0 else EXP[(LOG[a] - LOG[b]) % 255]


def rs_generator(n):
    g = [1]
    for i in range(1, n + 1):
        ng = [0] * (len(g) + 1)
        for j, c in enumerate(g):
            ng[j] ^= c
            ng[j + 1] ^= gmul(c, EXP[i])
        g = ng
    return g  # highest degree first


def rs_ecc(data, n):
    g = rs_generator(n)
    rem = list(data) + [0] * n
    for i in range(len(data)):
        c = rem[i]
        if c:
            for j in range(1, len(g)):
                rem[i + j] ^= gmul(g[j], c)
    return rem[len(data):]


def poly_eval(p, x):  # p highest degree first
    y = 0
    for c in p:
        y = gmul(y, x) ^ c
    return y


def eval_low(p, x):  # p lowest degree first
    y = 0
    for c in reversed(p):
        y = gmul(y, x) ^ c
    return y


def rs_decode(cw, n):
    """Bounded-distance RS decode (b=1). Returns (corrected codewords, number corrected) or raises ValueError."""
    synd = [poly_eval(cw, EXP[j]) for j in range(1, n + 1)]
    if not any(synd):
        return list(cw), 0
    # Berlekamp-Massey (lambda lowest degree first)
    lam, b, L, m, bb = [1], [1], 0, 1, 1
    for k in range(n):
        d = synd[k]
        for i in range(1, L + 1):
            if i < len(lam):
                d ^= gmul(lam[i], synd[k - i])
        if d == 0:
            m += 1
            continue
        coef = gdiv(d, bb)
        t = lam[:] + [0] * max(0, len(b) + m - len(lam))
        for i, c in enumerate(b):
            t[i + m] ^= gmul(coef, c)
        if 2 * L <= k:
            b, L, bb, m = lam, k + 1 - L, d, 1
        else:
            m += 1
        lam = t
    while len(lam) > 1 and lam[-1] == 0:
        lam.pop()
    if L > n // 2 or len(lam) - 1 != L:
        raise ValueError("too many errors")
    N = len(cw)
    # Chien search: position p (index in cw, 0 = highest degree N-1) has locator X = alpha^(N-1-p)
    errs = []
    for p in range(N):
        X = EXP[(N - 1 - p) % 255]
        v = eval_low(lam, gdiv(1, X))
        if v == 0:
            errs.append((p, X))
    if len(errs) != L:
        raise ValueError("too many errors")
    # Omega = S(x) * Lambda(x) mod x^n  (S lowest first: S1 + S2 x + ...)
    om = [0] * n
    for i in range(n):
        for j, c in enumerate(lam):
            if i - j >= 0:
                om[i] ^= gmul(c, synd[i - j])
    out = list(cw)
    for p, X in errs:
        Xinv = gdiv(1, X)
        num = eval_low(om, Xinv)
        der = [lam[i] if i % 2 == 1 else 0 for i in range(1, len(lam))]  # formal derivative, lowest first
        den = eval_low(der, Xinv)
        if den == 0:
            raise ValueError("too many errors")
        out[p] ^= gdiv(num, den)
    if any(poly_eval(out, EXP[j]) for j in range(1, n + 1)):
        raise ValueError("too many errors")
    return out, len(errs)


# ---------------------------------------------------------------- ASCII encodation
def encode_ascii(text, gs1=False):
    cw = [232] if gs1 else []
    i = 0
    while i < len(text):
        c = text[i]
        if c == FNC1:
            cw.append(232); i += 1
        elif c.isdigit() and i + 1 < len(text) and text[i + 1].isdigit():
            cw.append(130 + int(text[i:i + 2])); i += 2
        else:
            o = ord(c)
            if o > 255:
                raise ValueError("not Latin-1")
            cw.extend([o + 1] if o < 128 else [235, o - 127]); i += 1
    return cw


def pad(cw, ndata):
    out = list(cw)
    if len(out) < ndata:
        out.append(129)
    while len(out) < ndata:
        pos = len(out) + 1
        r = ((149 * pos) % 253) + 1
        t = 129 + r
        out.append(t if t <= 254 else t - 254)
    return out


def smallest_size(ncw):
    for s in sorted(SIZES):
        if SIZES[s][0] >= ncw:
            return s
    raise ValueError("too long")


# ---------------------------------------------------------------- placement (ISO 16022 Annex F)
def placement(nrow, ncol):
    arr = [[None] * ncol for _ in range(nrow)]

    def module(r, c, pos, bit):
        if r < 0:
            r += nrow; c += 4 - ((nrow + 4) % 8)
        if c < 0:
            c += ncol; r += 4 - ((ncol + 4) % 8)
        arr[r][c] = (pos, bit)

    def utah(r, c, pos):
        for dr, dc, bit in ((-2, -2, 1), (-2, -1, 2), (-1, -2, 3), (-1, -1, 4), (-1, 0, 5), (0, -2, 6), (0, -1, 7), (0, 0, 8)):
            module(r + dr, c + dc, pos, bit)

    def corner(lst, pos):
        for k, (r, c) in enumerate(lst):
            module(r, c, pos, k + 1)

    pos, r, c = 0, 4, 0
    while True:
        if r == nrow and c == 0:
            corner([(nrow - 1, 0), (nrow - 1, 1), (nrow - 1, 2), (0, ncol - 2), (0, ncol - 1), (1, ncol - 1), (2, ncol - 1), (3, ncol - 1)], pos); pos += 1
        if r == nrow - 2 and c == 0 and ncol % 4:
            corner([(nrow - 3, 0), (nrow - 2, 0), (nrow - 1, 0), (0, ncol - 4), (0, ncol - 3), (0, ncol - 2), (0, ncol - 1), (1, ncol - 1)], pos); pos += 1
        if r == nrow - 2 and c == 0 and ncol % 8 == 4:
            corner([(nrow - 3, 0), (nrow - 2, 0), (nrow - 1, 0), (0, ncol - 2), (0, ncol - 1), (1, ncol - 1), (2, ncol - 1), (3, ncol - 1)], pos); pos += 1
        if r == nrow + 4 and c == 2 and not ncol % 8:
            corner([(nrow - 1, 0), (nrow - 1, ncol - 1), (0, ncol - 3), (0, ncol - 2), (0, ncol - 1), (1, ncol - 3), (1, ncol - 2), (1, ncol - 1)], pos); pos += 1
        while True:
            if r < nrow and c >= 0 and arr[r][c] is None:
                utah(r, c, pos); pos += 1
            r -= 2; c += 2
            if not (r >= 0 and c < ncol):
                break
        r += 1; c += 3
        while True:
            if r >= 0 and c < ncol and arr[r][c] is None:
                utah(r, c, pos); pos += 1
            r += 2; c -= 2
            if not (r < nrow and c >= 0):
                break
        r += 3; c += 1
        if not (r < nrow or c < ncol):
            break
    if arr[nrow - 1][ncol - 1] is None:
        arr[nrow - 1][ncol - 1] = "1"; arr[nrow - 2][ncol - 2] = "1"
        arr[nrow - 1][ncol - 2] = "0"; arr[nrow - 2][ncol - 1] = "0"
    return arr


def symbol_map(size):
    """Map symbol (row, col) -> (pos, bit) | '0' | '1' (fixed/finder)."""
    nd, ne, reg, nreg = SIZES[size]
    inner = reg * nreg
    pm = placement(inner, inner)
    sym = [[None] * size for _ in range(size)]
    blk = reg + 2
    for R in range(size):
        for C in range(size):
            rr, cc = R % blk, C % blk
            if cc == 0 or rr == blk - 1:
                sym[R][C] = "1"
            elif rr == 0:
                sym[R][C] = "1" if cc % 2 == 0 else "0"
            elif cc == blk - 1:
                sym[R][C] = "1" if rr % 2 == 1 else "0"
            else:
                sym[R][C] = pm[(R // blk) * reg + rr - 1][(C // blk) * reg + cc - 1]
    return sym


def encode(text, gs1=False, size=None):
    data = encode_ascii(text, gs1)
    need = smallest_size(len(data))
    if size is None:
        size = need
    elif SIZES[size][0] < len(data):
        raise ValueError(f"{size}x{size} too small; smallest is {need}x{need}")
    nd, ne, _, _ = SIZES[size]
    cw = pad(data, nd)
    cw = cw + rs_ecc(cw, ne)
    sm = symbol_map(size)
    rows = []
    for R in range(size):
        row = ""
        for C in range(size):
            v = sm[R][C]
            row += v if isinstance(v, str) else ("1" if cw[v[0]] & (1 << (8 - v[1])) else "0")
        rows.append(row)
    return {"size": size, "smallest_size": need, "data_codewords": data, "codewords": cw, "matrix": rows}


def read_codewords(rows):
    size = len(rows)
    nd, ne, _, _ = SIZES[size]
    sm = symbol_map(size)
    cw = [0] * (nd + ne)
    for R in range(size):
        for C in range(size):
            v = sm[R][C]
            if not isinstance(v, str) and rows[R][C] == "1":
                cw[v[0]] |= 1 << (8 - v[1])
    return cw


def decode_ascii(cw):
    out, gs1, i = [], False, 0
    while i < len(cw):
        c = cw[i]
        if c == 129:
            break
        if c == 232:
            if i == 0:
                gs1 = True
            else:
                out.append(FNC1)
        elif 1 <= c <= 128:
            out.append(chr(c - 1))
        elif 130 <= c <= 229:
            out.append(f"{c - 130:02d}")
        elif c == 235:
            i += 1; out.append(chr(cw[i] + 127))
        else:
            raise ValueError(f"codeword {c} not ASCII encodation")
        i += 1
    return "".join(out), gs1


def decode(rows):
    size = len(rows)
    nd, ne, _, _ = SIZES[size]
    cw = read_codewords(rows)
    fixed, ncorr = rs_decode(cw, ne)
    text, gs1 = decode_ascii(fixed[:nd])
    return text, gs1, ncorr
