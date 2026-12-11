"""ELF64 / GNU ar helpers (stdlib only): patching for build.py and the reference normalisation for truth.

Reference rules (as Marek states them in the idea file):
  - .a archive: ignore every member header's date, uid, gid and mode (incl. the "/" symbol table header);
    member names, sizes and contents must match.
  - ELF executable (ET_EXEC/ET_DYN): ignore the descriptor of the NT_GNU_BUILD_ID note in .note.gnu.build-id.
  - allow-list (s5): mask exactly st_size bytes of a named symbol in the named artefact.
"""
import hashlib
import struct

AR_MAGIC = b"!<arch>\n"


# ---------------------------------------------------------------- ar
def ar_headers(data):
    """[(hdr_offset, name_field, data_offset, size)]"""
    assert data[:8] == AR_MAGIC, "not an ar archive"
    out, off = [], 8
    while off < len(data):
        h = data[off:off + 60]
        size = int(h[48:58].decode().strip())
        out.append((off, h[0:16].decode().rstrip(), off + 60, size))
        off += 60 + size + (size & 1)
    return out


def _field(val, width):
    s = str(val).encode()
    assert len(s) <= width
    return s + b" " * (width - len(s))


def ar_set_headers(data, member_dates, armap_date, uid=0, gid=0, mode="100644"):
    """Rewrite header date/uid/gid/mode like GNU ar in U (non-deterministic) mode. member_dates: list per member."""
    b = bytearray(data)
    i = 0
    for off, name, _, _ in ar_headers(data):
        if name == "/":
            b[off + 16:off + 28] = _field(armap_date, 12)
            continue
        if name == "//":
            continue
        b[off + 16:off + 28] = _field(member_dates[i], 12)
        b[off + 28:off + 34] = _field(uid, 6)
        b[off + 34:off + 40] = _field(gid, 6)
        b[off + 40:off + 48] = _field(mode, 8)
        i += 1
    return bytes(b)


def ar_normalise(data):
    b = bytearray(data)
    for off, name, _, _ in ar_headers(data):
        if name == "//":
            continue
        b[off + 16:off + 48] = b" " * 32
    return bytes(b)


def ar_members(data):
    """[(name, bytes)] excluding the symbol table / long-name table."""
    out = []
    for off, name, d, size in ar_headers(data):
        if name in ("/", "//"):
            continue
        out.append((name.rstrip("/"), data[d:d + size]))
    return out


# ---------------------------------------------------------------- ELF64 little endian
def is_elf(data):
    return data[:4] == b"\x7fELF"


def elf_type(data):
    return struct.unpack_from("<H", data, 16)[0]   # 1 REL, 2 EXEC, 3 DYN


def elf_sections(data):
    shoff, = struct.unpack_from("<Q", data, 0x28)
    shentsize, shnum, shstrndx = struct.unpack_from("<HHH", data, 0x3A)
    secs = []
    for i in range(shnum):
        name, typ, flags, addr, off, size, link, info, align, entsize = struct.unpack_from(
            "<IIQQQQIIQQ", data, shoff + i * shentsize)
        secs.append(dict(name_off=name, type=typ, addr=addr, off=off, size=size, link=link, entsize=entsize))
    strtab = secs[shstrndx]
    for s in secs:
        e = data.index(b"\0", strtab["off"] + s["name_off"])
        s["name"] = data[strtab["off"] + s["name_off"]:e].decode()
    return secs


def build_id_range(data):
    """(offset, length) of the GNU build-id descriptor, or None."""
    for s in elf_sections(data):
        if s["name"] == ".note.gnu.build-id":
            namesz, descsz, ntype = struct.unpack_from("<III", data, s["off"])
            assert ntype == 3
            d = s["off"] + 12 + ((namesz + 3) & ~3)
            return d, descsz
    return None


def set_build_id(data, idhex):
    off, n = build_id_range(data)
    new = bytes.fromhex(idhex)
    assert len(new) == n
    b = bytearray(data)
    b[off:off + n] = new
    return bytes(b)


def symbol_range(data, symname):
    """(file offset, size) of a defined symbol, or None."""
    secs = elf_sections(data)
    for s in secs:
        if s["type"] != 2:   # SHT_SYMTAB
            continue
        strs = secs[s["link"]]
        for i in range(s["size"] // 24):
            st_name, st_info, st_other, st_shndx, st_value, st_size = struct.unpack_from(
                "<IBBHQQ", data, s["off"] + i * 24)
            e = data.index(b"\0", strs["off"] + st_name)
            if data[strs["off"] + st_name:e].decode() != symname or st_shndx == 0 or st_shndx >= 0xff00:
                continue
            sec = secs[st_shndx]
            if elf_type(data) == 1:
                return sec["off"] + st_value, st_size
            return sec["off"] + (st_value - sec["addr"]), st_size
    return None


def patch_unique(data, old, new, count=None):
    assert len(old) == len(new), (old, new)
    n = data.count(old)
    if count is not None:
        assert n == count, (old, n, count)
    return data.replace(old, new)


# ---------------------------------------------------------------- reference normalisation
def kind(path, data):
    if data[:8] == AR_MAGIC:
        return "archive"
    if is_elf(data):
        return "object" if elf_type(data) == 1 else "executable"
    return "file"


def normalise(path, data, masks=()):
    """masks: symbol names to blank in this artefact. Returns (normalised bytes, masked_count)."""
    k = kind(path, data)
    b = data
    if k == "archive":
        b = ar_normalise(b)
    elif k == "executable" and build_id_range(b):
        off, n = build_id_range(b)
        b = b[:off] + b"\0" * n + b[off + n:]
    used = 0
    for sym in masks:
        r = symbol_range(b, sym) if is_elf(b) else None
        if r:
            off, n = r
            b = b[:off] + b"\0" * n + b[off + n:]
            used += 1
    return b, used


def sha(b):
    return hashlib.sha256(b).hexdigest()


def diff_ranges(a, b):
    """byte ranges [(start, end)] where a and b differ (same length assumed; else whole)."""
    if len(a) != len(b):
        return [(0, max(len(a), len(b)))]
    out, start = [], None
    for i in range(len(a)):
        if a[i] != b[i]:
            if start is None:
                start = i
        elif start is not None:
            out.append((start, i))
            start = None
    if start is not None:
        out.append((start, len(a)))
    return out


# ---------------------------------------------------------------- ninja's MurmurHash64A (build log v5)
def murmur64a(key: bytes, seed=0xDECAFBADDECAFBAD):
    m = 0xc6a4a7935bd1e995
    r = 47
    mask = 0xFFFFFFFFFFFFFFFF
    h = (seed ^ (len(key) * m)) & mask
    nblocks = len(key) // 8
    for i in range(nblocks):
        k = struct.unpack_from("<Q", key, i * 8)[0]
        k = (k * m) & mask
        k ^= k >> r
        k = (k * m) & mask
        h ^= k
        h = (h * m) & mask
    tail = key[nblocks * 8:]
    t = len(tail)
    if t:
        for i in range(t - 1, -1, -1):
            h ^= tail[i] << (8 * i)
        h = (h * m) & mask
    h ^= h >> r
    h = (h * m) & mask
    h ^= h >> r
    return h
