"""Reference model for lexpress, written from Ji-ho's docs in samples/docs/ (not from any product): synthetic
statutes in the LX feed format, and the house renderings (EPUB chapter markup, print layout, partner plain text,
old/new comparison), the Hanja reading rules and the plugins' documented effects."""
import random
import re
from xml.sax.saxutils import escape

CIRCLED = [chr(0x2460 + i) for i in range(20)]
MOK = "가나다라마바사아자차카타파하"


# ------------------------------------------------------------------------------------------- Korean helpers
def has_final(s):
    c = s[-1]
    if "가" <= c <= "힣":
        return (ord(c) - 0xAC00) % 28 != 0
    if c.isdigit():
        return c in "013678"
    return False


def josa(word, pair):
    a, b = pair.split("/")
    return word + (a if has_final(word) else b)


CHO = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
JUNG = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ"


def decomp(c):
    n = ord(c) - 0xAC00
    return n // 588, (n % 588) // 28, n % 28


def comp(i, m, f):
    return chr(0xAC00 + i * 588 + m * 28 + f)


def initial_rule(syl):
    i, m, f = decomp(syl)
    if CHO[i] == "ㄹ":
        return comp(CHO.index("ㅇ") if JUNG[m] in "ㅑㅕㅖㅛㅠㅣ" else CHO.index("ㄴ"), m, f)
    if CHO[i] == "ㄴ" and JUNG[m] in "ㅕㅛㅠㅣ":
        return comp(CHO.index("ㅇ"), m, f)
    return syl


def is_hanja(c):
    return 0x4E00 <= ord(c) <= 0x9FFF


def read_hanja_run(run, words, chars, initial):
    out = []
    i = 0
    maxw = max(len(w) for w in words) if words else 1
    while i < len(run):
        hit = None
        for L in range(min(maxw, len(run) - i), 1, -1):
            if run[i:i + L] in words:
                hit = run[i:i + L]
                break
        if hit:
            out.append(words[hit])
            i += len(hit)
            continue
        r = chars[run[i]]
        if i == 0 and initial:
            r = initial_rule(r)
        elif r in ("렬", "률") and out:
            prev = out[-1][-1]
            pf = decomp(prev)[2]
            if pf == 0 or pf == 4:  # vowel or ㄴ
                r = "열" if r == "렬" else "율"
        out.append(r)
        i += 1
    return "".join(out)


def hanja_runs(text):
    """[(start, end)] of maximal Hanja runs"""
    return [(m.start(), m.end()) for m in re.finditer(r"[一-鿿]+", text)]


def run_initial(text, s):
    return s == 0 or not ("가" <= text[s - 1] <= "힣" or is_hanja(text[s - 1]))


def ruby_markup(text, words, chars):
    out = []
    pos = 0
    for s, e in hanja_runs(text):
        out.append(escape(text[pos:s]))
        out.append(f"<ruby>{text[s:e]}<rt>{read_hanja_run(text[s:e], words, chars, run_initial(text, s))}</rt></ruby>")
        pos = e
    out.append(escape(text[pos:]))
    return "".join(out)


def with_readings(text, words, chars):
    out = []
    pos = 0
    for s, e in hanja_runs(text):
        out.append(text[pos:e])
        out.append(f"({read_hanja_run(text[s:e], words, chars, run_initial(text, s))})")
        pos = e
    out.append(text[pos:])
    return "".join(out)


# ------------------------------------------------------------------------------------------- statute generator
ACTORS = ["국가와 지방자치단체", "행정안전부장관", "해양수산부장관", "시ㆍ도지사", "시장ㆍ군수ㆍ구청장", "농림축산식품부장관"]
THINGS = ["기본계획", "시행계획", "실태조사", "전문인력 양성 사업", "지원 사업", "표준 지침", "등록 대장", "평가 결과"]
TITLES = ["국가 등의 책무", "기본계획의 수립", "시행계획", "실태조사", "위원회의 설치", "위원회의 구성", "위원의 임기",
          "사업의 지원", "전문인력의 양성", "등록", "등록의 취소", "보고 및 검사", "청문", "권한의 위임", "자료의 제출",
          "비용의 지원", "협회의 설립", "포상", "벌칙 적용에서 공무원 의제", "과태료"]


def sentence(rnd, art_no, topic):
    a = rnd.choice(ACTORS)
    t = rnd.choice(THINGS)
    forms = [
        f"{josa(a, '은/는')} {josa(topic, '을/를')} 위하여 필요한 시책을 수립ㆍ시행하여야 한다.",
        f"{josa(a, '은/는')} 제{max(1, art_no - rnd.randint(1, 3))}조에 따른 {josa(t, '을/를')} {rnd.randint(2, 5)}년마다 수립하여야 한다.",
        f"제1항에 따른 {t}의 내용, 절차 및 방법 등에 필요한 사항은 대통령령으로 정한다.",
        f"이 조에 따른 {t}의 세부 기준은 {josa(a, '이/가')} 정하여 고시한다.",
        f"{josa(a, '은/는')} {josa(t, '을/를')} 위하여 관계 중앙행정기관의 장, 지방자치단체의 장 및 공공기관의 장에게 필요한 자료의 제출을 요청할 수 있다. 이 경우 요청을 받은 자는 특별한 사유가 없으면 그 요청에 따라야 한다.",
        f"{t}의 수립ㆍ변경 및 시행에 관하여 {josa(a, '은/는')} 미리 관계 기관과 협의하여야 하며, 협의 결과를 공개하여야 한다.",
    ]
    s = rnd.choice(forms)
    if rnd.random() < 0.18:
        s += f" <개정 {rnd.randint(2010, 2024)}. {rnd.randint(1, 12)}. {rnd.randint(1, 28)}.>"
    if rnd.random() < 0.12:
        s = s.replace(" ", "  ", 1)
    return s


def long_sentence(rnd, art_no, topic):
    return " ".join(sentence(rnd, art_no, topic) for _ in range(3))


def gen_act(seed, law_id, name, topic, n_articles, chapters, branches=(), deleted=(), hanja_text=None):
    """hanja_text: optional generator(rnd) -> sentence used instead of sentence()"""
    rnd = random.Random(seed)
    sent = (lambda r, n, t: hanja_text(r)) if hanja_text else sentence
    keys = [(n, 0) for n in range(1, n_articles + 1)] + list(branches)
    keys.sort()
    arts = []
    for (no, br) in keys:
        a = {"no": no, "branch": br}
        if (no, br) in deleted:
            a["deleted"] = f"{rnd.randint(2015, 2024)}. {rnd.randint(1, 12)}. {rnd.randint(1, 28)}."
            arts.append(a)
            continue
        if no == 1 and br == 0:
            a["title"] = "목적"
            a["body"] = f"이 법은 {topic}에 관한 사항을 규정함으로써 국민의 삶의 질 향상과 국가 발전에 이바지함을 목적으로 한다." if not hanja_text else hanja_text(rnd, purpose=True)
        elif no == 2 and br == 0:
            a["title"] = "정의"
            hos = []
            for k in range(rnd.randint(3, 6)):
                term = rnd.choice(THINGS) if not hanja_text else hanja_text(rnd, term=True)
                ho = {"no": k + 1, "text": f"\"{term}\"{'이란' if has_final(term) else '란'} {josa(topic, '과/와')} 관련하여 {josa(rnd.choice(ACTORS), '이/가')} 정하는 것을 말한다." if not hanja_text else hanja_text(rnd)}
                if rnd.random() < 0.35:
                    ho["mok"] = [{"no": MOK[j], "text": sent(rnd, no, topic)} for j in range(rnd.randint(2, 4))]
                hos.append(ho)
            a["hang"] = [{"no": 1, "text": "이 법에서 사용하는 용어의 뜻은 다음과 같다.", "ho": hos, "bare": True}]
        else:
            a["title"] = rnd.choice(TITLES) if not hanja_text else hanja_text(rnd, title=True)
            r = rnd.random()
            if r < 0.3:
                a["body"] = sent(rnd, no, topic)
            else:
                hang = []
                for h in range(rnd.randint(2, 4)):
                    t = long_sentence(rnd, no, topic) if (rnd.random() < 0.15 and not hanja_text) else sent(rnd, no, topic)
                    hh = {"no": h + 1, "text": t}
                    if rnd.random() < 0.25:
                        hh["ho"] = [{"no": k + 1, "text": sent(rnd, no, topic)} for k in range(rnd.randint(2, 4))]
                    hang.append(hh)
                a["hang"] = hang
        arts.append(a)
    # chapters: split articles into roughly equal runs
    chaps = []
    if chapters:
        per = max(1, len(arts) // len(chapters))
        for ci, title in enumerate(chapters):
            first = arts[min(ci * per, len(arts) - 1)]
            chaps.append({"no": ci + 1, "title": title, "start": (first["no"], first["branch"])})
    return {"id": law_id, "name": name, "kind": "법률", "prom": str(10000 + seed % 9000), "eff": "20250101",
            "articles": arts, "chapters": chaps}


def akey(a):
    return (a["no"], a["branch"])


def art_label(a):
    return f"제{a['no']}조" + (f"의{a['branch']}" if a["branch"] else "")


def art_id(a):
    return f"a{a['no']}" + (f"-{a['branch']}" if a["branch"] else "")


def to_xml(act, shuffle_seed=None):
    units = []
    for c in act["chapters"]:
        st = f"{c['start'][0]}" + (f"의{c['start'][1]}" if c["start"][1] else "")
        units.append(f"<조문단위><조문여부>전문</조문여부><장번호>{c['no']}</장번호><조문내용>제{c['no']}장 {escape(c['title'])}</조문내용>"
                     f"<시작조문>{st}</시작조문></조문단위>")
    for a in act["articles"]:
        s = f"<조문단위><조문여부>조문</조문여부><조문번호>{a['no']}</조문번호>"
        if a["branch"]:
            s += f"<조문가지번호>{a['branch']}</조문가지번호>"
        if a.get("deleted"):
            s += f"<삭제>{a['deleted']}</삭제></조문단위>"
            units.append(s)
            continue
        s += f"<조문제목>{escape(a['title'])}</조문제목>"
        if a.get("body") is not None:
            s += f"<조문내용>{escape(a['body'])}</조문내용>"
        for h in a.get("hang", []):
            s += "<항>"
            if not h.get("bare"):
                s += f"<항번호>{CIRCLED[h['no'] - 1]}</항번호>"
            s += f"<항내용>{escape(h['text'])}</항내용>"
            for ho in h.get("ho", []):
                s += f"<호><호번호>{ho['no']}.</호번호><호내용>{escape(ho['text'])}</호내용>"
                for m in ho.get("mok", []):
                    s += f"<목><목번호>{m['no']}.</목번호><목내용>{escape(m['text'])}</목내용></목>"
                s += "</호>"
            s += "</항>"
        s += "</조문단위>"
        units.append(s)
    if shuffle_seed is not None:
        rnd = random.Random(shuffle_seed)
        heads = [u for u in units if "<조문여부>전문" in u]
        body = [u for u in units if "<조문여부>전문" not in u]
        branch = [u for u in body if "<조문가지번호>" in u]
        rest = [u for u in body if "<조문가지번호>" not in u]
        for _ in range(3):
            i, j = rnd.randrange(len(rest)), rnd.randrange(len(rest))
            rest[i], rest[j] = rest[j], rest[i]
        units = heads + rest + branch
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<법령 법령ID="{act["id"]}" 공포번호="{act["prom"]}" 시행일자="{act["eff"]}">\n'
            f'<기본정보><법령명>{escape(act["name"])}</법령명><법종구분>{act["kind"]}</법종구분></기본정보>\n<조문>\n'
            + "\n".join(units) + "\n</조문>\n</법령>\n")


# ------------------------------------------------------------------------------------------- blocks
def blocks(a):
    """reading-order blocks of an article: (kind, label, text, path) kind 0 body, 1 항, 2 호, 3 목"""
    out = []
    if a.get("deleted"):
        return out
    if a.get("body") is not None:
        out.append((0, "", a["body"], "본문"))
    for h in a.get("hang", []):
        lab = "" if h.get("bare") else CIRCLED[h["no"] - 1]
        out.append((1, lab, h["text"], f"{lab or '본문'}"))
        for ho in h.get("ho", []):
            out.append((2, f"{ho['no']}.", ho["text"], f"{lab}{ho['no']}."))
            for m in ho.get("mok", []):
                out.append((3, f"{m['no']}.", m["text"], f"{lab}{ho['no']}.{m['no']}."))
    return out


def apply_plugins(act, plugins):
    """plugins: list of names (documented effects); returns new act and failure log [(plugin, art_id, reason)]"""
    import copy
    act = copy.deepcopy(act)
    log = []
    for a in act["articles"]:
        if a.get("deleted"):
            continue
        items = []
        if a.get("body") is not None:
            items.append((0, a, "body"))
        for h in a.get("hang", []):
            items.append((1, h, "text"))
            for ho in h.get("ho", []):
                items.append((2, ho, "text"))
                for m in ho.get("mok", []):
                    items.append((3, m, "text"))
        for kind, obj, key in items:
            for p in plugins:
                t = obj[key]
                r = plugin_effect(p, t, kind, a)
                if isinstance(r, tuple):
                    log.append((p, art_id(a), r[1]))
                else:
                    obj[key] = r
    return act, log


def plugin_effect(p, t, kind, a):
    b = t.encode()
    if p == "spacing":
        return re.sub(" +", " ", t).strip(" ")
    if p == "middot":
        return t.replace("ㆍ", "·")
    if p == "loop":
        return ("fail", "fuel")
    if p == "grow":
        return ("fail", "memory")
    if p == "longtrap":
        return ("fail", "trap") if len(b) > 300 else t
    if p == "badutf8":
        return ("fail", "utf8")
    if p == "refs":
        if kind <= 1:
            return t.replace("이 조", f"제{a['no']}조" + (f"의{a['branch']}" if a["branch"] else ""))
        return t
    raise ValueError(p)


# ------------------------------------------------------------------------------------------- EPUB markup
def heading(a):
    if a.get("deleted"):
        return f"{art_label(a)} 삭제 <{a['deleted']}>"
    return art_label(a) + (f"({a['title']})" if a.get("title") else "")


def section_xhtml(a, ruby=None):
    """ruby: (words, chars) or None. Returns the house markup lines for one article."""
    txt = (lambda s: ruby_markup(s, *ruby)) if ruby else escape
    cls = "article deleted" if a.get("deleted") else "article"
    lines = [f'<section id="{art_id(a)}" class="{cls}">', f"<h3>{txt(heading(a)) if not a.get('deleted') else escape(heading(a))}</h3>"]
    for kind, lab, text, _p in blocks(a):
        c = {0: "hang", 1: "hang", 2: "ho", 3: "mok"}[kind]
        if lab:
            lines.append(f'<p class="{c}"><span class="no">{lab}</span> {txt(text)}</p>')
        else:
            lines.append(f'<p class="{c}">{txt(text)}</p>')
    lines.append("</section>")
    return lines


def ordered_units(act):
    """chapter headings and articles in reading order"""
    arts = sorted(act["articles"], key=akey)
    starts = {c["start"]: c for c in act["chapters"]}
    out = []
    for a in arts:
        if akey(a) in starts:
            out.append(("chapter", starts[akey(a)]))
        out.append(("article", a))
    return out


# ------------------------------------------------------------------------------------------- print layout
W, LINES = 60, 38
CLOSE = set(")」』〉》.,:;?!·%”’")
OPEN = set("(「『〈《“‘")


def wid(s):
    return sum(1 if ord(c) < 0x100 else 2 for c in s)


def layout(act):
    out = []  # (page, line, indent, text)
    page, line = 1, 0

    def emit(indent, text):
        nonlocal page, line
        line += 1
        if line > LINES:
            page += 1
            line = 1
        out.append((page, line, indent, text))

    def para(first_prefix, text, indent, hang, keep=False):
        nonlocal page, line
        words = [w for w in text.split(" ") if w]
        if first_prefix:
            words = [first_prefix] + words if words else [first_prefix]
        if keep and line + 1 == LINES:
            emit(0, "")
        cur, cur_ind = "", indent
        i = 0
        while i < len(words):
            w = words[i]
            avail = W - cur_ind
            if not cur:
                if wid(w) <= avail:
                    cur = w
                    i += 1
                    continue
                # split a word longer than the line
                k = 0
                acc = 0
                while k < len(w) and acc + wid(w[k]) <= avail:
                    acc += wid(w[k])
                    k += 1
                for _ in range(2):
                    if k < len(w) and w[k] in CLOSE and k > 1:
                        k -= 1
                if k > 1 and w[k - 1] in OPEN:
                    k -= 1
                emit(cur_ind, w[:k])
                words[i] = w[k:]
                cur_ind = hang
                continue
            if wid(cur) + 1 + wid(w) <= avail:
                cur += " " + w
                i += 1
            else:
                emit(cur_ind, cur)
                cur, cur_ind = "", hang
        if cur:
            emit(cur_ind, cur)

    for kind, u in ordered_units(act):
        if kind == "chapter":
            if line != 0 and line != LINES:
                emit(0, "")
            if line + 1 >= LINES - 1 and line != LINES:
                while line < LINES:
                    emit(0, "")
            emit(0, f"제{u['no']}장 {u['title']}")
            continue
        a = u
        bl = blocks(a)
        head = heading(a)
        if not bl:
            para(head, "", 0, 0, keep=True)
            continue
        k0, lab0, t0, _ = bl[0]
        first = head + (" " + lab0 if lab0 else "")
        para(first, t0, 0, 0 if k0 == 0 or not lab0 else 3, keep=True)
        for kind_, lab, text, _p in bl[1:]:
            ind = {1: 0, 2: 2, 3: 4}[kind_]
            para(lab, text, ind, ind + wid(lab) + 1)
    while out and out[-1][3] == "":
        out.pop()
    return "".join(f"{p:03d}:{ln:02d}|{' ' * ind}{t}\n" if t else f"{p:03d}:{ln:02d}|\n" for p, ln, ind, t in out)


# ------------------------------------------------------------------------------------------- partner plain text, comparison
def plaintext(act, ruby):
    out = []
    for a in sorted(act["articles"], key=akey):
        key = f"{a['no']}" + (f"-{a['branch']}" if a["branch"] else "")
        if a.get("deleted"):
            out.append(f"{act['id']}\t{key}\tD\t\t삭제 <{a['deleted']}>")
            continue
        out.append(f"{act['id']}\t{key}\tT\t\t{with_readings(a['title'], *ruby)}")
        for kind, lab, text, _p in blocks(a):
            out.append(f"{act['id']}\t{key}\t{'BHOM'[kind]}\t{lab}\t{with_readings(text, *ruby)}")
    return "\n".join(out) + "\n"


def compare(old, new):
    o = {akey(a): a for a in old["articles"]}
    n = {akey(a): a for a in new["articles"]}
    out = []
    for k in sorted(set(o) | set(n)):
        a, b = o.get(k), n.get(k)
        lab = art_label(b or a)
        if a is None or a.get("deleted"):
            if b is not None and not b.get("deleted"):
                out.append(f"{lab} <신설>")
            continue
        if b is None or b.get("deleted"):
            out.append(f"{lab} <삭제>")
            continue
        ob = {p: t for _k, _l, t, p in blocks(a)}
        nb = {p: t for _k, _l, t, p in blocks(b)}
        order = [p for _k, _l, _t, p in blocks(a)] + [p for _k, _l, _t, p in blocks(b) if p not in ob]
        rows = []
        if a.get("title") != b.get("title"):
            rows.append(f"- 제목 {a.get('title')}")
            rows.append(f"+ 제목 {b.get('title')}")
        for p in order:
            if p in ob and p in nb:
                if ob[p] != nb[p]:
                    rows += [f"- {p} {ob[p]}", f"+ {p} {nb[p]}"]
            elif p in ob:
                rows.append(f"- {p} {ob[p]}")
            else:
                rows.append(f"+ {p} {nb[p]}")
        if rows:
            out.append(lab)
            out += rows
    return "\n".join(out) + "\n"
