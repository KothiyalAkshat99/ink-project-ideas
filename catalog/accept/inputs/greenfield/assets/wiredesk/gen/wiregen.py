#!/usr/bin/env python3
"""wiredesk fixture generator (own work, CC0). Deterministic: no clock, no network; random.Random(4242) only for the
election-night bulk set. Usage (from the assets folder):
    python3 -I gen/wiregen.py              # samples/, truth/, check_inputs/ (everything committed)
    python3 -I gen/wiregen.py --election   # samples/election-night/election-night-2026-05-07.tar (gitignored)
Agencies, stories, places and people are fictional. NewsML-G2 element names follow the IPTC NewsML-G2 specification;
the items themselves are written here. Media Topic codes/labels: IPTC Media Topics (CC BY 4.0), top level + soccer.
"""
import io, json, os, random, re, sys, tarfile
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stories as S  # noqa: E402

ROOT = os.path.dirname(HERE)
SAM = os.path.join(ROOT, "samples")
TRU = os.path.join(ROOT, "truth")
CHK = os.path.join(ROOT, "check_inputs")
NS = "http://iptc.org/std/nar/2006-10-01/"
CAT = "http://www.iptc.org/std/catalog/catalog.IPTC-G2-Standards_38.xml"


def w(path, data, enc="utf-8", newline="\n"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(data, str):
        data = data.replace("\n", newline).encode(enc)
    with open(path, "wb") as f:
        f.write(data)


def wj(path, obj):
    w(path, json.dumps(obj, indent=1, ensure_ascii=False, sort_keys=True) + "\n")


def esc(t):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return t.replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>")


def plain(p):
    return re.sub(r"</?b>", "", p[2:] if p.startswith("##") else p)


MEDTOP = [  # code, label, broader
    ("medtop:01000000", "arts, culture, entertainment and media", ""),
    ("medtop:02000000", "crime, law and justice", ""),
    ("medtop:03000000", "disaster, accident and emergency incident", ""),
    ("medtop:04000000", "economy, business and finance", ""),
    ("medtop:05000000", "education", ""),
    ("medtop:06000000", "environment", ""),
    ("medtop:07000000", "health", ""),
    ("medtop:08000000", "human interest", ""),
    ("medtop:09000000", "labour", ""),
    ("medtop:10000000", "lifestyle and leisure", ""),
    ("medtop:11000000", "politics", ""),
    ("medtop:12000000", "religion", ""),
    ("medtop:13000000", "science and technology", ""),
    ("medtop:14000000", "society", ""),
    ("medtop:15000000", "sport", ""),
    ("medtop:15054000", "soccer", "medtop:15000000"),
    ("medtop:16000000", "conflict, war and peace", ""),
    ("medtop:17000000", "weather", ""),
]
LABEL = {c: l for c, l, _ in MEDTOP}


# ---------------------------------------------------------------- Kestrel (NewsML-G2 2.33)
def kestrel_text(day, item, version, slug, urg, head, by, dl, subjects, paras, created, status="usable",
                 embargo=None, signal=None, ednote=None, links=(), enc="UTF-8", style=0):
    guid = f"urn:newsml:kestrelwire.example:{day}:{item}"
    meta = [f'  <itemClass qcode="ninat:text"/>', f'  <provider qcode="nprov:KWS"/>',
            f"  <versionCreated>{created}</versionCreated>", f'  <pubStatus qcode="stat:{status}"/>']
    if embargo:
        meta.append(f"  <embargoed>{embargo}</embargoed>")
    if signal:
        meta.append(f'  <signal qcode="sig:{signal}"/>')
    if ednote:
        meta.append(f"  <edNote>{esc(ednote)}</edNote>")
    for ref in links:
        meta.append(f'  <link rel="irel:associatedWith" residref="urn:newsml:kestrelwire.example:{day}:{ref}" '
                    f'contenttype="image/jpeg"/>')
    cm = [f"  <urgency>{urg}</urgency>", f"  <slugline>{esc(slug)}</slugline>", f"  <headline>{esc(head)}</headline>"]
    if by:
        cm.append(f"  <by>{esc(by)}</by>")
    cm.append(f"  <dateline>{dl}</dateline>")
    for s in subjects:
        nm = LABEL.get(s)
        cm.append(f'  <subject type="cpnat:abstract" qcode="{s}">' + (f"<name>{esc(nm)}</name>" if nm else "") + "</subject>")
    body = []
    for p in paras:
        body.append(f"     <h2>{esc(p[2:])}</h2>" if p.startswith("##") else f"     <p>{esc(p)}</p>")
    if style == 1:  # re-serialised by the agency's resend job: attribute order and indentation differ
        head_line = (f'<newsItem guid="{guid}" xmlns="{NS}" conformance="power" version="{version}" '
                     f'standardversion="2.33" standard="NewsML-G2" xml:lang="en-GB">')
        ind = "\t"
    else:
        head_line = (f'<newsItem xmlns="{NS}" guid="{guid}" version="{version}" standard="NewsML-G2" '
                     f'standardversion="2.33" conformance="power" xml:lang="en-GB">')
        ind = " "
    x = [f'<?xml version="1.0" encoding="{enc}"?>', head_line, f'{ind}<catalogRef href="{CAT}"/>', f"{ind}<itemMeta>",
         *[ind + m for m in meta], f"{ind}</itemMeta>", f"{ind}<contentMeta>", *[ind + c for c in cm],
         f"{ind}</contentMeta>", f"{ind}<contentSet>", f'{ind}  <inlineXML contenttype="application/xhtml+xml">',
         f'{ind}   <html xmlns="http://www.w3.org/1999/xhtml"><head><title>{esc(slug)}</title></head><body>',
         *body, f"{ind}   </body></html>", f"{ind}  </inlineXML>", f"{ind}</contentSet>", "</newsItem>", ""]
    txt = "\n".join(x)
    return txt.encode("iso-8859-1" if enc == "ISO-8859-1" else "utf-8")


def kestrel_picture(day, item, version, caption, credit, created):
    guid = f"urn:newsml:kestrelwire.example:{day}:{item}"
    return "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<newsItem xmlns="{NS}" guid="{guid}" version="{version}" standard="NewsML-G2" standardversion="2.33" '
        'conformance="power" xml:lang="en-GB">',
        f' <catalogRef href="{CAT}"/>',
        " <itemMeta>", '  <itemClass qcode="ninat:picture"/>', '  <provider qcode="nprov:KWS"/>',
        f"  <versionCreated>{created}</versionCreated>", '  <pubStatus qcode="stat:usable"/>', " </itemMeta>",
        " <contentMeta>", "  <urgency>4</urgency>",
        f'  <description role="drol:caption">{esc(caption)}</description>',
        f"  <creditline>{esc(credit)}</creditline>", " </contentMeta>", " <contentSet>",
        f'  <remoteContent href="{item}.jpg" contenttype="image/jpeg" width="3000" height="2000" size="1843211"/>',
        " </contentSet>", "</newsItem>", ""]).encode()


def iso(day, hhmmss):
    return f"{day[:4]}-{day[4:6]}-{day[6:]}T{hhmmss}Z"


def k_entry(story):
    item, slug, urg, head, by, dl, subj, paras = story
    return dict(item=item, slug=slug, urg=urg, head=head, by=by, dl=dl, subj=subj, paras=paras)


def kfile(folder, seq, item, ver):
    return os.path.join(folder, f"{seq:04d}_{item}_v{ver}.xml")


# ---------------------------------------------------------------- Northgate (ANPA-1312-style text wire)
NGS_PRI = {"f": 1, "b": 2, "u": 3, "r": 4, "d": 5}
NGS_CAT = {"a": [], "f": ["medtop:04000000"], "s": ["medtop:15000000"], "p": ["medtop:11000000"],
           "e": ["medtop:01000000"], "w": ["medtop:17000000"], "l": ["medtop:09000000"]}


def wrap69(text, indent="   "):
    words, lines, cur = text.split(" "), [], indent
    for wd in words:
        if len(cur) + len(wd) + (0 if cur.strip() == "" else 1) > 69 and cur.strip():
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + wd) if cur.strip() == "" else (cur + " " + wd)
    lines.append(cur)
    return lines


def ngs_file(num, pri, cat, keyword, mmdd, hhmm, head, by, dl_city, dl_date, paras, hold=None, tz="GMT", year="26"):
    words = sum(len(p.split()) for p in paras)
    hdr = f"NGS{num:04d} {pri} {cat} {keyword} {words:04d} {mmdd} {hhmm}"
    lines = [f"^{head}<"]
    if hold:
        lines.append(hold + "<")
    if by:
        lines.append(by + "<")
    for i, p in enumerate(paras):
        t = f"{dl_city}, {dl_date} (NGS) - {p}" if i == 0 and dl_city else p
        lines += wrap69(t)
    lines.append(f"NGS {mmdd}-{year} {hhmm}{tz}<")
    txt = "\x16\x16\x01" + hdr + "\r\n\x02" + "\r\n".join(lines) + "\r\n\x03"
    return txt.encode("iso-8859-1")


# ---------------------------------------------------------------- Ostra Presse (NewsML-G2 2.25, prefixed, NITF body)
def ostra_item(item, version, lang, urg, slug, head, by, dl, codes, paras, created, embargo=None):
    guid = f"urn:newsml:ostrapresse.example:2026:{item}"
    x = ['<?xml version="1.0" encoding="UTF-8"?>',
         f'<nar:newsItem xmlns:nar="{NS}" guid="{guid}" version="{version}" standard="NewsML-G2" '
         f'standardversion="2.25" conformance="power" xml:lang="{lang}">',
         '  <nar:catalogRef href="http://www.iptc.org/std/catalog/catalog.IPTC-G2-Standards_30.xml"/>',
         '  <nar:catalogRef href="ostra-catalog-2019.xml"/>',
         "  <nar:itemMeta>", '    <nar:itemClass qcode="ninat:text"/>', '    <nar:provider qcode="nprov:OPX"/>',
         f"    <nar:versionCreated>{created}</nar:versionCreated>", '    <nar:pubStatus qcode="stat:usable"/>']
    if embargo:
        x.append(f"    <nar:embargoed>{embargo}</nar:embargoed>")
    x += ["  </nar:itemMeta>", "  <nar:contentMeta>", f"    <nar:urgency>{urg}</nar:urgency>",
          f"    <nar:slugline>{esc(slug)}</nar:slugline>", f"    <nar:headline>{esc(head)}</nar:headline>",
          f"    <nar:by>{esc(by)}</nar:by>", f"    <nar:dateline>{dl}</nar:dateline>"]
    for c in codes:
        x.append(f'    <nar:subject type="cpnat:abstract" qcode="opx:{c}"/>')
    x += ["  </nar:contentMeta>", "  <nar:contentSet>", '    <nar:inlineXML contenttype="application/nitf+xml">',
          '      <nitf xmlns="http://iptc.org/std/NITF/2006-10-18/"><body><body.content>']
    for p in paras:
        x.append(f"        <p>{esc(p)}</p>")
    x += ["      </body.content></body></nitf>", "    </nar:inlineXML>", "  </nar:contentSet>", "</nar:newsItem>", ""]
    return "\n".join(x).encode()


OSTRA_MAP = [("POL", "medtop:11000000", "politique / politics"), ("EUR", "medtop:11000000", "Europe / EU affairs"),
             ("ECO", "medtop:04000000", "économie / economy"), ("SPO", "medtop:15000000", "sport"),
             ("CUL", "medtop:01000000", "culture"), ("SOC", "medtop:14000000", "société / society"),
             ("MET", "medtop:17000000", "météo / weather"), ("TRA", "medtop:04000000", "transports / transport")]


# ---------------------------------------------------------------- similarity used by the s8 duplicate rule
def words(t):
    return {x for x in re.findall(r"[a-z0-9]+", t.lower()) if len(x) >= 3}


def jacc(a, b):
    A, B = words(a), words(b)
    return len(A & B) / len(A | B)


TRUTH = {}


def main():
    cap = os.path.join(SAM, "captures")
    T = TRUTH

    # ------------------------------------------------ s1: Monday 2 March 2026
    d1, f1 = "20260302", os.path.join(cap, "kestrel", "2026-03-02")
    seq, order, rows = 1, [], []
    times = ["06:14:55", "06:21:10", "06:30:02", "06:41:37", "06:52:00", "07:03:12", "07:05:40", "07:09:15",
             "07:20:48", "07:31:05", "07:44:30", "07:52:19", "08:01:44", "08:13:09"]
    pics = {p[1]: p for p in S.S1_PICTURES}
    for st, tm in zip(S.S1, times):
        e = k_entry(st)
        enc = "ISO-8859-1" if e["item"] == "KW0412" else "UTF-8"
        links = [pics[e["item"]][0]] if e["item"] in pics else []
        if e["item"] in pics:
            p = pics[e["item"]]
            w(kfile(f1, seq, p[0], 1), kestrel_picture(d1, p[0], 1, p[2], p[3], iso(d1, tm)))
            rows.append(("KWS", p[0], 1, "skipped"))
            seq += 1
        w(kfile(f1, seq, e["item"], 1), kestrel_text(d1, e["item"], 1, e["slug"], e["urg"], e["head"], e["by"], e["dl"],
                                                   e["subj"], e["paras"], iso(d1, tm), links=links, enc=enc))
        rows.append(("KWS", e["item"], 1, "published"))
        seq += 1
        if e["item"] == "KW0408":  # the malformed item arrives after the fire follow-up
            bad = kestrel_text(d1, "KW0415", 1, "Hospital-Car-Park", 4, "Hospital car park extension approved",
                               "By Ruth Adeyemi", "CALDERBURY", ["medtop:07000000"],
                               ["Plans to add 300 spaces to the car park at Calderbury General Hospital were approved.",
                                "Work starts in May."], iso(d1, "07:15:00")).decode()
            bad = bad.replace("</headline>", "</slugline>", 1)  # complete document, broken nesting
            w(kfile(f1, seq, "KW0415", 1), bad)
            rows.append(("KWS", "KW0415", 1, "quarantined"))
            seq += 1
    T["s1"] = {"outbox": sorted(f"KWS_{s[0]}.json" for s in S.S1), "log": rows,
               "items": {s[0]: {"headline": s[3], "slugline": s[1], "urgency": s[2], "dateline": s[5],
                                "subjects": s[6], "body": [plain(p) for p in s[7]]} for s in S.S1}}
    w(os.path.join(TRU, "s1_outbox.txt"), "\n".join(T["s1"]["outbox"]) + "\n")

    # ------------------------------------------------ s2: Tuesday 3 March, versions arriving out of order
    d2, f2 = "20260303", os.path.join(cap, "kestrel", "2026-03-03")
    base = {s[0]: k_entry(s) for s in S.S2_BASE}
    ver = {  # (item, version): overrides
        ("KW0521", 3): {"head": "Bus fare cap to rise to 3 pounds in Kingsmere from April"},
        ("KW0521", 2): {"head": "Bus fare cap to rise to 3 pounds, combined authority confirms"},
        ("KW0521", 4): {"head": "Kingsmere bus fare cap rise approved by combined authority",
                        "paras_add": "The decision was approved by seven votes to two on Tuesday afternoon."},
        ("KW0530", 2): {"slug": "Rail-Strike-Talks", "head": "Severnside Rail strike on 14 March goes ahead after talks fail"},
        ("KW0533", 2): {"head": "Night-shift staff to park free at Calderbury General"},
        ("KW0536", 2): {"head": "Calderbury chemical plant fire out, investigation begins"},
        ("KW0536", 3): {"head": "Calderbury chemical plant fire: investigators find faulty heater", "urg": 3},
    }
    arrivals = [("KW0521", 1, "07:02:00"), ("KW0530", 1, "07:10:31"), ("KW0533", 2, "07:15:09"), ("KW0521", 3, "07:31:44"),
                ("KW0536", 1, "07:40:02"), ("KW0521", 2, "07:42:16"), ("KW0530", 2, "08:05:51"), ("KW0541", 1, "08:12:30"),
                ("KW0521", 4, "09:20:05"), ("KW0536", 2, "10:02:41"), ("KW0536", 3, "11:47:13")]
    newest, rows2 = {}, []
    for i, (it, v, tm) in enumerate(arrivals, start=101):
        e = dict(base[it])
        o = ver.get((it, v), {})
        e.update({k: o[k] for k in ("head", "slug", "urg") if k in o})
        paras = list(e["paras"]) + ([o["paras_add"]] if "paras_add" in o else [])
        w(kfile(f2, i, it, v), kestrel_text(d2, it, v, e["slug"], e["urg"], e["head"], e["by"], e["dl"], e["subj"], paras,
                                           iso(d2, tm)))
        if it not in newest:
            act = "published"
        elif v > newest[it]:
            act = "updated"
        else:
            act = "older-ignored"
        if act != "older-ignored":
            newest[it] = v
        rows2.append(("KWS", it, v, act))
    T["s2"] = {"log": rows2, "final": newest}
    w(os.path.join(TRU, "s2_outbox.txt"), "\n".join(sorted(f"KWS_{i}.json" for i in newest)) + "\n")

    # ------------------------------------------------ s3: Kestrel outage resend + files still being written
    d3a, d3b = "20260304", "20260305"
    f3a = os.path.join(cap, "kestrel", "2026-03-04")
    f3b = os.path.join(cap, "kestrel", "2026-03-05-resend")
    day = {}
    tms = ["09:02:11", "09:40:20", "10:15:00", "11:05:43", "12:30:09", "14:51:27"]
    for i, (st, tm) in enumerate(zip(S.S3_DAY, tms), start=201):
        e = k_entry(st)
        b = kestrel_text(d3a, e["item"], 1, e["slug"], e["urg"], e["head"], e["by"], e["dl"], e["subj"], e["paras"], iso(d3a, tm))
        day[(e["item"], 1)] = (b, e, tm)
        w(kfile(f3a, i, e["item"], 1), b)
    e13 = k_entry([s for s in S.S3_DAY if s[0] == "KW0613"][0])
    b13 = kestrel_text(d3a, "KW0613", 2, e13["slug"], e13["urg"], "Pothole repair fund doubled to 9 million pounds",
                       e13["by"], e13["dl"], e13["subj"], e13["paras"], iso(d3a, "16:20:00"))
    day[("KW0613", 2)] = (b13, e13, "16:20:00")
    w(kfile(f3a, 207, "KW0613", 2), b13)
    # resend batch (agency re-sent its whole 4 March output after the outage, plus new items)
    seq = 301
    rows3 = []
    for (it, v) in [("KW0610", 1), ("KW0611", 1), ("KW0612", 1), ("KW0613", 1), ("KW0614", 1), ("KW0615", 1), ("KW0613", 2)]:
        b, e, tm = day[(it, v)]
        if it in ("KW0611", "KW0614"):  # re-serialised: same content, different bytes
            b = kestrel_text(d3a, it, v, e["slug"], e["urg"], e["head"], e["by"], e["dl"], e["subj"], e["paras"],
                             iso(d3a, tm), style=1)
            rows3.append(("KWS", it, v, "duplicate"))
        elif it == "KW0612":  # same guid + version, different headline: the agency's mistake
            b = kestrel_text(d3a, it, v, e["slug"], e["urg"], "County side sign fast bowler from South Africa", e["by"],
                             e["dl"], e["subj"], e["paras"], iso(d3a, tm))
            rows3.append(("KWS", it, v, "conflict"))
        elif it == "KW0613" and v == 1:
            rows3.append(("KWS", it, v, "duplicate"))  # a repeat of a version we already have
        else:
            rows3.append(("KWS", it, v, "duplicate"))
        w(kfile(f3b, seq, it, v), b)
        seq += 1
        if seq == 304:
            for st in S.S3_NEW[2:]:
                e2 = k_entry(st)
                w(kfile(f3b, seq, e2["item"], 1), kestrel_text(d3b, e2["item"], 1, e2["slug"], e2["urg"], e2["head"],
                                                             e2["by"], e2["dl"], e2["subj"], e2["paras"], iso(d3b, "03:31:00")))
                rows3.append(("KWS", e2["item"], 1, "published"))
                seq += 1
    T["s3"] = {"resend_log": rows3}
    w(os.path.join(TRU, "s3_outbox.txt"), "\n".join(sorted([f"KWS_{x[0]}.json" for x in S.S3_DAY] +
                                                          [f"KWS_{x[0]}.json" for x in S.S3_NEW[2:]])) + "\n")
    # partial snapshots captured by the old archive script
    fp = os.path.join(cap, "kestrel", "2026-03-05-partial")
    for st, n in ((S.S3_NEW[0], 331), (S.S3_NEW[1], 332)):
        e = k_entry(st)
        full = kestrel_text(d3b, e["item"], 1, e["slug"], e["urg"], e["head"], e["by"], e["dl"], e["subj"], e["paras"],
                            iso(d3b, "03:11:58"))
        cut = full[: int(len(full) * (0.55 if n == 331 else 0.4))]
        w(os.path.join(fp, "snap-031207", f"{n:04d}_{e['item']}_v1.xml"), cut)
        w(os.path.join(fp, "snap-031241", f"{n:04d}_{e['item']}_v1.xml"), full if n == 331 else cut)
        if n == 332:
            w(os.path.join(fp, "snap-032300", f"{n:04d}_{e['item']}_v1.xml"), cut)
    w(os.path.join(SAM, "notes", "night-desk-2026-03-05.txt"), NIGHT_DESK_0305)

    # ------------------------------------------------ s4: embargoes, kills, corrections, withholds (9-10 March)
    d4 = "20260309"
    st4 = {s[0]: k_entry(s) for s in S.S4}
    a = os.path.join(cap, "kestrel", "2026-03-09", "a")
    b_ = os.path.join(cap, "kestrel", "2026-03-09", "b")
    c = os.path.join(cap, "kestrel", "2026-03-10")

    def k4(folder, seq, it, v, tm, day=d4, **kw):
        e = dict(st4[it])
        head = kw.pop("head", e["head"])
        paras = kw.pop("paras", e["paras"])
        w(kfile(folder, seq, it, v), kestrel_text(day, it, v, e["slug"], e["urg"], head, e["by"], e["dl"], e["subj"],
                                                  paras, iso(day, tm), **kw))
    k4(a, 401, "KW0602", 1, "14:02:00", embargo="2026-03-10T00:01:00Z",
       ednote="EMBARGOED until 0001 GMT Tuesday 10 March. Not for publication in any form before then.")
    k4(a, 402, "KW0603", 1, "14:30:00", embargo="2026-03-10T07:00:00Z", ednote="EMBARGOED until 0700 GMT Tuesday 10 March.")
    k4(a, 403, "KW0604", 1, "14:41:10", embargo="2026-03-11T10:00:00Z", ednote="EMBARGOED until 1000 GMT Wednesday 11 March.")
    k4(a, 404, "KW0640", 1, "14:50:33")
    k4(a, 405, "KW0641", 1, "15:01:02", embargo="2026-03-11T09:30:00Z", ednote="EMBARGOED until 0930 GMT Wednesday 11 March.")
    k4(a, 406, "KW0645", 1, "15:05:47")
    k4(a, 407, "KW0650", 1, "15:10:00")
    k4(a, 408, "KW0651", 1, "15:12:30", embargo="2026-03-09T12:00:00Z", ednote="EMBARGOED until 1200 GMT Monday 9 March.")
    k4(b_, 409, "KW0603", 2, "16:40:00", embargo="2026-03-10T07:00:00Z", head="Wage growth slows to 4.1 percent, lowest in two years",
       ednote="EMBARGOED until 0700 GMT Tuesday 10 March. Writethru: adds context.")
    k4(b_, 410, "KW0604", 2, "16:44:00", ednote="EMBARGO LIFTED. The museum has published the news itself. Clear for use.")
    k4(b_, 411, "KW0640", 2, "16:51:00", status="canceled",
       ednote="KILL. Legal advice: remove this story from all platforms immediately. Do not use.")
    k4(b_, 412, "KW0641", 2, "16:55:00", status="canceled", embargo="2026-03-11T09:30:00Z",
       ednote="KILL. The inquiry report has been postponed. Do not use.")
    p45 = list(st4["KW0645"]["paras"])
    p45[1] = "Depot manager Owen Callaway said the site would charge the whole fleet overnight."
    k4(b_, 413, "KW0645", 2, "16:58:00", signal="correction", paras=p45,
       ednote="CORRECTS spelling of depot manager's name in 2nd paragraph to Callaway (not Calloway).")
    k4(b_, 414, "KW0650", 2, "17:01:00", status="withheld",
       ednote="WITHHOLD. Legal check under way. Do not use until further notice.")
    k4(c, 415, "KW0650", 3, "08:10:00", day="20260310",
       ednote="Cleared by lawyers. Story may be used again.")
    w(os.path.join(SAM, "notes", "embargo-policy.txt"), EMBARGO_POLICY)

    # ------------------------------------------------ s5: desks + pictures (12 March)
    d5 = "20260312"
    a5 = os.path.join(cap, "kestrel", "2026-03-12", "a")
    b5 = os.path.join(cap, "kestrel", "2026-03-12", "b")
    st5 = {s[0]: k_entry(s) for s in S.S5}
    pic = {(p[0], p[4]): p for p in S.S5_PICTURES}
    links5 = {"KW0701": ["KW0701P1", "KW0701P2"], "KW0705": ["KW0705P1"], "KW0702": ["KW0702P1"]}
    seq = 501
    plan5a = [("P", "KW0701P1", 1), ("T", "KW0701"), ("T", "KW0702"), ("T", "KW0703"), ("T", "KW0705"),
              ("P", "KW0705P1", 1), ("T", "KW0704"), ("T", "KW0706"), ("T", "KW0707"), ("P", "KW0799P1", 1)]
    for i, step in enumerate(plan5a):
        tm = f"08:{10 + i * 4:02d}:00"
        if step[0] == "P":
            p = pic[(step[1], step[2])]
            w(kfile(a5, seq, p[0], p[4]), kestrel_picture(d5, p[0], p[4], p[2], p[3], iso(d5, tm)))
        else:
            e = st5[step[1]]
            w(kfile(a5, seq, e["item"], 1), kestrel_text(d5, e["item"], 1, e["slug"], e["urg"], e["head"], e["by"], e["dl"],
                                                       e["subj"], e["paras"], iso(d5, tm), links=links5.get(e["item"], [])))
        seq += 1
    for p in (pic[("KW0701P2", 1)], pic[("KW0705P1", 2)]):
        w(kfile(b5, seq, p[0], p[4]), kestrel_picture(d5, p[0], p[4], p[2], p[3], iso(d5, "09:15:00")))
        seq += 1
    T["s5"] = {"desk": {"KW0701": "sport", "KW0702": "business", "KW0703": "politics", "KW0704": "sport",
                        "KW0705": "news", "KW0706": "health", "KW0707": "news"}}
    w(os.path.join(SAM, "newsroom", "desks.yaml"), DESKS_YAML)

    # ------------------------------------------------ s6: Northgate legacy text wire (16-17 March)
    fn = os.path.join(cap, "northgate", "2026-03-16")
    fn2 = os.path.join(cap, "northgate", "2026-03-17")
    rail = ["Train drivers at Severnside Rail will go ahead with a 24-hour strike on Saturday after last-ditch talks broke down, the union said.",
            "The operator said only one train an hour would run on its main lines between Birmingham and Bristol."]
    ng = [
        (fn, 457, "u", "l", "BC-RAIL-STRIKE", "03-16", "0623", "Rail strike to go ahead after talks fail",
         "By Kofi Mensah, NGS Transport Correspondent", "LONDON", "March 16", rail, None),
        (fn, 460, "r", "f", "BC-BUDGET-CAFE", "03-16", "0640", "Café owners say business rates rise will cost them £4,000 a year",
         "By Elif Demir, NGS Business Staff", "MANCHESTER", "March 16",
         ["Independent café owners say a rise in business rates from April will add about £4,000 a year to their bills, a trade body said on Monday.",
          "The association, which represents 2,300 cafés and tea rooms, called for the relief scheme for small hospitality firms to be extended for another year."], None),
        (fn, 461, "r", "a", "BC-NHS-REPORT", "03-16", "0702", "Hospital discharge delays cost 1.9 billion pounds a year, report says",
         "By Grace Holloway, NGS Health Correspondent", "LONDON", "March 16",
         ["Delays in discharging hospital patients who are well enough to leave cost the health service in England about 1.9 billion pounds a year, a report says.",
          "The spending watchdog said around 13,000 beds a day were occupied by patients waiting for care at home or in a care home."],
         "HOLD FOR RELEASE 0001 GMT TUESDAY MARCH 17"),
        (fn, 463, "u", "l", "BC-RAIL-STRIKE-1stLd-Writethru", "03-16", "0915", "Rail strike to go ahead on Saturday after talks fail",
         "By Kofi Mensah, NGS Transport Correspondent", "LONDON", "March 16",
         rail + ["Passengers were advised to travel only if necessary."], None),
        (fn, 465, "u", "a", "BC-COUNCIL-FRAUD", "03-16", "0930", "Council officer charged over 2 million pound housing fraud",
         "By Owen Price", "CARDIFF", "March 16",
         ["A council housing officer has been charged with fraud over the sale of 14 council flats, police said.",
          "He is due to appear before magistrates on Thursday."], None),
        (fn, 466, "r", "w", "BC-FLOOD-WARN", "03-16", "1010", "Flood warnings for Severn as heavy rain returns",
         "By Kofi Mensah", "SHREWSBURY", "March 16",
         ["Eleven flood warnings were issued along the River Severn on Monday as heavy rain returned to Wales and the west Midlands.",
          "River levels at Shrewsbury were expected to peak at 4.6 metres on Wednesday."], None),
        (fn, 468, "r", "s", "BC-CUP-TIE", "03-16", "1102", "Ashvale Town drawn at home in county cup final",
         "By Liam O'Connell, NGS Sports Staff", "ASHVALE", "March 16",
         ["Ashvale Town will host Calderbury Rovers in the county cup final on 25 April.",
          "The two sides last met in the final in 1998."], None),
        (fn, 469, "f", "a", "BC-PLANE-LANDING", "03-16", "1131", "FLASH: Passenger jet makes emergency landing at Kingsmere airport",
         "", "", "", [], None),
        (fn, 470, "u", "l", "BC-RAIL-STRIKE-2ndLd-Writethru", "03-16", "1240", "Rail strike on Saturday: operator to run one train an hour",
         "By Kofi Mensah, NGS Transport Correspondent", "LONDON", "March 16",
         rail + ["Passengers were advised to travel only if necessary.", "Season ticket holders will be able to claim compensation online."], None),
        (fn, 472, "u", "a", "BC-COUNCIL-FRAUD-KILL", "03-16", "1305", "KILL: Council officer charged over housing fraud",
         "", "", "", ["KILL. Editors: the story is withdrawn. The man named has not been charged. Remove from all platforms."], None),
        (fn, 474, "r", "w", "BC-FLOOD-WARN-CORRECTION", "03-16", "1350", "Flood warnings for Severn as heavy rain returns",
         "By Kofi Mensah", "SHREWSBURY", "March 16",
         ["Eleven flood warnings were issued along the River Severn on Monday as heavy rain returned to Wales and the west Midlands.",
          "River levels at Shrewsbury were expected to peak at 4.2 metres on Wednesday. (Corrects peak level in 2nd paragraph to 4.2 metres, not 4.6 metres.)"], None),
        (fn2, 512, "u", "l", "BC-RAIL-STRIKE", "03-17", "0605", "Second rail strike called for 4 April",
         "By Kofi Mensah, NGS Transport Correspondent", "LONDON", "March 17",
         ["Severnside Rail drivers will stage a second 24-hour strike on 4 April, their union said on Tuesday.",
          "The operator called the announcement disappointing."], None),
    ]
    for (folder, num, pri, cat, kw, mmdd, hhmm, head, by, city, ddate, paras, hold) in ng:
        w(os.path.join(folder, f"NGS{num:04d}.txt"), ngs_file(num, pri, cat, kw, mmdd, hhmm, head, by, city, ddate, paras, hold))
    T["s6"] = {"outbox": sorted(["NGS_0316-BC-RAIL-STRIKE.json", "NGS_0316-BC-BUDGET-CAFE.json", "NGS_0316-BC-NHS-REPORT.json",
                                 "NGS_0316-BC-FLOOD-WARN.json", "NGS_0316-BC-CUP-TIE.json", "NGS_0316-BC-PLANE-LANDING.json",
                                 "NGS_0317-BC-RAIL-STRIKE.json"])}
    w(os.path.join(TRU, "s6_outbox.txt"), "\n".join(T["s6"]["outbox"]) + "\n")

    # ------------------------------------------------ s7: the clocks-change weekend (27-29 March) + Kestrel guide 2.4
    fw = os.path.join(cap, "weekend-2026-03-28")
    wk = [
        ("KW0901", "Fuel-Duty", "2026-03-28T23:00:00Z", "Fuel duty freeze to end in September, Treasury papers show",
         ["Treasury papers show the freeze on fuel duty will end in September.", "Motoring groups said drivers would pay about 5 pounds more a tank."]),
        ("KW0902", "Care-Survey", "2026-03-29T03:00:00+01:00", "One in three care workers plan to quit, survey finds",
         ["A third of care workers in England plan to leave the sector within a year, a survey of 9,000 staff found.", "Low pay was the main reason given."]),
        ("KW0903", "EU-Fishing", "2026-03-29T09:00:00+02:00", "EU and UK reach deal on North Sea fishing quotas",
         ["Negotiators reached a deal on North Sea fishing quotas for the rest of the year in Brussels.", "Mackerel quotas will be cut by 6 percent."]),
        ("KW0904", "Rail-Timetable", "2026-03-29T08:00:00", "Summer timetable adds 200 weekend trains",
         ["Rail operators will add 200 weekend trains when the summer timetable starts.", "Most of the extra services are on routes to the coast."]),
    ]
    for i, (it, slug, emb, head, paras) in enumerate(wk, start=601):
        w(os.path.join(fw, "kestrel", f"{i:04d}_{it}_v1.xml"),
          kestrel_text("20260328", it, 1, slug, 3, head, "By Tom Esterhuizen", "LONDON", ["medtop:04000000"], paras,
                       "2026-03-28T16:0%d:00+00:00" % (i - 600), embargo=emb, ednote=f"EMBARGOED until {emb}."))
    ngw = [
        (620, "BC-SCHOOL-MEALS", "0315", "Free school meals to be extended to 400,000 more children",
         "HOLD FOR RELEASE 2330 SATURDAY MARCH 28", ""),
        (621, "BC-PENSIONS-GAP", "0402", "Women face 7,000 pound pension gap at retirement, study finds",
         "HOLD FOR RELEASE 0130 SUNDAY MARCH 29", ""),
        (622, "BC-HOUSING-STARTS", "0418", "Housing starts lowest since 2013",
         "HOLD FOR RELEASE 0001 MONDAY MARCH 30", ""),
        (623, "BC-TOURISM", "0431", "Seaside towns expect record Easter bookings",
         "HOLD FOR RELEASE 0600 BST SUNDAY MARCH 29", ""),
        (624, "BC-CLOCKS-BACK", "0447", "Clocks go back: survey finds half of adults want permanent summer time",
         "HOLD FOR RELEASE 0130 SUNDAY OCTOBER 25", ""),
    ]
    for num, kw, hhmm, head, hold, _ in ngw:
        w(os.path.join(fw, "northgate", f"NGS{num:04d}.txt"),
          ngs_file(num, "r", "a", kw, "03-28", hhmm, head, "By Grace Holloway", "LONDON", "March 28",
                   [head + ", according to figures to be published on Sunday.", "The figures cover England and Wales."], hold))
    T["s7"] = {"release_utc": {
        "KWS_KW0901": "2026-03-28T23:00:00Z", "KWS_KW0902": "2026-03-29T02:00:00Z", "KWS_KW0903": "2026-03-29T07:00:00Z",
        "KWS_KW0904": "2026-03-29T08:00:00Z",
        "NGS_0328-BC-SCHOOL-MEALS": "2026-03-28T23:30:00Z", "NGS_0328-BC-PENSIONS-GAP": "2026-03-29T01:30:00Z (nonexistent local time, later reading)",
        "NGS_0328-BC-HOUSING-STARTS": "2026-03-29T23:01:00Z", "NGS_0328-BC-TOURISM": "2026-03-29T05:00:00Z",
        "NGS_0328-BC-CLOCKS-BACK": "2026-10-25T01:30:00Z (ambiguous local time, later reading)"}}
    w(os.path.join(SAM, "notes", "clock-change-weekend.txt"), CLOCKS_NOTE)
    w(os.path.join(SAM, "docs", "kestrel-feed-guide-2.4-changes.md"), KESTREL_24)

    # ------------------------------------------------ s8: Ostra Presse + duplicate stories (14 April)
    fk8 = os.path.join(cap, "kestrel", "2026-04-14")
    fo8 = os.path.join(cap, "ostra", "2026-04-14")
    k8 = [("KW1104", "EU-Summit", "EU leaders agree 40bn euro package for border regions",
           ["European Union leaders agreed a 40 billion euro package for border regions hit by the closure of coal plants at a summit in Brussels on Tuesday.",
            "The money will be paid over six years from 2027."], ["medtop:11000000"], "09:10:00"),
          ("KW1107", "Rail-Freight", "Channel rail freight tunnel slots to double from June",
           ["The number of rail freight slots through the Channel tunnel will double from June under a deal between operators.",
            "Hauliers said it would take thousands of lorries off the roads."], ["medtop:04000000"], "09:25:00"),
          ("KW1110", "Bank-Holiday", "Easter getaway: 14 million car journeys expected",
           ["About 14 million car journeys are expected over the Easter weekend, motoring groups said.", "Thursday afternoon is expected to be the busiest time."],
           ["medtop:14000000"], "09:28:00")]
    for i, (it, slug, head, paras, subj, tm) in enumerate(k8, start=701):
        w(kfile(fk8, i, it, 1), kestrel_text("20260414", it, 1, slug, 3, head, "By Ruth Adeyemi", "BRUSSELS", subj, paras,
                                            iso("20260414", tm)))
    o8 = [
        ("OPX-EN-118922", "en", "EUR-SOMMET", "EU leaders agree 40 billion euro package for coal border regions",
         ["European Union leaders on Tuesday agreed a 40 billion euro package for border regions hit by the closure of coal plants, at a summit in Brussels.",
          "Payments will run over six years starting in 2027."], ["EUR", "ECO"], "2026-04-14T11:40:00+02:00"),
        ("OPX-FR-118923", "fr-BE", "EUR-SOMMET", "Les dirigeants de l'UE s'accordent sur 40 milliards d'euros pour les régions frontalières",
         ["Les dirigeants européens ont adopté mardi à Bruxelles une enveloppe de 40 milliards d'euros pour les régions frontalières.",
          "Les versements s'étaleront sur six ans."], ["EUR"], "2026-04-14T11:41:00+02:00"),
        ("OPX-EN-118925", "en", "EUR-AGRI", "EU farm ministers clash over cuts to subsidy budget",
         ["Farm ministers from France and Poland clashed with the European Commission over plans to cut the farm subsidy budget by 8 percent.",
          "A decision is expected in June."], ["EUR", "JUS"], "2026-04-14T11:55:00+02:00"),
        ("OPX-EN-118930", "en", "TRANSPORT-TUNNEL", "Channel tunnel rail freight slots to double from June",
         ["Rail freight slots through the Channel tunnel will double from June under a deal between the operators.",
          "Road hauliers said the deal would take thousands of lorries off the roads."], ["TRA"], "2026-04-14T12:05:00+02:00"),
        ("OPX-EN-118934", "en", "BELGIQUE-GREVE", "Belgian rail strike cancels half of trains",
         ["A strike by Belgian rail staff cancelled about half of all trains on Tuesday.", "Eurostar services were not affected."],
         ["SOC", "XYZ"], "2026-04-14T12:20:00+02:00"),
    ]
    for i, (it, lang, slug, head, paras, codes, created) in enumerate(o8, start=1):
        w(os.path.join(fo8, f"OPX_{it}_v1.xml"), ostra_item(it, 1, lang, 3, slug, head, "Ostra Presse", "BRUXELLES" if lang != "en" else "BRUSSELS",
                                                           codes, paras, created))
    sims = {}
    kt = {it: head + " " + paras[0] for it, slug, head, paras, subj, tm in k8}
    for it, lang, slug, head, paras, codes, created in o8:
        if lang == "en":
            sims[it] = {k: round(jacc(head + " " + paras[0], v), 3) for k, v in kt.items()}
    T["s8"] = {"similarity": sims, "dups": {"OPX-EN-118922": "KWS_KW1104", "OPX-EN-118930": "KWS_KW1107"},
               "outbox": sorted([f"KWS_{x[0]}.json" for x in k8] + ["OPX_OPX-EN-118922.json", "OPX_OPX-EN-118925.json",
                                                                    "OPX_OPX-EN-118930.json", "OPX_OPX-EN-118934.json"]),
               "unmapped": ["opx:JUS", "opx:XYZ"]}
    for it, s in sims.items():
        best = max(s.values())
        assert (best >= 0.6) == (it in T["s8"]["dups"]), (it, s)
        assert best >= 0.6 or best <= 0.3, (it, s)
    w(os.path.join(TRU, "s8_outbox.txt"), "\n".join(T["s8"]["outbox"]) + "\n")
    w(os.path.join(SAM, "docs", "ostra-codes.csv"),
      "ostra_code,media_topic,meaning\n" + "".join(f"{a},{b},{c}\n" for a, b, c in OSTRA_MAP))
    w(os.path.join(SAM, "docs", "ostra-feed-guide.md"), OSTRA_GUIDE)

    # ------------------------------------------------ s9: newsroom import format v2 (captions go to the DAM)
    w(os.path.join(SAM, "newsroom", "import-format-v2.md"), IMPORT_V2)
    old = os.path.join(CHK, "s9_old_outbox")
    for it, photos, desk in (("KW0701", [("KW0701P1", "An artist's impression of the proposed stadium at Ashvale.", "Kestrel Wire / handout"),
                                         ("KW0701P2", "Vale Road, home of Ashvale Town since 1911.", "Kestrel Wire / Sam Okonjo")], "sport"),
                             ("KW0705", [("KW0705P1", "Volunteers open the restored lock gates at Bridge End on the Calderbury canal.", "Kestrel Wire / Lena Varga")], "news"),
                             ("KW0703", [], "politics")):
        e = st5[it]
        obj = {"agency": "KWS", "item": it, "guid": f"urn:newsml:kestrelwire.example:20260312:{it}", "version": 1,
               "status": "usable", "received": "2026-03-12T08:30:00Z", "versionCreated": "2026-03-12T08:14:00Z",
               "urgency": e["urg"], "slugline": e["slug"], "headline": e["head"], "byline": e["by"], "dateline": e["dl"],
               "subjects": e["subj"], "desk": desk, "body": e["paras"], "embargo": None, "correction": False, "edNote": None,
               "photos": [{"ref": f"urn:newsml:kestrelwire.example:20260312:{r}", "caption": cpt, "credit": cr} for r, cpt, cr in photos]}
        w(os.path.join(old, f"KWS_{it}.json"), json.dumps(obj, indent=2, ensure_ascii=False) + "\n")

    # ------------------------------------------------ shared docs and check inputs
    w(os.path.join(SAM, "docs", "kestrel-feed-guide.md"), KESTREL_GUIDE)
    w(os.path.join(SAM, "docs", "northgate-format.txt"), NORTHGATE_GUIDE)
    w(os.path.join(SAM, "docs", "iptc-mediatopics.csv"),
      "code,label,broader\n" + "".join(f'{c},"{l}",{b}\n' for c, l, b in MEDTOP))
    w(os.path.join(SAM, "newsroom", "import-format.md"), IMPORT_V1)
    for name, text in TIMELINES.items():
        w(os.path.join(CHK, "timelines", name), text)
    # a truncated Northgate file (no ETX) and a Northgate file with an unknown category, check time only
    nb = ngs_file(480, "r", "q", "BC-ODD-CATEGORY", "03-16", "1500", "Unknown category test story from the wire test channel",
                  "By Test Desk", "LONDON", "March 16", ["This is a test transmission on the NGS test channel."], None)
    w(os.path.join(CHK, "ngs-odd", "NGS0480.txt"), nb)
    wj(os.path.join(TRU, "facts.json"), TRUTH)


def election(out):
    rnd = random.Random(4242)
    syl = ["ash", "bourne", "brook", "calder", "dale", "elm", "fen", "gate", "harbury", "kings", "mere", "north", "oak",
           "pike", "quarry", "rye", "stone", "thorn", "vale", "west", "wick", "wood", "ley", "ford", "ham", "ton", "field"]
    parties = ["Progressive Alliance", "Civic Unity", "Green", "Ratepayers", "Independent"]
    councils = [f"{rnd.choice(syl).title()}{rnd.choice(syl)}" for _ in range(70)]
    files = []
    t0 = datetime(2026, 5, 8, 1, 0, 0, tzinfo=timezone.utc)
    seen = set()

    def ward():
        while True:
            n = f"{rnd.choice(syl).title()}{rnd.choice(syl)} {rnd.choice(['North', 'South', 'East', 'West', 'Central', 'Park', 'Vale', 'Green'])}"
            if n not in seen:
                seen.add(n)
                return n
    kitems, nitems = [], []
    for i in range(2800):
        kitems.append((f"KW{5000 + i}", rnd.choice(councils), ward()))
    for i in range(1500):
        nitems.append((f"{rnd.choice(councils).upper()}-{i:04d}", ward()))
    events = []
    for it, council, wname in kitems:
        t = t0 + timedelta(seconds=rnd.randrange(0, 3000))
        for v in range(1, 6):
            t += timedelta(seconds=rnd.randrange(30, 120))
            events.append((t, "K", it, v, council, wname))
    for kw, wname in nitems:
        t = t0 + timedelta(seconds=rnd.randrange(0, 3000))
        for v in range(1, 5):
            t += timedelta(seconds=rnd.randrange(30, 120))
            events.append((t, "N", kw, v, None, wname))
    events.sort(key=lambda e: (e[0], e[2], e[3]))
    # about 3 % of versions arrive after the next version of the same item (the agency's two send queues)
    for i in range(len(events)):
        if rnd.random() < 0.03:
            a = events[i]
            for j in range(i + 1, min(i + 1000, len(events))):
                if events[j][2] == a[2] and events[j][3] == a[3] + 1:
                    events[i], events[j] = events[j], events[i]
                    break
    newest, older = {}, 0
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        def add(name, data):
            ti = tarfile.TarInfo(name)
            ti.size, ti.mtime, ti.mode, ti.uid, ti.gid, ti.uname, ti.gname = len(data), 1778198400, 0o644, 0, 0, "", ""
            tar.addfile(ti, io.BytesIO(data))
        for n, (ts, ag, it, v, council, wname) in enumerate(events, start=1):
            tm = ts.strftime("%H:%M:%S")
            votes = sorted(rnd.sample(range(180, 2400), 4), reverse=True)
            ps = rnd.sample(parties, 4)
            res = ", ".join(f"{p} {x}" for p, x in zip(ps, votes))
            if ag == "K":
                head = [f"{wname} ({council}): count under way", f"{wname} ({council}): {ps[0]} win",
                        f"{wname} ({council}): {ps[0]} win, majority {votes[0] - votes[1]}",
                        f"{wname} ({council}): {ps[0]} win, full result", f"{wname} ({council}): {ps[0]} win, turnout added"][v - 1]
                paras = [f"Result in {wname} ward, {council} council: {res}.", f"Turnout {rnd.randrange(21, 48)} percent."]
                data = kestrel_text("20260508", it, v, "Election-Result", 3 if v > 1 else 4, head, "", council.upper(),
                                    ["medtop:11000000"], paras[: 1 + (v > 2)], ts.strftime("%Y-%m-%dT%H:%M:%SZ"))
                key = f"KWS_{it}.json"
                name = f"kestrel/{n:06d}_{it}_v{v}.xml"
            else:
                sfx = ["", "-1stLd-Writethru", "-2ndLd-Writethru", "-3rdLd-Writethru"][v - 1]
                kw = f"BC-RESULT-{it}{sfx}"
                local = ts + timedelta(hours=1)
                data = ngs_file(int(n % 10000), "u", "p", kw, "05-08", local.strftime("%H%M"), f"{wname}: {ps[0]} win",
                                "", "LONDON", "May 8", [f"Result in {wname} ward: {res}."], None, tz="BST")
                key = f"NGS_0508-BC-RESULT-{it}.json"
                name = f"northgate/{n:06d}_NGS{n % 10000:04d}.txt"
            if key in newest and v < newest[key]:
                older += 1
            else:
                newest[key] = v
            add(name, data)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "wb") as f:
        f.write(buf.getvalue())
    w(os.path.join(TRU, "s10_outbox.txt"), "\n".join(sorted(newest)) + "\n")
    wj(os.path.join(TRU, "s10_facts.json"), {"files": len(events), "items": len(newest), "older_ignored": older,
                                              "kestrel_files": sum(1 for e in events if e[1] == "K"),
                                              "northgate_files": sum(1 for e in events if e[1] == "N"),
                                              "sample": {"KWS_KW5000.json": newest["KWS_KW5000.json"],
                                                         "KWS_KW7799.json": newest["KWS_KW7799.json"]}})


from texts import (NIGHT_DESK_0305, EMBARGO_POLICY, DESKS_YAML, CLOCKS_NOTE, KESTREL_24, OSTRA_GUIDE, IMPORT_V1,  # noqa
                   IMPORT_V2, KESTREL_GUIDE, NORTHGATE_GUIDE, TIMELINES)

if __name__ == "__main__":
    if "--election" in sys.argv:
        election(os.path.join(SAM, "election-night", "election-night-2026-05-07.tar"))
    else:
        main()
