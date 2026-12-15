#!/usr/bin/env python3
"""wavstat: Ines's own WAV measuring script (stdlib only). Prints key=value lines per channel.

usage: wavstat.py FILE.wav [--from N] [--to N] [--goertzel F1,F2,...] [--first K] [--only KEY]
  frames, channels, rate, format; per channel c: peak, rms, first (K samples), first_nonzero (index of the first
  |x| > 1e-6), zc_freq (from zero crossings in the window), max_step (largest |x[n]-x[n-1]|), nonfinite (count),
  goertzel_<F> (amplitude of a sine at F Hz in the window, 1.0 = full scale).
  --only KEY prints just the value of that key (e.g. ch0.rms), nothing else.
Reads PCM 16/24/32-bit and IEEE float 32/64 WAV (also WAVE_FORMAT_EXTENSIBLE)."""
import math
import struct
import sys


def read_wav(path):
    b = open(path, "rb").read()
    if b[:4] != b"RIFF" or b[8:12] != b"WAVE":
        raise SystemExit("not a RIFF/WAVE file")
    pos, fmt, data = 12, None, None
    while pos + 8 <= len(b):
        cid, size = b[pos:pos + 4], struct.unpack("<I", b[pos + 4:pos + 8])[0]
        body = b[pos + 8:pos + 8 + size]
        if cid == b"fmt ":
            tag, ch, rate, _, _, bits = struct.unpack("<HHIIHH", body[:16])
            if tag == 0xFFFE and len(body) >= 26:
                tag = struct.unpack("<H", body[24:26])[0]
            fmt = (tag, ch, rate, bits)
        elif cid == b"data":
            data = body
        pos += 8 + size + (size & 1)
    tag, ch, rate, bits = fmt
    n = len(data) // (bits // 8) // ch
    if tag == 3:
        vals = struct.unpack("<%d%s" % (n * ch, "f" if bits == 32 else "d"), data[:n * ch * bits // 8])
    elif bits == 16:
        vals = [v / 32768.0 for v in struct.unpack("<%dh" % (n * ch), data[:n * ch * 2])]
    elif bits == 24:
        vals = [int.from_bytes(data[i:i + 3], "little", signed=True) / 8388608.0 for i in range(0, n * ch * 3, 3)]
    else:
        vals = [v / 2147483648.0 for v in struct.unpack("<%di" % (n * ch), data[:n * ch * 4])]
    chans = [list(vals[c::ch]) for c in range(ch)]
    return rate, chans, "float%d" % bits if tag == 3 else "pcm%d" % bits


_ONLY = None


def emit(line):
    k, _, v = line.partition("=")
    if _ONLY is None:
        print(line)
    elif k == _ONLY:
        print(v)


def main():
    global _ONLY
    a = sys.argv[1:]
    _ONLY = a[a.index("--only") + 1] if "--only" in a else None
    path = a[0]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    rate, chans, form = read_wav(path)
    n = len(chans[0]) if chans else 0
    lo, hi = int(opt("--from", 0)), int(opt("--to", n))
    k = int(opt("--first", 8))
    gz = [float(x) for x in opt("--goertzel", "").split(",") if x]
    for line in (f"frames={n}", f"channels={len(chans)}", f"rate={rate}", f"format={form}"):
        emit(line)
    for c, x in enumerate(chans):
        w = x[lo:hi]
        fin = [v for v in w if math.isfinite(v)]
        nonfin = len(w) - len(fin)
        peak = max((abs(v) for v in fin), default=0.0)
        rms = math.sqrt(sum(v * v for v in fin) / len(fin)) if fin else 0.0
        fnz = next((i for i, v in enumerate(x) if not math.isfinite(v) or abs(v) > 1e-6), -1)
        zc = sum(1 for i in range(1, len(fin)) if (fin[i - 1] < 0 <= fin[i]) or (fin[i - 1] >= 0 > fin[i]))
        zcf = zc / 2 / (len(fin) / rate) if fin else 0.0
        step = max((abs(fin[i] - fin[i - 1]) for i in range(1, len(fin))), default=0.0)
        for line in (f"ch{c}.peak={peak:.6f}", f"ch{c}.rms={rms:.6f}", f"ch{c}.first_nonzero={fnz}",
                     f"ch{c}.zc_freq={zcf:.2f}", f"ch{c}.max_step={step:.6f}", f"ch{c}.nonfinite={nonfin}",
                     f"ch{c}.first=" + " ".join(f"{v:.6f}" for v in x[lo:lo + k])):
            emit(line)
        for f in gz:
            re_ = sum(v * math.cos(2 * math.pi * f * i / rate) for i, v in enumerate(fin))
            im_ = sum(v * math.sin(2 * math.pi * f * i / rate) for i, v in enumerate(fin))
            emit(f"ch{c}.goertzel_{f:g}={2 * math.hypot(re_, im_) / len(fin) if fin else 0:.6f}")


if __name__ == "__main__":
    main()
