"""The Maritsa 8 in Python, as far as I need it: runs FILE.m8 or FILE.m8b and prints what would be on the screen.
   python3 m8.py FILE [--keys ABC] [--steps N] R. Dimov, for testing only, it is slow. Nothing in here is a secret.
exit 0 ended, 3 an opcode that does not exist, 4 too many steps"""
import sys

CYR = "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЬЮЯ№█"
def char(c): return "\n" if c == 13 else chr(c) if 32 <= c < 96 else CYR[c - 96] if 96 <= c < 128 else "?"

M = {}          # opcode -> (name, mode); the regular part of the 6502 first
for col, names in ((1, "ora and eor adc sta lda cmp sbc"), (2, "asl rol lsr ror stx ldx dec inc"), (0, "- bit - - sty ldy cpy cpx")):
    for row, n in enumerate(names.split()):
        b = row * 32 + col
        if col == 1:
            for k, m in enumerate("inx zp imm abs iny zpx aby abx".split()):
                if not (n == "sta" and m == "imm"): M[b + k * 4] = (n, m)
        elif col == 2:
            for k, m in ((4, "zp"), (12, "abs"), (20, "zpx"), (28, "abx")): M[b + k] = (n, m)
            if row < 4: M[b + 8] = (n, "acc")
        elif n != "-": M[b + 4] = (n, "zp"); M[b + 12] = (n, "abs")
del M[0x9E]
M.update({0x96: ("stx", "zpy"), 0xB6: ("ldx", "zpy"), 0xBE: ("ldx", "aby"), 0xA2: ("ldx", "imm"), 0x94: ("sty", "zpx"), 0xB4: ("ldy", "zpx"), 0xBC: ("ldy", "abx"), 0xA0: ("ldy", "imm"), 0xC0: ("cpy", "imm"), 0xE0: ("cpx", "imm"), 0x4C: ("jmp", "abs"), 0x6C: ("jmp", "ind"), 0x20: ("jsr", "abs")})
for i, n in enumerate("bpl bmi bvc bvs bcc bcs bne beq".split()): M[0x10 + 32 * i] = (n, "rel")
for c, n in zip((0, 8, 0x18, 0x28, 0x38, 0x40, 0x48, 0x58, 0x60, 0x68, 0x78, 0x88, 0x8A, 0x98, 0x9A, 0xA8, 0xAA, 0xB8, 0xBA, 0xC8, 0xCA, 0xD8, 0xE8, 0xEA, 0xF8), "brk php clc plp sec rti pha cli rts pla sei dey txa tya txs tay tax clv tsx iny dex cld inx nop sed".split()): M[c] = (n, "imp")
SIZE = dict(imp=1, acc=1, imm=2, zp=2, zpx=2, zpy=2, inx=2, iny=2, rel=2, abs=3, abx=3, aby=3, ind=3)


class End(Exception): pass


class Machine:
    def __init__(s, data, keys=""):
        banked = data[:2] == b"MB"
        if data[:2] not in (b"M8", b"MB"): raise End("no program for the Maritsa")
        s.load = data[2] | data[3] << 8; n = data[4] | data[5] << 8; h = 7 if banked else 6
        s.m = bytearray(65536); s.banks = [data[h + n + 8192 * i:h + n + 8192 * i + 8192] for i in range(data[6])] if banked else []
        if len(data) != h + n + 8192 * len(s.banks): raise End("the length in the head is wrong")
        s.m[s.load:s.load + n] = data[h:h + n]; s.len = n; s.bank = 0; s.keys = list(keys); s.out = []; s.a = s.x = s.y = 0; s.p = 0x20; s.s = 0xFF; s.pc = s.load; s.steps = 0; s.push(0xFF); s.push(0xFE)

    def rd(s, a):
        a &= 65535
        if 0xA000 <= a < 0xC000: return s.banks[s.bank][a - 0xA000] if s.bank < len(s.banks) else 0xFF
        return s.m[a]

    def wr(s, a, v):
        a &= 65535
        if a == 0xC000: s.bank = v
        elif a < 0xA000: s.m[a] = v

    def push(s, v): s.m[256 + s.s] = v; s.s = s.s - 1 & 255
    def pop(s): s.s = s.s + 1 & 255; return s.m[256 + s.s]
    def flag(s, f, v): s.p = s.p | f if v else s.p & ~f
    def nz(s, v): s.flag(2, v == 0); s.flag(128, v & 128); return v

    def adc(s, v):
        c = s.p & 1
        if s.p & 8: lo = (s.a & 15) + (v & 15) + c; hi = (s.a >> 4) + (v >> 4) + (lo > 9); r = (lo + 6 & 15 if lo > 9 else lo) | (hi + 6 & 15 if hi > 9 else hi) << 4; s.flag(1, hi > 9); s.a = s.nz(r); return
        t = s.a + v + c; s.flag(64, ~(s.a ^ v) & (s.a ^ t) & 128); s.flag(1, t > 255); s.a = s.nz(t & 255)

    def sbc(s, v):
        if s.p & 8: b = 1 - (s.p & 1); t = (s.a >> 4) * 10 + (s.a & 15) - (v >> 4) * 10 - (v & 15) - b; s.flag(1, t >= 0); t %= 100; s.a = s.nz(t // 10 << 4 | t % 10); return
        s.adc(v ^ 255)

    def step(s):
        pc = s.pc; s.steps += 1
        if pc >= 0xF000:
            if pc == 0xF000: s.out.append(char(s.a))
            elif pc in (0xF003, 0xFFFF): raise End("")
            elif pc == 0xF006: s.a = s.nz(ord(s.keys.pop(0)) & 127 if s.keys else 0)
            else: raise End("nothing at $%04X" % pc)
            s.pc = (s.pop() | s.pop() << 8) + 1 & 65535; return
        o = s.rd(pc)
        if o not in M: raise End("no opcode $%02X at $%04X, bank %d" % (o, pc, s.bank))
        n, m = M[o]; k = SIZE[m]; b = s.rd(pc + 1) if k > 1 else 0; w = b | s.rd(pc + 2) << 8 if k > 2 else 0; s.pc = pc + k
        if m == "imm": a = pc + 1
        elif m == "zp": a = b
        elif m == "zpx": a = b + s.x & 255
        elif m == "zpy": a = b + s.y & 255
        elif m == "abs": a = w
        elif m == "abx": a = w + s.x & 65535
        elif m == "aby": a = w + s.y & 65535
        elif m == "ind": a = s.rd(w) | s.rd(w & 0xFF00 | w + 1 & 255) << 8
        elif m == "inx": a = s.m[b + s.x & 255] | s.m[b + s.x + 1 & 255] << 8
        elif m == "iny": a = (s.m[b] | s.m[b + 1 & 255] << 8) + s.y & 65535
        elif m == "rel": a = pc + 2 + (b - 256 if b > 127 else b) & 65535
        else: a = 0
        if n == "lda": s.a = s.nz(s.rd(a))
        elif n == "ldx": s.x = s.nz(s.rd(a))
        elif n == "ldy": s.y = s.nz(s.rd(a))
        elif n == "sta": s.wr(a, s.a)
        elif n == "stx": s.wr(a, s.x)
        elif n == "sty": s.wr(a, s.y)
        elif n == "ora": s.a = s.nz(s.a | s.rd(a))
        elif n == "and": s.a = s.nz(s.a & s.rd(a))
        elif n == "eor": s.a = s.nz(s.a ^ s.rd(a))
        elif n == "adc": s.adc(s.rd(a))
        elif n == "sbc": s.sbc(s.rd(a))
        elif n in ("cmp", "cpx", "cpy"): r = {"cmp": s.a, "cpx": s.x, "cpy": s.y}[n]; v = s.rd(a); s.flag(1, r >= v); s.nz(r - v & 255)
        elif n == "bit": v = s.rd(a); s.flag(2, not v & s.a); s.flag(128, v & 128); s.flag(64, v & 64)
        elif n in ("asl", "lsr", "rol", "ror"):
            v = s.a if m == "acc" else s.rd(a); c = s.p & 1
            if n in ("asl", "rol"): s.flag(1, v & 128); v = (v << 1 | (c if n == "rol" else 0)) & 255
            else: s.flag(1, v & 1); v = v >> 1 | (c << 7 if n == "ror" else 0)
            s.nz(v)
            if m == "acc": s.a = v
            else: s.wr(a, v)
        elif n in ("inc", "dec"): s.wr(a, s.nz(s.rd(a) + (1 if n == "inc" else -1) & 255))
        elif m == "rel":
            f, want = {"bpl": (128, 0), "bmi": (128, 1), "bvc": (64, 0), "bvs": (64, 1), "bcc": (1, 0), "bcs": (1, 1), "bne": (2, 0), "beq": (2, 1)}[n]
            if bool(s.p & f) == bool(want): s.pc = a
        elif n == "jmp": s.pc = a
        elif n == "jsr": r = pc + 2; s.push(r >> 8); s.push(r & 255); s.pc = a
        elif n == "rts": s.pc = (s.pop() | s.pop() << 8) + 1 & 65535
        elif n == "pha": s.push(s.a)
        elif n == "pla": s.a = s.nz(s.pop())
        elif n == "php": s.push(s.p | 0x30)
        elif n == "plp": s.p = s.pop() & 0xEF | 0x20
        elif n == "tax": s.x = s.nz(s.a)
        elif n == "tay": s.y = s.nz(s.a)
        elif n == "txa": s.a = s.nz(s.x)
        elif n == "tya": s.a = s.nz(s.y)
        elif n == "tsx": s.x = s.nz(s.s)
        elif n == "txs": s.s = s.x
        elif n == "inx": s.x = s.nz(s.x + 1 & 255)
        elif n == "iny": s.y = s.nz(s.y + 1 & 255)
        elif n == "dex": s.x = s.nz(s.x - 1 & 255)
        elif n == "dey": s.y = s.nz(s.y - 1 & 255)
        elif n in ("clc", "sec"): s.flag(1, n == "sec")
        elif n in ("cld", "sed"): s.flag(8, n == "sed")
        elif n in ("cli", "sei"): s.flag(4, n == "sei")
        elif n == "clv": s.flag(64, 0)
        elif n == "brk": raise End("BRK at $%04X, bank %d" % (pc, s.bank))
        elif n == "rti": s.p = s.pop() | 0x20; s.pc = s.pop() | s.pop() << 8

    def run(s, limit=2000000):
        """the text on the screen, and how it ended: '' or why not"""
        try:
            while s.steps < limit: s.step()
            return "".join(s.out), "still running after %d steps, at $%04X" % (limit, s.pc)
        except End as e: return "".join(s.out), str(e)


if __name__ == "__main__":
    a = sys.argv[1:]; keys = a[a.index("--keys") + 1] if "--keys" in a else ""; n = int(a[a.index("--steps") + 1]) if "--steps" in a else 2000000
    try: text, why = Machine(open(a[0], "rb").read(), keys).run(n)
    except End as e: text, why = "", str(e)
    sys.stdout.write(text + ("" if text.endswith("\n") or not text else "\n"))
    if why: sys.stderr.write(why + "\n"); sys.exit(4 if why.startswith("still") else 3)
