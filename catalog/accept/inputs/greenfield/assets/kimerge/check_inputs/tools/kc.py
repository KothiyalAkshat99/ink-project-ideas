"""KiCad files as nested lists, their text kept. Standard library only; works for boards, schematics, footprints, symbol libraries."""
import re
import sys

sys.setrecursionlimit(5000)
DEEP = 200


class Bad(Exception):
    pass


class Node:
    """( head ...): items are (blank before, atom text | Node); tail is the blank before the closing bracket"""
    __slots__ = ("items", "tail", "_c")

    def __init__(n, items=None, tail=""):
        n.items, n.tail, n._c = items if items is not None else [], tail, None

    @property
    def head(n):
        a = n.items[0][1] if n.items else ""
        return a if isinstance(a, str) else ""

    def kids(n, head=None):
        return [x for _, x in n.items if isinstance(x, Node) and (head is None or x.head == head)]

    def kid(n, head):
        return next(iter(n.kids(head)), None)

    def atoms(n):
        """the plain values behind the head, quotes off"""
        return [plain(x) for _, x in n.items[1:] if isinstance(x, str)]

    def get(n, head, d=None):
        k = n.kid(head)
        a = k.atoms() if k else []
        return a[0] if a else d

    def text(n):
        return "(" + "".join(w + (x if isinstance(x, str) else x.text()) for w, x in n.items) + n.tail + ")"

    def canon(n):
        """what counts when two are compared: numbers as numbers, quotes off, blanks gone"""
        if n._c is None:
            n._c = tuple(value(x) if isinstance(x, str) else x.canon() for _, x in n.items)
        return n._c


def plain(a):
    if a[:1] == '"':
        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", "r": "\r"}.get(m[1], m[1]), a[1:-1])
    return a


def value(a):
    p = plain(a)
    if a[:1] != '"' and re.fullmatch(r"[-+]?(\d+\.?\d*|\.\d+)", p):
        v = p.lstrip("+")
        neg = v.startswith("-")
        v = v.lstrip("-")
        i, _, f = v.partition(".")
        v = (i.lstrip("0") or "0") + ("." + f.rstrip("0") if f.rstrip("0") else "")
        return "-" + v if neg and v != "0" else v
    return p


TOK = re.compile(r'(\s*)(?:(\()|(\))|("(?:[^"\\]|\\.)*")|([^\s()"]+))', re.S)


def parse(s):
    """(text before, Node, text behind)"""
    i, stack, root, pre = 0, [], None, ""
    n = len(s)
    while True:
        m = TOK.match(s, i)
        if not m:
            break
        w = m[1]
        line = lambda: s.count("\n", 0, m.start(0) + len(w)) + 1
        if root is not None:
            raise Bad(f"line {line()}: something after the end")
        if m[2]:
            if len(stack) >= DEEP:
                raise Bad(f"line {line()}: too deep")
            if not stack:
                pre = w
            stack.append((w, Node()))
        elif m[3]:
            if not stack:
                raise Bad(f"line {line()}: a bracket too many")
            w0, nd = stack.pop()
            nd.tail = w
            if not nd.items or not isinstance(nd.items[0][1], str) or nd.items[0][1][:1] == '"':
                raise Bad(f"line {line()}: a bracket without a word")
            if stack:
                stack[-1][1].items.append((w0, nd))
            else:
                root = nd
        else:
            if not stack:
                raise Bad(f"line {line()}: no bracket")
            stack[-1][1].items.append((w, m[4] or m[5]))
        i = m.end()
    rest = s[i:]
    if rest.strip():
        raise Bad(f"line {s.count(chr(10), 0, i + len(rest) - len(rest.lstrip())) + 1}: a string without an end")
    if root is None:
        raise Bad(f"line {s.count(chr(10)) + 1}: the end is missing" if stack else "empty")
    return pre, root, rest


ONE = {"footprint", "module", "symbol", "segment", "arc", "via", "zone", "wire", "junction", "label"}


def ident(n):
    """tstamp or uuid"""
    k = n.kid("tstamp") or n.kid("uuid")
    a = k.atoms() if k else []
    return a[0].lower() if a else None


if __name__ == "__main__":                        # kc.py same A B: the same things, whatever the blanks
    a, b = (parse(open(p, encoding="utf-8").read())[1].canon() for p in sys.argv[2:4])
    print("same" if a == b else "different")
