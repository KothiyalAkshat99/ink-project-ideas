"""Minimal miniSEED 2 / miniSEED 3 writer and reader with Steim1/Steim2, stdlib only (tsfold asset generator).

Written from the public SEED 2.4 manual (fixed header, blockette 1000, Steim1/2 frames) and the FDSN miniSEED 3
specification (2023). Steim frames are always big-endian; the miniSEED 2 header byte order follows the word-order
byte of blockette 1000; miniSEED 3 headers are little-endian with a CRC-32C.
"""
import struct
from datetime import datetime, timedelta, timezone

UTC = timezone.utc
EPOCH = datetime(1970, 1, 1, tzinfo=UTC)

S2_OPTS = ((7, 4, 3, 2), (6, 5, 3, 1), (5, 6, 3, 0), (4, 8, 1, None), (3, 10, 2, 3), (2, 15, 2, 2), (1, 30, 2, 1))
S1_OPTS = ((4, 8, 1), (2, 16, 2), (1, 32, 3))


def _fits(d, bits):
    lim = 1 << (bits - 1)
    return -lim <= d < lim


def steim_encode(samples, start, prev_last, nframes, steim=2):
    """Pack samples[start:] into nframes Steim frames. Returns (bytes, n_used)."""
    n = len(samples)
    words_per = []  # list of frames, each a list of 16 (nibble, word)
    i = start
    opts = S2_OPTS if steim == 2 else S1_OPTS
    for f in range(nframes):
        frame = [(0, 0)] * 16
        first = 3 if f == 0 else 1
        for wpos in range(first, 16):
            if i >= n:
                break
            for opt in opts:
                k, bits = opt[0], opt[1]
                if i + k > n:
                    continue
                ds = []
                ok = True
                for j in range(k):
                    d = samples[i + j] - (samples[i + j - 1] if i + j > start else prev_last)
                    if not _fits(d, bits):
                        ok = False
                        break
                    ds.append(d)
                if not ok:
                    continue
                mask = (1 << bits) - 1
                val = 0
                for d in ds:
                    val = (val << bits) | (d & mask)
                if steim == 2:
                    nib, dnib = opt[2], opt[3]
                    word = val if dnib is None else ((dnib << 30) | val)
                else:
                    nib = opt[2]
                    word = val
                frame[wpos] = (nib, word & 0xFFFFFFFF)
                i += k
                break
            else:
                raise ValueError("difference too large for Steim")
        words_per.append(frame)
    used = i - start
    out = bytearray()
    for f, frame in enumerate(words_per):
        if f == 0:
            frame[1] = (0, samples[start] & 0xFFFFFFFF)
            frame[2] = (0, samples[start + used - 1] & 0xFFFFFFFF)
        ctrl = 0
        for j, (nib, _) in enumerate(frame):
            ctrl |= nib << (30 - 2 * j)
        frame[0] = (0, ctrl)
        out += b"".join(struct.pack(">I", w) for _, w in frame)
    return bytes(out), used


def _sx(v, bits):
    return v - (1 << bits) if v & (1 << (bits - 1)) else v


def steim_decode(data, nsamples, steim=2):
    diffs = []
    x0 = xn = None
    for f in range(len(data) // 64):
        w = struct.unpack(">16I", data[f * 64:(f + 1) * 64])
        ctrl = w[0]
        for j in range(1, 16):
            nib = (ctrl >> (30 - 2 * j)) & 3
            word = w[j]
            if f == 0 and j == 1:
                x0 = _sx(word, 32)
                continue
            if f == 0 and j == 2:
                xn = _sx(word, 32)
                continue
            if nib == 0:
                continue
            if nib == 1:
                diffs += [_sx((word >> s) & 0xFF, 8) for s in (24, 16, 8, 0)]
            elif steim == 1:
                if nib == 2:
                    diffs += [_sx((word >> s) & 0xFFFF, 16) for s in (16, 0)]
                else:
                    diffs.append(_sx(word, 32))
            else:
                dnib = word >> 30
                if nib == 2:
                    k, bits = {1: (1, 30), 2: (2, 15), 3: (3, 10)}[dnib]
                else:
                    k, bits = {0: (5, 6), 1: (6, 5), 2: (7, 4)}[dnib]
                m = (1 << bits) - 1
                diffs += [_sx((word >> (bits * (k - 1 - q))) & m, bits) for q in range(k)]
    out = [x0]
    for d in diffs[1:nsamples]:
        out.append(out[-1] + d)
    assert len(out) == nsamples, (len(out), nsamples)
    assert out[-1] == xn, "reverse integration constant mismatch"
    return out


def btime(us):
    t = EPOCH + timedelta(microseconds=us)
    return t.year, t.timetuple().tm_yday, t.hour, t.minute, t.second, t.microsecond // 100


def ms2_record(seq, net, sta, loc, cha, start_us, samples, i0, prev_last, reclen=512, steim=2, rate=(100, 1),
               little=False, time_corr=0, act_flags=0, quality="D"):
    """One miniSEED 2 record. Returns (bytes, n_used)."""
    nframes = (reclen - 64) // 64
    data, used = steim_encode(samples, i0, prev_last, nframes, steim)
    e = "<" if little else ">"
    y, doy, hh, mm, ss, frac = btime(start_us)
    hdr = (b"%06d" % seq) + quality.encode() + b" " + sta.ljust(5).encode() + loc.ljust(2).encode() + \
        cha.ljust(3).encode() + net.ljust(2).encode()
    hdr += struct.pack(e + "HHBBBBH", y, doy, hh, mm, ss, 0, frac)
    hdr += struct.pack(e + "Hhh", used, rate[0], rate[1])
    hdr += struct.pack(e + "BBBB", act_flags, 0, 0, 1)
    hdr += struct.pack(e + "iHH", time_corr, 64, 48)
    b1000 = struct.pack(e + "HHBBBB", 1000, 0, 10 if steim == 1 else 11, 0 if little else 1,
                        {512: 9, 4096: 12}[reclen], 0)
    rec = hdr + b1000 + b"\x00" * (64 - 56) + data
    assert len(rec) == reclen
    return rec, used


def ms2_parse(rec):
    """-> dict(net, sta, loc, cha, start_us, n, rate, samples) honouring byte order and time correction."""
    y_be = struct.unpack(">H", rec[20:22])[0]
    e = ">" if 1900 <= y_be <= 2100 else "<"
    y, doy, hh, mm, ss, _, frac = struct.unpack(e + "HHBBBBH", rec[20:30])
    n, fac, mul = struct.unpack(e + "Hhh", rec[30:36])
    act = rec[36]
    tc, doff, boff = struct.unpack(e + "iHH", rec[40:48])
    enc = rec[boff + 4]
    t = datetime(y, 1, 1, tzinfo=UTC) + timedelta(days=doy - 1, hours=hh, minutes=mm, seconds=ss,
                                                   microseconds=frac * 100)
    us = int((t - EPOCH) / timedelta(microseconds=1))
    if tc and not (act & 0x02):
        us += tc * 100
    rate = (fac * mul) if fac > 0 and mul > 0 else (1.0 / (-fac) * mul if fac < 0 and mul > 0 else None)
    s = steim_decode(rec[doff:], n, 1 if enc == 10 else 2)
    return {"net": rec[18:20].decode().strip(), "sta": rec[8:13].decode().strip(), "loc": rec[13:15].decode().strip(),
            "cha": rec[15:18].decode().strip(), "start_us": us, "n": n, "rate": rate, "samples": s}


# ---- CRC-32C (Castagnoli), for miniSEED 3
_T = []
for _i in range(256):
    _c = _i
    for _ in range(8):
        _c = (_c >> 1) ^ 0x82F63B78 if _c & 1 else _c >> 1
    _T.append(_c)


def crc32c(b):
    c = 0xFFFFFFFF
    for x in b:
        c = _T[(c ^ x) & 0xFF] ^ (c >> 8)
    return c ^ 0xFFFFFFFF


def ms3_record(sid, start_ns, samples, i0, prev_last, rate=100.0, nframes=7, pubver=1, extra=b""):
    data, used = steim_encode(samples, i0, prev_last, nframes, 2)
    t = EPOCH + timedelta(microseconds=start_ns // 1000)
    nano = (start_ns % 1_000_000_000)
    sidb = sid.encode()
    hdr = b"MS" + struct.pack("<BBIHHBBBBdIIBBHI", 3, 0, nano, t.year, t.timetuple().tm_yday, t.hour, t.minute,
                                t.second, 11, rate, used, 0, pubver, len(sidb), len(extra), len(data))
    rec = bytearray(hdr + sidb + extra + data)
    struct.pack_into("<I", rec, 28, crc32c(bytes(rec)))
    return bytes(rec), used


def ms3_parse(rec):
    (v, flags, nano, y, doy, hh, mm, ss, enc, rate, n, crc, pub, lsid, lex, ldata) = struct.unpack(
        "<BBIHHBBBBdIIBBHI", rec[2:40])
    chk = bytearray(rec[:40 + lsid + lex + ldata])
    struct.pack_into("<I", chk, 28, 0)
    assert crc32c(bytes(chk)) == crc
    t = datetime(y, 1, 1, tzinfo=UTC) + timedelta(days=doy - 1, hours=hh, minutes=mm, seconds=ss)
    ns = int((t - EPOCH) / timedelta(microseconds=1)) * 1000 + nano
    sid = rec[40:40 + lsid].decode()
    s = steim_decode(rec[40 + lsid + lex:40 + lsid + lex + ldata], n, 2)
    return {"sid": sid, "start_ns": ns, "n": n, "rate": rate, "samples": s, "len": 40 + lsid + lex + ldata}


def us_of(iso):
    t = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return int((t - EPOCH) / timedelta(microseconds=1))


def iso_of(us):
    t = EPOCH + timedelta(microseconds=us)
    return t.strftime("%Y-%m-%dT%H:%M:%S.") + f"{t.microsecond:06d}Z"
