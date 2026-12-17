"""docs/WIRE.md in plain Python: Ed25519 (RFC 8032), X25519 (RFC 7748), HKDF-SHA-256, AES-256-GCM, cards, envelopes, key letters, sticks. For tests and made-up data only: slow, and not hardened against anybody who measures time."""
import hashlib, hmac, json, struct, zlib
H = lambda *b: hashlib.sha256(b''.join(b)).digest()
P = 2**255 - 19; L = 2**252 + 27742317777372353535851937790883648493; Dd = -121665 * pow(121666, -1, P) % P; I = pow(2, (P - 1) // 4, P)


def _x(y, sign):
    if y >= P: return None
    x2 = (y * y - 1) * pow(Dd * y * y + 1, -1, P) % P; x = pow(x2, (P + 3) // 8, P)
    if (x * x - x2) % P: x = x * I % P
    if (x * x - x2) % P or (x == 0 and sign): return None
    return P - x if x & 1 != sign else x


def _add(p, q):
    a = (p[1] - p[0]) * (q[1] - q[0]) % P; b = (p[1] + p[0]) * (q[1] + q[0]) % P; c = 2 * p[3] * q[3] * Dd % P; d = 2 * p[2] * q[2] % P; e, f, g, h = b - a, d - c, d + c, b + a
    return e * f % P, g * h % P, f * g % P, e * h % P


def _dbl(p):
    a = p[0] * p[0] % P; b = p[1] * p[1] % P; c = 2 * p[2] * p[2] % P; h = a + b; e = h - (p[0] + p[1]) ** 2 % P; g = a - b; f = c + g
    return e * f % P, g * h % P, f * g % P, e * h % P


_gy = 4 * pow(5, -1, P) % P; _gx = _x(_gy, 0); G = (_gx, _gy, 1, _gx * _gy % P); ZERO = (0, 1, 1, 0); _tab = []


def _base(s):
    if not _tab:
        q = G
        for _ in range(64):
            row = [ZERO]
            for _ in range(15): row.append(_add(row[-1], q))
            _tab.append(row); q = _add(row[8], row[8])
    r = ZERO
    for i in range(64): r = _add(r, _tab[i][s >> 4 * i & 15])
    return r


def _mul(s, p):
    t = [ZERO]
    for _ in range(15): t.append(_add(t[-1], p))
    r = ZERO
    for i in range(63, -1, -1):
        r = _dbl(_dbl(_dbl(_dbl(r)))); r = _add(r, t[s >> 4 * i & 15])
    return r


def _pack(p): z = pow(p[2], -1, P); x, y = p[0] * z % P, p[1] * z % P; return (y | (x & 1) << 255).to_bytes(32, 'little')


def _unpack(b): y = int.from_bytes(b, 'little'); s = y >> 255; y &= 2**255 - 1; x = _x(y, s); return None if x is None else (x, y, 1, x * y % P)


def _half(seed): h = hashlib.sha512(seed).digest(); a = int.from_bytes(h[:32], 'little'); return a & (1 << 254) - 8 | 1 << 254, h[32:]


def sign_pub(seed): return _pack(_base(_half(seed)[0]))


def sign(seed, m):
    a, pre = _half(seed); A = _pack(_base(a)); r = int.from_bytes(hashlib.sha512(pre + m).digest(), 'little') % L; R = _pack(_base(r))
    return R + ((r + int.from_bytes(hashlib.sha512(R + A + m).digest(), 'little') * a) % L).to_bytes(32, 'little')


def verify(pub, m, sig):
    A = _unpack(pub); s = int.from_bytes(sig[32:], 'little')
    if A is None or s >= L or len(sig) != 64: return False
    k = int.from_bytes(hashlib.sha512(sig[:32] + pub + m).digest(), 'little') % L; neg = (P - A[0], A[1], 1, P - A[3])
    return _pack(_add(_base(s), _mul(k, neg))) == sig[:32]


def x25519(k, u=(9).to_bytes(32, 'little')):
    k = int.from_bytes(k, 'little') & (1 << 254) - 8 | 1 << 254; u = int.from_bytes(u, 'little') & (1 << 255) - 1; x2, z2, x3, z3, sw = 1, 0, u, 1, 0
    for t in range(254, -1, -1):
        b = k >> t & 1
        if sw ^ b: x2, x3, z2, z3 = x3, x2, z3, z2
        sw = b; a, c = x2 + z2, x2 - z2; aa, cc = a * a % P, c * c % P; e = aa - cc; da, cb = (x3 - z3) * a % P, (x3 + z3) * c % P; x3 = (da + cb) ** 2 % P; z3 = u * (da - cb) ** 2 % P; x2 = aa * cc % P; z2 = e * (aa + 121665 * e) % P
    if sw: x2, z2 = x3, z3
    return (x2 * pow(z2, P - 2, P) % P).to_bytes(32, 'little')


def hkdf(secret, info): return hmac.new(hmac.new(bytes(32), secret, 'sha256').digest(), info + b'\1', 'sha256').digest()


def _sbox():
    s = [0] * 256; p = q = 1
    while 1:
        p = p ^ p << 1 & 255 ^ (27 if p & 128 else 0); q ^= q << 1; q ^= q << 2; q ^= q << 4; q &= 255
        if q & 128: q ^= 9
        x = q
        for k in range(1, 5): x ^= (q << k | q >> 8 - k) & 255
        s[p] = x ^ 99
        if p == 1: s[0] = 99; return s


S = _sbox(); T0 = [(lambda d: d << 24 | v << 16 | v << 8 | d ^ v)((v << 1 ^ (283 if v & 128 else 0)) & 255) for v in S]
T = [T0] + [[(x >> r | x << 32 - r) & 0xffffffff for x in T0] for r in (8, 16, 24)]


def _keys(key):
    w = list(struct.unpack('>8I', key)); rc = 1; sub = lambda t: S[t >> 24] << 24 | S[t >> 16 & 255] << 16 | S[t >> 8 & 255] << 8 | S[t & 255]
    for i in range(8, 60):
        t = w[-1]
        if i % 8 == 0: t = sub((t << 8 | t >> 24) & 0xffffffff) ^ rc << 24; rc <<= 1
        elif i % 8 == 4: t = sub(t)
        w.append(w[-8] ^ t)
    return w


def _block(w, b):
    s = [x ^ y for x, y in zip(struct.unpack('>4I', b), w)]
    for r in range(4, 56, 4): s = [T[0][s[i] >> 24] ^ T[1][s[(i + 1) % 4] >> 16 & 255] ^ T[2][s[(i + 2) % 4] >> 8 & 255] ^ T[3][s[(i + 3) % 4] & 255] ^ w[r + i] for i in range(4)]
    return struct.pack('>4I', *((S[s[i] >> 24] << 24 | S[s[(i + 1) % 4] >> 16 & 255] << 16 | S[s[(i + 2) % 4] >> 8 & 255] << 8 | S[s[(i + 3) % 4] & 255]) ^ w[56 + i] for i in range(4)))


def _gcm(key, nonce, data, aad, enc):
    w = _keys(key); out = bytearray()
    for i in range(0, len(data), 16): out += bytes(a ^ b for a, b in zip(data[i:i + 16], _block(w, nonce + struct.pack('>I', 2 + i // 16))))
    h = int.from_bytes(_block(w, bytes(16)), 'big'); pw = []
    for _ in range(128): pw.append(h); h = h >> 1 ^ (0xe1 << 120 if h & 1 else 0)
    y = 0; c = bytes(out) if enc else data; pad = lambda b: b + bytes(-len(b) % 16); g = pad(aad) + pad(c) + struct.pack('>QQ', 8 * len(aad), 8 * len(c))
    for i in range(0, len(g), 16):
        v = y ^ int.from_bytes(g[i:i + 16], 'big'); y = 0
        while v: n = v.bit_length(); y ^= pw[128 - n]; v ^= 1 << n - 1
    return bytes(out), bytes(a ^ b for a, b in zip(y.to_bytes(16, 'big'), _block(w, nonce + b'\0\0\0\1')))


def seal(key, nonce, data, aad=b''): c, t = _gcm(key, nonce, data, aad, 1); return c + t


def unseal(key, nonce, data, aad=b''):
    if len(data) < 16: return None
    p, t = _gcm(key, nonce, data[:-16], aad, 0); return p if t == data[-16:] else None


class Me:
    def __init__(s, text):
        d = dict(l.split() for l in text.splitlines() if l.strip()); s.name, s.seed, s.key = d['name'], bytes.fromhex(d['sign']), bytes.fromhex(d['box']); s.sign, s.box = sign_pub(s.seed), x25519(s.key)
    def card(s, v=1): return f'hushmesh-card {v} {s.name} {s.sign.hex()} {s.box.hex()}\n'


ident = lambda e: H(e)[:16].hex()
js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode()
Z = bytes(8)


def message(me, body, rnd, epoch=None, key=None, version=1, aad_only=False):
    """rnd: function n -> n bytes"""
    b = body if isinstance(body, bytes) else js(body)
    if version == 2: c = zlib.compressobj(9, 8, -15); b = c.compress(b) + c.flush()
    h = b'HM' + bytes([version, 0 if epoch is None else 1]) + (epoch or Z) + me.sign + rnd(12)
    m = h + (b if epoch is None else seal(key, h[44:56], b, h)); return m + sign(me.seed, m)


def letter(me, before, roster, rnd, key=None):
    """-> envelope, epoch key. roster: {'g','no','t','m':[[name, sign hex, box hex], ...],'out','after'}"""
    key = key or rnd(32); h = b'HM\1\2' + before + me.sign + rnd(12) + bytes([len(roster['m'])])
    for m in roster['m']:
        box = bytes.fromhex(m[2]); e = rnd(32); E = x25519(e); h += H(box)[:8] + E + seal(hkdf(x25519(e, box), b'hushmesh key' + E + box), bytes(12), key)
    h += seal(key, h[44:56], js(roster), h); return h + sign(me.seed, h), key


def open_letter(me, e):
    """-> key, roster; (None, None) if there is nothing for me; (None, 'bad') if it does not open"""
    n = e[56]; a = 57 + 88 * n; tag = H(me.box)[:8]
    for i in range(n):
        s = e[57 + 88 * i:145 + 88 * i]
        if s[:8] == tag:
            k = unseal(hkdf(x25519(me.key, s[8:40]), b'hushmesh key' + s[8:40] + me.box), bytes(12), s[40:]); r = k and unseal(k, e[44:56], e[a:-64], e[:a])
            try: return (k, json.loads(r)) if r else (None, 'bad')
            except ValueError: return None, 'bad'
    return None, None


def stick(es): return b'HMS1' + b''.join(struct.pack('>I', len(e)) + e for e in es)


def unstick(b):
    """-> envelopes, 1 if the end is broken"""
    i = 4; o = []
    while i < len(b):
        if i + 4 > len(b) or i + 4 + int.from_bytes(b[i:i + 4], 'big') > len(b): return o, 1
        n = int.from_bytes(b[i:i + 4], 'big'); o.append(b[i + 4:i + 4 + n]); i += 4 + n
    return o, 0


if __name__ == '__main__':
    hx = bytes.fromhex; s = hx('4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb'); g = sign(s, b'\x72')
    assert sign_pub(s).hex().startswith('3d4017c3') and g.hex().startswith('92a009a9') and verify(sign_pub(s), b'\x72', g) and not verify(sign_pub(s), b'\x73', g)
    assert x25519(hx('77076d0a7318a57d3c16c17251b26645' + '4c66c2b3e2a4e8c5' * 2), x25519(hx('5d' * 32))) == x25519(hx('5d' * 32), x25519(hx('77076d0a7318a57d3c16c17251b26645' + '4c66c2b3e2a4e8c5' * 2)))
    k = hx('feffe9928665731c6d6a8f9467308308' * 2); n = hx('cafebabefacedbaddecaf888'); p = hx('d9313225f88406e5a55909c5aff5269a86a7a9531534f7da2e4c303d8a318a721c3c0c95956809532fcf0e2449a6b525b16aedf5aa0de657ba637b39'); a = hx('feedfacedeadbeeffeedfacedeadbeefabaddad2')
    assert seal(k, n, p, a)[-16:].hex() == '76fc6ece0f4e1768cddf8853bb2d551b' and unseal(k, n, seal(k, n, p, a), a) == p; print('ok')
