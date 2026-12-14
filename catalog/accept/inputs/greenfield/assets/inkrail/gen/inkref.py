"""Reference implementation of the rules in inkrail's notes (shaping, line breaking, dithering, rendering, the
panel cost model). Used only by build_all.py to compute truth. Hand-written 2026-12-14 (next50 carding pass, w3).
Stdlib only, integer arithmetic only."""
import hashlib

# ------------------------------------------------------------------------------------------------ character classes
CONS = set(range(0x0E01, 0x0E2F))
ASCENDER = {0x0E1B, 0x0E1D, 0x0E1F, 0x0E2C}
DESC_CUT = {0x0E0D, 0x0E10}            # ญ ฐ lose their descender over a below vowel
DESC_KEEP = {0x0E0E, 0x0E0F}           # ฎ ฏ keep it; the below vowel goes lower
ABOVE = {0x0E31, 0x0E34, 0x0E35, 0x0E36, 0x0E37, 0x0E47, 0x0E4D}
TONE = {0x0E48, 0x0E49, 0x0E4A, 0x0E4B, 0x0E4C}
BELOW = {0x0E38, 0x0E39, 0x0E3A}
AM = 0x0E33
LEADING = {0x0E40, 0x0E41, 0x0E42, 0x0E43, 0x0E44}
FOLLOWING = {0x0E30, 0x0E32, 0x0E33, 0x0E45}
MARKS = ABOVE | TONE | BELOW
DOTTED = 0x25CC


def gname(cp, suffix=""):
    return "uni%04X%s" % (cp, suffix)


def normalise(text):
    """Feed clean-up from the s6 field report: NIKHAHIT+SARA AA -> SARA AM; identical marks repeated -> one."""
    t = text.replace("ํา", "ำ")
    out = []
    for ch in t:
        if out and ord(ch) in MARKS and out[-1] == ch:
            continue
        out.append(ch)
    return "".join(out)


def clusters(text):
    """Base consonant + following marks (+ SARA AM). A mark with no consonant before it starts its own cluster."""
    cl = []
    for ch in normalise(text):
        c = ord(ch)
        if (c in MARKS or c == AM) and cl and ord(cl[-1][0]) in CONS and ord(cl[-1][-1]) != AM:
            cl[-1] += ch
        else:
            cl.append(ch)
    return cl


def shape_cluster(cl):
    """Glyph names for one cluster, in drawing order: base, below, above, tones, then SARA AA if from SARA AM."""
    cps = [ord(c) for c in cl]
    base = cps[0]
    rest = cps[1:]
    if base in MARKS or base == AM:  # stray mark: dotted circle as base
        rest = cps
        base = DOTTED
    below = [c for c in rest if c in BELOW]
    above = [c for c in rest if c in ABOVE]
    tones = [c for c in rest if c in TONE]
    am = AM in rest
    if am:
        above = above + [0x0E4D]
    asc = base in ASCENDER
    g = []
    g.append(gname(base, ".short") if (base in DESC_CUT and below) else gname(base))
    for b in below:
        g.append(gname(b, ".low") if base in DESC_KEEP else gname(b))
    for a in above:
        g.append(gname(a, ".left") if asc else gname(a))
    for t in tones:
        suf = "" if above else ".low"
        if asc:
            suf = ".lowleft" if suf else ".left"
        g.append(gname(t, suf))
    if am:
        g.append(gname(0x0E32))
    return g


def shape(text, font):
    """[(glyph name, pen x)] for a single line; marks sit at the pen position after their base."""
    out, x = [], 0
    for cl in clusters(text):
        for name in shape_cluster(cl):
            out.append((name, x))
            x += font[name]["adv"]
    return out, x


def width(text, font):
    return shape(text, font)[1]


# ------------------------------------------------------------------------------------------------- segmentation
def is_thai(ch):
    return 0x0E00 <= ord(ch) <= 0x0E7F


def segment_thai(run, words, maxlen):
    """Fewest uncovered characters, then fewest words; ties -> longer first word. Unknown clusters merge."""
    n = len(run)
    cls_end = [0] * n  # end of the cluster starting at i
    for i in range(n):
        j = i + 1
        while j < n and (ord(run[j]) in MARKS or ord(run[j]) == AM):
            j += 1
        cls_end[i] = j

    def word_ok(i, j):
        if run[i:j] not in words:
            return False
        if j < n and (ord(run[j]) in MARKS or ord(run[j]) in FOLLOWING):
            return False
        if ord(run[j - 1]) in LEADING:
            return False
        return True

    INF = (10 ** 9, 10 ** 9)
    best = [INF] * (n + 1)
    choice = [None] * (n + 1)
    best[n] = (0, 0)
    for i in range(n - 1, -1, -1):
        if (ord(run[i]) in MARKS or ord(run[i]) == AM) and i > 0:
            continue  # never start a token on a mark (a stray mark at the start of a run is its own piece)
        for j in range(min(n, i + maxlen), i, -1):
            if best[j] != INF and word_ok(i, j):
                c = (best[j][0], best[j][1] + 1)
                if c < best[i]:
                    best[i], choice[i] = c, ("w", j)
        j = cls_end[i]
        if best[j] != INF:
            c = (best[j][0] + (j - i), best[j][1])
            if c < best[i]:
                best[i], choice[i] = c, ("u", j)
    toks, i, unk = [], 0, ""
    while i < n:
        kind, j = choice[i]
        if kind == "u":
            unk += run[i:j]
        else:
            if unk:
                toks.append(unk)
                unk = ""
            toks.append(run[i:j])
        i = j
    if unk:
        toks.append(unk)
    return toks


def tokens(text, words, maxlen):
    out, i = [], 0
    while i < len(text):
        ch = text[i]
        if ch == " ":
            out.append(" ")
            i += 1
        elif is_thai(ch):
            j = i
            while j < len(text) and is_thai(text[j]):
                j += 1
            out += segment_thai(text[i:j], words, maxlen)
            i = j
        else:
            j = i
            while j < len(text) and text[j] != " " and not is_thai(text[j]):
                j += 1
            out.append(text[i:j])
            i = j
    return out


def break_lines(text, words, maxlen, font, w, nlines):
    toks = tokens(normalise(text), words, maxlen)
    lines, cur, pend = [], [], False
    q = list(toks)
    while q:
        t = q.pop(0)
        if t == " ":
            pend = bool(cur)
            continue
        cand = "".join(cur) + (" " if pend else "") + t
        if width(cand, font) <= w:
            if pend:
                cur.append(" ")
            cur.append(t)
            pend = False
            continue
        if not cur:  # a token wider than the field: split at cluster boundaries
            cls = clusters(t)
            k = len(cls)
            while k > 1 and width("".join(cls[:k]), font) > w:
                k -= 1
            lines.append(["".join(cls[:k])])
            q.insert(0, "".join(cls[k:]))
            continue
        lines.append(cur)
        cur, pend = [t], False
        if width(t, font) > w:
            cur = []
            q.insert(0, t)
    if cur:
        lines.append(cur)
    if len(lines) > nlines:
        lines = lines[:nlines]
        last = lines[-1]
        while True:
            s = "".join(last).rstrip(" ")
            if width(s + "...", font) <= w or not s:
                lines[-1] = [s + "..."]
                break
            if len(last) > 1:
                last.pop()
                while last and last[-1] == " ":
                    last.pop()
            else:
                cls = clusters(last[0])
                last[0] = "".join(cls[:-1])
    return ["".join(l).rstrip(" ") for l in lines]


# ---------------------------------------------------------------------------------------------------- dithering
def fs_dither(w, h, gray):
    """Floyd-Steinberg, left to right on every row, threshold 128, integer error, each share truncated toward zero.
    gray: list of rows of ints 0..255. Returns rows of 0/1 (1 = black)."""
    v = [list(r) for r in gray]
    out = [[0] * w for _ in range(h)]

    def tdiv(a, b):
        q = abs(a) // b
        return q if a >= 0 else -q
    for y in range(h):
        for x in range(w):
            old = v[y][x]
            new = 255 if old >= 128 else 0
            out[y][x] = 0 if new else 1
            e = old - new
            if x + 1 < w:
                v[y][x + 1] += tdiv(e * 7, 16)
            if y + 1 < h:
                if x > 0:
                    v[y + 1][x - 1] += tdiv(e * 3, 16)
                v[y + 1][x] += tdiv(e * 5, 16)
                if x + 1 < w:
                    v[y + 1][x + 1] += tdiv(e * 1, 16)
    return out


def tri_dither(w, h, rgb):
    """Red where R>=160, G<96, B<96 (2); other pixels: luminance (299R+587G+114B)//1000 dithered as above, with no
    error diffused into red pixels (their share is dropped)."""
    red = [[1 if (p[0] >= 160 and p[1] < 96 and p[2] < 96) else 0 for p in row] for row in rgb]
    v = [[(299 * p[0] + 587 * p[1] + 114 * p[2]) // 1000 for p in row] for row in rgb]
    out = [[0] * w for _ in range(h)]

    def tdiv(a, b):
        q = abs(a) // b
        return q if a >= 0 else -q

    def add(yy, xx, amount):
        if 0 <= xx < w and yy < h and not red[yy][xx]:
            v[yy][xx] += amount
    for y in range(h):
        for x in range(w):
            if red[y][x]:
                out[y][x] = 2
                continue
            old = v[y][x]
            new = 255 if old >= 128 else 0
            out[y][x] = 0 if new else 1
            e = old - new
            add(y, x + 1, tdiv(e * 7, 16))
            add(y + 1, x - 1, tdiv(e * 3, 16))
            add(y + 1, x, tdiv(e * 5, 16))
            add(y + 1, x + 1, tdiv(e * 1, 16))
    return out


def canon(rows):
    return "\n".join("".join(str(c) for c in r) for r in rows)


def canon_sha(rows):
    return hashlib.sha256(canon(rows).encode()).hexdigest()


# ------------------------------------------------------------------------------------------------------ render
def render_text(fb, font, ascent, line_h, fx, fy, fw, fh, lines, align):
    for i, line in enumerate(lines):
        gl, tw = shape(line, font)
        if align == "right":
            ox = fx + fw - tw
        elif align == "center":
            ox = fx + (fw - tw) // 2
        else:
            ox = fx
        base = fy + ascent + i * line_h
        for name, px in gl:
            g = font[name]
            gx0 = ox + px + g["xoff"]
            gy0 = base - g["yoff"] - g["h"]
            for yy, row in enumerate(g["rows"]):
                for xx in range(g["w"]):
                    if row >> (g["w"] - 1 - xx) & 1:
                        X, Y = gx0 + xx, gy0 + yy
                        if fx <= X < fx + fw and fy <= Y < fy + fh:
                            fb[Y][X] = 1


# ------------------------------------------------------------------------------------------------------ cost model
def cost_full(kind, W, H):
    return (48 if kind == "mono" else 96) * W * H


def cost_windows(wins):
    return sum(12 * w * h + 2000 for (x, y, w, h) in wins)


def align8(x, y, w, h):
    x0 = x - x % 8
    x1 = x + w
    x1 = x1 + (-x1) % 8
    return (x0, y, x1 - x0, h)
