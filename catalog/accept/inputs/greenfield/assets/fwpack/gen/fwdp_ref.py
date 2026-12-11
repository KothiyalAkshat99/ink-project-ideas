"""QA reference for the s7 OTA patch format (written from samples/images/s7/device-apply.txt).
Not shown to the builder. Pure stdlib.

  encode(old, new, maxop=4096)  -> patch bytes  (simple greedy block matcher; COPY/ADD only)
  apply(old, patch)             -> new bytes, raises PatchError(kind) with kind in {"base", "corrupt", "version"}
  info(patch)                   -> dict (base/target len+crc, op count, copied/new bytes)
  check_window(patch, window)   -> True if every op len <= window  (the "window" rule of the device doc:
                                   one op is staged in the working buffer, so op len is the buffer use)
  device_sim_peak(patch)        -> peak working-buffer use in bytes = max op len (COPY/ADD/DIFF stage their len)
"""
import struct, zlib

MAGIC = b"FWDP"

class PatchError(Exception):
    def __init__(self, kind, msg):
        super().__init__(msg); self.kind = kind

def _crc(b):
    return zlib.crc32(b) & 0xFFFFFFFF

def encode(old, new, maxop=4096, blk=16, minmatch=24, version=1):
    idx = {}
    for i in range(0, len(old) - blk + 1):
        idx.setdefault(old[i:i + blk], i)
    ops = bytearray(); lit = bytearray()
    def flush():
        p = 0
        while p < len(lit):
            n = min(maxop, len(lit) - p)
            ops.extend(b"\x02" + struct.pack("<H", n) + lit[p:p + n]); p += n
        lit.clear()
    i = 0
    while i < len(new):
        j = idx.get(new[i:i + blk])
        if j is not None:
            n = 0
            while i + n < len(new) and j + n < len(old) and new[i + n] == old[j + n]:
                n += 1
            if n >= minmatch:
                flush()
                p = 0
                while p < n:
                    k = min(maxop, n - p)
                    ops.extend(b"\x01" + struct.pack("<IH", j + p, k)); p += k
                i += n
                continue
        lit.append(new[i]); i += 1
    flush()
    ops.append(0)
    head = MAGIC + struct.pack("<HHIIII", version, 0, len(old), _crc(old), len(new), _crc(new))
    return bytes(head + ops)

def _ops(patch):
    if len(patch) < 24 or patch[:4] != MAGIC:
        raise PatchError("corrupt", "bad magic / short header")
    ver, _r, blen, bcrc, tlen, tcrc = struct.unpack("<HHIIII", patch[4:24])
    if ver != 1:
        raise PatchError("version", "unknown format version %d" % ver)
    p = 24; ops = []
    while True:
        if p >= len(patch):
            raise PatchError("corrupt", "missing END op")
        op = patch[p]; p += 1
        if op == 0:
            break
        if op == 1:
            src, n = struct.unpack("<IH", patch[p:p + 6]); p += 6; ops.append((1, src, n, b""))
        elif op == 2:
            (n,) = struct.unpack("<H", patch[p:p + 2]); p += 2; ops.append((2, 0, n, patch[p:p + n])); p += n
        elif op == 3:
            src, n = struct.unpack("<IH", patch[p:p + 6]); p += 6; ops.append((3, src, n, patch[p:p + n])); p += n
        else:
            raise PatchError("corrupt", "unknown op 0x%02X at %d" % (op, p - 1))
        if n > 4096:
            raise PatchError("corrupt", "op len %d > 4096" % n)
    if p != len(patch):
        raise PatchError("corrupt", "trailing bytes after END")
    return (blen, bcrc, tlen, tcrc), ops

def info(patch):
    (blen, bcrc, tlen, tcrc), ops = _ops(patch)
    copied = sum(n for t, s, n, d in ops if t == 1)
    new = sum(n for t, s, n, d in ops if t == 2)
    diff = sum(n for t, s, n, d in ops if t == 3)
    return {"base_len": blen, "base_crc": "0x%08X" % bcrc, "target_len": tlen, "target_crc": "0x%08X" % tcrc,
            "ops": len(ops), "copied_bytes": copied, "new_bytes": new, "diff_bytes": diff, "patch_size": len(patch)}

def apply(old, patch):
    (blen, bcrc, tlen, tcrc), ops = _ops(patch)
    if len(old) != blen or _crc(old) != bcrc:
        raise PatchError("base", "base crc mismatch")
    out = bytearray()
    for t, s, n, d in ops:
        if t == 1:
            out += old[s:s + n]
        elif t == 2:
            out += d
        else:
            out += bytes((old[s + i] + d[i]) & 0xFF for i in range(n))
    if len(out) != tlen or _crc(bytes(out)) != tcrc:
        raise PatchError("corrupt", "target crc mismatch")
    return bytes(out)

def check_window(patch, window):
    _h, ops = _ops(patch)
    return all(n <= window for t, s, n, d in ops)

def device_sim_peak(patch):
    _h, ops = _ops(patch)
    return max((n for t, s, n, d in ops), default=0)
