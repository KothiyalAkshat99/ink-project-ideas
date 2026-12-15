"""Shared helpers for the fwpack asset generators: CRC models, HEX/SREC/TI-TXT writers, a small
firmware model (objects -> sections -> layout), ELF32 writer, GNU ld and lld map writers.
Pure stdlib. Deterministic: everything derives from names + seeds via SHAKE-128."""
import hashlib, struct

# ---------------------------------------------------------------- CRC (Rocksoft model)
CRC_MODELS = {
    "CRC-32/ISO-HDLC": dict(width=32, poly=0x04C11DB7, init=0xFFFFFFFF, refin=True, refout=True, xorout=0xFFFFFFFF, check=0xCBF43926),
    "CRC-32/MPEG-2": dict(width=32, poly=0x04C11DB7, init=0xFFFFFFFF, refin=False, refout=False, xorout=0, check=0x0376E6E7),
    "CRC-16/CCITT-FALSE": dict(width=16, poly=0x1021, init=0xFFFF, refin=False, refout=False, xorout=0, check=0x29B1),
    "CRC-16/XMODEM": dict(width=16, poly=0x1021, init=0, refin=False, refout=False, xorout=0, check=0x31C3),
}

def _reflect(v, w):
    r = 0
    for i in range(w):
        if v >> i & 1:
            r |= 1 << (w - 1 - i)
    return r

_TABLES = {}
def crc(name, data):
    m = CRC_MODELS[name]; w = m["width"]; top = 1 << (w - 1); mask = (1 << w) - 1
    t = _TABLES.get(name)
    if t is None:
        t = []
        for b in range(256):
            c = b << (w - 8)
            for _ in range(8):
                c = ((c << 1) ^ m["poly"]) & mask if c & top else (c << 1) & mask
            t.append(c)
        _TABLES[name] = t
    c = m["init"]
    for b in data:
        if m["refin"]:
            b = _reflect(b, 8)
        c = ((c << 8) & mask) ^ t[((c >> (w - 8)) ^ b) & 0xFF]
    if m["refout"]:
        c = _reflect(c, w)
    return c ^ m["xorout"]

for _n, _m in CRC_MODELS.items():
    assert crc(_n, b"123456789") == _m["check"], _n

# ---------------------------------------------------------------- deterministic bytes
def shake(tag, n):
    return hashlib.shake_128(tag.encode()).digest(n)

def thumb_code(tag, n):
    """Plausible Thumb-2 looking bytes: push {r7,lr} prologue, bx lr / pop epilogue, pseudo-random middle."""
    if n <= 0:
        return b""
    body = bytearray(shake("code:" + tag, n))
    if n >= 4:
        body[0:2] = b"\x80\xb5"           # push {r7, lr}
        body[-2:] = b"\x80\xbd"           # pop {r7, pc}
    if n >= 8:
        body[2:4] = b"\x00\xaf"           # add r7, sp, #0
    return bytes(body)

def rodata_bytes(tag, n, strings=()):
    out = bytearray()
    for s in strings:
        out += s.encode() + b"\0"
    while len(out) % 4:
        out += b"\0"
    out += shake("ro:" + tag, max(0, n - len(out)))
    return bytes(out[:n])

# ---------------------------------------------------------------- image helpers
def segments_from(chunks):
    """chunks: list of (addr, bytes) -> merged sorted non-overlapping (addr, bytes)."""
    mem = {}
    for a, b in chunks:
        for i, v in enumerate(b):
            mem[a + i] = v
    segs = []
    for a in sorted(mem):
        if segs and segs[-1][0] + len(segs[-1][1]) == a:
            segs[-1][1].append(mem[a])
        else:
            segs.append([a, bytearray([mem[a]])])
    return [(a, bytes(b)) for a, b in segs]

def segments_fast(chunks):
    chunks = sorted(chunks)
    out = []
    for a, b in chunks:
        if out and out[-1][0] + len(out[-1][1]) == a:
            out[-1][1].extend(b)
        elif out and out[-1][0] + len(out[-1][1]) > a:
            raise ValueError("overlap at 0x%X" % a)
        else:
            out.append([a, bytearray(b)])
    return [(a, bytes(b)) for a, b in out]

def seg_csv(segs):
    lines = ["start,end,length"]
    for a, b in segs:
        lines.append("0x%08X,0x%08X,%d" % (a, a + len(b) - 1, len(b)))
    return "\n".join(lines) + "\n"

# ---------------------------------------------------------------- Intel HEX
def _hexrec(rtype, addr16, data, lower=False):
    rec = bytes([len(data), (addr16 >> 8) & 0xFF, addr16 & 0xFF, rtype]) + bytes(data)
    cs = (-sum(rec)) & 0xFF
    s = ":" + (rec + bytes([cs])).hex().upper()
    return s.lower() if lower else s

def write_hex(segs, reclen=16, mode="linear", start=None, eof=True, crlf=False, lower=False, corrupt_line=None):
    """mode: 'linear' (type 04) or 'segment' (type 02). start: ('03', cs, ip) or ('05', addr)."""
    lines = []
    cur_hi = None
    for a, b in segs:
        off = 0
        while off < len(b):
            addr = a + off
            if mode == "linear":
                hi = addr >> 16
                if hi != cur_hi:
                    if not (hi == 0 and cur_hi is None):
                        lines.append(_hexrec(4, 0, struct.pack(">H", hi), lower))
                    cur_hi = hi
                lo = addr & 0xFFFF
                n = min(reclen, len(b) - off, 0x10000 - lo)
            else:
                seg = (addr >> 4) & 0xF000
                if seg != cur_hi:
                    if not (seg == 0 and cur_hi is None):
                        lines.append(_hexrec(2, 0, struct.pack(">H", seg), lower))
                    cur_hi = seg
                lo = addr - (seg << 4)
                n = min(reclen, len(b) - off, 0x10000 - lo)
            lines.append(_hexrec(0, lo, b[off:off + n], lower))
            off += n
    if start:
        if start[0] == "03":
            lines.append(_hexrec(3, 0, struct.pack(">HH", start[1], start[2]), lower))
        else:
            lines.append(_hexrec(5, 0, struct.pack(">I", start[1]), lower))
    if eof:
        lines.append(":00000001FF" if not lower else ":00000001ff")
    if corrupt_line is not None:
        l = lines[corrupt_line]
        last = int(l[-2:], 16)
        bad = "%02X" % ((last + 0x11) & 0xFF)
        lines[corrupt_line] = l[:-2] + (bad.lower() if lower else bad)
    nl = "\r\n" if crlf else "\n"
    return nl.join(lines) + nl

# ---------------------------------------------------------------- S-records / TI-TXT
def _srec(t, addr, alen, data):
    body = addr.to_bytes(alen, "big") + bytes(data)
    count = len(body) + 1
    cs = (~(count + sum(body))) & 0xFF
    return "S%d%02X%s%02X" % (t, count, body.hex().upper(), cs)

def write_srec(segs, header="fwpack", reclen=16, width=None, start=0, bad_count=False):
    maxa = max(a + len(b) - 1 for a, b in segs)
    if width is None:
        width = 1 if maxa <= 0xFFFF else (2 if maxa <= 0xFFFFFF else 3)
    alen = width + 1
    lines = [_srec(0, 0, 2, header.encode())]
    n = 0
    for a, b in segs:
        for off in range(0, len(b), reclen):
            lines.append(_srec(width, a + off, alen, b[off:off + reclen])); n += 1
    cnt = n + (7 if bad_count else 0)
    lines.append(_srec(5, cnt & 0xFFFF, 2, b"") if cnt <= 0xFFFF else _srec(6, cnt, 3, b""))
    lines.append(_srec(10 - width, start, alen, b""))
    return "\n".join(lines) + "\n"

def write_titxt(segs, crlf=True):
    lines = []
    for a, b in segs:
        lines.append("@%04X" % a if a <= 0xFFFF else "@%X" % a)
        for off in range(0, len(b), 16):
            lines.append(" ".join("%02X" % x for x in b[off:off + 16]))
    lines.append("q")
    nl = "\r\n" if crlf else "\n"
    return nl.join(lines) + nl

# ---------------------------------------------------------------- firmware model
class Sec:
    def __init__(self, obj, name, kind, size, align=4, syms=None, data=None):
        self.obj, self.name, self.kind, self.size, self.align = obj, name, kind, size, align
        self.syms = syms or []           # list of (name, offset, size, is_func)
        self.data = data
        self.vma = self.lma = None

class Obj:
    def __init__(self, path, module, archive=None, member=None):
        self.path, self.module = path, module
        self.archive, self.member = archive, member
        self.secs = []
    def gnu_name(self, winpaths=False, toolroot=None):
        if self.archive:
            return "%s(%s)" % (self.archive, self.member)
        if winpaths:
            return "C:/work/lock/" + self.path
        return self.path

def output_layout(objs, flash_base, ram_base, data_lma_target=None):
    """Assign addresses. Returns dict of output sections:
    name -> dict(vma, lma, size, items=[('sec', Sec) | ('fill', addr, size)], nobits)"""
    order = [(".isr_vector", ["isr"]), (".text", ["text"]), (".rodata", ["rodata"]),
             (".ARM.exidx", ["exidx"]), (".data", ["data"]), (".bss", ["bss", "common"]),
             ("._user_heap_stack", ["heap"])]
    outs = {}
    addr = flash_base
    lma_next = None
    for oname, kinds in order:
        if oname == ".data":
            lma_next = addr
            addr = ram_base
        if oname == ".bss":
            pass
        start = addr
        items = []
        for k in kinds:
            for o in objs:
                for s in o.secs:
                    if s.kind != k:
                        continue
                    al = (addr + s.align - 1) // s.align * s.align
                    if al != addr:
                        items.append(("fill", addr, al - addr))
                        addr = al
                    s.vma = addr
                    items.append(("sec", s))
                    addr += s.size
        # align end of output section to 4
        al = (addr + 3) // 4 * 4
        if al != addr:
            items.append(("fill", addr, al - addr)); addr = al
        size = addr - start
        if oname == ".data":
            lma = lma_next
            for it in items:
                if it[0] == "sec":
                    it[1].lma = lma + (it[1].vma - start)
            data_lma = lma
            flash_end = lma + size
        else:
            lma = start
            for it in items:
                if it[0] == "sec":
                    it[1].lma = it[1].vma
        outs[oname] = dict(vma=start, lma=lma, size=size, items=items,
                           nobits=oname in (".bss", "._user_heap_stack"))
    return outs

def sec_bytes(s):
    if s.data is not None:
        return s.data
    tag = s.obj.path + ":" + s.name + ":" + str(s.size) + ":" + getattr(s, "ver", "")
    if s.kind in ("text", "isr"):
        if s.kind == "isr":
            # vector table: initial SP + thumb handler addresses
            n = s.size // 4
            words = [0x20018000] + [0x08008201 + 4 * i for i in range(1, n)]
            return struct.pack("<%dI" % n, *words)[:s.size]
        return thumb_code(tag, s.size)
    if s.kind == "exidx":
        return struct.pack("<II", 0x7FFFF000, 1) * (s.size // 8)
    if s.kind == "data":
        return shake("data:" + tag, s.size)
    if s.kind == "rodata":
        return rodata_bytes(tag, s.size, getattr(s, "strings", ()))
    return b""

def flash_image(outs):
    """Bytes at LMA for every loadable (non-NOBITS) output section."""
    chunks = []
    for oname, o in outs.items():
        if o["nobits"] or o["size"] == 0:
            continue
        buf = bytearray(b"\0" * o["size"])
        for it in o["items"]:
            if it[0] == "sec":
                s = it[1]; off = s.vma - o["vma"]
                buf[off:off + s.size] = sec_bytes(s)
            # fill stays 0 (GNU ld default fill for code is 0)
        chunks.append((o["lma"], bytes(buf)))
    return segments_fast(chunks)

# ---------------------------------------------------------------- ELF32 writer
def write_elf32(outs, entry, symbols, machine=40, bigendian=False, elfclass=1, drop_phdrs=False):
    """outs from output_layout. symbols: list (name, value, size, is_func, shndx_name)."""
    E = ">" if bigendian else "<"
    names = [n for n in outs if outs[n]["size"] > 0]
    shstr = bytearray(b"\0"); shname = {}
    for n in names + [".symtab", ".strtab", ".shstrtab"]:
        shname[n] = len(shstr); shstr += n.encode() + b"\0"
    ehsize = 52 if elfclass == 1 else 64
    phent = 32 if elfclass == 1 else 56
    shent = 40 if elfclass == 1 else 64
    # program headers: flash (isr..exidx), data, bss
    flash = [n for n in names if outs[n]["lma"] == outs[n]["vma"] and not outs[n]["nobits"]]
    phdrs = []
    if not drop_phdrs:
        f0 = outs[flash[0]]; fl = outs[flash[-1]]
        phdrs.append(["flash", f0["vma"], f0["lma"], fl["vma"] + fl["size"] - f0["vma"], 5])
        if ".data" in names:
            d = outs[".data"]; phdrs.append(["data", d["vma"], d["lma"], d["size"], 6])
        nb = [n for n in names if outs[n]["nobits"]]
        if nb:
            b0 = outs[nb[0]]; bl = outs[nb[-1]]
            phdrs.append(["bss", b0["vma"], b0["vma"], bl["vma"] + bl["size"] - b0["vma"], 6])
    off = ehsize + phent * len(phdrs)
    off = (off + 15) // 16 * 16
    body = bytearray()
    secoff = {}
    for n in names:
        o = outs[n]
        if o["nobits"]:
            secoff[n] = off + len(body); continue
        while (off + len(body)) % 4:
            body += b"\0"
        secoff[n] = off + len(body)
        buf = bytearray(o["size"])
        for it in o["items"]:
            if it[0] == "sec":
                s = it[1]; buf[s.vma - o["vma"]: s.vma - o["vma"] + s.size] = sec_bytes(s)
        body += buf
    # symtab
    strtab = bytearray(b"\0")
    symtab = bytearray()
    idx = {n: i + 1 for i, n in enumerate(names)}
    def sym(nameoff, value, size, info, shndx):
        if elfclass == 1:
            return struct.pack(E + "IIIBBH", nameoff, value, size, info, 0, shndx)
        return struct.pack(E + "IBBHQQ", nameoff, info, 0, shndx, value, size)
    symtab += sym(0, 0, 0, 0, 0)
    for (sname, value, size, is_func, secname) in symbols:
        no = len(strtab); strtab += sname.encode() + b"\0"
        info = (1 << 4) | (2 if is_func else 1)
        symtab += sym(no, value, size, info, idx.get(secname, 0xFFF1))
    while (off + len(body)) % 4:
        body += b"\0"
    symoff = off + len(body); body += symtab
    stroff = off + len(body); body += strtab
    shoff_str = off + len(body); body += shstr
    while (off + len(body)) % 4:
        body += b"\0"
    shoff = off + len(body)
    shdrs = bytearray(b"\0" * shent)
    def shdr(name, typ, flags, addr, offset, size, link=0, info=0, align=4, entsize=0):
        if elfclass == 1:
            return struct.pack(E + "IIIIIIIIII", name, typ, flags, addr, offset, size, link, info, align, entsize)
        return struct.pack(E + "IIQQQQIIQQ", name, typ, flags, addr, offset, size, link, info, align, entsize)
    for n in names:
        o = outs[n]
        flags = 2 | (4 if n in (".isr_vector", ".text") else 0) | (1 if n in (".data", ".bss", "._user_heap_stack") else 0)
        typ = 8 if o["nobits"] else (0x70000001 if n == ".ARM.exidx" else 1)
        shdrs += shdr(shname[n], typ, flags, o["vma"], secoff[n], o["size"])
    nsec = len(names)
    shdrs += shdr(shname[".symtab"], 2, 0, 0, symoff, len(symtab), link=nsec + 2, info=1, entsize=16 if elfclass == 1 else 24)
    shdrs += shdr(shname[".strtab"], 3, 0, 0, stroff, len(strtab), align=1)
    shdrs += shdr(shname[".shstrtab"], 3, 0, 0, shoff_str, len(shstr), align=1)
    shnum = nsec + 4
    ident = b"\x7fELF" + bytes([elfclass, 2 if bigendian else 1, 1, 0]) + b"\0" * 8
    if elfclass == 1:
        eh = ident + struct.pack(E + "HHIIIIIHHHHHH", 2, machine, 1, entry, ehsize if phdrs else 0, shoff,
                                 0x05000400, ehsize, phent, len(phdrs), shent, shnum, shnum - 1)
    else:
        eh = ident + struct.pack(E + "HHIQQQIHHHHHH", 2, machine, 1, entry, ehsize if phdrs else 0, shoff,
                                 0, ehsize, phent, len(phdrs), shent, shnum, shnum - 1)
    ph = bytearray()
    for kind, vaddr, paddr, size, flags in phdrs:
        if kind == "bss":
            fo, fsz = secoff[[n for n in names if outs[n]["nobits"]][0]], 0
        elif kind == "data":
            fo, fsz = secoff[".data"], size
        else:
            fo, fsz = secoff[flash[0]], size
        if elfclass == 1:
            ph += struct.pack(E + "IIIIIIII", 1, fo, vaddr, paddr, fsz, size, flags, 4)
        else:
            ph += struct.pack(E + "IIQQQQQQ", 1, flags, fo, vaddr, paddr, fsz, size, 4)
    out = bytearray(eh) + ph
    out += b"\0" * (off - len(out))
    out += body
    out += shdrs
    return bytes(out)

# ---------------------------------------------------------------- GNU ld map
def _h(v):
    return "0x%x" % v

def gnu_map(outs, objs, memory, winpaths=False, toolroot="/opt/gcc-arm-none-eabi-12.3.rel1", discarded=(), commons=()):
    L = []
    def objname(o):
        if o.archive:
            root = ("c:/st/stm32cubeide_1.13/plugins/gnu-tools-for-stm32.12.3/tools" if winpaths else toolroot)
            if "mbed" in o.archive:
                root = "C:/work/lock/third_party/mbedtls/build" if winpaths else "third_party/mbedtls/build"
                return "%s/%s(%s)" % (root, o.archive, o.member)
            return "%s/arm-none-eabi/lib/thumb/v7e-m+fp/hard/%s(%s)" % (root, o.archive, o.member)
        return o.gnu_name(winpaths)
    L.append("Archive member included to satisfy reference by file (symbol)")
    L.append("")
    seen = set()
    for o in objs:
        if o.archive and o.archive not in ("libmbedcrypto.a",) and (o.archive, o.member) not in seen:
            seen.add((o.archive, o.member))
            L.append(objname(o))
            L.append("                              app/main.o (%s)" % (o.secs[0].syms[0][0] if o.secs and o.secs[0].syms else o.member))
    for o in objs:
        if o.archive == "libmbedcrypto.a":
            L.append(objname(o))
            L.append("                              app/ota.o (mbedtls_%s_init)" % o.member.split(".")[0])
    L.append("")
    if commons:
        L.append("Allocating common symbols")
        L.append("Common symbol       size              file")
        L.append("")
        for (sym, size, o) in commons:
            L.append("%-20s%-18s%s" % (sym, _h(size), objname(o)))
        L.append("")
    L.append("Discarded input sections")
    L.append("")
    for (name, size, o) in discarded:
        L.append(_inline(name, 0, size, objname(o)))
    L.append("")
    L.append("Memory Configuration")
    L.append("")
    L.append("Name             Origin             Length             Attributes")
    for (n, org, ln, attr) in memory:
        L.append("%-17s0x%08x         0x%08x         %s" % (n, org, ln, attr))
    L.append("*default*        0x00000000         0xffffffff")
    L.append("")
    L.append("Linker script and memory map")
    L.append("")
    seenload = []
    for o in objs:
        nm = objname(o) if not o.archive else objname(o).split("(")[0]
        if nm not in seenload:
            seenload.append(nm)
            L.append("LOAD " + nm)
    L.append("                0x20018000                _estack = (ORIGIN (RAM) + LENGTH (RAM))")
    L.append("                0x00000200                _Min_Heap_Size = 0x200")
    L.append("                0x00000400                _Min_Stack_Size = 0x400")
    L.append("")
    for oname, o in outs.items():
        if o["size"] == 0 and oname != ".ARM.exidx":
            continue
        L.append("%-16s0x%08x%11s" % (oname, o["vma"], _h(o["size"])) if len(oname) < 16 else oname)
        if len(oname) >= 16:
            L.append("%16s0x%08x%11s" % ("", o["vma"], _h(o["size"])))
        if oname == ".data":
            L.append("                0x%08x                _sidata = LOADADDR (.data)" % o["lma"])
            L.append(" *(.data)")
        elif oname == ".bss":
            L.append(" *(.bss)")
        else:
            L.append(" *(%s)" % (oname if oname != ".text" else ".text*"))
        for it in o["items"]:
            if it[0] == "fill":
                L.append(" *fill*         0x%08x%11s " % (it[1], _h(it[2])))
                continue
            s = it[1]
            if s.kind == "common":
                L.append(" COMMON         0x%08x%11s %s" % (s.vma, _h(s.size), objname(s.obj)))
            else:
                L.append(_inline(s.name, s.vma, s.size, objname(s.obj)))
            for (sym, so, ss, f) in s.syms:
                L.append("                0x%08x                %s" % (s.vma + so, sym))
        L.append("")
    L.append("/DISCARD/")
    L.append(" libc.a(*)")
    L.append(" libm.a(*)")
    L.append(" libgcc.a(*)")
    L.append("OUTPUT(lock.elf elf32-littlearm)")
    L.append("LOAD linker stubs")
    return "\n".join(L) + "\n"

def _inline(name, addr, size, objn):
    if len(name) >= 15:
        return " %s\n                0x%08x%11s %s" % (name, addr, _h(size), objn)
    return " %-15s0x%08x%11s %s" % (name, addr, _h(size), objn)

# ---------------------------------------------------------------- lld map
def lld_map(outs, objs, lto=False, llvmroot="/opt/LLVM-ET-Arm-18.1.3-Linux-x86_64"):
    L = ["             VMA              LMA     Size Align Out     In      Symbol"]
    def row(vma, lma, size, align, indent, text):
        return "%16x %16x %8x %5d %s%s" % (vma, lma, size, align, " " * indent, text)
    def inname(s):
        o = s.obj
        if s.kind == "exidx":
            return "<internal>:(.ARM.exidx)"
        if o.archive:
            if "mbed" in o.archive:
                base = "third_party/mbedtls/build/%s(%s)" % (o.archive, o.member)
            else:
                base = "%s/lib/clang-runtimes/arm-none-eabi/armv7em_hard_fpv4_sp_d16/lib/%s(%s)" % (
                    llvmroot, o.archive.replace("libc_nano", "libc").replace("libgcc", "libclang_rt.builtins"), o.member.replace("lib_a-", ""))
            if lto and "mbed" in o.archive:
                return "ld-temp.o:(%s)" % s.name
            return "%s:(%s)" % (base, s.name)
        if lto and not o.path.startswith("startup/"):
            return "ld-temp.o:(%s)" % s.name
        return "%s:(%s)" % (o.path, s.name)
    for oname, o in outs.items():
        if o["size"] == 0:
            continue
        L.append(row(o["vma"], o["lma"], o["size"], 4 if oname != "._user_heap_stack" else 8, 0, oname))
        for it in o["items"]:
            if it[0] == "fill":
                continue   # lld does not print fill rows
            s = it[1]
            L.append(row(s.vma, s.lma, s.size, s.align, 8, inname(s) if s.kind != "common" else "%s:(COMMON)" % s.obj.path))
            for (sym, so, ss, f) in s.syms:
                L.append(row(s.vma + so, s.lma + so, 0, 1, 16, sym))
    L.append(row(0, 0, 0x50, 1, 0, ".ARM.attributes"))
    L.append(row(0, 0, 0x2a, 1, 0, ".comment"))
    L.append(row(0, 0, 0x2a, 1, 8, "<internal>:(.comment)"))
    return "\n".join(L) + "\n"
