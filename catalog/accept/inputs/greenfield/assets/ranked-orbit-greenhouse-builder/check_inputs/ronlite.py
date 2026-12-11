"""Tiny RON reader for the ringfarm checks (stdlib). Handles what serde's ron writes and the level files use:
named or anonymous structs `Name(a: 1)` / `(a: 1)`, tuples `(1, 2)`, lists `[..]`, maps `{k: v}`, strings, chars,
numbers, true/false, unit enum variants `Hatch`, newtype/struct variants `Place(socket: 0)`, Some(x)/None,
comments (// and /* */) and `#![enable(...)]` headers. Structs come back as dicts with key "__name__" when named."""
import re

_TOK = re.compile(r'\s+|//[^\n]*|/\*.*?\*/|#!\[[^\]]*\]|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])\'|'
                  r'[-+]?(?:\d[\d_]*\.?[\d_]*(?:[eE][-+]?\d+)?|\.\d+|inf|NaN)|[A-Za-z_][A-Za-z0-9_]*|[()\[\]{},:]', re.S)


def _tokens(s):
    pos, out = 0, []
    while pos < len(s):
        m = _TOK.match(s, pos)
        if not m:
            raise ValueError("RON: unexpected %r at %d" % (s[pos:pos + 20], pos))
        t = m.group(0)
        pos = m.end()
        if t.strip() and not t.startswith("//") and not t.startswith("/*") and not t.startswith("#!["):
            out.append(t)
    return out


class _P:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self, k=0):
        return self.t[self.i + k] if self.i + k < len(self.t) else None

    def eat(self, want=None):
        t = self.peek()
        if want is not None and t != want:
            raise ValueError("RON: expected %r got %r" % (want, t))
        self.i += 1
        return t

    def value(self):
        t = self.peek()
        if t is None:
            raise ValueError("RON: unexpected end")
        if t == "(":
            return self.paren(None)
        if t == "[":
            self.eat("[")
            out = []
            while self.peek() != "]":
                out.append(self.value())
                if self.peek() == ",":
                    self.eat(",")
            self.eat("]")
            return out
        if t == "{":
            self.eat("{")
            out = {}
            while self.peek() != "}":
                k = self.value()
                self.eat(":")
                out[k if not isinstance(k, list) else tuple(k)] = self.value()
                if self.peek() == ",":
                    self.eat(",")
            self.eat("}")
            return out
        if t[0] == '"':
            self.eat()
            return bytes(t[1:-1], "utf-8").decode("unicode_escape") if "\\" in t else t[1:-1]
        if t[0] == "'":
            self.eat()
            return t[1:-1]
        if re.match(r"[-+]?(\d|\.\d)", t):
            self.eat()
            t = t.replace("_", "")
            return float(t) if any(c in t for c in ".eE") else int(t)
        if t in ("true", "false"):
            self.eat()
            return t == "true"
        if t == "None":
            self.eat()
            return None
        if re.match(r"[A-Za-z_]", t):
            self.eat()
            if self.peek() == "(":
                if t == "Some":
                    self.eat("(")
                    v = self.value()
                    self.eat(")")
                    return v
                return self.paren(t)
            return t   # unit variant / identifier
        raise ValueError("RON: bad token %r" % t)

    def paren(self, name):
        self.eat("(")
        if self.peek() == ")":
            self.eat(")")
            return {"__name__": name} if name else ()
        named = re.match(r"[A-Za-z_]", self.peek() or "") and self.peek(1) == ":"
        if named:
            out = {"__name__": name} if name else {}
            while self.peek() != ")":
                k = self.eat()
                self.eat(":")
                out[k] = self.value()
                if self.peek() == ",":
                    self.eat(",")
            self.eat(")")
            return out
        items = []
        while self.peek() != ")":
            items.append(self.value())
            if self.peek() == ",":
                self.eat(",")
        self.eat(")")
        if name:   # newtype / tuple variant
            return {"__name__": name, "__items__": items if len(items) != 1 else items[0]}
        return tuple(items)


def loads(s):
    p = _P(_tokens(s))
    v = p.value()
    if p.peek() is not None:
        raise ValueError("RON: trailing %r" % p.peek())
    return v


def load(path):
    with open(path, encoding="utf-8") as f:
        return loads(f.read())


def fields(v):
    """A struct or struct variant's fields as a plain dict (newtype variants unwrapped)."""
    if isinstance(v, dict) and "__items__" in v:
        v = v["__items__"]
    return {k: x for k, x in v.items() if k != "__name__"} if isinstance(v, dict) else v
