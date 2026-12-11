"""QA-side reference paginator for slugline (2026-12-11 enrichment). Pure stdlib, deterministic.

Lays a Fountain script out on the Courier 12 grid (10 characters per inch, 6 lines per inch) and paginates it with
the rules the idea file states. It is a REFERENCE, not the answer key for a single right pagination: the model may
state slightly different keep-together rules, so the specs compare its numbers with tolerances (page counts within
a few pages, scene start pages within one page, eighths totals within a page).

Grid (columns from the left paper edge, Letter 8.5 x 11 in):
  action / scene heading 15 (1.5 in), width 60; character cue 37 (3.7 in); dialogue 25 (2.5 in), width 35;
  parenthetical 31 (3.1 in), width 25; transition right-aligned to column 75; centred text centred on 15..75.
  55 body lines per Letter page, 60 per A4 page.
Rules: a scene heading needs 2 lines of its next element on the same page; dialogue splits only after a sentence
end with >= 2 lines each side ((MORE) at the bottom, NAME (CONT'D) on top); action splits only after a sentence end
with >= 2 lines each side; a parenthetical is never last (the speech moves); a transition never starts a page (it
pulls the previous block); dual dialogue moves whole; '===' forces a new page.
Usage: python3 -I ref_paginator.py SCRIPT [--paper letter|a4] [--json]"""
import json, re, sys

LINES = {"letter": 55, "a4": 60}
ABBREV = ("MR.", "MRS.", "MS.", "DR.", "ST.", "PC.", "NO.")
HEAD = re.compile(r"^(INT|EXT|EST|INT\./EXT|INT/EXT|I/E)[. ]", re.I)


def read(path):
    b = open(path, "rb").read()
    if b.startswith(b"\xef\xbb\xbf"):
        b = b[3:]
    return b.decode("utf-8").replace("\r\n", "\n")


def strip_notes(text):
    text = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    text = re.sub(r"\[\[.*?\]\]", "", text, flags=re.S)
    return text


def parse(text):
    """-> (title dict, [(type, payload)]) ; payload: str, or (cue, [(kind, text)]) for speech, or (left, right) dual"""
    lines = strip_notes(text).split("\n")
    title, i = {}, 0
    if lines and re.match(r"^[A-Za-z][A-Za-z ]*:", lines[0]):
        key = None
        while i < len(lines) and lines[i].strip():
            m = re.match(r"^([A-Za-z][A-Za-z ]*):\s*(.*)$", lines[i])
            if m and not lines[i].startswith((" ", "\t")):
                key = m.group(1); title[key] = m.group(2).strip()
            elif key:
                title[key] = (title[key] + "\n" + lines[i].strip()).strip()
            i += 1
    blocks, cur = [], []
    for ln in lines[i:] + [""]:
        if ln.strip() == "" and not ln.startswith("  "):
            if cur:
                blocks.append(cur); cur = []
        else:
            cur.append(ln.rstrip())
    els = []
    for b in blocks:
        first = b[0].strip()
        if first.startswith(("#", "=")) and first != "===":
            continue                                   # sections / synopses never print
        if first == "===":
            els.append(("pagebreak", "")); continue
        if first.startswith("~"):
            els.append(("lyrics", [x.strip().lstrip("~") for x in b])); continue
        if first.startswith(">") and first.endswith("<"):
            els.append(("centered", first[1:-1].strip())); continue
        if first.startswith(">"):
            els.append(("transition", first[1:].strip())); continue
        if len(b) == 1 and (first.startswith(".") and not first.startswith("..") or HEAD.match(first)):
            h = re.sub(r"\s*#[^#]+#\s*$", "", first.lstrip(".")).upper()
            num = re.search(r"#([^#]+)#\s*$", first)
            els.append(("heading", (h, num.group(1) if num else None))); continue
        if len(b) == 1 and first.isupper() and (first.endswith("TO:") or first in ("FADE IN:", "FADE OUT.", "FADE TO BLACK.")):
            els.append(("transition", first)); continue
        cue = first
        is_cue = len(b) > 1 and (cue.startswith("@") or (re.sub(r"\(.*?\)", "", cue).replace("^", "").strip().isupper()
                                                         and not cue.startswith("!")))
        if is_cue:
            body = []
            for x in b[1:]:
                x = x.strip()
                body.append(("paren", x) if x.startswith("(") and x.endswith(")") else ("dialogue", x))
            dual = cue.rstrip().endswith("^")
            sp = (cue.lstrip("@").replace("^", "").strip(), body)
            if dual and els and els[-1][0] == "speech":
                els[-1] = ("dual", (els[-1][1], sp))
            else:
                els.append(("speech", sp))
            continue
        els.append(("action", " ".join(x.strip().lstrip("!") if k == 0 else x.strip() for k, x in enumerate(b))))
    return title, els


def wrap(text, width):
    words, out, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            out.append(cur); cur = w
        else:
            cur = (cur + " " + w) if cur else w
    if cur:
        out.append(cur)
    return out or [""]


def sentence_end(line):
    t = line.rstrip()
    if not t or t[-1] not in ".?!":
        return False
    last = t.split()[-1].upper()
    return last not in ABBREV


def layout(els):
    """-> list of blocks: dict(kind, scene, rows=[(col, text)], split='action'|'speech'|None, cue)"""
    blocks, scene = [], 0
    for kind, p in els:
        if kind == "heading":
            scene += 1
            blocks.append(dict(kind="heading", scene=scene, rows=[(15, p[0])], num=p[1]))
        elif kind == "action":
            blocks.append(dict(kind="action", scene=scene, rows=[(15, x) for x in wrap(p, 60)]))
        elif kind == "lyrics":
            blocks.append(dict(kind="lyrics", scene=scene, rows=[(15, x) for x in p]))
        elif kind == "centered":
            blocks.append(dict(kind="centered", scene=scene, rows=[(15 + (60 - len(p)) // 2, p)]))
        elif kind == "transition":
            blocks.append(dict(kind="transition", scene=scene, rows=[(75 - len(p), p)]))
        elif kind == "pagebreak":
            blocks.append(dict(kind="pagebreak", scene=scene, rows=[]))
        elif kind == "speech":
            cue, body = p
            rows = [(37, cue)]
            for k, t in body:
                rows += [(31, x) for x in wrap(t, 25)] if k == "paren" else [(25, x) for x in wrap(t, 35)]
            blocks.append(dict(kind="speech", scene=scene, rows=rows, cue=re.sub(r"\s*\(CONT'D\)$", "", cue)))
        elif kind == "dual":
            (c1, b1), (c2, b2) = p
            h = max(1 + sum(len(wrap(t, 14)) for _, t in b1), 1 + sum(len(wrap(t, 14)) for _, t in b2))
            blocks.append(dict(kind="dual", scene=scene, rows=[(15, "%s / %s" % (c1, c2))] + [(15, "")] * (h - 1)))
    return blocks


def paginate(blocks, paper="letter"):
    """-> pages: list of lists of (scene, col, text); blank separator lines are (scene, None, '')"""
    L = LINES[paper]
    pages, page = [], []

    def flush():
        nonlocal page
        while page and page[-1][1] is None:
            page.pop()
        pages.append(page); page = []

    i = 0
    while i < len(blocks):
        b = blocks[i]
        if b["kind"] == "pagebreak":
            flush(); i += 1; continue
        gap = 1 if page else 0
        rows = b["rows"]
        need = gap + len(rows)
        if b["kind"] == "heading" and i + 1 < len(blocks):
            nxt = blocks[i + 1]["rows"]
            need += 1 + min(2, len(nxt))
        avail = L - len(page)
        if need <= avail:
            if gap:
                page.append((b["scene"], None, ""))
            page += [(b["scene"], c, t) for c, t in rows]
            i += 1; continue
        if not page:                                    # taller than a page: hard split
            page += [(b["scene"], c, t) for c, t in rows[:L]]
            b = dict(b, rows=rows[L:]); blocks[i] = b; flush(); continue
        split_at = None
        room = avail - gap
        if b["kind"] == "action":
            for k in range(min(room, len(rows) - 2), 1, -1):
                if sentence_end(rows[k - 1][1]):
                    split_at = k; break
        elif b["kind"] == "speech":
            for k in range(min(room - 1, len(rows) - 2), 2, -1):   # room for (MORE)
                if rows[k - 1][0] == 25 and sentence_end(rows[k - 1][1]) and rows[k][0] == 25:
                    split_at = k; break
        if split_at:
            page.append((b["scene"], None, ""))
            page += [(b["scene"], c, t) for c, t in rows[:split_at]]
            rest = rows[split_at:]
            if b["kind"] == "speech":
                page.append((b["scene"], 37, "(MORE)"))
                rest = [(37, b["cue"] + " (CONT'D)")] + rest
            flush()
            blocks[i] = dict(b, rows=rest)
            continue
        if b["kind"] == "transition" and len(page) > 1:    # never first on a page: pull the previous line along
            last = page.pop()
            while page and page[-1][1] is None:
                page.pop()
            flush(); page.append(last); continue
        flush()
    if page:
        flush()
    return pages


def eighths(pages, paper="letter"):
    """scene -> eighths (int), per-page shares by line count, nearest eighth, min 1, page totals forced to 8"""
    out = {}
    for pg in pages:
        cnt = {}
        for sc, col, _ in pg:
            if col is not None:
                cnt[sc] = cnt.get(sc, 0) + 1
        tot = sum(cnt.values()) or 1
        shares = {sc: max(1, round(8 * n / tot)) for sc, n in cnt.items()}
        diff = 8 - sum(shares.values())
        if shares and diff:
            big = max(shares, key=lambda s: (cnt[s], -s))
            shares[big] = max(1, shares[big] + diff)
        for sc, v in shares.items():
            out[sc] = out.get(sc, 0) + v
    return out


def run(path, paper="letter"):
    title, els = parse(read(path))
    blocks = layout(els)
    pages = paginate(blocks, paper)
    heads = [b for b in blocks if b["kind"] == "heading"]
    start = {}
    for n, pg in enumerate(pages, 1):
        for sc, col, t in pg:
            if col is not None:
                start.setdefault(sc, n)
    e8 = eighths(pages, paper)
    numbers, last_int = [], 0
    for h in heads:
        if h["num"]:
            numbers.append(h["num"])
            m = re.match(r"\d+", h["num"])
            last_int = int(m.group(0)) if m else last_int
        else:
            last_int += 1; numbers.append(str(last_int))
    scenes = [dict(number=numbers[k], heading=h["rows"][0][1], page_start=start.get(h["scene"]),
                   eighths=e8.get(h["scene"], 0)) for k, h in enumerate(heads)]
    rows = []
    for n, pg in enumerate(pages, 1):
        printed = [t for _, c, t in pg if c is not None]
        rows.append(dict(page=n, first_line=printed[0] if printed else "", last_line=printed[-1] if printed else "",
                         scenes=sorted({numbers[sc - 1] for sc, c, _ in pg if c is not None and sc > 0}, key=_natkey)))
    return dict(paper=paper, page_count=len(pages), title_page=bool(title), pages=rows, scenes=scenes,
                total_eighths=sum(s["eighths"] for s in scenes))


def _natkey(s):
    m = re.match(r"(\d+)(.*)", s)
    return (int(m.group(1)), m.group(2)) if m else (10 ** 9, s)


if __name__ == "__main__":
    a = sys.argv[1:]
    paper = a[a.index("--paper") + 1] if "--paper" in a else "letter"
    r = run(a[0], paper)
    if "--json" in a:
        print(json.dumps(r, indent=1))
    else:
        print("pages", r["page_count"], "scenes", len(r["scenes"]), "eighths", r["total_eighths"])
