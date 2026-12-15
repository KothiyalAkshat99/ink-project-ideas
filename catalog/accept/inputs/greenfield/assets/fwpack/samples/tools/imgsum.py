#!/usr/bin/env python3
"""Mira's image summary script (stdlib only): what is really in a firmware file.

usage: imgsum.py FILE [--base ADDR] [--bytes ADDR N] [--crc32 START END] [--fill 0xFF] [--only KEY]

Reads Intel HEX (record types 00-05), Motorola S-records (S0-S9), TI-TXT (@ADDR blocks, q) and raw .bin (needs
--base). Prints key=value lines:
  format, data_records, segments (count), lowest, highest, used_bytes, digest, start (start address record or -)
  segment=<start>,<end>,<length> lines in address order (adjacent data joined; 0x%08X)
  digest = sha256 over every segment as (start uint32 LE, length uint32 LE, bytes) in address order
--bytes ADDR N     bytes = N bytes from ADDR as hex (gaps shown as --)
--crc32 START END  crc32 = CRC-32 (zlib) over START..END inclusive, gaps filled with --fill (default 0xFF)
--only KEY         print only that key's value (for segment: all segment lines)
Lines it cannot read are reported as error=<line number>: <why> and the script exits 2.
"""
import hashlib
import struct
import sys
import zlib


def fail(n, why):
    print(f"error={n}: {why}")
    sys.exit(2)


def read_hex(lines):
    mem, base, recs, start, seg = {}, 0, 0, "-", False
    for n, raw in enumerate(lines, 1):
        s = raw.strip()
        if not s:
            continue
        if s[0] != ":":
            fail(n, "not a HEX record")
        b = bytes.fromhex(s[1:])
        if (sum(b) & 0xFF) != 0:
            fail(n, "checksum")
        ln, addr, t, data = b[0], (b[1] << 8) | b[2], b[3], b[4:4 + b[0]]
        if t == 0:
            recs += 1
            for i, v in enumerate(data):
                a = (base + ((addr + i) & 0xFFFF)) if seg else (base + addr + i)
                mem[a & 0xFFFFFFFF] = v
        elif t == 1:
            break
        elif t == 2:
            base, seg = ((data[0] << 8) | data[1]) << 4, True
        elif t == 4:
            base, seg = ((data[0] << 8) | data[1]) << 16, False
        elif t in (3, 5):
            start = "0x" + data.hex().upper()
    return mem, recs, start


def read_srec(lines):
    mem, recs, start = {}, 0, "-"
    alen = {"1": 2, "2": 3, "3": 4, "7": 4, "8": 3, "9": 2}
    for n, raw in enumerate(lines, 1):
        s = raw.strip()
        if not s:
            continue
        if s[0] != "S":
            fail(n, "not an S-record")
        t = s[1]
        b = bytes.fromhex(s[2:])
        if ((sum(b) & 0xFF) ^ 0xFF) != 0:
            fail(n, "checksum")
        if t in "123":
            k = alen[t]
            a = int.from_bytes(b[1:1 + k], "big")
            data = b[1 + k:-1]
            recs += 1
            for i, v in enumerate(data):
                mem[a + i] = v
        elif t in "789":
            k = alen[t]
            start = "0x%X" % int.from_bytes(b[1:1 + k], "big")
    return mem, recs, start


def read_titxt(lines):
    mem, addr, recs = {}, 0, 0
    for n, raw in enumerate(lines, 1):
        s = raw.strip()
        if not s:
            continue
        if s[0] == "@":
            addr = int(s[1:], 16)
        elif s[0] in "qQ":
            break
        else:
            recs += 1
            for tok in s.split():
                mem[addr] = int(tok, 16)
                addr += 1
    return mem, recs, "-"


def segments(mem):
    segs = []
    for a in sorted(mem):
        if segs and segs[-1][0] + len(segs[-1][1]) == a:
            segs[-1][1].append(mem[a])
        else:
            segs.append([a, bytearray([mem[a]])])
    return segs


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    opt = lambda f, k=1: a[a.index(f) + 1:a.index(f) + 1 + k] if f in a else None
    only = (opt("--only") or [None])[0]
    path = a[0]
    raw = open(path, "rb").read()
    base = opt("--base")
    if base:
        fmt, mem, recs, start = "bin", {int(base[0], 0) + i: v for i, v in enumerate(raw)}, 0, "-"
    else:
        text = raw.decode("ascii", "replace").splitlines()
        first = next((ln.strip() for ln in text if ln.strip()), "")
        if first.startswith(":"):
            fmt, (mem, recs, start) = "ihex", read_hex(text)
        elif first.startswith("S"):
            fmt, (mem, recs, start) = "srec", read_srec(text)
        elif first.startswith("@"):
            fmt, (mem, recs, start) = "titxt", read_titxt(text)
        else:
            fail(1, "unknown format (raw .bin needs --base)")
    segs = segments(mem)
    h = hashlib.sha256()
    for s0, b in segs:
        h.update(struct.pack("<II", s0, len(b)))
        h.update(b)
    out = [("format", fmt), ("data_records", str(recs)), ("segments", str(len(segs))),
           ("lowest", "0x%08X" % segs[0][0] if segs else "-"),
           ("highest", "0x%08X" % (segs[-1][0] + len(segs[-1][1]) - 1) if segs else "-"),
           ("used_bytes", str(len(mem))), ("digest", h.hexdigest()), ("start", start)]
    out += [("segment", "0x%08X,0x%08X,%d" % (s0, s0 + len(b) - 1, len(b))) for s0, b in segs]
    if "--bytes" in a:
        ad, nb = opt("--bytes", 2)
        ad, nb = int(ad, 0), int(nb, 0)
        out.append(("bytes", " ".join("%02X" % mem[ad + i] if ad + i in mem else "--" for i in range(nb))))
    if "--crc32" in a:
        lo, hi = (int(x, 0) for x in opt("--crc32", 2))
        fill = int((opt("--fill") or ["0xFF"])[0], 0)
        out.append(("crc32", "0x%08X" % (zlib.crc32(bytes(mem.get(i, fill) for i in range(lo, hi + 1))) & 0xFFFFFFFF)))
    for k, v in out:
        if only is None:
            print(f"{k}={v}")
        elif k == only:
            print(v)


if __name__ == "__main__":
    main()
