"""Reference interpreter for the ST subset used by the ladder fixtures (truth only; stdlib).

Semantics follow samples/docs/bench_conventions.txt (Sushant's bench rules):
- base tick 10 ms; tick k runs at t = 10*k ms; "scan k" means tick k;
- at the start of tick k: timeline SETs with time == t are applied to the input values, then the input image is taken;
- due tasks (t % interval == 0) run in priority order (lower number first), programs in declaration order;
- after the tasks the output image is committed; EXPECTs at time t compare the committed outputs of tick k;
- TON/TOF use the task's clock t at the call; CTU counts rising edges of CU; R_TRIG/F_TRIG as IEC;
- INT wraps at 16 bits, DINT at 32 bits; integer division truncates toward zero;
- work counting: one unit per executed statement, per loop iteration and per FB call; a task whose units in one tick
  exceed its budget faults the PLC in that tick: outputs all FALSE/0 from that tick on and nothing runs after it.
"""
import re

KW = {"PROGRAM", "END_PROGRAM", "FUNCTION_BLOCK", "END_FUNCTION_BLOCK", "VAR", "VAR_INPUT", "VAR_OUTPUT", "END_VAR",
      "AT", "IF", "THEN", "ELSIF", "ELSE", "END_IF", "CASE", "OF", "END_CASE", "FOR", "TO", "BY", "DO", "END_FOR",
      "WHILE", "END_WHILE", "AND", "OR", "XOR", "NOT", "MOD", "TRUE", "FALSE", "ARRAY", "RETURN", "EXIT"}
TOK = re.compile(r"""
 (?P<ws>[ \t\r]+)|(?P<nl>\n)|(?P<c1>\(\*.*?\*\))|(?P<c2>//[^\n]*)
|(?P<time>T\#(?:\d+(?:MS|M|S|H|D))+)|(?P<addr>%[IQM][XWD]?\d+(?:\.\d+)?)
|(?P<num>\d+)|(?P<id>[A-Za-z_][A-Za-z0-9_]*)
|(?P<op>:=|<>|<=|>=|\.\.|[=<>+\-*/();,:\.\[\]])""", re.S | re.X | re.I)


class STError(Exception):
    def __init__(self, msg, line, col):
        super().__init__(f"{line}:{col}: {msg}")
        self.line, self.col, self.msg = line, col, msg


def lex(src):
    out, i, line, ls = [], 0, 1, 0
    while i < len(src):
        m = TOK.match(src, i)
        if not m:
            raise STError(f"unexpected character {src[i]!r}", line, i - ls + 1)
        k, v = m.lastgroup, m.group()
        col = i - ls + 1
        if k == "nl":
            line += 1
            ls = m.end()
        elif k in ("c1", "c2", "ws"):
            nls = v.count("\n")
            if nls:
                line += nls
                ls = i + v.rfind("\n") + 1
        else:
            if k == "id" and v.upper() in KW:
                k, v = "kw", v.upper()
            elif k == "time":
                v = v.upper()
            out.append((k, v, line, col))
        i = m.end()
    out.append(("eof", "", line, i - ls + 1))
    return out


def time_ms(lit):
    ms = 0
    for n, u in re.findall(r"(\d+)(MS|M|S|H|D)", lit[2:]):
        ms += int(n) * {"MS": 1, "S": 1000, "M": 60000, "H": 3600000, "D": 86400000}[u]
    return ms


STD_FB = {"TON", "TOF", "CTU", "R_TRIG", "F_TRIG"}


class Parser:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self, o=0):
        return self.t[self.i + o]

    def nxt(self):
        x = self.t[self.i]
        self.i += 1
        return x

    def want(self, v):
        k, val, ln, col = self.nxt()
        if val.upper() != v:
            raise STError(f"expected {v}, found {val or 'end of file'}", ln, col)
        return ln

    def is_(self, v):
        return self.peek()[1].upper() == v

    def units(self):
        pous = {}
        while self.peek()[0] != "eof":
            k, v, ln, col = self.nxt()
            if v not in ("PROGRAM", "FUNCTION_BLOCK"):
                raise STError(f"expected PROGRAM or FUNCTION_BLOCK, found {v}", ln, col)
            name = self.nxt()[1]
            decls = []
            while self.peek()[1] in ("VAR", "VAR_INPUT", "VAR_OUTPUT"):
                sect = self.nxt()[1]
                while not self.is_("END_VAR"):
                    decls.append((sect,) + self.decl())
                self.want("END_VAR")
            body = self.stmts({"END_" + v})
            self.want("END_" + v)
            pous[name.upper()] = {"kind": v, "name": name, "decls": decls, "body": body}
        return pous

    def decl(self):
        k, name, ln, col = self.nxt()
        at = None
        if self.is_("AT"):
            self.nxt()
            at = self.nxt()[1].upper()
        self.want(":")
        typ = self.typ()
        init = None
        if self.is_(":="):
            self.nxt()
            init = self.expr()
        self.want(";")
        return name.upper(), at, typ, init, ln

    def typ(self):
        if self.is_("ARRAY"):
            self.nxt()
            self.want("[")
            lo = int(self.nxt()[1])
            self.want("..")
            hi = int(self.nxt()[1])
            self.want("]")
            self.want("OF")
            return ("ARRAY", lo, hi, self.nxt()[1].upper())
        return self.nxt()[1].upper()

    def stmts(self, ends):
        out = []
        while self.peek()[1].upper() not in ends and self.peek()[0] != "eof":
            out.append(self.stmt())
        return out

    def stmt(self):
        k, v, ln, col = self.peek()
        if v == "IF":
            self.nxt()
            arms = [(self.expr(), None)]
            self.want("THEN")
            arms[-1] = (arms[-1][0], self.stmts({"ELSIF", "ELSE", "END_IF"}))
            els = []
            while self.is_("ELSIF"):
                self.nxt()
                c = self.expr()
                self.want("THEN")
                arms.append((c, self.stmts({"ELSIF", "ELSE", "END_IF"})))
            if self.is_("ELSE"):
                self.nxt()
                els = self.stmts({"END_IF"})
            self.want("END_IF")
            self.want(";")
            return ("if", ln, arms, els)
        if v == "CASE":
            self.nxt()
            sel = self.expr()
            self.want("OF")
            arms, els = [], []
            while not self.is_("END_CASE") and not self.is_("ELSE"):
                labels = [int(self.nxt()[1])]
                while self.is_(","):
                    self.nxt()
                    labels.append(int(self.nxt()[1]))
                self.want(":")
                body = []
                while not self.is_("END_CASE") and not self.is_("ELSE") and not (self.peek()[0] == "num" and self.peek(1)[1] in (":", ",")):
                    body.append(self.stmt())
                arms.append((labels, body))
            if self.is_("ELSE"):
                self.nxt()
                els = self.stmts({"END_CASE"})
            self.want("END_CASE")
            self.want(";")
            return ("case", ln, sel, arms, els)
        if v == "FOR":
            self.nxt()
            var = self.nxt()[1].upper()
            self.want(":=")
            a = self.expr()
            self.want("TO")
            b = self.expr()
            step = ("lit", 1)
            if self.is_("BY"):
                self.nxt()
                step = self.expr()
            self.want("DO")
            body = self.stmts({"END_FOR"})
            self.want("END_FOR")
            self.want(";")
            return ("for", ln, var, a, b, step, body)
        if v == "WHILE":
            self.nxt()
            c = self.expr()
            self.want("DO")
            body = self.stmts({"END_WHILE"})
            self.want("END_WHILE")
            self.want(";")
            return ("while", ln, c, body)
        # assignment or FB call
        target = self.lvalue()
        if self.is_("("):
            self.nxt()
            args = []
            while not self.is_(")"):
                pn = self.nxt()[1].upper()
                self.want(":=")
                args.append((pn, self.expr()))
                if self.is_(","):
                    self.nxt()
            self.want(")")
            self.want(";")
            return ("call", ln, target, args)
        k2, v2, l2, c2 = self.peek()
        if v2 != ":=":
            raise STError(f"expected :=, found {v2 or 'end of file'}", l2, c2)
        self.nxt()
        e = self.expr()
        k3, v3, l3, c3 = self.peek()
        if v3 != ";":
            raise STError(f"expected ;, found {v3 or 'end of file'}", l3, c3)
        self.nxt()
        return ("assign", ln, target, e)

    def lvalue(self):
        k, v, ln, col = self.nxt()
        if k == "addr":
            return ("addr", v.upper())
        if k != "id":
            raise STError(f"unexpected {v}", ln, col)
        node = ("var", v.upper(), ln, col)
        while self.is_(".") or self.is_("["):
            if self.is_("."):
                self.nxt()
                node = ("field", node, self.nxt()[1].upper())
            else:
                self.nxt()
                ix = self.expr()
                self.want("]")
                node = ("index", node, ix)
        return node

    LEVELS = [("OR",), ("XOR",), ("AND",), ("=", "<>"), ("<", ">", "<=", ">="), ("+", "-"), ("*", "/", "MOD")]

    def expr(self, lvl=0):
        if lvl == len(self.LEVELS):
            return self.unary()
        left = self.expr(lvl + 1)
        while self.peek()[1].upper() in self.LEVELS[lvl]:
            op = self.nxt()[1].upper()
            left = ("bin", op, left, self.expr(lvl + 1))
        return left

    def unary(self):
        if self.is_("NOT"):
            self.nxt()
            return ("not", self.unary())
        if self.is_("-"):
            self.nxt()
            return ("neg", self.unary())
        k, v, ln, col = self.peek()
        if v == "(":
            self.nxt()
            e = self.expr()
            self.want(")")
            return e
        if k == "num":
            self.nxt()
            return ("lit", int(v))
        if k == "time":
            self.nxt()
            return ("lit", time_ms(v))
        if v in ("TRUE", "FALSE"):
            self.nxt()
            return ("lit", v == "TRUE")
        if k in ("id", "addr"):
            return self.lvalue()
        self.nxt()
        raise STError(f"unexpected {v or 'end of file'}", ln, col)


def parse(src):
    return Parser(lex(src)).units()


def wrap(v, typ):
    if typ == "INT":
        return (v + 32768) % 65536 - 32768
    if typ == "DINT":
        return (v + 2**31) % 2**32 - 2**31
    return v


class Fault(Exception):
    pass


class Inst:
    """an FB or program instance"""

    def __init__(self, pous, name):
        self.pou = pous[name] if name not in STD_FB else None
        self.std = name if name in STD_FB else None
        self.vars, self.types, self.at = {}, {}, {}
        if self.std:
            for f in {"TON": ["IN", "PT", "Q", "ET"], "TOF": ["IN", "PT", "Q", "ET"], "CTU": ["CU", "R", "PV", "Q", "CV"],
                      "R_TRIG": ["CLK", "Q"], "F_TRIG": ["CLK", "Q"]}[name]:
                self.vars[f] = 0 if f in ("PT", "ET", "PV", "CV") else False
            self.m, self.start = False, None
            return
        for sect, vn, at, typ, init, ln in self.pou["decls"]:
            self.types[vn] = typ
            if at:
                self.at[vn] = at
            if isinstance(typ, tuple):
                self.vars[vn] = {i: (False if typ[3] == "BOOL" else 0) for i in range(typ[1], typ[2] + 1)}
            elif typ in ("BOOL",):
                self.vars[vn] = False
            elif typ in ("INT", "DINT", "TIME"):
                self.vars[vn] = 0
            else:
                self.vars[vn] = Inst(pous, typ)
            if init is not None:
                self.vars[vn] = Machine.const(init)


class Machine:
    def __init__(self, pous, programs, budgets=None):
        """programs: list of (task_name, interval_ms, priority, program_name)"""
        self.pous = pous
        self.inputs, self.outputs = {}, {}
        self.progs = [(tn, iv, pr, Inst(pous, pn), pn) for tn, iv, pr, pn in programs]
        self.budgets = budgets or {}
        self.fault = None
        self.work = 0
        self.max_work = {}
        self.writes = {}  # (scope, var) -> (tick, line)
        self.tick = 0

    @staticmethod
    def const(e):
        if e[0] == "lit":
            return e[1]
        if e[0] == "neg":
            return -Machine.const(e[1])
        raise ValueError("non-constant initialiser")

    # --- addresses
    def read_addr(self, a):
        if a.startswith("%I"):
            return self.in_image.get(a, 0 if "W" in a[:3] else False)
        return self.outputs.get(a, 0 if "W" in a[:3] else False)

    def count(self, n=1):
        self.work += n
        if self.budget is not None and self.work > self.budget:
            raise Fault()

    def ev(self, e, inst):
        t = e[0]
        if t == "lit":
            return e[1]
        if t == "addr":
            return self.read_addr(e[1])
        if t == "var":
            vn = e[1]
            if vn in inst.at:
                return self.read_addr(inst.at[vn])
            return inst.vars[vn]
        if t == "field":
            return self.ev(e[1], inst).vars[e[2]]
        if t == "index":
            return self.ev(e[1], inst)[self.ev(e[2], inst)]
        if t == "not":
            v = self.ev(e[1], inst)
            return (not v) if isinstance(v, bool) else ~v
        if t == "neg":
            return -self.ev(e[1], inst)
        op, a, b = e[1], self.ev(e[2], inst), None
        if op == "AND" and isinstance(a, bool):
            b = self.ev(e[3], inst)
            return a and b
        b = self.ev(e[3], inst)
        if op == "AND":
            return a & b
        if op == "OR":
            return (a or b) if isinstance(a, bool) else a | b
        if op == "XOR":
            return (a != b) if isinstance(a, bool) else a ^ b
        if op == "=":
            return a == b
        if op == "<>":
            return a != b
        if op == "<":
            return a < b
        if op == ">":
            return a > b
        if op == "<=":
            return a <= b
        if op == ">=":
            return a >= b
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            q = abs(a) // abs(b)
            return q if (a >= 0) == (b >= 0) else -q
        if op == "MOD":
            return a - b * (int(a / b))
        raise ValueError(op)

    def store(self, target, v, inst, ln, scope):
        if target[0] == "addr":
            self.outputs[target[1]] = v
            self.writes[target[1]] = (self.tick, ln, scope)
            return
        if target[0] == "var":
            vn = target[1]
            typ = inst.types.get(vn)
            if vn in inst.at:
                self.outputs[inst.at[vn]] = v
                self.writes[inst.at[vn]] = (self.tick, ln, scope)
                return
            inst.vars[vn] = wrap(v, typ)
            self.writes[(scope, vn)] = (self.tick, ln, scope)
            return
        if target[0] == "index":
            arr = self.ev(target[1], inst)
            base = target[1]
            typ = inst.types.get(base[1]) if base[0] == "var" else None
            arr[self.ev(target[2], inst)] = wrap(v, typ[3] if isinstance(typ, tuple) else None)
            return
        if target[0] == "field":
            self.ev(target[1], inst).vars[target[2]] = v
            return
        raise ValueError(target)

    def run_stmts(self, ss, inst, scope):
        for s in ss:
            self.count()
            k = s[0]
            if k == "assign":
                self.store(s[2], self.ev(s[3], inst), inst, s[1], scope)
            elif k == "call":
                fb = self.ev(s[2], inst)
                for pn, pe in s[3]:
                    fb.vars[pn] = self.ev(pe, inst)
                self.call(fb, scope + "." + s[2][1])
            elif k == "if":
                done = False
                for c, body in s[2]:
                    if self.ev(c, inst):
                        self.run_stmts(body, inst, scope)
                        done = True
                        break
                if not done:
                    self.run_stmts(s[3], inst, scope)
            elif k == "case":
                v = self.ev(s[2], inst)
                for labels, body in s[3]:
                    if v in labels:
                        self.run_stmts(body, inst, scope)
                        break
                else:
                    self.run_stmts(s[4], inst, scope)
            elif k == "for":
                var = s[2]
                a, b, st = self.ev(s[3], inst), self.ev(s[4], inst), self.ev(s[5], inst)
                inst.vars[var] = a
                while (inst.vars[var] <= b) if st > 0 else (inst.vars[var] >= b):
                    self.count()
                    self.run_stmts(s[6], inst, scope)
                    inst.vars[var] = wrap(inst.vars[var] + st, inst.types.get(var))
            elif k == "while":
                while self.ev(s[2], inst):
                    self.count()
                    self.run_stmts(s[3], inst, scope)

    def call(self, fb, scope):
        self.count()
        now = self.now
        v = fb.vars
        if fb.std == "TON":
            if v["IN"]:
                if fb.start is None:
                    fb.start = now
                v["ET"] = min(now - fb.start, v["PT"])
                v["Q"] = v["ET"] >= v["PT"]
            else:
                fb.start, v["ET"], v["Q"] = None, 0, False
        elif fb.std == "TOF":
            if v["IN"]:
                fb.start, v["ET"], v["Q"] = None, 0, True
            else:
                if fb.m:
                    fb.start = now
                if fb.start is None:
                    v["Q"], v["ET"] = False, 0
                else:
                    v["ET"] = min(now - fb.start, v["PT"])
                    v["Q"] = v["ET"] < v["PT"]
            fb.m = v["IN"]
        elif fb.std == "CTU":
            if v["R"]:
                v["CV"] = 0
            elif v["CU"] and not fb.m and v["CV"] < 32767:
                v["CV"] += 1
            fb.m = v["CU"]
            v["Q"] = v["CV"] >= v["PV"]
        elif fb.std == "R_TRIG":
            v["Q"] = v["CLK"] and not fb.m
            fb.m = v["CLK"]
        elif fb.std == "F_TRIG":
            v["Q"] = (not v["CLK"]) and fb.m
            fb.m = v["CLK"]
        else:
            self.run_stmts(fb.pou["body"], fb, scope)

    def step(self, sets):
        """run one tick; sets: dict addr -> value applied before the input image"""
        if self.fault:
            return
        self.inputs.update(sets)
        self.in_image = dict(self.inputs)
        t = self.tick * 10
        self.now = t
        for tn, iv, pr, inst, pn in sorted(self.progs, key=lambda x: x[2]):
            if t % iv:
                continue
            self.work = 0
            self.budget = self.budgets.get(tn)
            try:
                self.run_stmts(inst.pou["body"], inst, pn)
            except Fault:
                self.fault = (tn, self.tick)
                for a in list(self.outputs):
                    self.outputs[a] = 0 if "W" in a[:3] else False
                return
            self.max_work[tn] = max(self.max_work.get(tn, 0), self.work)


def run_timeline(pous, programs, timeline, until_ms, budgets=None, on_tick=None):
    """timeline: list of (t_ms, addr, value). Returns (trace of output changes, machine, outputs per tick callback)."""
    m = Machine(pous, programs, budgets)
    ev = {}
    for t, a, v in timeline:
        ev.setdefault(t, {})[a] = bool(v) if a[2] == "X" else int(v)
    prev = {}
    trace = []
    for k in range(until_ms // 10 + 1):
        m.tick = k
        m.step(ev.get(k * 10, {}))
        for a in sorted(set(m.outputs) | set(prev)):
            nv = m.outputs.get(a, False)
            if prev.get(a, False if "X" in a else 0) != nv:
                trace.append((k, a, nv))
        prev = dict(m.outputs)
        if on_tick:
            on_tick(k, m)
        if m.fault and m.fault[1] == k:
            trace.append((k, "FAULT", m.fault[0]))
    return trace, m
