"""A second Pip compiler, written from docs/pip, docs/machine and docs/fast alone, to see whether the budgets of s8 are fair: what one would write first.
python3 -I gen/plain_pip.py GAME.pip OUT.s [naive]     writes a source for the console; shares no code with pebble.cpp.
Everything goes through r0. The right side is only put on the stack if it is more than a number or a variable. A question jumps straight away, numbers are calculated beforehand,
times, by and modulo with a power of two become a shift or an `and`. Variables live in memory, r6 is always 0. naive: nothing of that, always the stack. There is no line table for the debugger."""
import re, sys
LEVEL = {o: i for i, l in enumerate("|| && | ^ & ==,!= <,<=,>,>= <<,>> +,- *,/,%".split()) for o in l.split(",")}
NAME = {"+": "add", "-": "sub", "*": "mul", "/": "div", "%": "mod", "<<": "shl", ">>": "shr", "&": "and", "|": "or", "^": "xor"}
HERE = {"+": lambda a, b: a + b, "-": lambda a, b: a - b, "*": lambda a, b: a * b, "/": lambda a, b: a // b, "%": lambda a, b: a % b, "<<": lambda a, b: a << b if b < 16 else 0, ">>": lambda a, b: a >> b, "&": lambda a, b: a & b, "|": lambda a, b: a | b, "^": lambda a, b: a ^ b, "==": lambda a, b: a == b, "!=": lambda a, b: a != b, "<": lambda a, b: a < b, "<=": lambda a, b: a <= b, ">": lambda a, b: a > b, ">=": lambda a, b: a >= b, "&&": lambda a, b: bool(a and b), "||": lambda a, b: bool(a or b)}
COMPARE = ("==", "!=", "<", "<=", ">", ">=")
class Pip:
    def __init__(self, text, naive):
        self.lines = [re.findall(r"0[xX][0-9a-fA-F]+|\w+|<<|>>|[<>=!]=|&&|\|\||\S", l.split("#")[0]) for l in text.split("\n")]; self.naive = naive
        self.out = []; self.consts = {}; self.globals = {}; self.n = 0; self.deep = 0; self.scopes = []; self.at = 0; self.loops = []
    # reading
    def peek(self): return self.t[0] if self.t else None
    def expr(self, level=0):
        if level == 10: return self.atom()
        a = self.expr(level + 1)
        while self.peek() in LEVEL and LEVEL[self.peek()] == level:
            o = self.t.pop(0); b = self.expr(level + 1)
            a = ("num", int(HERE[o](a[1], b[1])) & 65535) if a[0] == b[0] == "num" and not (o in "/%" and b[1] == 0) and not self.naive else (o, a, b)
        return a
    def atom(self):
        x = self.t.pop(0)
        if x == "(": a = self.expr(); self.t.pop(0); return a
        if x in "-~!":
            a = self.atom()
            if a[0] == "num": return ("num", {"-": -a[1], "~": ~a[1], "!": int(not a[1])}[x] & 65535)
            return ("-", ("num", 0), a) if x == "-" else ("^", a, ("num", 65535)) if x == "~" else ("==", a, ("num", 0))
        if x[0].isdigit(): return ("num", int(x, 0))
        if self.peek() == "(":
            self.t.pop(0); args = []
            while self.peek() != ")":
                args.append(self.expr())
                if self.peek() == ",": self.t.pop(0)
            self.t.pop(0); return ("call", x, args)
        if self.peek() == "[": self.t.pop(0); i = self.expr(); self.t.pop(0); return ("item", x, i)
        for s in reversed(self.scopes):
            if x in s: return ("local", s[x])
        return ("num", self.consts[x]) if x in self.consts else ("global", self.globals[x])
    def whole(self, words): self.t = list(words); return self.expr()
    # writing
    def say(self, s): self.out.append("        " + s)
    def label(self): self.n += 1; return "L%d" % self.n
    def put(self, l): self.out.append(l + ":")
    def push(self, r): self.say("push " + r); self.deep += 1
    def pop(self, r): self.say("pop " + r); self.deep -= 1
    def where(self, v): return "[r6+%d]" % v[1] if v[0] == "global" else "[sp+%d]" % (2 * (self.deep + v[1]))
    def simple(self, e): return not self.naive and e[0] in ("num", "global", "local")
    def load(self, r, e): self.say("set %s, %d" % (r, e[1]) if e[0] == "num" else "ldw %s, %s" % (r, self.where(e)))
    def two(self, a, b):
        """a into r0 and b into r1"""
        if self.simple(b): self.value(a); self.load("r1", b)
        else: self.value(a); self.push("r0"); self.value(b); self.say("mov r1, r0"); self.pop("r0")
    def value(self, e):
        k = e[0]
        if k in ("num", "global", "local"): self.load("r0", e)
        elif k == "item": self.value(e[2]); self.say("shli r0, 1"); self.say("ldw r0, [r0+%d]" % self.globals[e[1]])
        elif k == "call": self.call(e[1], e[2])
        elif k in NAME:
            b = e[2]
            if b[0] != "num" and k in "+*&|^" and self.simple(e[1]) and e[1][0] == "num": return self.value((k, b, e[1]))
            if b[0] == "num" and not self.naive:
                self.value(e[1]); n = b[1]; two = n and n & n - 1 == 0; s = n.bit_length() - 1
                if two and k in "*/": self.say("%s r0, %d" % ("shli" if k == "*" else "shri", s)) if s else None
                elif two and k == "%": self.say("andi r0, %d" % (n - 1))
                else: self.say("%si r0, %d" % (NAME[k], n))
            else: self.two(e[1], b); self.say(NAME[k] + " r0, r1")
        else: no, end = self.label(), self.label(); self.ask(e, no); self.say("set r0, 1"); self.say("jmp " + end); self.put(no); self.say("set r0, 0"); self.put(end)
    def ask(self, e, no):
        """goes on if it is so, and to `no` if not"""
        k = e[0]
        if k == "&&": self.ask(e[1], no); self.ask(e[2], no)
        elif k == "||": mid, yes = self.label(), self.label(); self.ask(e[1], mid); self.say("jmp " + yes); self.put(mid); self.ask(e[2], no); self.put(yes)
        elif k in COMPARE:
            self.two(e[1], e[2]); a, b = ("r0", "r1") if k in ("==", "!=", "<", ">=") else ("r1", "r0"); self.say("%s %s, %s, %s" % ({"==": "jne", "!=": "jeq", "<": "jge", ">": "jge", ">=": "jlt", "<=": "jlt"}[k], a, b, no))
        elif k == "num": self.say("jmp " + no) if not e[1] else None
        else: self.value(e); self.say("jeq r0, r6, " + no)
    def call(self, f, args):
        if f in ("wait", "halt", "rnd", "key", "frame", "peek", "poke", "clear", "dot"):
            last = max([i for i, a in enumerate(args) if not self.simple(a)] or [-1])
            for i in range(last + 1):
                self.value(args[i])
                if i < last: self.push("r0")
            if last > 0: self.say("mov r%d, r0" % last)
            for i in range(last - 1, -1, -1): self.pop("r%d" % i)
            for i in range(last + 1, len(args)): self.load("r%d" % i, args[i])
            if f == "wait": self.say("wait"); self.say("ldw r0, [r6+%d]" % self.frames); self.say("addi r0, 1"); self.say("stw r0, [r6+%d]" % self.frames)
            elif f == "halt": self.say("halt")
            elif f == "rnd": self.say("rnd r0")
            elif f == "key": self.say("ldb r0, [r6+0xEF00]")
            elif f == "frame": self.say("ldw r0, [r6+%d]" % self.frames)
            elif f == "peek": self.say("ldb r0, [r0]")
            elif f == "poke": self.say("stb r1, [r0]")
            elif f == "clear": self.say("set r1, 0xE000"); self.say("fill r1, r0, 3072")
            else:
                out = self.label(); self.say("set r3, 64"); self.say("jge r0, r3, " + out); self.say("set r3, 48"); self.say("jge r1, r3, " + out); self.say("shli r1, 6"); self.say("add r1, r0"); self.say("stb r2, [r1+0xE000]"); self.put(out)
            if f in ("wait", "poke", "clear", "dot"): self.say("set r0, 0")
            return
        for a in args: self.value(a); self.push("r0")
        self.say("call f_" + f)
        if args: self.say("addi sp, %d" % (2 * len(args))); self.deep -= len(args)
    # statements
    def program(self):
        L = self.lines; a = 0x9000; i = 0
        for t in L:
            if t[:1] == ["const"]: self.consts[t[1]] = self.whole(t[3:])[1]
        first = []
        for t in L:
            if t[:1] == ["fn"]: break
            if t[:1] == ["var"]:
                self.globals[t[1]] = a; n = self.whole(t[3:-1])[1] if t[2:3] == ["["] else 1
                if t[2:3] == ["="]: first.append((a, self.whole(t[3:])[1]))
                a += 2 * n
        self.frames = a; self.say("set r6, 0")
        for x, v in first: self.say("set r0, %d" % v); self.say("stw r0, [r6+%d]" % x)
        self.say("call f_main"); self.say("halt"); self.at = 0
        while self.at < len(L):
            t = L[self.at]; self.at += 1
            if t[:1] == ["fn"]: self.function(t)
        return "\n".join(self.out) + "\n"
    def function(self, t):
        args = [x for x in t[3:-1] if x != ","]; i = self.at; d = 1; room = 0            # every `var` in it gets a place
        while d: w = self.lines[i][:1]; d += (w in (["if"], ["while"])) - (w == ["end"]); room += w == ["var"]; i += 1
        self.room = room; self.used = 0; self.deep = 0; n = len(args); self.scopes = [{x: room + 1 + n - 1 - k for k, x in enumerate(args)}]
        self.put("f_" + t[1]); self.say("subi sp, %d" % (2 * room)) if room else None; self.block(); self.at += 1; self.say("set r0, 0"); self.back(); self.scopes = []
    def back(self): self.say("addi sp, %d" % (2 * self.room)) if self.room else None; self.say("ret")
    def block(self):
        self.scopes.append({})
        while self.lines[self.at][:1] not in (["end"], ["else"]): t = self.lines[self.at]; self.at += 1; t and self.statement(t)
        self.scopes.pop()
    def statement(self, t):
        k = t[0]
        if k == "var":
            e = self.whole(t[3:]) if t[2:] else ("num", 0); self.value(e); self.scopes[-1][t[1]] = self.used; self.used += 1; self.say("stw r0, " + self.where(("local", self.scopes[-1][t[1]])))
        elif k == "while":
            top, out = self.label(), self.label(); self.put(top); self.ask(self.whole(t[1:]), out); self.loops.append((top, out)); self.block(); self.at += 1; self.loops.pop(); self.say("jmp " + top); self.put(out)
        elif k == "if":
            out = self.label(); c = t[1:]
            while True:
                no = self.label(); self.ask(self.whole(c), no) if c else None; self.block(); e = self.lines[self.at]; self.at += 1
                if e[0] == "end": self.put(no); break
                self.say("jmp " + out); self.put(no); c = e[2:]
            self.put(out)
        elif k == "break": self.say("jmp " + self.loops[-1][1])
        elif k == "continue": self.say("jmp " + self.loops[-1][0])
        elif k == "return": self.value(self.whole(t[1:]) if t[1:] else ("num", 0)); self.back()
        elif t[1] == "(": self.value(self.whole(t))
        elif t[1] == "=": self.value(self.whole(t[2:])); self.say("stw r0, " + self.where(self.whole(t[:1])))
        else:
            self.t = t[2:]; i = self.expr(); del self.t[:2]; e = self.expr(); g = self.globals[k]; self.value(i)
            if self.simple(e): self.load("r1", e)
            else: self.push("r0"); self.value(e); self.say("mov r1, r0"); self.pop("r0")
            self.say("shli r0, 1"); self.say("stw r1, [r0+%d]" % g)
if __name__ == "__main__":
    p = Pip(open(sys.argv[1]).read(), "naive" in sys.argv); s = p.program(); open(sys.argv[2], "w").write(s)
    if "vars" in sys.argv: print(" ".join("%s=%d" % x for x in p.globals.items()))
