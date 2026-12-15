#!/usr/bin/env python3
"""QA-side reference checker for Fitch-style natural-deduction proofs in the course's plain-text notation
(forall x: Calgary rule names, CC BY 4.0 textbook; our own implementation). Stdlib only.

Used by gen/fitchgen.py to compute truth. Never shipped to the persona's folder.

Proof file format (the course notation sheet, logic/notation.txt):
  optional header lines (Problem ..., Premises: ..., Conclusion: ..., Name: ...)
  proof lines:  <n> <bars> <formula><2+ spaces or tab><justification>
  bar lines:    <bars>---   (the Fitch bar under premises / under an assumption)
The depth of a line = number of '|' before the formula minus 1.
"""
import re

# ------------------------------------------------------------------ symbols
ASCII_MAP = [  # longest first; applied to formula text only
    ("<->", "↔"), ("<=>", "↔"), ("->", "→"), ("=>", "→"), (">", "→"),
    ("\\/", "∨"), ("/\\", "∧"), ("&", "∧"), ("^", "∧"), ("~", "¬"), ("-", "¬"),
    ("_|_", "⊥"), ("#", "⊥"),
]
RULE_ALIASES = {
    "R": "R", "REIT": "R",
    "∧I": "∧I", "∧E": "∧E", "∨I": "∨I", "∨E": "∨E", "→I": "→I", "→E": "→E", "↔I": "↔I", "↔E": "↔E",
    "¬I": "¬I", "¬E": "¬E", "X": "X", "IP": "IP",
    "DS": "DS", "MT": "MT", "DNE": "DNE", "LEM": "LEM", "DEM": "DeM",
    "∀E": "∀E", "∀I": "∀I", "∃E": "∃E", "∃I": "∃I", "=I": "=I", "=E": "=E",
    "PR": "PR", "AS": "AS", "MP": "→E",
}
RULE_ASCII = [("&", "∧"), ("^", "∧"), ("<->", "↔"), ("->", "→"), (">", "→"), ("~", "¬"), ("-", "¬"),
              ("V", "∨"), ("\\/", "∨"), ("A", "∀"), ("E", "∃")]
BASIC = ["R", "∧I", "∧E", "∨I", "∨E", "→I", "→E", "↔I", "↔E", "¬I", "¬E", "X", "IP"]
DERIVED = ["DS", "MT", "DNE", "LEM", "DeM"]
FOL = ["∀E", "∀I", "∃E", "∃I", "=I", "=E"]


def decode(raw: bytes) -> str:
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    try:
        t = raw.decode("utf-8")
    except UnicodeDecodeError:
        t = raw.decode("cp1252")
    return t.replace("\r\n", "\n").replace("\r", "\n")


class ParseError(Exception):
    def __init__(self, line, msg):
        super().__init__(msg)
        self.line, self.msg = line, msg


# ------------------------------------------------------------------ formulas
# AST: ("atom", P, (terms...)) | ("eq", t1, t2) | ("bot",) | ("not", f) | (op, f, g) op in and/or/imp/iff
#      | ("all", v, f) | ("ex", v, f)
BIN = {"∧": "and", "∨": "or", "→": "imp", "↔": "iff"}
BINSYM = {v: k for k, v in BIN.items()}


def normalise_formula_text(s: str) -> str:
    s = s.replace("\t", " ")
    for a, u in ASCII_MAP:
        if a == "-":  # '-' as negation only when not part of '->' (already replaced)
            s = s.replace("-", "¬")
        elif a == ">":
            s = s.replace(">", "→")
        else:
            s = s.replace(a, u)
    # 'v' as disjunction: a lone lowercase v between spaces
    s = re.sub(r"(?<=[\s)])v(?=[\s(¬~])", "∨", s)
    return s


def tokenize(s):
    toks, i = [], 0
    while i < len(s):
        c = s[i]
        if c.isspace():
            i += 1
        elif c in "()¬⊥=∧∨→↔∀∃":
            toks.append(c)
            i += 1
        elif c.isalpha():
            j = i + 1
            while j < len(s) and s[j].isdigit():
                j += 1
            toks.append(s[i:j])
            i = j
        else:
            raise ValueError(f"unexpected character {c!r}")
    return toks


def is_var(t):
    return len(t) >= 1 and t[0] in "stuvwxyz"


def is_name(t):
    return len(t) >= 1 and "a" <= t[0] <= "r"


class P:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self, x=None):
        tok = self.peek()
        if tok is None or (x is not None and tok != x):
            raise ValueError(f"expected {x or 'more'}, got {tok or 'end of formula'}")
        self.i += 1
        return tok

    def formula(self):
        left = self.unary()
        if self.peek() in BIN:
            op = BIN[self.take()]
            right = self.unary()
            if self.peek() in BIN:
                raise ValueError("ambiguous: two connectives without brackets (add brackets)")
            return (op, left, right)
        return left

    def unary(self):
        tok = self.peek()
        if tok == "¬":
            self.take()
            return ("not", self.unary())
        if tok in ("∀", "∃"):
            self.take()
            v = self.take()
            if not is_var(v):
                raise ValueError(f"quantifier needs a variable (s-z), got {v}")
            return ("all" if tok == "∀" else "ex", v, self.unary())
        if tok == "(":
            self.take()
            f = self.formula()
            self.take(")")
            return f
        if tok == "⊥":
            self.take()
            return ("bot",)
        if tok is None:
            raise ValueError("formula ends too early")
        if tok[0].isupper():
            self.take()
            pred = tok
            terms = []
            while self.peek() is not None and self.peek()[0].islower():
                terms.append(self.take())
            return ("atom", pred, tuple(terms))
        if tok[0].islower():
            t1 = self.take()
            self.take("=")
            t2 = self.take()
            return ("eq", t1, t2)
        raise ValueError(f"unexpected {tok}")


def parse_formula(text):
    s = normalise_formula_text(text.strip())
    toks = tokenize(s)
    if not toks:
        raise ValueError("empty formula")
    p = P(toks)
    f = p.formula()
    if p.peek() is not None:
        if p.peek() == ")":
            raise ValueError("unbalanced brackets")
        raise ValueError(f"unexpected {p.peek()} after the formula")
    return f


def show(f, top=True):
    k = f[0]
    if k == "atom":
        return f[1] + "".join(f[2])
    if k == "eq":
        return f"{f[1]} = {f[2]}"
    if k == "bot":
        return "⊥"
    if k == "not":
        return "¬" + show(f[1], False)
    if k in ("all", "ex"):
        return ("∀" if k == "all" else "∃") + f[1] + show(f[2], False)
    s = f"{show(f[1], False)} {BINSYM[k]} {show(f[2], False)}"
    return s if top else f"({s})"


def subst(f, v, t):
    """replace free occurrences of variable v by term t"""
    k = f[0]
    if k == "atom":
        return ("atom", f[1], tuple(t if x == v else x for x in f[2]))
    if k == "eq":
        return ("eq", t if f[1] == v else f[1], t if f[2] == v else f[2])
    if k == "bot":
        return f
    if k == "not":
        return ("not", subst(f[1], v, t))
    if k in ("all", "ex"):
        return f if f[1] == v else (k, f[1], subst(f[2], v, t))
    return (k, subst(f[1], v, t), subst(f[2], v, t))


def names(f):
    k = f[0]
    if k == "atom":
        return {x for x in f[2] if is_name(x)}
    if k == "eq":
        return {x for x in (f[1], f[2]) if is_name(x)}
    if k == "bot":
        return set()
    if k == "not":
        return names(f[1])
    if k in ("all", "ex"):
        return names(f[2])
    return names(f[1]) | names(f[2])


def instance_of(body, v, target):
    """target == body[v:=c] for some name c (or no free v at all) -> c or '' ; None if not"""
    cands = names(target) or {"a"}
    for c in sorted(cands):
        if subst(body, v, c) == target:
            return c
    if subst(body, v, "\0") == target:
        return ""
    return None


def eq_replace_ok(src, dst, a, b):
    """dst is src with some (any subset, possibly all/none) occurrences of name a replaced by b"""
    if src[0] != dst[0]:
        return False
    k = src[0]
    if k == "atom":
        return src[1] == dst[1] and len(src[2]) == len(dst[2]) and all(
            x == y or (x == a and y == b) for x, y in zip(src[2], dst[2]))
    if k == "eq":
        return all(x == y or (x == a and y == b) for x, y in ((src[1], dst[1]), (src[2], dst[2])))
    if k == "bot":
        return True
    if k == "not":
        return eq_replace_ok(src[1], dst[1], a, b)
    if k in ("all", "ex"):
        return src[1] == dst[1] and eq_replace_ok(src[2], dst[2], a, b)
    return eq_replace_ok(src[1], dst[1], a, b) and eq_replace_ok(src[2], dst[2], a, b)


# ------------------------------------------------------------------ proof files
LINE_RE = re.compile(r"^\s*(\d+)[.:]?\s+(.*)$")
BAR_RE = re.compile(r"^\s*((?:\|\s*)+)-{2,}\s*$")


def split_problems(text):
    """A file may hold several proofs, each starting with a 'Problem X' header line."""
    blocks, cur, head = [], [], None
    for i, ln in enumerate(text.split("\n"), 1):
        m = re.match(r"^\s*(?:Problem|Uppgift)\s+([0-9.]+[a-z]?)\b", ln, re.I)
        if m:
            if cur or head:
                blocks.append((head, cur))
            head, cur = m.group(1), []
            continue
        cur.append((i, ln))
    blocks.append((head, cur))
    return [b for b in blocks if b[0] is not None or any(l.strip() for _, l in b[1])]


def parse_proof(numbered_lines):
    """-> dict(lines=[...], header={...}); raises ParseError(line_no_in_file, msg)"""
    header, lines, pending_bar = {}, [], []
    for fno, raw in numbered_lines:
        ln = raw.rstrip()
        if not ln.strip():
            continue
        hm = re.match(r"^\s*(Premises|Premisser|Conclusion|Slutsats|Name|Namn)\s*:\s*(.*)$", ln, re.I)
        if hm:
            header[hm.group(1).lower()[:4]] = hm.group(2).strip()
            continue
        if BAR_RE.match(ln):
            depth = ln.count("|") - 1
            if not lines:
                raise ParseError(fno, "Fitch bar before any line")
            lines[-1]["bar"] = depth
            continue
        m = LINE_RE.match(ln)
        if not m:
            if ln.lstrip().startswith("#"):
                continue
            raise ParseError(fno, "not a proof line (no line number)")
        num, rest = int(m.group(1)), m.group(2)
        rest = rest.replace("\t", "    ")
        bm = re.match(r"^((?:\|\s*)+)(.*)$", rest)
        if not bm:
            raise ParseError(fno, "line has no Fitch bar '|'")
        depth = bm.group(1).count("|") - 1
        body = bm.group(2)
        parts = re.split(r"\s{2,}", body.strip(), maxsplit=1)
        if len(parts) < 2:
            raise ParseError(fno, "no justification (separate it from the formula by two spaces or a tab)")
        ftxt, jtxt = parts[0], parts[1].strip()
        try:
            f = parse_formula(ftxt)
        except ValueError as e:
            raise ParseError(fno, f"formula: {e}")
        rule, cites = parse_just(jtxt, fno)
        lines.append({"n": num, "file_line": fno, "depth": depth, "f": f, "rule": rule, "cites": cites,
                      "bar": None})
    for i, l in enumerate(lines):
        if l["n"] != i + 1:
            raise ParseError(l["file_line"], f"line number {l['n']} out of sequence (expected {i + 1})")
    return {"header": header, "lines": lines}


def parse_just(j, fno):
    j = j.replace("–", "-").replace("—", "-").strip()
    m = re.match(r"^(\S+)\s*(.*)$", j)
    r = m.group(1)
    rest = m.group(2)
    key = r.upper()
    for a, u in RULE_ASCII:
        if key.startswith(a.upper()) and key not in RULE_ALIASES:
            cand = u + key[len(a):]
            if cand in RULE_ALIASES:
                key = cand
                break
    key = key.replace("V", "∨") if key not in RULE_ALIASES and key.replace("V", "∨") in RULE_ALIASES else key
    if key not in RULE_ALIASES:
        raise ParseError(fno, f"unknown rule {r!r}")
    rule = RULE_ALIASES[key]
    cites = []
    for c in [x.strip() for x in re.split(r"[,\s]+", rest) if x.strip()]:
        mm = re.fullmatch(r"(\d+)-(\d+)", c)
        if mm:
            cites.append((int(mm.group(1)), int(mm.group(2))))
        elif c.isdigit():
            cites.append(int(c))
        else:
            raise ParseError(fno, f"bad citation {c!r}")
    return rule, cites


# ------------------------------------------------------------------ structure
def structure(proof):
    """subproofs as (start, end, depth, parent_start or 0); validates assumption placement"""
    lines = proof["lines"]
    subs, stack = [], []  # stack of [start, depth]
    errors = {}
    for l in lines:
        d = l["depth"]
        while stack and (stack[-1][1] > d or (l["rule"] == "AS" and stack[-1][1] >= d)):
            s = stack.pop()
            s.append(l["n"] - 1)
            subs.append(s)
        if l["rule"] == "AS":
            prev = stack[-1][1] if stack else 0
            if d != prev + 1:
                errors.setdefault(l["n"], ("structure", "an assumption must open a new subproof one level deeper"))
            stack.append([l["n"], d, stack[-1][0] if stack else 0])
        else:
            cur = stack[-1][1] if stack else 0
            if d != cur:
                errors.setdefault(l["n"], ("structure", "line depth does not match an open subproof"))
    last = lines[-1]["n"] if lines else 0
    while stack:
        s = stack.pop()
        s.append(last)
        subs.append(s)
    out = [{"start": s[0], "end": s[3], "depth": s[1], "parent": s[2]} for s in subs]
    out.sort(key=lambda s: s["start"])
    return out, errors


def container_chain(subs, n):
    """starts of the subproofs that contain line n (innermost last)"""
    return [s["start"] for s in subs if s["start"] <= n <= s["end"]]


# ------------------------------------------------------------------ checking
def check(proof, allowed=None, problem=None, stop_first=False):
    """-> list of per-line verdicts {n, ok, kind, msg}; plus overall."""
    lines = proof["lines"]
    by = {l["n"]: l for l in lines}
    subs, serr = structure(proof)
    sub_by_start = {s["start"]: s for s in subs}
    verdicts = []
    seen_body = False
    for l in lines:
        n, f, rule, cites = l["n"], l["f"], l["rule"], l["cites"]
        kind, msg = None, None
        if n in serr:
            kind, msg = serr[n]
        elif rule == "PR":
            if l["depth"] != 0 or seen_body:
                kind, msg = "structure", "premises must come first, in the main proof"
            elif problem and problem.get("premises") is not None and show(f) not in problem["premises"]:
                kind, msg = "premise", f"{show(f)} is not a premise of this problem"
        elif rule == "AS":
            seen_body = True
            if cites:
                kind, msg = "citation", "an assumption cites nothing"
        else:
            seen_body = True
            if allowed is not None and rule not in allowed:
                kind, msg = "not-allowed", f"{rule} is not allowed in this problem set"
            else:
                kind, msg = cite_problems(n, cites, by, subs, sub_by_start)
                if kind is None:
                    kind, msg = rule_problems(l, by, sub_by_start, subs)
        verdicts.append({"n": n, "ok": kind is None, "kind": kind, "msg": msg})
        if stop_first and kind:
            break
    return verdicts, subs


def cite_problems(n, cites, by, subs, sub_by_start):
    here = set(container_chain(subs, n))
    for c in cites:
        if isinstance(c, tuple):
            i, j = c
            if i == n or j == n or (i <= n <= j):
                return "citation", f"{i}–{j} includes the line itself"
            if i > n or j > n:
                return "citation", f"{i}–{j} is a later line"
            s = sub_by_start.get(i)
            if not s or s["end"] != j:
                return "citation", f"{i}–{j} is not a whole subproof"
            if s["parent"] and s["parent"] not in here:
                return "citation", f"subproof {i}–{j} is inside a closed subproof"
        else:
            if c == n:
                return "citation", f"line {n} cites itself"
            if c > n:
                return "citation", f"line {c} is a later line"
            if c not in by:
                return "citation", f"line {c} does not exist"
            owners = set(container_chain(subs, c))
            if not owners <= here:
                return "citation", f"line {c} is inside a closed subproof"
    return None, None


def undischarged_names(n, by, subs):
    """names in premises and in assumptions of subproofs still open at line n"""
    out = set()
    here = set(container_chain(subs, n))
    for m, l in by.items():
        if m >= n:
            continue
        if l["rule"] == "PR" or (l["rule"] == "AS" and m in here):
            out |= names(l["f"])
    return out


def rule_problems(l, by, sub_by_start, subs):
    n, f, rule, cites = l["n"], l["f"], l["rule"], l["cites"]
    singles = [by[c]["f"] for c in cites if not isinstance(c, tuple)]
    ranges = [(by[i]["f"], by[j]["f"], i, j) for (i, j) in [c for c in cites if isinstance(c, tuple)]]
    nl, nr = len(singles), len(ranges)

    def need(a, b):
        if (nl, nr) != (a, b):
            return "citation", f"{rule} cites {a} line(s) and {b} subproof(s)"
        return None
    bad = ("rule", None)
    if rule == "R":
        e = need(1, 0)
        if e: return e
        return (None, None) if singles[0] == f else ("rule", "R repeats a line unchanged")
    if rule == "∧I":
        e = need(2, 0)
        if e: return e
        return (None, None) if f[0] == "and" and {f[1], f[2]} <= set(singles) and (
            (singles[0], singles[1]) in ((f[1], f[2]), (f[2], f[1]))) else ("rule", "∧I needs both conjuncts cited")
    if rule == "∧E":
        e = need(1, 0)
        if e: return e
        s = singles[0]
        return (None, None) if s[0] == "and" and f in (s[1], s[2]) else ("rule", "∧E needs a conjunction containing this line")
    if rule == "∨I":
        e = need(1, 0)
        if e: return e
        return (None, None) if f[0] == "or" and singles[0] in (f[1], f[2]) else ("rule", "∨I needs one disjunct cited")
    if rule == "∨E":
        e = need(1, 2)
        if e: return e
        d = singles[0]
        if d[0] != "or":
            return "rule", "∨E needs a disjunction"
        (a1, c1, _, _), (a2, c2, _, _) = ranges
        if c1 == f and c2 == f and {a1, a2} == {d[1], d[2]} and (a1 != a2 or d[1] == d[2]):
            return None, None
        return "rule", "∨E needs one subproof from each disjunct ending in this line"
    if rule == "→I":
        e = need(0, 1)
        if e: return e
        a, c, _, _ = ranges[0]
        return (None, None) if f == ("imp", a, c) else ("rule", "→I gives assumption → last line of the subproof")
    if rule == "→E":
        e = need(2, 0)
        if e: return e
        for x, y in ((singles[0], singles[1]), (singles[1], singles[0])):
            if x == ("imp", y, f):
                return None, None
        return "rule", "→E needs a conditional and its antecedent"
    if rule == "↔I":
        e = need(0, 2)
        if e: return e
        (a1, c1, _, _), (a2, c2, _, _) = ranges
        if f[0] == "iff" and ((a1, c1, a2, c2) == (f[1], f[2], f[2], f[1]) or (a2, c2, a1, c1) == (f[1], f[2], f[2], f[1])):
            return None, None
        return "rule", "↔I needs a subproof each way"
    if rule == "↔E":
        e = need(2, 0)
        if e: return e
        for x, y in ((singles[0], singles[1]), (singles[1], singles[0])):
            if x[0] == "iff" and ((x[1] == y and x[2] == f) or (x[2] == y and x[1] == f)):
                return None, None
        return "rule", "↔E needs a biconditional and one side"
    if rule == "¬I":
        e = need(0, 1)
        if e: return e
        a, c, _, _ = ranges[0]
        return (None, None) if c == ("bot",) and f == ("not", a) else ("rule", "¬I needs a subproof from A ending in ⊥")
    if rule == "¬E":
        e = need(2, 0)
        if e: return e
        x, y = singles
        if f == ("bot",) and (x == ("not", y) or y == ("not", x)):
            return None, None
        return "rule", "¬E needs A and ¬A and gives ⊥"
    if rule == "X":
        e = need(1, 0)
        if e: return e
        return (None, None) if singles[0] == ("bot",) else ("rule", "X needs ⊥")
    if rule == "IP":
        e = need(0, 1)
        if e: return e
        a, c, _, _ = ranges[0]
        return (None, None) if c == ("bot",) and a == ("not", f) else ("rule", "IP needs a subproof from ¬A ending in ⊥")
    if rule == "DS":
        e = need(2, 0)
        if e: return e
        for x, y in ((singles[0], singles[1]), (singles[1], singles[0])):
            if x[0] == "or" and ((y == ("not", x[1]) and f == x[2]) or (y == ("not", x[2]) and f == x[1])):
                return None, None
        return "rule", "DS needs A ∨ B and the negation of one disjunct"
    if rule == "MT":
        e = need(2, 0)
        if e: return e
        for x, y in ((singles[0], singles[1]), (singles[1], singles[0])):
            if x[0] == "imp" and y == ("not", x[2]) and f == ("not", x[1]):
                return None, None
        return "rule", "MT needs A → B and ¬B and gives ¬A"
    if rule == "DNE":
        e = need(1, 0)
        if e: return e
        return (None, None) if singles[0] == ("not", ("not", f)) else ("rule", "DNE needs ¬¬A")
    if rule == "LEM":
        e = need(0, 2)
        if e: return e
        (a1, c1, _, _), (a2, c2, _, _) = ranges
        if c1 == f and c2 == f and (a2 == ("not", a1) or a1 == ("not", a2)):
            return None, None
        return "rule", "LEM needs subproofs from A and from ¬A ending in this line"
    if rule == "DeM":
        e = need(1, 0)
        if e: return e
        s = singles[0]
        pairs = []
        for x, y in ((s, f), (f, s)):
            if x[0] == "not" and x[1][0] in ("or", "and"):
                inner = x[1]
                dual = "and" if inner[0] == "or" else "or"
                pairs.append(y == (dual, ("not", inner[1]), ("not", inner[2])))
        return (None, None) if any(pairs) else ("rule", "DeM swaps ¬(A ∨ B) and ¬A ∧ ¬B (or ¬(A ∧ B) and ¬A ∨ ¬B)")
    if rule == "∀E":
        e = need(1, 0)
        if e: return e
        s = singles[0]
        if s[0] == "all":
            c = instance_of(s[2], s[1], f)
            if c is not None:
                return None, None
        return "rule", "∀E replaces the variable by one name everywhere"
    if rule == "∃I":
        e = need(1, 0)
        if e: return e
        if f[0] == "ex":
            for c in sorted(names(singles[0]) or {"a"}):
                if subst(f[2], f[1], c) == singles[0]:
                    return None, None
        return "rule", "∃I replaces some or all of one name by the variable"
    if rule == "∀I":
        e = need(1, 0)
        if e: return e
        if f[0] == "all":
            src = singles[0]
            for c in sorted(names(src)):
                if subst(f[2], f[1], c) == src:
                    if c in names(f):
                        return "fresh", f"∀I: {c} still occurs in the result"
                    if c in undischarged_names(l["n"], by, subs):
                        return "fresh", f"∀I: {c} occurs in an undischarged assumption"
                    return None, None
        return "rule", "∀I replaces every occurrence of one name by the variable"
    if rule == "∃E":
        e = need(1, 1)
        if e: return e
        s = singles[0]
        a, c_last, i, j = ranges[0]
        if s[0] != "ex" or c_last != f:
            return "rule", "∃E needs ∃xA and a subproof from an instance ending in this line"
        c = instance_of(s[2], s[1], a)
        if c is None or c == "":
            return "rule", "∃E: the assumption is not an instance of the existential"
        if c in names(s) or c in names(f):
            return "fresh", f"∃E: {c} must not occur in the existential or the conclusion"
        if c in undischarged_names(i, by, subs):
            return "fresh", f"∃E: {c} occurs in an undischarged assumption"
        return None, None
    if rule == "=I":
        e = need(0, 0)
        if e: return e
        return (None, None) if f[0] == "eq" and f[1] == f[2] else ("rule", "=I gives c = c")
    if rule == "=E":
        e = need(2, 0)
        if e: return e
        for x, y in ((singles[0], singles[1]), (singles[1], singles[0])):
            if x[0] == "eq":
                a, b = x[1], x[2]
                if eq_replace_ok(y, f, a, b) or eq_replace_ok(y, f, b, a):
                    return None, None
        return "rule", "=E replaces some occurrences of one side of an identity by the other"
    return bad


def verdict(text, problem=None, allowed=None):
    """whole-proof verdict for one proof text: dict(valid, first_bad, kind, lines, subproofs, parse_error)"""
    blocks = split_problems(text)
    lines = blocks[0][1] if len(blocks) == 1 else [x for b in blocks for x in b[1]]
    return verdict_lines(lines, problem, allowed)


def verdict_lines(numbered, problem=None, allowed=None):
    try:
        pr = parse_proof(numbered)
    except ParseError as e:
        return {"valid": False, "parse_error": {"file_line": e.line, "msg": e.msg}, "first_bad": None,
                "kind": "parse", "bad_lines": [], "proof": None}
    hdr = pr["header"]
    prob = dict(problem or {})
    if "premises" not in prob and "prem" in hdr:
        prob["premises"] = [show(parse_formula(x)) for x in split_top(hdr["prem"])]
    if "conclusion" not in prob and "conc" in hdr:
        prob["conclusion"] = show(parse_formula(hdr["conc"]))
    vs, subs = check(pr, allowed, prob)
    bad = [v for v in vs if not v["ok"]]
    end_kind = None
    last = pr["lines"][-1] if pr["lines"] else None
    if last is not None and last["depth"] != 0:
        end_kind = ("open-subproof", "the proof ends inside a subproof")
    elif last is not None and prob.get("conclusion") and show(last["f"]) != prob["conclusion"]:
        end_kind = ("conclusion", f"the last line is not the conclusion {prob['conclusion']}")
    elif last is not None and prob.get("premises") is not None:
        used = [show(l["f"]) for l in pr["lines"] if l["rule"] == "PR"]
        if not set(used) <= set(prob["premises"]):
            pass
    return {"valid": not bad and end_kind is None, "first_bad": bad[0]["n"] if bad else None,
            "kind": bad[0]["kind"] if bad else (end_kind[0] if end_kind else None),
            "msg": bad[0]["msg"] if bad else (end_kind[1] if end_kind else None),
            "bad_lines": [v["n"] for v in bad], "end": end_kind[0] if end_kind else None,
            "subproofs": [(s["start"], s["end"]) for s in subs], "proof": pr, "parse_error": None,
            "verdicts": vs}


def split_top(s):
    """split a premise list at top-level commas"""
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur)
    return [x.strip() for x in out if x.strip()]


def depends(proof, n):
    """premises and assumptions line n rests on (transitively through cited lines; subproof citations discharge
    their assumption)."""
    by = {l["n"]: l for l in proof["lines"]}
    subs, _ = structure(proof)
    here = container_chain(subs, n)
    seen, todo, out = set(), [n], set()
    while todo:
        m = todo.pop()
        if m in seen:
            continue
        seen.add(m)
        l = by[m]
        if l["rule"] in ("PR", "AS"):
            out.add(m)
            continue
        for c in l["cites"]:
            if isinstance(c, tuple):
                i, j = c
                for k in range(i + 1, j + 1):
                    todo.append(k)
            else:
                todo.append(c)
    # assumptions of subproofs that are closed at n are discharged
    open_as = set(here)
    return sorted(x for x in out if by[x]["rule"] == "PR" or x in open_as)
