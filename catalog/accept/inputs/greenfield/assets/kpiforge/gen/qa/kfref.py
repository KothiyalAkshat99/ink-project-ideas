"""QA reference for the persona's KPI formula language (.kf files). Stdlib only.

File:   kpi <name> ["title"] [unit <unit>] = <expr>      continuation lines start with whitespace; '#' comments.
        (s9) a line 'valid_from YYYY-MM-DD' / 'decided YYYY-MM-DD' directly after a kpi line belongs to it.
Expr:   numbers, counter names (dots and inner hyphens: RRC.ConnEstabAtt.mo-Data), other KPI names,
        sum(FAMILY.*) over the family's subcounters (never .Sum), min(a, b), max(a, b), period_s,
        + - * / and parentheses. '/' gives no value when the bottom is 0 or missing; no value propagates.
"""
import re

TOKEN = re.compile(r"\s*(?:(?P<num>\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)|(?P<name>[A-Za-z_][A-Za-z0-9_.]*(?:-[A-Za-z][A-Za-z0-9_.]*)*\*?)"
                   r"|(?P<op>[-+*/(),]))")


class KfError(Exception):
    pass


def tokenize(s):
    pos, out = 0, []
    s = s.rstrip()
    while pos < len(s):
        m = TOKEN.match(s, pos)
        if not m or m.end() == pos:
            raise KfError("bad character at %d: %r" % (pos, s[pos:pos + 5]))
        pos = m.end()
        if m.group("num"):
            out.append(("num", float(m.group("num"))))
        elif m.group("name"):
            out.append(("name", m.group("name")))
        else:
            out.append(("op", m.group("op")))
    return out


class Parser:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def take(self, v=None):
        tok = self.peek()
        if v is not None and tok[1] != v:
            raise KfError("expected %s got %r" % (v, tok[1]))
        self.i += 1
        return tok

    def expr(self):
        n = self.term()
        while self.peek()[1] in ("+", "-"):
            op = self.take()[1]
            n = (op, n, self.term())
        return n

    def term(self):
        n = self.unary()
        while self.peek()[1] in ("*", "/"):
            op = self.take()[1]
            n = (op, n, self.unary())
        return n

    def unary(self):
        if self.peek()[1] == "-":
            self.take()
            return ("neg", self.unary())
        return self.atom()

    def atom(self):
        k, v = self.take()
        if k == "num":
            return ("num", v)
        if k == "op" and v == "(":
            n = self.expr()
            self.take(")")
            return n
        if k == "name":
            if self.peek()[1] == "(":
                self.take("(")
                args = [self.expr()]
                while self.peek()[1] == ",":
                    self.take(",")
                    args.append(self.expr())
                self.take(")")
                if v == "sum":
                    if len(args) != 1 or args[0][0] != "ref" or not args[0][1].endswith(".*"):
                        raise KfError("sum() takes one FAMILY.*")
                    return ("family", args[0][1][:-2])
                if v in ("min", "max"):
                    return (v, args)
                raise KfError("unknown function " + v)
            return ("ref", v)
        raise KfError("unexpected %r" % v)


def parse_expr(s):
    p = Parser(tokenize(s))
    n = p.expr()
    if p.i != len(p.t):
        raise KfError("trailing tokens")
    return n


HEAD = re.compile(r'^kpi\s+([A-Za-z_][A-Za-z0-9_]*)\s*(?:"([^"]*)")?\s*(?:unit\s+(\S+))?\s*=\s*(.*)$')


def load(path_or_text, text=False):
    """-> dict name -> list of versions {name,title,unit,expr(ast),src,valid_from,decided} (file order)."""
    src = path_or_text if text else open(path_or_text, encoding="utf-8").read()
    kpis = {}
    cur = None
    lines = src.splitlines()
    for raw in lines + [""]:
        line = raw.split("#", 1)[0].rstrip()
        if cur is not None and line[:1] in (" ", "\t") and line.strip() and not line.strip().startswith(("valid_from", "decided")):
            cur["src"] += " " + line.strip()
            continue
        if cur is not None and line.strip().startswith(("valid_from", "decided")):
            k, v = line.split()
            cur[k] = v
            continue
        if cur is not None:
            cur["expr"] = parse_expr(cur["src"])
            kpis.setdefault(cur["name"], []).append(cur)
            cur = None
        if not line.strip():
            continue
        m = HEAD.match(line.strip())
        if not m:
            raise KfError("bad line: " + raw)
        cur = {"name": m.group(1), "title": m.group(2), "unit": m.group(3), "src": m.group(4), "valid_from": None,
               "decided": None}
    return kpis


def refs(node, out=None):
    out = set() if out is None else out
    k = node[0]
    if k == "ref":
        out.add(node[1])
    elif k == "family":
        out.add(node[1] + ".*")
    elif k in ("+", "-", "*", "/"):
        refs(node[1], out)
        refs(node[2], out)
    elif k == "neg":
        refs(node[1], out)
    elif k in ("min", "max"):
        for a in node[1]:
            refs(a, out)
    return out


def family_members(fam, names):
    pre = fam + "."
    return sorted(n for n in names if n.startswith(pre) and "." not in n[len(pre):] and n[len(pre):] != "Sum")


def evaluate(node, agg, kpis, pick=None, _stack=()):
    """agg: dict counter -> aggregated value (None/absent = no value), plus 'period_s'.
    kpis: name -> AST (already resolved for the date). Returns float or None."""
    k = node[0]
    if k == "num":
        return node[1]
    if k == "ref":
        n = node[1]
        if n == "period_s":
            return agg.get("period_s")
        if n in kpis:
            if n in _stack:
                raise KfError("cycle " + n)
            return evaluate(kpis[n], agg, kpis, pick, _stack + (n,))
        return agg.get(n)
    if k == "family":
        mem = family_members(node[1], agg.keys())
        vals = [agg[m] for m in mem if agg.get(m) is not None]
        return float(sum(vals)) if vals else None
    if k == "neg":
        x = evaluate(node[1], agg, kpis, pick, _stack)
        return None if x is None else -x
    if k in ("min", "max"):
        xs = [evaluate(a, agg, kpis, pick, _stack) for a in node[1]]
        if any(x is None for x in xs):
            return None
        return min(xs) if k == "min" else max(xs)
    a = evaluate(node[1], agg, kpis, pick, _stack)
    b = evaluate(node[2], agg, kpis, pick, _stack)
    if a is None or b is None:
        return None
    if k == "+":
        return a + b
    if k == "-":
        return a - b
    if k == "*":
        return a * b
    if k == "/":
        return None if b == 0 else a / b
    raise KfError(k)
