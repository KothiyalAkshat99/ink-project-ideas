#!/usr/bin/env python3
"""Independent read-only FAT12/16/32 + exFAT reader used to cross-check the enrichment truth (import only).

Written separately from fsimg.py (the writer): it parses the on-disk structures of a finished image and is used to
confirm the generator's own placement (cluster runs, free counts, lost chains, cross-links). Not a recovery tool.
"""
import struct


def runs_of(chain):
    """[[start, length], ...] for a cluster chain (list of ints)."""
    out = []
    for c in chain:
        if out and c == out[-1][0] + out[-1][1]:
            out[-1][1] += 1
        else:
            out.append([c, 1])
    return out


class FatVol:
    def __init__(self, path, part_lba=0, sector=512, fat_copy=0):
        self.f = open(path, "rb")
        self.base = part_lba * sector
        bs = self.rd(0, 512)
        self.bps = struct.unpack_from("<H", bs, 11)[0]
        self.spc = bs[13]
        self.reserved = struct.unpack_from("<H", bs, 14)[0]
        self.nfats = bs[16]
        self.root_entries = struct.unpack_from("<H", bs, 17)[0]
        tot16 = struct.unpack_from("<H", bs, 19)[0]
        fatsz16 = struct.unpack_from("<H", bs, 22)[0]
        tot32 = struct.unpack_from("<I", bs, 32)[0]
        self.total = tot16 or tot32
        self.fatsz = fatsz16 or struct.unpack_from("<I", bs, 36)[0]
        root_secs = (self.root_entries * 32 + self.bps - 1) // self.bps
        self.root_lba = self.reserved + self.nfats * self.fatsz
        self.data_lba = self.root_lba + root_secs
        self.ncl = (self.total - self.data_lba) // self.spc
        self.type = 12 if self.ncl < 4085 else 16 if self.ncl < 65525 else 32
        self.root_cluster = struct.unpack_from("<I", bs, 44)[0] if self.type == 32 else 0
        self.cs = self.bps * self.spc
        self.label_bpb = bs[71:82] if self.type == 32 else bs[43:54]
        self.fat = self.read_fat(fat_copy)

    def rd(self, off, n):
        self.f.seek(self.base + off)
        return self.f.read(n)

    def read_fat(self, copy):
        raw = self.rd((self.reserved + copy * self.fatsz) * self.bps, self.fatsz * self.bps)
        n = self.ncl + 2
        if self.type == 32:
            return [x & 0x0FFFFFFF for x in struct.unpack_from(f"<{n}I", raw)]
        if self.type == 16:
            return list(struct.unpack_from(f"<{n}H", raw))
        out = []
        for i in range(n):
            v = struct.unpack_from("<H", raw, i * 3 // 2)[0]
            out.append(v >> 4 if i & 1 else v & 0xFFF)
        return out

    @property
    def eoc_min(self):
        return {12: 0xFF8, 16: 0xFFF8, 32: 0x0FFFFFF8}[self.type]

    @property
    def bad(self):
        return {12: 0xFF7, 16: 0xFFF7, 32: 0x0FFFFFF7}[self.type]

    def chain(self, start, limit=None):
        """Follow the FAT from start; returns (chain, problem) with problem in {None, 'loop', 'bad link'}."""
        out, seen, c = [], set(), start
        limit = limit or self.ncl + 2
        while True:
            if c < 2 or c >= self.ncl + 2:
                return out, "bad link"
            if c in seen:
                return out, "loop"
            seen.add(c); out.append(c)
            nx = self.fat[c]
            if nx >= self.eoc_min:
                return out, None
            if nx == 0 or nx == self.bad:
                return out, "bad link"
            c = nx
            if len(out) > limit:
                return out, "too long"

    def coff(self, c):
        return (self.data_lba + (c - 2) * self.spc) * self.bps

    def read_chain(self, chain):
        return b"".join(self.rd(self.coff(c), self.cs) for c in chain)

    def dir_bytes(self, cluster):
        if cluster == 0 and self.type != 32:
            return self.rd(self.root_lba * self.bps, self.root_entries * 32), [], None
        ch, prob = self.chain(cluster)
        return self.read_chain(ch), ch, prob

    @staticmethod
    def parse_dir(raw):
        """Live entries only: list of dict(name, short, attr, first, size, raw_time)."""
        out, lfn = [], []
        for i in range(0, len(raw), 32):
            e = raw[i:i + 32]
            if e[0] == 0:
                break
            if e[0] == 0xE5:
                lfn = []
                continue
            attr = e[11]
            if attr == 0x0F:
                lfn.append(e)
                continue
            short = e[:11]
            if attr & 0x08 or short in (b".          ", b"..         "):
                lfn = []
                continue
            name = None
            if lfn:
                s = 0
                for b in short:
                    s = (((s & 1) << 7) + (s >> 1) + b) & 0xFF
                if all(x[13] == s for x in lfn):
                    units = b""
                    for x in reversed(lfn):
                        units += x[1:11] + x[14:26] + x[28:32]
                    u = [units[k:k + 2] for k in range(0, len(units), 2)]
                    if b"\0\0" in u:
                        u = u[:u.index(b"\0\0")]
                    name = b"".join(u).decode("utf-16-le")
                lfn = []
            if name is None:
                b, x = short[:8].rstrip(b" "), short[8:].rstrip(b" ")
                name = (b + (b"." + x if x else b"")).decode("cp437", "replace")
            first = (struct.unpack_from("<H", e, 20)[0] << 16) | struct.unpack_from("<H", e, 26)[0]
            out.append({"name": name, "attr": attr, "first": first, "size": struct.unpack_from("<I", e, 28)[0]})
        return out

    def walk(self):
        """Yield (path, entry, chain, problem) for every live file and directory (pre-order), plus dir chains."""
        stack = [("", self.root_cluster)]
        self.dir_chains = {"": self.dir_bytes(self.root_cluster)[1]}
        while stack:
            prefix, cl = stack.pop(0)
            raw, _, _ = self.dir_bytes(cl)
            for e in self.parse_dir(raw):
                path = prefix + e["name"]
                if e["attr"] & 0x10:
                    ch, prob = self.chain(e["first"]) if e["first"] else ([], None)
                    self.dir_chains[path] = ch
                    yield path, e, ch, prob
                    stack.append((path + "/", e["first"]))
                else:
                    if e["first"] == 0:
                        yield path, e, [], None
                        continue
                    need = -(-e["size"] // self.cs)
                    ch, prob = self.chain(e["first"], limit=need + 4)
                    yield path, e, ch, prob

    def check(self):
        """Cross-links and lost chains (read-only chkdsk view) on the chosen FAT copy."""
        owner = {}
        cross = []
        files = list(self.walk())
        all_chains = [("<root>", self.dir_chains[""])] + [(p, ch) for p, e, ch, prob in files]
        loops = [p for p, e, ch, prob in files if prob == "loop"]
        for p, ch in all_chains:
            for c in ch:
                if c in owner and owner[c] != p:
                    cross.append((owner[c], p, c))
                else:
                    owner.setdefault(c, p)
        pairs = {}
        for a, b, c in cross:
            key = tuple(sorted((a, b)))
            pairs.setdefault(key, c)
        used = set(owner)
        allocated = {c for c in range(2, self.ncl + 2) if self.fat[c] != 0 and self.fat[c] != self.bad}
        orphan = allocated - used
        # lost chains = orphan clusters that no other orphan cluster points to are chain heads
        pointed = {self.fat[c] for c in orphan}
        heads = sorted(c for c in orphan if c not in pointed)
        lost = []
        for h in heads:
            ch, _ = self.chain(h)
            lost.append({"start": h, "clusters": len(ch)})
        free = sum(1 for c in range(2, self.ncl + 2) if self.fat[c] == 0)
        return {"cross_linked": [{"files": list(k), "first_shared_cluster": v} for k, v in sorted(pairs.items())],
                "lost_chains": lost, "loops": loops, "fat_free_clusters": free}


class ExFatVol:
    def __init__(self, path, part_lba=0, sector=512):
        self.f = open(path, "rb")
        self.base = part_lba * sector
        bs = self.rd(0, 512)
        assert bs[3:11] == b"EXFAT   "
        (self.part_off, self.vol_len, self.fat_off, self.fat_len, self.heap_off, self.ncl, self.root_cl, self.serial,
         self.rev, self.flags, self.bps_shift, self.spc_shift, self.nfats, _) = struct.unpack_from("<QQIIIIIIHHBBBB", bs, 64)
        self.bps = 1 << self.bps_shift
        self.cs = self.bps << self.spc_shift
        fat = self.rd(self.fat_off * self.bps, (self.ncl + 2) * 4)
        self.fat = list(struct.unpack_from(f"<{self.ncl + 2}I", fat))
        self.boot_checksum_ok = self._boot_checksum()

    def rd(self, off, n):
        self.f.seek(self.base + off)
        return self.f.read(n)

    def _boot_checksum(self):
        region = self.rd(0, 11 * self.bps)
        chk = 0
        for i, b in enumerate(region):
            if i in (106, 107, 112):
                continue
            chk = (((chk & 1) << 31) | (chk >> 1)) + b & 0xFFFFFFFF
        stored = struct.unpack_from("<I", self.rd(11 * self.bps, 4))[0]
        return chk == stored

    def coff(self, c):
        return (self.heap_off + ((c - 2) << self.spc_shift)) * self.bps

    def chain(self, first, size, nofat):
        n = max(1, -(-size // self.cs))
        if nofat:
            return list(range(first, first + n))
        out, c = [], first
        while len(out) < n and 2 <= c < self.ncl + 2:
            out.append(c)
            c = self.fat[c]
        return out

    def read(self, chain):
        return b"".join(self.rd(self.coff(c), self.cs) for c in chain)

    def entries(self, chain_first, chain_len_bytes=None, nofat=False):
        raw = self.read(self.chain(chain_first, chain_len_bytes or self.cs, nofat))
        out, i = [], 0
        while i < len(raw):
            t = raw[i]
            if t == 0:
                break
            if t in (0x83, 0x81, 0x82):
                out.append({"type": t, "raw": raw[i:i + 32]})
                i += 32
                continue
            if t in (0x85, 0x05):
                sec = raw[i + 1]
                blob = raw[i:i + 32 * (sec + 1)]
                s1 = blob[32:64]
                flags = s1[1]
                nn = s1[3]
                vdl, first, dlen = struct.unpack_from("<Q", s1, 8)[0], struct.unpack_from("<I", s1, 20)[0], \
                    struct.unpack_from("<Q", s1, 24)[0]
                name = b"".join(blob[64 + 32 * k + 2: 64 + 32 * k + 32] for k in range(sec - 1))[:nn * 2].decode("utf-16-le")
                attr = struct.unpack_from("<H", blob, 4)[0]
                chk = 0
                for j, b in enumerate(blob):
                    if j in (2, 3):
                        continue
                    chk = (((chk & 1) << 15) | (chk >> 1)) + b & 0xFFFF
                out.append({"type": t, "in_use": t == 0x85, "name": name, "attr": attr, "first": first,
                            "vdl": vdl, "size": dlen, "nofat": bool(flags & 2),
                            "set_checksum_ok": chk == struct.unpack_from("<H", blob, 2)[0],
                            "create_10ms": blob[20], "create_ts": struct.unpack_from("<I", blob, 8)[0],
                            "create_utc": blob[22]})
                i += 32 * (sec + 1)
                continue
            i += 32
        return out

    def label(self):
        for e in self.entries(self.root_cl, 4 * self.cs):
            if e["type"] == 0x83:
                n = e["raw"][1]
                return e["raw"][2:2 + 2 * n].decode("utf-16-le")
        return None

    def bitmap_free(self):
        for e in self.entries(self.root_cl, 4 * self.cs):
            if e["type"] == 0x81:
                first, ln = struct.unpack_from("<IQ", e["raw"], 20)
                bm = self.read(self.chain(first, ln, False))[:ln]
                used = sum(bin(b).count("1") for b in bm[: self.ncl // 8])
                for k in range(self.ncl % 8):
                    used += (bm[self.ncl // 8] >> k) & 1
                return self.ncl - used
        return None

    def walk(self):
        stack = [("", self.root_cl, 4 * self.cs, False)]
        while stack:
            prefix, first, ln, nofat = stack.pop(0)
            for e in self.entries(first, ln, nofat):
                if e["type"] not in (0x85,):
                    continue
                path = prefix + e["name"]
                ch = self.chain(e["first"], e["size"], e["nofat"]) if e["first"] else []
                yield path, e, ch
                if e["attr"] & 0x10:
                    stack.append((path + "/", e["first"], e["size"], e["nofat"]))
