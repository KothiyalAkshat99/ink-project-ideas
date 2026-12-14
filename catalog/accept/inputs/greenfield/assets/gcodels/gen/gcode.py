"""Reference checker for the gcodels fixtures (truth only; stdlib). Implements samples/docs/diagnostics.txt.

A diagnostic is (line, start, end, code) with 0-based line and columns counted in UTF-16 code units (LSP default) or
UTF-8 bytes; internally columns are Python string indices and converted at the end.
"""
import re

LETTERS = set("ABCDFGHIJKLMNPQRSTXYZ")
NUM = r"[-+]?(?:\d+\.?\d*|\.\d+)"


def u16(line, i):
    return len(line[:i].encode("utf-16-le")) // 2


def u8(line, i):
    return len(line[:i].encode("utf-8"))


class Rules:
    """machine limits: from a v1 .limits file (key=value) or a .rules file"""

    def __init__(self):
        self.name = None
        self.units = "mm"
        self.travel = {}
        self.spindle = []  # (max, tool_lo, tool_hi) ; tool range None = always
        self.feed = None
        self.tools = None
        self.forbid = []  # (gcode, unless or None)


def parse_limits_v1(text):
    r = Rules()
    for ln in text.splitlines():
        ln = ln.split("#", 1)[0].strip()
        if not ln:
            continue
        k, v = [x.strip() for x in ln.split("=", 1)]
        if k == "machine":
            r.name = v
        elif k == "units":
            r.units = v
        elif k in ("x_min", "x_max", "y_min", "y_max", "z_min", "z_max"):
            ax = k[0].upper()
            lo, hi = r.travel.get(ax, (None, None))
            r.travel[ax] = (float(v), hi) if k.endswith("min") else (lo, float(v))
        elif k == "spindle_max":
            r.spindle.append((float(v), None, None))
        elif k == "feed_max":
            r.feed = float(v)
        elif k == "tools":
            a, b = v.split("..")
            r.tools = (int(a), int(b))
    return r


class RuleError(Exception):
    def __init__(self, line, col, msg):
        self.line, self.col, self.msg = line, col, msg


RTOK = re.compile(r"\s*(?:(?P<num>[-+]?\d+(?:\.\d+)?(?![\d.]))|(?P<dots>\.\.)|(?P<str>\"[^\"\n]*\"?)|(?P<word>[A-Za-z_][A-Za-z0-9_\-]*)|(?P<bad>\S))")


def rule_tokens(line):
    out, i = [], 0
    while i < len(line):
        if line[i] == "#":
            break
        m = RTOK.match(line, i)
        if not m or m.end() == i:
            break
        k = m.lastgroup
        if k is None:
            break
        out.append((k, m.group(k), m.start(k)))
        i = m.end()
        if line[i:].strip().startswith("#") or not line[i:].strip():
            break
    return out


def parse_rules(text, loader=None):
    """the .rules language of s6 (+ extends in s10). Raises RuleError(line0, col0) at the first error."""
    r = Rules()
    for li, line in enumerate(text.split("\n")):
        t = rule_tokens(line)
        if not t:
            continue

        def need(i, kind, what):
            if i >= len(t):
                raise RuleError(li, len(line.rstrip()), f"expected {what}")
            if t[i][0] != kind or (kind == "word" and what.startswith("'") and t[i][1] != what.strip("'")):
                raise RuleError(li, t[i][2], f"expected {what}")
            return t[i][1]

        kw = t[0][1]
        if t[0][0] != "word":
            raise RuleError(li, t[0][2], "expected a keyword")
        if kw == "machine":
            r.name = need(1, "word", "machine name")
        elif kw == "units":
            u = need(1, "word", "mm or inch")
            if u not in ("mm", "inch"):
                raise RuleError(li, t[1][2], "expected mm or inch")
            r.units = u
        elif kw == "travel":
            ax = need(1, "word", "axis")
            if ax not in ("X", "Y", "Z", "A", "B"):
                raise RuleError(li, t[1][2], "unknown axis")
            lo = float(need(2, "num", "number"))
            need(3, "dots", "'..'")
            hi = float(need(4, "num", "number"))
            r.travel[ax] = (lo, hi)
        elif kw == "spindle":
            need(1, "word", "'max'")
            mx = float(need(2, "num", "number"))
            if len(t) > 3:
                need(3, "word", "'when'")
                need(4, "word", "'tool'")
                need(5, "word", "'in'")
                a = int(float(need(6, "num", "number")))
                need(7, "dots", "'..'")
                b = int(float(need(8, "num", "number")))
                r.spindle.append((mx, a, b))
            else:
                r.spindle.append((mx, None, None))
        elif kw == "feed":
            need(1, "word", "'max'")
            r.feed = float(need(2, "num", "number"))
        elif kw == "tools":
            a = int(float(need(1, "num", "number")))
            need(2, "dots", "'..'")
            r.tools = (a, int(float(need(3, "num", "number"))))
        elif kw == "forbid":
            g = need(1, "word", "G code")
            if not re.fullmatch(r"G\d+", g):
                raise RuleError(li, t[1][2], "expected a G code")
            unless = None
            if len(t) > 2:
                need(2, "word", "'unless'")
                unless = need(3, "word", "G code")
                if not re.fullmatch(r"G\d+", unless):
                    raise RuleError(li, t[3][2], "expected a G code")
            r.forbid.append((g, unless))
        elif kw == "extends":
            s = need(1, "str", "a quoted file name")
            if not s.endswith('"') or len(s) < 2:
                raise RuleError(li, t[1][2], "unterminated string")
            base = loader(s.strip('"'))
            for k in ("units", "feed", "tools", "name"):
                if getattr(base, k) is not None and k != "name":
                    setattr(r, k, getattr(base, k))
            r.travel.update(base.travel)
            r.spindle += base.spindle
            r.forbid += base.forbid
        else:
            raise RuleError(li, t[0][2], f"unknown keyword {kw}")
        # trailing junk
    return r


# ----------------------------------------------------------------------------------------------- programs
WORD = re.compile(r"([A-Za-z])\s*(" + NUM + r"|#\d+|\[)")
COMMENT = re.compile(r"\([^()\n]*\)")


def strip_comments(line):
    """returns (code with comments blanked, unterminated_comment_index or None)"""
    out = list(line)
    i = 0
    unterminated = None
    while i < len(line):
        if line[i] == "(":
            j = line.find(")", i)
            if j < 0:
                unterminated = i
                for k in range(i, len(line)):
                    out[k] = " "
                break
            for k in range(i, j + 1):
                out[k] = " "
            i = j + 1
        else:
            i += 1
    return "".join(out), unterminated


def bracket_error(code, start, end):
    """index of the first unmatched bracket in code[start:end] or None"""
    depth, opens = 0, []
    for i in range(start, end):
        c = code[i]
        if c == "[":
            opens.append(i)
        elif c == "]":
            if not opens:
                return i
            opens.pop()
    return opens[0] if opens else None


def machine_of(lines):
    for ln in lines[:12]:
        m = re.search(r"\((?:MAQUINA|MÁQUINA|MACHINE)\s*:\s*([A-Z0-9\-]+)\s*\)", ln, re.I)
        if m:
            return m.group(1).upper()
    return None


def check(text, rules_by_machine, defined_programs, w301=True, enc="utf-16"):
    """diagnostics of one file: list of (line, start, end, code)"""
    lines = re.split(r"\r\n|\r|\n", text)
    out = []
    conv = u16 if enc == "utf-16" else u8

    def add(li, a, b, code):
        ln = lines[li]
        out.append((li, conv(ln, a), conv(ln, b), code))

    mach = machine_of(lines)
    rules = rules_by_machine.get(mach) if mach else None
    units = "inch" if rules and rules.units == "inch" else "mm"
    absolute = True
    tool = None
    # per program (O block) structures
    labels, gotos, stack = set(), [], []

    def close_program():
        for li, a, b, n in gotos:
            if n not in labels:
                add(li, a, b, "E004")
        for li, a, b, n in stack:
            add(li, a, b, "E003")

    for li, raw in enumerate(lines):
        line = raw.rstrip("\r")
        code, unterminated = strip_comments(line)
        if unterminated is not None:
            add(li, unterminated, len(line), "E006")
        s = code.strip()
        if not s or s == "%":
            continue
        m = re.match(r"\s*O(\d{4})\b", code)
        if m:
            close_program()
            labels, gotos, stack = set(), [], []
            continue
        pos = 0
        m = re.match(r"\s*N(\d+)\s*", code)
        if m:
            labels.add(int(m.group(1)))
            pos = m.end()
        rest = code[pos:]
        # macro statements
        be = bracket_error(code, pos, len(code))
        if be is not None:
            add(li, be, be + 1, "E002")
            continue
        m = re.match(r"\s*WHILE\s*\[.*\]\s*DO\s*(\d)\s*$", rest)
        if m:
            st = rest.rindex("DO")
            stack.append((li, pos + st, pos + m.end(1), int(m.group(1))))
            continue
        m = re.match(r"\s*END\s*(\d)\s*$", rest)
        if m:
            n = int(m.group(1))
            if stack and stack[-1][3] == n:
                stack.pop()
            else:
                st = rest.index("END")
                add(li, pos + st, pos + m.end(1), "E003")
            continue
        m = re.match(r"\s*(?:IF\s*\[.*\]\s*)?GOTO\s*(\d+)\s*$", rest)
        if m:
            st = rest.rindex("GOTO")
            gotos.append((li, pos + st, pos + m.end(1), int(m.group(1))))
            continue
        m = re.match(r"\s*(?:IF\s*\[.*\]\s*THEN\s*)?#(\d+)\s*=", rest)
        if m:
            v = int(m.group(1))
            if w301 and 500 <= v <= 999:
                a = pos + rest.index("#" + m.group(1))
                add(li, a, a + 1 + len(m.group(1)), "W301")
            continue
        # word block
        words = []
        i = pos
        while i < len(code):
            c = code[i]
            if c.isspace():
                i += 1
                continue
            mw = WORD.match(code, i)
            if not mw:
                add(li, i, i + 1, "E001")
                break
            letter = mw.group(1).upper()
            if letter not in LETTERS:
                add(li, i, i + 1, "E001")
                break
            if mw.group(2) == "[":
                j = i + 1
                d = 0
                while j < len(code):
                    if code[j] == "[":
                        d += 1
                    elif code[j] == "]":
                        if d == 0:
                            break
                        d -= 1
                    j += 1
                end = j + 1
                words.append((letter, None, i, end))
                i = end
                continue
            val = mw.group(2)
            words.append((letter, val, i, mw.end()))
            i = mw.end()
        gset = {f"G{int(float(v))}" for l_, v, a, b in words if l_ == "G" and v and not v.startswith("#")}
        if "G20" in gset:
            units = "inch"
        if "G21" in gset:
            units = "mm"
        if "G90" in gset:
            absolute = True
        if "G91" in gset:
            absolute = False
        for l_, v, a, b in words:
            if l_ == "T" and v and not v.startswith("#"):
                tool = int(float(v))
                if rules and rules.tools and not (rules.tools[0] <= tool <= rules.tools[1]):
                    add(li, a, b, "W104")
        # subprogram references
        ms = [w for w in words if w[0] == "M" and w[1] and not w[1].startswith("#") and int(float(w[1])) == 98]
        gs = [w for w in words if w[0] == "G" and w[1] and not w[1].startswith("#") and int(float(w[1])) == 65]
        if ms or gs:
            for l_, v, a, b in words:
                if l_ == "P" and v and not v.startswith("#"):
                    if int(float(v)) not in defined_programs:
                        add(li, a, b, "E005")
        if not rules:
            continue
        scale = 25.4 if units == "inch" else 1.0
        for l_, v, a, b in words:
            if v is None or v.startswith("#"):
                continue
            x = float(v)
            if l_ in rules.travel and absolute:
                lo, hi = rules.travel[l_]
                if not (lo - 1e-9 <= x * scale <= hi + 1e-9):
                    add(li, a, b, "W101")
            elif l_ == "S":
                for mx, ta, tb in rules.spindle:
                    if ta is None or (tool is not None and ta <= tool <= tb):
                        if x > mx + 1e-9:
                            add(li, a, b, "W102")
                            break
            elif l_ == "F" and rules.feed is not None and x * scale > rules.feed + 1e-9:
                add(li, a, b, "W103")
        for g, unless in rules.forbid:
            if g in gset and (unless is None or unless not in gset):
                w = [x for x in words if x[0] == "G" and x[1] and f"G{int(float(x[1]))}" == g][0]
                add(li, w[2], w[3], "W105")
    close_program()
    return sorted(out)


def programs_in(text):
    return {int(m.group(1)) for m in re.finditer(r"(?m)^\s*O(\d{4})\b", text)}


def first_assignments(files):
    """files: {relpath: text} -> {var: (relpath, line, start_idx, end_idx)}"""
    out = {}
    for rel in sorted(files):
        for li, line in enumerate(re.split(r"\r\n|\r|\n", files[rel])):
            code, _ = strip_comments(line)
            for m in re.finditer(r"#(\d+)\s*=", code):
                v = int(m.group(1))
                if v not in out:
                    out[v] = (rel, li, m.start(), m.start() + 1 + len(m.group(1)))
    return out


def program_defs(files):
    out = {}
    for rel in sorted(files):
        for li, line in enumerate(re.split(r"\r\n|\r|\n", files[rel])):
            m = re.match(r"\s*O(\d{4})\b", line)
            if m and int(m.group(1)) not in out:
                out[int(m.group(1))] = (rel, li, m.start(), m.end())
    return out
