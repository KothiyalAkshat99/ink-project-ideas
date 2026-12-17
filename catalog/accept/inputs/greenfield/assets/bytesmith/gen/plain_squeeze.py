"""A second squeezer, written from docs/squeeze/SQUEEZE.md alone, to see whether the limits are fair: what one would write first.
python3 -I gen/plain_squeeze.py OLD.m8 NEW.m8 [runs|window|rle]      shares no code with smith.cpp.
runs (default): a control byte, 1-127 so many bytes follow, 128-255 copy 3-130 bytes, two bytes of distance.
window: the old LZSS, a byte of eight flags, then a byte or 12 bits of distance and 4 bits of length (3-18).
rle: only the same byte again and again, for comparison. All greedy: the longest match now, no looking ahead."""
import sys
OP = {"lda#": 0xA9, "ldy#": 0xA0, "ldx#": 0xA2, "lda": 0xA5, "sta": 0x85, "ldx": 0xA6, "stx": 0x86, "inc": 0xE6, "dec": 0xC6, "lsr": 0x46, "adc": 0x65, "adc#": 0x69, "sbc": 0xE5, "and#": 0x29, "cmp#": 0xC9, "ora#": 0x09, "lda()": 0xB1, "sta()": 0x91, "clc": 0x18, "sec": 0x38, "iny": 0xC8, "dex": 0xCA, "tax": 0xAA, "tya": 0x98, "jsr": 0x20, "jmp": 0x4C, "rts": 0x60, "bne": 0xD0, "beq": 0xF0, "bmi": 0x30, "bcc": 0x90, "bcs": 0xB0, "lsra": 0x4A}
def machine(text, org, names):
    for turn in (0, 1):
        out = bytearray(); at = dict(names) if not turn else at
        for w in text.split("\n"):
            w = w.split()
            if not w: continue
            if w[0].endswith(":"): at[w[0][:-1]] = org + len(out); continue
            o = OP[w[0]]; out.append(o)
            if len(w) > 1:
                v = at.get(w[1].lstrip("<>"), 0) if not w[1].isdigit() else int(w[1])
                if w[0] in ("jsr", "jmp"): out += bytes((v & 255, v >> 8))
                elif w[0][0] == "b": out.append(v - org - len(out) - 1 & 255)
                else: out.append(v >> 8 if w[1][0] == ">" else v & 255)
        at["data"] = org + len(out)
    return bytes(out)
# 240 source, 242 target, 244 from where, 246 how many, 247 flags
HEAD = "lda# <data\nsta 240\nlda# >data\nsta 241\nlda# <old\nsta 242\nlda# >old\nsta 243\n"
RUNS = HEAD + """next:
ldy# 0
jsr byte
beq done
bmi copy
tax
lit:
jsr byte
sta() 242
inc 242
bne l1
inc 243
l1:
dex
bne lit
beq next
copy:
and# 127
clc
adc# 3
tax
jsr byte
sta 246
lda 242
sec
sbc 246
sta 244
jsr byte
sta 246
lda 243
sbc 246
sta 245
more:
lda() 244
sta() 242
iny
dex
bne more
tya
clc
adc 242
sta 242
bcc next
inc 243
bcs next
byte:
lda() 240
inc 240
bne b1
inc 241
b1:
ora# 0
rts
done:
jmp old
"""
def longest(d, i, far, most):
    best = (0, 0)
    for j in range(max(0, i - far), i):
        n = 0
        while n < most and i + n < len(d) and d[j + n] == d[i + n]: n += 1
        if n > best[0]: best = (n, i - j)
    return best
def runs(d, rle=False):
    out = bytearray(); lit = bytearray(); i = 0
    def flush():
        for k in range(0, len(lit), 127): out.append(len(lit[k:k + 127])); out.extend(lit[k:k + 127])
        lit.clear()
    while i < len(d):
        n, far = longest(d, i, 1 if rle else 65535, 130)
        if n >= 4: flush(); out.extend((128 + n - 3, far & 255, far >> 8)); i += n
        else: lit.append(d[i]); i += 1
    flush(); out.append(0); return bytes(out)
def window(d):
    out = bytearray(); i = 0; k = 8; at = 0
    while i < len(d):
        if k == 8: at = len(out); out.append(0); k = 0
        n, far = longest(d, i, 4095, 18)
        if n >= 3: out[at] |= 1 << k; out += bytes((far & 255, far >> 8 << 4 | n - 3)); i += n
        else: out.append(d[i]); i += 1
        k += 1
    return bytes(out)
if __name__ == "__main__":
    f = open(sys.argv[1], "rb").read(); how = (sys.argv + ["runs"])[3]; load = f[2] | f[3] << 8; d = f[6:]; best = f
    if how == "window": print(len(window(d)) + 2 + 110 + 6); sys.exit()      # only the size, with 110 bytes for the unpacker
    z = runs(d, how == "rle"); org = 0x9F00 - len(z); names = {"old": load, "data": 0}
    c = machine(RUNS, org, names); names = {"old": load}; new = b"M8" + bytes((org & 255, org >> 8)) + (len(c) + len(z)).to_bytes(2, "little") + c + z
    if len(new) < len(f): best = new
    open(sys.argv[2], "wb").write(best); print("%d bytes, now %d" % (len(f), len(best)))
