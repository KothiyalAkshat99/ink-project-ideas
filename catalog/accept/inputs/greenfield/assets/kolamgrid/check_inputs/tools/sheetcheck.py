"""Looks into a PDF sheet the way docs/DRAW.md asks for it. Standard library only.
  sheetcheck.py FILE     one line: form=ok pages=N a4=yes plain=yes margin=ok footers=ok, then the texts that start with `No.` or `answer`, one per line"""
import re
import sys


def mul(a, b):
    return (a[0] * b[0] + a[1] * b[2], a[0] * b[1] + a[1] * b[3], a[2] * b[0] + a[3] * b[2], a[2] * b[1] + a[3] * b[3], a[4] * b[0] + a[5] * b[2] + b[4], a[4] * b[1] + a[5] * b[3] + b[5])


def tokens(s):
    i = 0
    while i < len(s):
        c = s[i]
        if c.isspace():
            i += 1
        elif c == "(":
            d, j, t = 1, i + 1, ""
            while d:
                if s[j] == "\\":
                    j += 1
                    m = re.match(r"[0-7]{1,3}", s[j:])
                    if m:
                        t += chr(int(m[0], 8))
                        j += len(m[0])
                        continue
                elif s[j] == "(":
                    d += 1
                elif s[j] == ")":
                    d -= 1
                    if not d:
                        break
                t += s[j]
                j += 1
            yield "s", t
            i = j + 1
        elif c in "[]":
            yield "w", c
            i += 1
        elif c == "<":
            j = s.index(">", i)
            while s[j:j + 1] == ">":
                j += 1
            yield "w", s[i:j]
            i = j
        else:
            m = re.match(r"/?[^\s()\[\]<>/]+", s[i:]) or re.match(r".", s[i:])
            yield "w", m[0]
            i += len(m[0])


def page(s, lo, hi):
    """(everything within the margins, [texts])"""
    ctm, stack, st, texts, ok = (1, 0, 0, 1, 0, 0), [], [], [], True
    tm = tl = (1, 0, 0, 1, 0, 0)
    size, lead = 10, 0

    def pt(x, y, m=None):
        nonlocal ok
        m = m or ctm
        X, Y = x * m[0] + y * m[2] + m[4], x * m[1] + y * m[3] + m[5]
        ok &= lo[0] <= X <= hi[0] and lo[1] <= Y <= hi[1]
    for k, v in tokens(s):
        if k == "s" or re.match(r"[-+]?\.?\d|/|\[|\]|<", v):
            st.append((k, v))
            continue
        n = [float(x) for q, x in st if q == "w" and re.fullmatch(r"[-+]?(\d+\.?\d*|\.\d+)", x)]
        if v == "q":
            stack.append(ctm)
        elif v == "Q":
            ctm = stack.pop()
        elif v == "cm":
            ctm = mul(n, ctm)
        elif v in ("m", "l"):
            pt(*n)
        elif v == "c":
            [pt(*n[i:i + 2]) for i in (0, 2, 4)]
        elif v in ("v", "y"):
            [pt(*n[i:i + 2]) for i in (0, 2)]
        elif v == "re":
            pt(n[0], n[1]), pt(n[0] + n[2], n[1] + n[3])
        elif v == "BT":
            tm = tl = (1, 0, 0, 1, 0, 0)
        elif v == "Tf":
            size = n[-1]
        elif v == "TL":
            lead = n[0]
        elif v in ("Td", "TD"):
            tm = tl = mul((1, 0, 0, 1, n[0], n[1]), tl)
            lead = -n[1] if v == "TD" else lead
        elif v == "T*":
            tm = tl = mul((1, 0, 0, 1, 0, -lead), tl)
        elif v == "Tm":
            tm = tl = tuple(n)
        elif v in ("Tj", "TJ", "'", '"'):
            if v in "'\"":
                tm = tl = mul((1, 0, 0, 1, 0, -lead), tl)
            t = "".join(x for q, x in st if q == "s")
            m = mul(tm, ctm)
            pt(0, 0, m)
            pt(.3 * size * len(t), .7 * size, m)
            texts.append(t)
        st = []
    return ok, texts


def main():
    b = open(sys.argv[1], "rb").read()
    s = b.decode("latin-1")
    form = s.startswith("%PDF-1.") and s.rstrip().endswith("%%EOF")
    m = re.search(r"startxref\s+(\d+)\s+%%EOF\s*$", s)
    x = int(m[1]) if m else 0
    form &= s[x:x + 4] == "xref"
    tab = re.match(r"xref\s+0 (\d+)\s+((?:\d{10} \d{5} [nf]\s{1,2}\n?)+)", s[x:])
    form &= bool(tab)
    objs = {}
    if tab:
        for i, r in enumerate(re.findall(r"(\d{10}) \d{5} ([nf])", tab[2])):
            if r[1] == "n":
                o = re.match(rf"\s*{i} 0 obj(.*?)endobj", s[int(r[0]):], re.S)
                form &= bool(o)
                if o:
                    objs[i] = o[1]
        form &= int(tab[1]) == len(re.findall(r" [nf]\s", tab[2]))
    trailer = s[x:]
    root = re.search(r"/Root\s+(\d+) 0 R", trailer)
    form &= bool(root)
    order = []

    def walk(i, box):
        o = objs.get(i, "")
        mb = re.search(r"/MediaBox\s*\[([^\]]*)\]", o)
        box = mb[1].split() if mb else box
        if re.search(r"/Type\s*/Pages", o):
            kids = re.search(r"/Kids\s*\[([^\]]*)\]", o)
            for q in re.findall(r"(\d+) 0 R", kids[1] if kids else ""):
                walk(int(q), box)
        else:
            order.append((o, box))
    if root:
        p = re.search(r"/Pages\s+(\d+) 0 R", objs.get(int(root[1]), ""))
        if p:
            walk(int(p[1]), None)
    plain = not re.search(r"/Filter", s)
    a4 = bool(order) and all(bx and [round(float(v)) for v in bx] == [0, 0, 595, 842] for _, bx in order)
    margin = foot = True
    names = []
    for i, (o, _) in enumerate(order, 1):
        c = re.search(r"/Contents\s+(?:(\d+) 0 R|\[([^\]]*)\])", o)
        ids = [int(c[1])] if c and c[1] else [int(q) for q in re.findall(r"(\d+) 0 R", c[2])] if c else []
        body = ""
        for q in ids:
            t = re.search(r"/Length\s+(\d+)(?! 0 R).*?stream\r?\n", objs.get(q, ""), re.S)
            if not t:
                form = False
                continue
            n = int(t[1])
            body += objs[q][t.end():t.end() + n] + "\n"
            form &= objs[q][t.end() + n:].strip().startswith("endstream")
        ok, texts = page(body, (40, 40), (555, 802))
        margin &= ok
        foot &= f"page {i} of {len(order)}" in texts
        names += [t for t in texts if t.startswith(("No.", "answer"))]
    w = lambda v, a="ok", b="wrong": a if v else b
    print(f"form={w(form)} pages={len(order)} a4={w(a4, 'yes', 'no')} plain={w(plain, 'yes', 'no')} margin={w(margin)} footers={w(foot)}")
    print("\n".join(names))


if __name__ == "__main__":
    main()
