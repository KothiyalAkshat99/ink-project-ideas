"""Pure-Python ECDSA P-256 / SHA-256 with RFC 6979 deterministic nonces (fixture signing only). Signatures are IEEE
P1363 (r || s, 32 + 32 bytes), the format .NET's ECDsa.SignData returns by default."""
import hashlib
import hmac

P = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
A = P - 3
B = 0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b
N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
G = (0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296,
     0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5)


def _add(p, q):
    if p is None:
        return q
    if q is None:
        return p
    if p[0] == q[0] and (p[1] + q[1]) % P == 0:
        return None
    if p == q:
        l = (3 * p[0] * p[0] + A) * pow(2 * p[1], -1, P) % P
    else:
        l = (q[1] - p[1]) * pow(q[0] - p[0], -1, P) % P
    x = (l * l - p[0] - q[0]) % P
    return x, (l * (p[0] - x) - p[1]) % P


def mul(k, pt=G):
    r = None
    while k:
        if k & 1:
            r = _add(r, pt)
        pt = _add(pt, pt)
        k >>= 1
    return r


# --- faster scalar multiplication (Jacobian coordinates, mixed addition, fixed-base table for G) ---
def _jdbl(X, Y, Z):
    if not Y:
        return 0, 1, 0
    YY = Y * Y % P
    S = 4 * X * YY % P
    ZZ = Z * Z % P
    M = 3 * (X - ZZ) * (X + ZZ) % P
    X3 = (M * M - 2 * S) % P
    return X3, (M * (S - X3) - 8 * YY * YY) % P, 2 * Y * Z % P


def _jadd_aff(X, Y, Z, x2, y2):
    if not Z:
        return x2, y2, 1
    ZZ = Z * Z % P
    U2 = x2 * ZZ % P
    S2 = y2 * ZZ * Z % P
    H = (U2 - X) % P
    R = (S2 - Y) % P
    if not H:
        if not R:
            return _jdbl(X, Y, Z)
        return 0, 1, 0
    HH = H * H % P
    HHH = H * HH % P
    V = X * HH % P
    X3 = (R * R - HHH - 2 * V) % P
    return X3, (R * (V - X3) - Y * HHH) % P, Z * H % P


def _to_aff(X, Y, Z):
    if not Z:
        return None
    zi = pow(Z, -1, P)
    z2 = zi * zi % P
    return X * z2 % P, Y * z2 * zi % P


_GT = []
_pt = G
for _i in range(256):
    _GT.append(_pt)
    _pt = _add(_pt, _pt)


def _mul_g(k):
    X, Y, Z = 0, 1, 0
    i = 0
    while k:
        if k & 1:
            X, Y, Z = _jadd_aff(X, Y, Z, *_GT[i])
        k >>= 1
        i += 1
    return _to_aff(X, Y, Z)


def _mul_any(k, pt):
    X, Y, Z = 0, 1, 0
    for b in bin(k)[2:]:
        X, Y, Z = _jdbl(X, Y, Z)
        if b == "1":
            X, Y, Z = _jadd_aff(X, Y, Z, *pt)
    return _to_aff(X, Y, Z)


def mul(k, pt=G):  # noqa: F811  (replaces the affine version above)
    k %= N
    if not k:
        return None
    return _mul_g(k) if pt == G else _mul_any(k, pt)


def _bits2int(b):
    return int.from_bytes(b, "big")


def _nonce(d, h1):
    x = d.to_bytes(32, "big")
    h = (_bits2int(h1) % N).to_bytes(32, "big")
    V, K = b"\x01" * 32, b"\x00" * 32
    K = hmac.new(K, V + b"\x00" + x + h, hashlib.sha256).digest()
    V = hmac.new(K, V, hashlib.sha256).digest()
    K = hmac.new(K, V + b"\x01" + x + h, hashlib.sha256).digest()
    V = hmac.new(K, V, hashlib.sha256).digest()
    while True:
        V = hmac.new(K, V, hashlib.sha256).digest()
        k = _bits2int(V)
        if 1 <= k < N:
            return k
        K = hmac.new(K, V + b"\x00", hashlib.sha256).digest()
        V = hmac.new(K, V, hashlib.sha256).digest()


def sign(d, msg: bytes) -> bytes:
    h1 = hashlib.sha256(msg).digest()
    e = _bits2int(h1) % N
    k = _nonce(d, h1)
    r = mul(k)[0] % N
    s = pow(k, -1, N) * (e + r * d) % N
    return r.to_bytes(32, "big") + s.to_bytes(32, "big")


def verify(pub, msg: bytes, sig: bytes) -> bool:
    if len(sig) != 64:
        return False
    r, s = _bits2int(sig[:32]), _bits2int(sig[32:])
    if not (1 <= r < N and 1 <= s < N):
        return False
    e = _bits2int(hashlib.sha256(msg).digest()) % N
    w = pow(s, -1, N)
    pt = _add(mul(e * w % N), mul(r * w % N, pub))
    return pt is not None and pt[0] % N == r


def pub_of(d):
    return mul(d)


def _b64pem(der, label):
    import base64
    b = base64.b64encode(der).decode()
    return f"-----BEGIN {label}-----\n" + "\n".join(b[i:i + 64] for i in range(0, len(b), 64)) + f"\n-----END {label}-----\n"


def spki_pem(pub):
    der = bytes.fromhex("3059301306072a8648ce3d020106082a8648ce3d030107034200") + b"\x04" + \
        pub[0].to_bytes(32, "big") + pub[1].to_bytes(32, "big")
    return _b64pem(der, "PUBLIC KEY")


def pkcs8_pem(d):
    pub = pub_of(d)
    der = bytes.fromhex("308187020100301306072a8648ce3d020106082a8648ce3d030107046d306b0201010420") + \
        d.to_bytes(32, "big") + bytes.fromhex("a144034200") + b"\x04" + pub[0].to_bytes(32, "big") + \
        pub[1].to_bytes(32, "big")
    return _b64pem(der, "PRIVATE KEY")
