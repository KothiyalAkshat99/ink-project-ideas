"""Reference reader for eCFR point-in-time XML (and the govinfo annual-edition XML) used to fix cfrwatch's truth.
Paragraph ids follow the CFR convention: (a) -> (1) -> (i) -> (A) -> italic (1) -> italic (i).
Python stdlib only."""
import sys
sys.dont_write_bytecode = True
import re
import xml.etree.ElementTree as ET

ROMAN = {"i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii", "xiii", "xiv", "xv", "xvi", "xvii",
         "xviii", "xix", "xx", "xxi", "xxii", "xxiii", "xxiv", "xxv"}
MARK = re.compile(r"^\s*\(([a-z]{1,4}|[0-9]{1,3}|[A-Z]{1,2})\)\s*")


def _txt(e):
    return re.sub(r"\s+", " ", "".join(e.itertext())).strip()


def _kind(m, italic):
    if m.isdigit():
        return "i1" if italic else "n"
    if m.isupper():
        return "A"
    if m in ROMAN:
        return "ri" if italic else "r?"
    return "a"


ORDER = ["a", "n", "r", "A", "i1", "ri"]


def _next_letter(prev):
    return chr(ord(prev) + 1) if prev and len(prev) == 1 else None


def paragraphs(sec):
    """[(label, text)] for a DIV8 (eCFR) or SECTION (annual); unlabeled paragraphs get the previous label + '#k'"""
    out = []
    stack = []  # list of (kind, mark)
    k_unl = 0
    for el in sec:
        if el.tag not in ("P", "FP"):
            continue
        t = _txt(el)
        if not t:
            continue
        italic = False
        first = el.text or ""
        marks = []
        rest = t
        # leading marks: '(a) <I>Heading.</I> (1) text' or '(a)(1) text' or '<I>(1)</I> text'
        if not first.strip() and len(el) and el[0].tag == "I" and MARK.match(_txt(el[0]) or ""):
            italic = True
        while True:
            m = MARK.match(rest)
            if not m:
                break
            marks.append(m.group(1))
            rest = rest[m.end():]
            h = re.match(r"^([A-Z][^.]{0,120}\.)\s+(?=\()", rest)
            if h and marks and len(marks) == 1:
                rest2 = rest[h.end():]
                if MARK.match(rest2):
                    rest = rest2
        if not marks:
            k_unl += 1
            lab = ("".join(f"({m})" for _, m in stack)) + f"#{k_unl}"
            out.append((lab, t))
            continue
        k_unl = 0
        for mk in marks:
            kind = _kind(mk, italic)
            if kind == "r?":
                # letter or roman: a letter if it continues the letter sequence at level 1
                lv1 = next((m for kk, m in stack if kk == "a"), None)
                if (stack and stack[-1][0] in ("n", "r", "A", "i1")) or (lv1 and _next_letter(lv1) != mk):
                    kind = "r"
                else:
                    kind = "a"
            # pop to the level of this kind
            if kind in [kk for kk, _ in stack]:
                while stack and stack[-1][0] != kind:
                    stack.pop()
                stack.pop()
            else:
                while stack and ORDER.index(stack[-1][0]) > ORDER.index(kind):
                    stack.pop()
            stack.append((kind, mk))
        out.append(("".join(f"({m})" for _, m in stack), t))
    return out


def sections_ecfr(path):
    root = ET.parse(path).getroot()
    res = {}
    for d in root.iter("DIV8"):
        if d.get("TYPE") != "SECTION":
            continue
        res[d.get("N")] = dict(head=_txt(d.find("HEAD")), paras=paragraphs(d))
    return res


def sections_annual(path, part):
    root = ET.parse(path).getroot()
    res = {}
    for p in root.iter("PART"):
        e = p.find("EAR")
        hd = _txt(p.find("HD")) if p.find("HD") is not None else ""
        if not re.match(rf"^PART {part}\b", hd):
            continue
        for s in p.iter("SECTION"):
            no = _txt(s.find("SECTNO")).replace("§", "").strip()
            res[no] = dict(head=_txt(s.find("SUBJECT")) if s.find("SUBJECT") is not None else "", paras=paragraphs(s))
    return res


if __name__ == "__main__":
    s = sections_ecfr(sys.argv[1])
    for k in sys.argv[2:]:
        for lab, t in s[k]["paras"]:
            print(k + lab, "|", t[:100])
