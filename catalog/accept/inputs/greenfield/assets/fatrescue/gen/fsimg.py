#!/usr/bin/env python3
"""Minimal FAT12/16/32 + exFAT image writer with real on-disk semantics (import only).

Supports: MBR / GPT / superfloppy layouts, LFN (incl. surrogate pairs) or code-page 8.3 names, explicit cluster
placement (fragmentation), deletion (0xE5 / InUse cleared, chain freed, data left), quick format, exFAT
allocation bitmap, up-case table, entry-set checksums, NoFatChain, UTC offsets. Images are written sparse.
"""
import struct, zlib, datetime as dt

SECTOR = 512


def fat_datetime(t):
    d = ((t.year - 1980) << 9) | (t.month << 5) | t.day
    tm = (t.hour << 11) | (t.minute << 5) | (t.second // 2)
    tenth = (t.second % 2) * 100 + t.microsecond // 10000
    return d, tm, tenth


def lfn_checksum(short11):
    s = 0
    for b in short11:
        s = (((s & 1) << 7) + (s >> 1) + b) & 0xFF
    return s


class Image:
    def __init__(self, path, size):
        self.f = open(path, "w+b")
        self.f.truncate(size)
        self.size = size

    def write(self, off, data):
        self.f.seek(off)
        self.f.write(data)

    def read(self, off, n):
        self.f.seek(off)
        return self.f.read(n)

    def close(self):
        self.f.close()


def write_mbr(img, parts, disk_sig=0x5EED1234):
    """parts: list of (type, lba_start, sectors)."""
    mbr = bytearray(512)
    mbr[440:444] = struct.pack("<I", disk_sig)
    for i, (ptype, start, n) in enumerate(parts):
        e = struct.pack("<B3sB3sII", 0, b"\xfe\xff\xff", ptype, b"\xfe\xff\xff", start, n)
        mbr[446 + 16 * i: 462 + 16 * i] = e
    mbr[510:512] = b"\x55\xaa"
    img.write(0, bytes(mbr))


def guid_bytes(s):
    import uuid
    return uuid.UUID(s).bytes_le


BASIC_DATA = "EBD0A0A2-B9E5-4433-87C0-68B6B72699C7"


def write_gpt(img, parts, disk_guid="5A0C3E7B-1F2D-4C11-9E3B-7A1D2C3B4E5F"):
    """parts: list of (name, first_lba, last_lba, guid). Writes protective MBR, primary + backup GPT."""
    total = img.size // SECTOR
    write_mbr(img, [(0xEE, 1, min(total - 1, 0xFFFFFFFF))])
    entries = bytearray(128 * 128)
    for i, (name, first, last, g) in enumerate(parts):
        e = guid_bytes(BASIC_DATA) + guid_bytes(g) + struct.pack("<QQQ", first, last, 0) + \
            name.encode("utf-16-le").ljust(72, b"\0")
        entries[i * 128:(i + 1) * 128] = e
    ecrc = zlib.crc32(entries) & 0xFFFFFFFF

    def header(cur, backup, entries_lba):
        h = bytearray(struct.pack("<8sIIIIQQQQ16sQIII", b"EFI PART", 0x00010000, 92, 0, 0, cur, backup, 34,
                                  total - 34, guid_bytes(disk_guid), entries_lba, 128, 128, ecrc))
        h[16:20] = struct.pack("<I", zlib.crc32(bytes(h)) & 0xFFFFFFFF)
        return bytes(h).ljust(512, b"\0")
    img.write(SECTOR, header(1, total - 1, 2))
    img.write(2 * SECTOR, bytes(entries))
    img.write((total - 33) * SECTOR, bytes(entries))
    img.write((total - 1) * SECTOR, header(total - 1, 1, total - 33))


# ------------------------------------------------------------------------------------------------ FAT
class Fat:
    def __init__(self, img, part_lba, sectors, fat_type, spc, label="NO NAME", oem=b"MSDOS5.0", root_entries=512,
                 reserved=None, volid=0x1234ABCD, codepage="cp437", media=0xF8, hidden=None):
        self.img, self.base = img, part_lba * SECTOR
        self.type, self.spc, self.sectors = fat_type, spc, sectors
        self.codepage = codepage
        self.reserved = reserved or (32 if fat_type == 32 else 1)
        self.root_entries = 0 if fat_type == 32 else root_entries
        root_secs = (self.root_entries * 32 + SECTOR - 1) // SECTOR
        # FAT size per the Microsoft formula
        tmp1 = sectors - (self.reserved + root_secs)
        tmp2 = (256 * spc) + 2
        if fat_type == 32:
            tmp2 //= 2
        self.fatsz = (tmp1 + tmp2 - 1) // tmp2
        if fat_type == 12:
            n = (sectors - self.reserved - root_secs) // spc + 2
            self.fatsz = ((n * 3 + 1) // 2 + SECTOR - 1) // SECTOR
        self.root_lba = self.reserved + 2 * self.fatsz
        self.data_lba = self.root_lba + root_secs
        self.nclusters = (sectors - self.data_lba) // spc
        kind = 12 if self.nclusters < 4085 else 16 if self.nclusters < 65525 else 32
        assert kind == fat_type, f"cluster count {self.nclusters} means FAT{kind}, not FAT{fat_type}"
        self.fat = [0] * (self.nclusters + 2)
        self.fat[0] = 0x0FFFFF00 | media if fat_type == 32 else (0xFF00 | media if fat_type == 16 else 0xF00 | media)
        self.fat[1] = 0x0FFFFFFF if fat_type == 32 else (0xFFFF if fat_type == 16 else 0xFFF)
        self.eoc = 0x0FFFFFFF if fat_type == 32 else (0xFFFF if fat_type == 16 else 0xFFF)
        self.next_free = 2
        self.label, self.oem, self.volid, self.media, self.hidden = label, oem, volid, media, part_lba if hidden is None else hidden
        self.dirs = {(): {"entries": [], "clusters": []}}
        if fat_type == 32:
            self.dirs[()]["clusters"] = self.alloc(max(4, 16384 // self.csize()))
            self.root_cluster = self.dirs[()]["clusters"][0]
        self.tree = []  # truth rows

    # -- clusters
    def cluster_off(self, c):
        return self.base + (self.data_lba + (c - 2) * self.spc) * SECTOR

    def csize(self):
        return self.spc * SECTOR

    def alloc(self, n, at=None):
        if at is not None:
            chain = list(at)
        else:
            chain = []
            c = self.next_free
            while len(chain) < n:
                if self.fat[c] == 0:
                    chain.append(c)
                c += 1
            self.next_free = c
        for a, b in zip(chain, chain[1:]):
            self.fat[a] = b
        self.fat[chain[-1]] = self.eoc
        return chain

    def free_chain(self, chain):
        for c in chain:
            self.fat[c] = 0

    def write_data(self, chain, data):
        cs = self.csize()
        for i, c in enumerate(chain):
            self.img.write(self.cluster_off(c), data[i * cs:(i + 1) * cs])

    # -- names
    def short_name(self, parent, name, short=None):
        if short:
            base, _, ext = short.partition(".")
            return (base.ljust(8)[:8] + ext.ljust(3)[:3]).encode(self.codepage)
        up = name.upper()
        base, _, ext = up.rpartition(".") if "." in up else (up, "", "")
        clean = lambda s: "".join(ch if (ch.isalnum() and ord(ch) < 128) or ch in "$%'-_@~`!(){}^#&" else "_" for ch in s.replace(" ", ""))
        b, e = clean(base), clean(ext)[:3]
        lossy = b != base or len(b) > 8 or clean(ext) != ext
        used = {x["short"] for x in self.dirs[parent]["entries"]}
        if not lossy and (b.ljust(8) + e.ljust(3)).encode() not in used:
            return (b.ljust(8) + e.ljust(3)).encode()
        for k in range(1, 100):
            tail = f"~{k}"
            cand = (b[: 8 - len(tail)] + tail).ljust(8) + e.ljust(3)
            if cand.encode() not in used:
                return cand.encode()
        raise RuntimeError("short name space")

    def make_entries(self, short11, name, attr, start, size, t, lfn=True, lfn_bad_checksum=False):
        out = []
        if lfn:
            u = name.encode("utf-16-le")
            units = [u[i:i + 2] for i in range(0, len(u), 2)]
            if len(units) % 13:
                units.append(b"\0\0")
            while len(units) % 13:
                units.append(b"\xff\xff")
            chk = lfn_checksum(short11) ^ (0x5A if lfn_bad_checksum else 0)
            n = len(units) // 13
            for i in range(n, 0, -1):
                part = units[(i - 1) * 13:i * 13]
                e = bytes([i | (0x40 if i == n else 0)]) + b"".join(part[:5]) + bytes([0x0F, 0, chk]) + \
                    b"".join(part[5:11]) + b"\0\0" + b"".join(part[11:13])
                out.append(bytearray(e))
        d, tm, tenth = fat_datetime(t)
        e = struct.pack("<11sBBBHHHHHHHI", short11, attr, 0x18 if name.islower() and not lfn else 0, tenth, tm, d, d,
                        (start >> 16) & 0xFFFF, tm, d, start & 0xFFFF, size)
        out.append(bytearray(e))
        return out

    def add(self, path, data=None, t=None, is_dir=False, at=None, lfn=True, short=None, lfn_bad_checksum=False,
            attr=None):
        parent, name = tuple(path[:-1]), path[-1]
        t = t or dt.datetime(2024, 6, 1, 12, 0, 0)
        short11 = self.short_name(parent, name, short)
        if is_dir:
            # a new directory gets 8 KiB (2 clusters at 4 KiB, more at smaller cluster sizes)
            chain = self.alloc(max(2, 8192 // self.csize()), at)
            self.dirs[tuple(path)] = {"entries": [], "clusters": chain}
            dot = self.make_entries(b".          ", ".", 0x10, chain[0], 0, t, lfn=False)
            pc = 0 if not parent or (self.type != 32 and not parent) else (self.dirs[parent]["clusters"][0] if parent else 0)
            dotdot = self.make_entries(b"..         ", "..", 0x10, pc, 0, t, lfn=False)
            self.dirs[tuple(path)]["entries"] += [{"short": b".", "raw": dot}, {"short": b"..", "raw": dotdot}]
            start, size = chain[0], 0
            a = 0x10
        else:
            n = max(1, -(-len(data) // self.csize())) if data else 0
            chain = self.alloc(n, at) if n else []
            if chain:
                self.write_data(chain, data)
            start, size = (chain[0] if chain else 0), len(data)
            a = 0x20 if attr is None else attr
        raw = self.make_entries(short11, name, a, start, size, t, lfn=lfn, lfn_bad_checksum=lfn_bad_checksum)
        self.dirs[parent]["entries"].append({"short": short11, "raw": raw, "name": name, "chain": chain,
                                             "path": "/".join(path), "dir": is_dir, "size": size, "time": t})
        return chain

    def delete(self, path):
        parent = tuple(path[:-1])
        for e in self.dirs[parent]["entries"]:
            if e.get("path") == "/".join(path):
                for r in e["raw"]:
                    r[0] = 0xE5
                self.free_chain(e["chain"])
                e["deleted"] = True
                return e
        raise KeyError(path)

    def flush(self, write_fats=True):
        # directories
        for key, d in self.dirs.items():
            blob = b"".join(bytes(r) for e in d["entries"] for r in e["raw"])
            if key == () and self.type != 32:
                assert len(blob) <= self.root_entries * 32
                self.img.write(self.base + self.root_lba * SECTOR, blob.ljust(self.root_entries * 32, b"\0"))
            else:
                cap = len(d["clusters"]) * self.csize()
                assert len(blob) <= cap, f"directory {key} too big"
                self.write_data(d["clusters"], blob.ljust(cap, b"\0"))
        if write_fats:
            fatb = self.fat_bytes()
            for i in range(2):
                self.img.write(self.base + (self.reserved + i * self.fatsz) * SECTOR, fatb)
        self.write_boot()

    def fat_bytes(self):
        if self.type == 32:
            b = b"".join(struct.pack("<I", x) for x in self.fat)
        elif self.type == 16:
            b = b"".join(struct.pack("<H", x) for x in self.fat)
        else:
            out = bytearray()
            for i in range(0, len(self.fat), 2):
                a = self.fat[i]; c = self.fat[i + 1] if i + 1 < len(self.fat) else 0
                v = a | (c << 12)
                out += bytes([v & 0xFF, (v >> 8) & 0xFF, (v >> 16) & 0xFF])
            b = bytes(out)
        return b.ljust(self.fatsz * SECTOR, b"\0")

    def boot_sector(self):
        bs = bytearray(512)
        bs[0:3] = b"\xEB\x58\x90" if self.type == 32 else b"\xEB\x3C\x90"
        bs[3:11] = self.oem.ljust(8)[:8]
        tot16 = self.sectors if self.sectors < 0x10000 and self.type != 32 else 0
        struct.pack_into("<HBHBHHBHHHII", bs, 11, SECTOR, self.spc, self.reserved, 2, self.root_entries, tot16,
                         self.media, 0 if self.type == 32 else self.fatsz, 63, 255, self.hidden,
                         0 if tot16 else self.sectors)
        lab = self.label.encode(self.codepage, "replace").ljust(11)[:11]
        if self.type == 32:
            struct.pack_into("<IHHIHH12sBBBI11s8s", bs, 36, self.fatsz, 0, 0, self.root_cluster, 1, 6, b"\0" * 12,
                             0x80, 0, 0x29, self.volid, lab, b"FAT32   ")
        else:
            struct.pack_into("<BBBI11s8s", bs, 36, 0x80, 0, 0x29, self.volid, lab,
                             b"FAT16   " if self.type == 16 else b"FAT12   ")
        bs[510:512] = b"\x55\xaa"
        return bytes(bs)

    def write_boot(self):
        bs = self.boot_sector()
        self.img.write(self.base, bs)
        if self.type == 32:
            free = sum(1 for x in self.fat[2:] if x == 0)
            fsi = bytearray(512)
            struct.pack_into("<I", fsi, 0, 0x41615252)
            struct.pack_into("<III", fsi, 484, 0x61417272, free, self.next_free)
            fsi[510:512] = b"\x55\xaa"
            self.img.write(self.base + SECTOR, bytes(fsi))
            self.img.write(self.base + 6 * SECTOR, bs)
            self.img.write(self.base + 7 * SECTOR, bytes(fsi))
        if self.label != "NO NAME":
            self.dirs[()]["entries"].insert(0, {"short": b"label", "raw": [bytearray(struct.pack(
                "<11sB20s", self.label.encode(self.codepage, "replace").ljust(11)[:11], 0x08, b"\0" * 20))]})
            self.label = "NO NAME"  # only once
            self.flush()

    def quick_format(self, new_label="NO NAME"):
        """New empty FAT + root; data area untouched (what a camera/Windows quick format does)."""
        self.fat = [self.fat[0], self.fat[1]] + [0] * (len(self.fat) - 2)
        self.next_free = 2
        self.dirs = {(): {"entries": [], "clusters": []}}
        if self.type == 32:
            self.dirs[()]["clusters"] = self.alloc(1)
            self.img.write(self.cluster_off(self.dirs[()]["clusters"][0]), b"\0" * self.csize())
        self.label = new_label
        self.flush()


# ------------------------------------------------------------------------------------------------ exFAT
def upcase_table():
    """Compressed up-case table: identity runs as 0xFFFF,count."""
    vals = []
    for c in range(0x10000):
        ch = chr(c)
        u = ch.upper() if 0xD800 > c or c > 0xDFFF else ch
        vals.append(ord(u) if len(u) == 1 and ord(u) < 0x10000 else c)
    out, i = [], 0
    while i < 0x10000:
        if vals[i] == i:
            j = i
            while j < 0x10000 and vals[j] == j:
                j += 1
            if j - i > 2:
                out += [0xFFFF, j - i]
                i = j
                continue
        out.append(vals[i]); i += 1
    data = b"".join(struct.pack("<H", v) for v in out)
    return data, vals


def tbl_checksum(data):
    s = 0
    for b in data:
        s = (((s & 1) << 31) | (s >> 1)) + b & 0xFFFFFFFF
    return s


def name_hash(name, up):
    h = 0
    units = struct.unpack(f"<{len(name.encode('utf-16-le')) // 2}H", name.encode("utf-16-le"))
    for u in units:
        u = up[u]
        for b in (u & 0xFF, u >> 8):
            h = (((h & 1) << 15) | (h >> 1)) + b & 0xFFFF
    return h


def exfat_ts(t, utc_offset_min):
    v = ((t.year - 1980) << 25) | (t.month << 21) | (t.day << 16) | (t.hour << 11) | (t.minute << 5) | (t.second // 2)
    off = 0x80 | ((utc_offset_min // 15) & 0x7F)
    return v, (t.second % 2) * 100 + t.microsecond // 10000, off


class ExFat:
    def __init__(self, img, part_lba, sectors, spc_shift=6, label="", volid=0xC0FFEE01):
        self.img, self.base, self.sectors = img, part_lba * SECTOR, sectors
        self.spc_shift = spc_shift
        self.cs = SECTOR << spc_shift
        self.fat_off = 128  # sectors
        n = (sectors - 256) // ((1 << spc_shift) + 0.0045)
        self.ncl = int(n)
        self.fat_len = -(-((self.ncl + 2) * 4) // SECTOR)
        self.heap_off = ((self.fat_off + self.fat_len + (1 << spc_shift) - 1) >> spc_shift) << spc_shift
        self.ncl = (sectors - self.heap_off) >> spc_shift
        self.fat = [0] * (self.ncl + 2)
        self.fat[0], self.fat[1] = 0xFFFFFFF8, 0xFFFFFFFF
        self.bitmap = bytearray(-(-self.ncl // 8))
        self.next_free = 2
        self.label, self.volid, self.part_lba = label, volid, part_lba
        self.up_data, self.up = upcase_table()
        self.bm_chain = self.alloc(-(-len(self.bitmap) // self.cs), contiguous=False)
        self.up_chain = self.alloc(-(-len(self.up_data) // self.cs), contiguous=False)
        self.root_chain = self.alloc(4, contiguous=False)
        self.dirs = {(): {"sets": [], "chain": self.root_chain}}

    def coff(self, c):
        return self.base + (self.heap_off + ((c - 2) << self.spc_shift)) * SECTOR

    def alloc(self, n, at=None, contiguous=True):
        chain = list(at) if at is not None else []
        c = self.next_free
        while len(chain) < n:
            if not (self.bitmap[(c - 2) // 8] >> ((c - 2) % 8)) & 1:
                chain.append(c)
            c += 1
        if at is None:
            self.next_free = c
        for x in chain:
            self.bitmap[(x - 2) // 8] |= 1 << ((x - 2) % 8)
        if not contiguous or any(b != a + 1 for a, b in zip(chain, chain[1:])):
            for a, b in zip(chain, chain[1:]):
                self.fat[a] = b
            self.fat[chain[-1]] = 0xFFFFFFFF
        return chain

    def write_chain(self, chain, data):
        for i, c in enumerate(chain):
            self.img.write(self.coff(c), data[i * self.cs:(i + 1) * self.cs])

    def entry_set(self, name, attr, first, size, t, utc_off, nofatchain, valid_len=None):
        u = name.encode("utf-16-le")
        nn = len(u) // 2
        names = [u[i:i + 30] for i in range(0, len(u), 30)]
        sec = 1 + len(names)
        ts, ms, off = exfat_ts(t, utc_off)
        e0 = bytearray(struct.pack("<BBHH2sIIIBBBBB7s", 0x85, sec, 0, attr, b"\0\0", ts, ts, ts, ms, ms, off, off, off, b"\0" * 7))
        flags = 0x01 | (0x02 if nofatchain else 0)
        e1 = bytearray(struct.pack("<BBBBHHQIIQ", 0xC0, flags, 0, nn, name_hash(name, self.up), 0,
                                     size if valid_len is None else valid_len, 0, first, size))
        ents = [e0, e1] + [bytearray(struct.pack("<BB30s", 0xC1, 0, n.ljust(30, b"\0"))) for n in names]
        blob = b"".join(bytes(e) for e in ents)
        chk = 0
        for i, b in enumerate(blob):
            if i in (2, 3):
                continue
            chk = (((chk & 1) << 15) | (chk >> 1)) + b & 0xFFFF
        ents[0][2:4] = struct.pack("<H", chk)
        return ents

    def add(self, path, data=None, t=None, is_dir=False, at=None, utc_off=60, contiguous=None, valid_len=None):
        parent, name = tuple(path[:-1]), path[-1]
        t = t or dt.datetime(2025, 7, 1, 12, 0, 0)
        if is_dir:
            chain = self.alloc(1, at)
            self.dirs[tuple(path)] = {"sets": [], "chain": chain}
            size, attr = self.cs, 0x10
        else:
            n = max(1, -(-len(data) // self.cs))
            chain = self.alloc(n, at, contiguous=True if contiguous is None else contiguous)
            self.write_chain(chain, data)
            size, attr = len(data), 0x20
        nofat = all(b == a + 1 for a, b in zip(chain, chain[1:])) and (contiguous is not False)
        ents = self.entry_set(name, attr, chain[0], size, t, utc_off, nofat, valid_len)
        self.dirs[parent]["sets"].append({"ents": ents, "path": "/".join(path), "chain": chain, "size": size,
                                          "nofat": nofat, "time": t, "dir": is_dir})
        return chain

    def delete(self, path):
        parent = tuple(path[:-1])
        for s in self.dirs[parent]["sets"]:
            if s["path"] == "/".join(path):
                for e in s["ents"]:
                    e[0] &= 0x7F
                for c in s["chain"]:
                    self.bitmap[(c - 2) // 8] &= ~(1 << ((c - 2) % 8))
                    self.fat[c] = 0
                s["deleted"] = True
                return s
        raise KeyError(path)

    def flush(self):
        for key, d in self.dirs.items():
            blob = b""
            if key == ():
                lab = self.label.encode("utf-16-le")
                blob += struct.pack("<BB22s8s", 0x83, len(lab) // 2, lab.ljust(22, b"\0"), b"\0" * 8)
                blob += struct.pack("<BB18sIQ", 0x81, 0, b"\0" * 18, self.bm_chain[0], len(self.bitmap))
                blob += struct.pack("<B3sI12sIQ", 0x82, b"\0" * 3, tbl_checksum(self.up_data),
                                    b"\0" * 12, self.up_chain[0], len(self.up_data))
            blob += b"".join(bytes(e) for s in d["sets"] for e in s["ents"])
            cap = len(d["chain"]) * self.cs
            assert len(blob) <= cap
            self.write_chain(d["chain"], blob.ljust(cap, b"\0"))
        self.write_chain(self.bm_chain, bytes(self.bitmap).ljust(len(self.bm_chain) * self.cs, b"\0"))
        self.write_chain(self.up_chain, self.up_data.ljust(len(self.up_chain) * self.cs, b"\0"))
        fatb = b"".join(struct.pack("<I", x) for x in self.fat)
        self.img.write(self.base + self.fat_off * SECTOR, fatb)
        self.write_boot()

    def write_boot(self):
        used = sum(bin(b).count("1") for b in self.bitmap)
        bs = bytearray(512)
        bs[0:3] = b"\xEB\x76\x90"; bs[3:11] = b"EXFAT   "
        struct.pack_into("<QQIIIIIIHHBBBB", bs, 64, self.part_lba, self.sectors, self.fat_off, self.fat_len,
                         self.heap_off, self.ncl, self.root_chain[0], self.volid, 0x0100,
                         getattr(self, "volume_flags", 0), 9, self.spc_shift, 1, 0x80)
        bs[112] = min(100, used * 100 // self.ncl)
        bs[510:512] = b"\x55\xaa"
        region = [bytes(bs)]
        for _ in range(8):
            ebs = bytearray(512); ebs[510:512] = b"\x55\xaa"; region.append(bytes(ebs))
        region += [b"\0" * 512, b"\0" * 512]  # OEM params, reserved
        chk = 0
        for si, sec in enumerate(region):
            for i, b in enumerate(sec):
                if si == 0 and i in (106, 107, 112):
                    continue
                chk = (((chk & 1) << 31) | (chk >> 1)) + b & 0xFFFFFFFF
        region.append(struct.pack("<I", chk) * 128)
        blob = b"".join(region)
        self.img.write(self.base, blob)
        self.img.write(self.base + 12 * SECTOR, blob)
