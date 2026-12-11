#!/usr/bin/env python3
"""Yusuf's production folder for readorder (ranked-accessibility-reading-order-editor) + truth. Stdlib only, deterministic.

  python3 -I gen/epubgen.py --out samples --truth truth --check-inputs check_inputs

Writes an EPUB 3 of an invented field-ecology textbook chapter as a typesetting vendor delivered it (unzipped and
zipped), the vendor's revision, the production system's move lists and Yusuf's rules. Truth is computed with
xml.etree on the same XHTML, following the rules in production/README_yusuf.txt.
"""
import argparse
import csv
import json
import re
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET

XH = "http://www.w3.org/1999/xhtml"
EP = "http://www.idpf.org/2007/ops"
BLOCKS = {"h1", "h2", "h3", "h4", "p", "figure", "figcaption", "aside", "div", "li", "blockquote", "table"}
ZDATE = (2026, 11, 20, 9, 0, 0)

# ------------------------------------------------------------------------------------------------ chapter text
CH3 = [
    ("h1", "h3", {}, "3 Sampling Along Transects"),
    ("p", "p3-0-1", {}, "A transect is the simplest repeatable sample a field ecologist can take: a line fixed at both "
     "ends, walked the same way every season, read at the same intervals. This chapter shows how to lay one out, how "
     "to record what you find along it, and how to turn those records into cover estimates you can defend."),
    ("section", "sec3-1", {}, None),
    ("h2", "h3-1", {}, "3.1 Why a line?"),
    ("p", "p3-1-1", {}, "Quadrats tell you a great deal about a small patch. A line tells you less about each point but "
     "crosses the gradients that matter: from wet to dry, from grazed to ungrazed, from the woodland edge into the "
     "open."),
    ("p", "p3-1-2", {"noteref": "fn3-1"}, "Because the line is fixed, the same points are revisited and change can be "
     "separated from the noise of where you happened to stand. Most long-running monitoring schemes we have recieved "
     "data from use some form of fixed line."),
    ("p", "p3-1-3", {}, "The cost is that a line samples a thin strip. Rare species away from it are missed entirely, "
     "which is why transects are usually paired with a walked species search."),
    ("/section",),
    ("section", "sec3-2", {}, None),
    ("h2", "h3-2", {}, "3.2 Laying out the line"),
    ("p", "p3-2-1", {}, "Start from a permanent marker at each end: a buried metal post found with a detector, or a "
     "surveyed point recorded to the nearest decimetre. Note both in the site file with a photograph looking along "
     "the line."),
    ("figure", "fig3-1", {"img": "images/fig3-1.png", "alt": "A tape stretched between two marker posts across a "
     "grassland slope", "cap": ("cap3-1", "Figure 3.1 A 50 m tape between the end markers of transect T4.")}, None),
    ("p", "p3-2-2", {}, "Run the tape out from the start marker and pin it every ten metres. On a slope or in wind the "
     "tape should be pulled"),
    ("aside", "fieldnote-1", {"epub:type": "sidebar", "role": "doc-example", "class": "field-note",
                              "h": ("fn-h1", "Field note: wind"),
                              "p": ("fn-p1", "On exposed sites we have stopped work when gusts lifted the tape more "
                                    "than a hand's width; readings taken in those conditions drifted by up to a "
                                    "metre.")}, None),
    ("p", "p3-2-3", {"class": "cont"}, "taut before any reading is taken, and the pins checked again at the end of "
     "the walk."),
    ("p", "p3-2-4", {}, "If a marker is lost, do not guess. Re-survey from the other end and record the line as "
     "re-established, with the date."),
    ("/section",),
    ("section", "sec3-3", {}, None),
    ("h2", "h3-3", {}, "3.3 Recording what touches the pin"),
    ("p", "p3-3-1", {"link": ("lnk-app-b", "appendix.xhtml#app-b", "Appendix B", "1")},
     "At each reading point lower a thin pin vertically and record every species that touches it, from the top of "
     "the canopy down. The recording sheet is reproduced in"),
    ("div", "ed-1", {"class": "ed-note", "hidden": "hidden"}, "ED: author to confirm pin diameter (2 mm or 4 mm?)."),
    ("figure", "fig3-2", {"img": "images/fig3-2.png", "alt": "Plan of the north site with three parallel transects",
                          "labelledby": "cap3-2"}, None),
    ("p", "cap3-2", {"class": "caption"}, "Figure 3.2 Transect layout at the north site."),
    ("p", "p3-3-2", {}, "Record bare ground, litter and rock as well as plants; a hit on nothing is data too. Where two "
     "recorders work together, one reads and one writes, and they swap every line."),
    ("figure", "fig3-3", {"img": "images/fig3-3.png", "alt": "Plan of the north site after the 2019 burn, transects "
     "shortened", "cap": ("cap3-3", "Figure 3.3 Transect layout at the north site after the 2019 burn, as in "
                          "Figure 3.2 but with T2 shortened.")}, None),
    ("p", "p3-3-3", {"noteref": "fn3-2", "link": ("lnk-tbl", "#tbl3-1", "Table 3.1", "1")},
     "Count hits per species per line. The worked numbers for transect T4 are in"),
    ("/section",),
    ("section", "sec3-4", {}, None),
    ("h2", "h3-4", {}, "3.4 From hits to cover"),
    ("p", "p3-4-1", {}, "Cover along a line is the share of reading points at which a species was hit at least once. "
     "With 50 points, each hit is worth two per cent."),
    ("p", "p3-4-2", {}, "Report cover with the number of points, never alone. Fifty points give a rough figure; two "
     "hundred give one you can compare between years. When you report change between two years, give both values "
     "and the points behind each, and say whether the line was re-established in between."),
    ("aside", "tip-1", {"epub:type": "sidebar", "role": "doc-tip", "class": "tip", "icon": True,
                        "h": ("tip-h1", "Tip"), "p": ("tip-p1", "Enter the sheet the same evening; a pencil hit read "
                                                      "a week later is a guess.")}, None),
    ("p", "p3-4-3", {}, "Table 3.1 gives hits and cover for the four lines walked at the north site in 2025."),
    ("table", "tbl3-1", {}, None),
    ("div", "ed-2", {"class": "ed-note", "hidden": "hidden", "h": ("h3-ed", "Check with author: units")},
     "Cover in per cent or as a fraction? Chapter 5 uses fractions."),
    ("/section",),
]
FOOTNOTES = [("fn3-1", "Including the county wetland survey and two national grassland schemes."),
             ("fn3-2", "Hits on dead material of a species are counted separately as litter.")]
TABLE = [("Line", "Points", "Grass hits", "Cover (%)"), ("T1", "50", "31", "62"), ("T2", "40", "22", "55"),
         ("T3", "50", "28", "56"), ("T4", "50", "35", "70")]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def render_chapter(items, title, foot=True, tabidx=True):
    o = ['<?xml version="1.0" encoding="UTF-8"?>', "<!DOCTYPE html>",
         f'<html xmlns="{XH}" xmlns:epub="{EP}" xml:lang="en" lang="en">',
         "<head>", '<meta charset="UTF-8"/>', f"<title>{esc(title)}</title>",
         '<link rel="stylesheet" type="text/css" href="../css/press.css"/>', "</head>",
         '<body epub:type="bodymatter">',
         '<section id="ch03" epub:type="chapter" role="doc-chapter" aria-labelledby="h3">']
    ind = "  "
    for it in items:
        tag = it[0]
        if tag == "section":
            o.append(f'{ind}<section id="{it[1]}">')
            ind += "  "
            continue
        if tag == "/section":
            ind = ind[:-2]
            o.append(f"{ind}</section>")
            continue
        _, bid, at, text = it
        if tag in ("h1", "h2", "h3"):
            o.append(f'{ind}<{tag} id="{bid}">{esc(text)}</{tag}>')
        elif tag == "p":
            cls = f' class="{at["class"]}"' if "class" in at else ""
            body = esc(text)
            if "link" in at:
                lid, href, label, ti = at["link"]
                t = f' tabindex="{ti}"' if tabidx and ti else ""
                body += f' <a id="{lid}" href="{href}"{t}>{label}</a>.'
            if "noteref" in at:
                n = at["noteref"]
                body += f'<a id="ref-{n}" epub:type="noteref" role="doc-noteref" href="#{n}">{n[-1]}</a>'
            o.append(f'{ind}<p id="{bid}"{cls}>{body}</p>')
        elif tag == "figure":
            lab = f' aria-labelledby="{at["labelledby"]}"' if "labelledby" in at else ""
            o.append(f'{ind}<figure id="{bid}"{lab}>')
            o.append(f'{ind}  <img src="../{at["img"]}" alt="{esc(at["alt"])}"/>')
            if "cap" in at:
                o.append(f'{ind}  <figcaption id="{at["cap"][0]}">{esc(at["cap"][1])}</figcaption>')
            o.append(f"{ind}</figure>")
        elif tag == "aside":
            o.append(f'{ind}<aside id="{bid}" epub:type="{at["epub:type"]}" role="{at["role"]}" class="{at["class"]}">')
            icon = '<span class="icon" aria-hidden="true">&#x2691;</span> ' if at.get("icon") else ""
            o.append(f'{ind}  <h3 id="{at["h"][0]}">{icon}{esc(at["h"][1])}</h3>')
            o.append(f'{ind}  <p id="{at["p"][0]}">{esc(at["p"][1])}</p>')
            o.append(f"{ind}</aside>")
        elif tag == "div":
            o.append(f'{ind}<div id="{bid}" class="{at["class"]}" hidden="hidden">')
            if "h" in at:
                o.append(f'{ind}  <h3 id="{at["h"][0]}">{esc(at["h"][1])}</h3>')
            o.append(f'{ind}  <p id="{bid}-p">{esc(text)}</p>')
            o.append(f"{ind}</div>")
        elif tag == "table":
            o.append(f'{ind}<table id="{bid}">')
            o.append(f'{ind}  <caption>Table 3.1 Hits and cover at the north site, 2025</caption>')
            o.append(f"{ind}  <tr>" + "".join(f"<th>{c}</th>" for c in TABLE[0]) + "</tr>")
            for r in TABLE[1:]:
                o.append(f"{ind}  <tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
            o.append(f"{ind}</table>")
    if foot:
        o.append('  <section id="notes3" epub:type="footnotes">')
        for fid, t in FOOTNOTES:
            o.append(f'    <aside id="{fid}" epub:type="footnote" role="doc-footnote"><p id="{fid}-p">{esc(t)} '
                     f'<a id="back-{fid}" href="#ref-{fid}" role="doc-backlink">Back</a></p></aside>')
        o.append("  </section>")
    o += ["</section>", "</body>", "</html>", ""]
    return "\n".join(o)


CH2 = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head>
<meta charset="UTF-8"/>
<title>Chapter 2. Choosing Sites</title>
<link rel="stylesheet" type="text/css" href="../css/press.css"/>
</head>
<body epub:type="bodymatter">
<section id="ch02" epub:type="chapter" role="doc-chapter" aria-labelledby="h2c">
  <h1 id="h2c">2 Choosing Sites</h1>
  <p id="p2-0-1">A monitoring site is chosen once and lived with for decades, so the choice deserves more care than it usually gets.</p>
  <section id="sec2-1">
    <h2 id="h2-1">2.1 Access and permission</h2>
    <p id="p2-1-1">Agree access in writing, including the season and the vehicles you will use. A site you cannot reach in a wet April is not a site.</p>
    <p id="p2-1-2">Record who gave permission and when it must be renewed.</p>
  </section>
</section>
</body>
</html>
"""

APPENDIX = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head>
<meta charset="UTF-8"/>
<title>Appendix B. Recording Sheet</title>
</head>
<body epub:type="backmatter">
<section id="app-b" epub:type="appendix" role="doc-appendix" aria-labelledby="hb">
  <h1 id="hb">Appendix B Recording Sheet</h1>
  <p id="pb-1">Line, date, recorders, weather, then one row per reading point with every species hit, top to bottom.</p>
</section>
</body>
</html>
"""


def package(title, ident, modified):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="pub-id" xml:lang="en">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="pub-id">{ident}</dc:identifier>
    <dc:title>{title}</dc:title>
    <dc:language>en</dc:language>
    <dc:creator>Hollin Vale University Press</dc:creator>
    <meta property="dcterms:modified">{modified}</meta>
    <meta property="schema:accessMode">textual</meta>
    <meta property="schema:accessMode">visual</meta>
    <meta property="schema:accessibilitySummary">Pending: reading order under review.</meta>
  </metadata>
  <manifest>
    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
    <item id="ch02" href="text/ch02.xhtml" media-type="application/xhtml+xml"/>
    <item id="ch03" href="text/ch03.xhtml" media-type="application/xhtml+xml"/>
    <item id="appb" href="text/appendix.xhtml" media-type="application/xhtml+xml"/>
    <item id="css" href="css/press.css" media-type="text/css"/>
    <item id="f31" href="images/fig3-1.png" media-type="image/png"/>
    <item id="f32" href="images/fig3-2.png" media-type="image/png"/>
    <item id="f33" href="images/fig3-3.png" media-type="image/png"/>
  </manifest>
  <spine>
    <itemref idref="nav" linear="no"/>
    <itemref idref="ch02"/>
    <itemref idref="ch03"/>
    <itemref idref="appb" linear="no"/>
  </spine>
</package>
"""


def nav(ids):
    li = "\n".join(f'        <li><a href="text/ch03.xhtml#{i}">{t}</a></li>' for i, t in ids)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head><meta charset="UTF-8"/><title>Contents</title></head>
<body>
  <nav epub:type="toc" id="toc">
    <h1>Contents</h1>
    <ol>
      <li><a href="text/ch02.xhtml#h2c">2 Choosing Sites</a></li>
      <li><a href="text/ch03.xhtml#h3">3 Sampling Along Transects</a>
      <ol>
{li}
      </ol></li>
      <li><a href="text/appendix.xhtml#hb">Appendix B</a></li>
    </ol>
  </nav>
</body>
</html>
"""


CSS = """body { font-family: serif; }
.field-note, .tip { float: right; width: 40%; margin: 0 0 1em 1em; border-left: 3px solid #666; padding-left: 0.6em; }
.caption { font-size: 0.9em; }
.ed-note { display: none; }
"""

PNG1 = bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010806000000"
                     "1f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082")


def write_epub_dir(root, ch3_text, nav_ids, modified):
    o = root / "OEBPS"
    for d in (root / "META-INF", o / "text", o / "css", o / "images"):
        d.mkdir(parents=True, exist_ok=True)
    (root / "mimetype").write_bytes(b"application/epub+zip")
    (root / "META-INF/container.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:'
        'container">\n  <rootfiles>\n    <rootfile full-path="OEBPS/package.opf" media-type="application/oebps-package+'
        'xml"/>\n  </rootfiles>\n</container>\n')
    (o / "package.opf").write_text(package("Field Methods for Vegetation Monitoring", "urn:isbn:9780000000000"
                                           if False else "urn:uuid:5f0c2a64-7d1e-4b8a-9c33-21e4a6b0d917", modified))
    (o / "nav.xhtml").write_text(nav(nav_ids))
    (o / "text/ch02.xhtml").write_text(CH2)
    (o / "text/ch03.xhtml").write_text(ch3_text)
    (o / "text/appendix.xhtml").write_text(APPENDIX)
    (o / "css/press.css").write_text(CSS)
    for n in ("fig3-1", "fig3-2", "fig3-3"):
        (o / f"images/{n}.png").write_bytes(PNG1)


def zip_epub(src, dst):
    files = sorted(p for p in src.rglob("*") if p.is_file() and p.name != "mimetype")
    with zipfile.ZipFile(dst, "w") as z:
        zi = zipfile.ZipInfo("mimetype", ZDATE)
        zi.compress_type = zipfile.ZIP_STORED
        z.writestr(zi, (src / "mimetype").read_bytes())
        for p in files:
            zi = zipfile.ZipInfo(str(p.relative_to(src)), ZDATE)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, p.read_bytes())


# ------------------------------------------------------------------------------------------------ truth helpers
def parse(text):
    return ET.fromstring(text.encode())


def local(el):
    return el.tag.split("}")[-1]


def hidden(el):
    return el.get("hidden") is not None or el.get("aria-hidden") == "true"


def blocks(root, skip_hidden=False):
    out = []

    def walk(el):
        if skip_hidden and hidden(el):
            return
        if local(el) in BLOCKS and el.get("id"):
            out.append(el)
        for c in el:
            walk(c)
    walk(root)
    return out


def text_of(el):
    s = "".join(t for c in [el] for t in _texts(c))
    return re.sub(r"\s+", " ", s).strip()


def raw_text(el):
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip()


def _texts(el):
    if hidden(el):
        return
    if el.text:
        yield el.text
    for c in el:
        yield from _texts(c)
        if c.tail:
            yield c.tail


def parent_map(root):
    return {c: p for p in root.iter() for c in p}


def find(root, bid):
    return next(e for e in root.iter() if e.get("id") == bid)


def move(root, bid, after=None, before=None):
    pm = parent_map(root)
    el = find(root, bid)
    src_parent = pm[el]
    idx = list(src_parent).index(el)
    prev = src_parent[idx - 1] if idx > 0 else None
    nxt = src_parent[idx + 1] if idx + 1 < len(src_parent) else None
    src_parent.remove(el)
    # join a split paragraph if the moved block was the only thing between it and its continuation
    if prev is not None and nxt is not None and local(prev) == "p" and local(nxt) == "p" and nxt.get("class") == "cont":
        prev.text = (prev.text or "").rstrip() + " " + text_of(nxt)
        src_parent.remove(nxt)
    pm = parent_map(root)
    ref = find(root, after or before)
    rp = pm[ref]
    i = list(rp).index(ref)
    rp.insert(i + 1 if after else i, el)
    return root


def write_csv(p, header, rows):
    with open(p, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def words(s):
    return set(re.findall(r"[a-z0-9]+", s.lower()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    a = ap.parse_args()
    S, TR, CI = Path(a.out), Path(a.truth), Path(a.check_inputs)
    for d in (S, TR, CI):
        d.mkdir(parents=True, exist_ok=True)
    T = {}
    nav_ids = [("h3-1", "3.1 Why a line?"), ("h3-2", "3.2 Laying out the line"), ("h3-3", "3.3 Recording what touches "
               "the pin"), ("h3-4", "3.4 From hits to cover"), ("h3-ed", "Check with author: units")]
    v1 = render_chapter(CH3, "Chapter 3. Sampling Along Transects")
    E1 = S / "epub" / "vendor_2026-11"
    write_epub_dir(E1, v1, nav_ids, "2026-11-20T09:00:00Z")
    root = parse(v1)

    # s1 structure: headings, asides, figures, figcaptions in document order (hidden ones included)
    rows = []
    for el in blocks(root, skip_hidden=True):
        if local(el) in ("h1", "h2", "h3", "aside", "figure", "figcaption"):
            rows.append([el.get("id"), local(el), el.get("role") or "", el.get(f"{{{EP}}}type") or ""])
    write_csv(TR / "ch03_structure.csv", ["id", "element", "role", "epub_type"], rows)

    # s2 linear order of the book: spine (linear items only), DOM order of id'd blocks
    ch2 = parse(CH2)
    order = [("ch02.xhtml", e.get("id")) for e in blocks(ch2)] + [("ch03.xhtml", e.get("id")) for e in blocks(root)]
    write_csv(TR / "book_order_v1.csv", ["doc", "pos", "id"], [(d, i + 1, b) for i, (d, b) in enumerate(order)])
    # interruptions: a p that does not end a sentence, followed by other blocks before the next p
    seq = blocks(root)
    pm = parent_map(root)
    inter = []
    for i, el in enumerate(seq):
        if local(el) == "p" and not re.search(r"[.?!:)”]$", text_of(el)):
            j = i + 1
            between = []
            while j < len(seq) and not (local(seq[j]) == "p" and pm[seq[j]] is pm[el]):
                between.append(seq[j])
                j += 1
            tops = [b.get("id") for b in between if pm[b] is pm[el]]
            if tops and j < len(seq):
                inter.append([el.get("id"), ";".join(tops), seq[j].get("id")])
    write_csv(TR / "ch03_interruptions.csv", ["paragraph", "interrupted_by", "continues_in"], inter)

    # s3 move the field note after p3-2-4 (end of 3.2): split paragraph joined
    r3 = move(parse(v1), "fieldnote-1", after="p3-2-4")
    write_csv(TR / "move_fieldnote_order.csv", ["pos", "id"], [(i + 1, e.get("id")) for i, e in enumerate(blocks(r3))])
    T["s3_joined_text"] = text_of(find(r3, "p3-2-2"))

    # s4 move Figure 3.2 after p3-3-3: its caption (aria-labelledby) goes with it
    r4 = parse(v1)
    r4 = move(r4, "fig3-2", after="p3-3-3")
    r4 = move(r4, "cap3-2", after="fig3-2")
    write_csv(TR / "move_fig32_order.csv", ["pos", "id"], [(i + 1, e.get("id")) for i, e in enumerate(blocks(r4))])

    # s5 hidden content excluded; nav entries pointing into hidden content
    write_csv(TR / "ch03_order_visible.csv", ["pos", "id"], [(i + 1, e.get("id")) for i, e in enumerate(blocks(root, True))])
    hid_ids = {e.get("id") for h in root.iter() if hidden(h) for e in h.iter() if e.get("id")}
    write_csv(TR / "nav_hidden_targets.csv", ["nav_target"], [[i] for i, _ in nav_ids if i in hid_ids])

    # s6 tab order vs reading order of focusable elements
    vis = [e for e in root.iter() if e.get("id") or True]
    foc = []

    def walkf(el):
        if hidden(el):
            return
        if local(el) == "a" and el.get("href") and el.get("tabindex") != "-1":
            foc.append(el)
        for c in el:
            walkf(c)
    walkf(root)
    reading = [f.get("id") or f"(href {f.get('href')})" for f in foc]
    pos_tab = sorted([f for f in foc if int(f.get("tabindex") or 0) > 0], key=lambda f: int(f.get("tabindex"))) + \
        [f for f in foc if int(f.get("tabindex") or 0) <= 0]
    tabs = [f.get("id") or f"(href {f.get('href')})" for f in pos_tab]
    write_csv(TR / "ch03_focus_order.csv", ["id", "reading_pos", "tab_pos"],
              [(x, reading.index(x) + 1, tabs.index(x) + 1) for x in reading])
    T["s6_focusables"] = len(reading)

    # s7 vendor revision: ids renumbered, typo fixed, 3.4 split into 3.4 + 3.5, field note moved, p3-3-2 dropped
    rev = []
    for it in CH3:
        if it[0] == "p" and it[1] == "p3-3-2":
            continue
        if it[0] == "aside" and it[1] == "fieldnote-1":
            continue
        if it[0] == "p" and it[1] == "p3-2-2":
            rev.append(("p", "p3-2-2", {}, it[3] + " taut before any reading is taken, and the pins checked again at "
                        "the end of the walk."))
            continue
        if it[0] == "p" and it[1] == "p3-2-3":
            continue
        if it[0] == "p" and it[1] == "p3-2-4":
            rev.append(it)
            rev.append(next(x for x in CH3 if x[0] == "aside" and x[1] == "fieldnote-1"))
            continue
        if it[0] == "p" and it[1] == "p3-1-2":
            rev.append(("p", it[1], it[2], it[3].replace("recieved", "received")))
            continue
        if it[0] == "p" and it[1] == "p3-4-2":
            a1, a2 = it[3].split(" When you report", 1)
            rev.append(("p", "p3-4-2a", {}, a1))
            rev.append(("/section",))
            rev.append(("section", "sec3-5", {}, None))
            rev.append(("h2", "h3-5", {}, "3.5 Reporting change"))
            rev.append(("p", "p3-4-2b", {}, "When you report" + a2))
            continue
        rev.append(it)
    # renumber ids the way the vendor's system does
    idmap, n = {}, 0
    out = []
    for it in rev:
        if it[0] in ("section", "/section") or len(it) < 4:
            out.append(it)
            continue
        tag, bid, at, text = it
        n += 1
        new = f"c03-{n:03d}"
        idmap[bid] = new
        at = dict(at)
        for k in ("cap", "h", "p"):
            if k in at:
                n += 1
                nid = f"c03-{n:03d}"
                idmap[at[k][0]] = nid
                at[k] = (nid, at[k][1])
        if "labelledby" in at:
            at["labelledby"] = "c03-cap-" + bid
        out.append((tag, new, at, text))
    out2 = []
    for it in out:
        if len(it) == 4 and it[0] == "p" and it[1] == idmap.get("cap3-2"):
            nid = "c03-cap-fig3-2"
            idmap["cap3-2"] = nid
            out2.append(("p", nid, it[2], it[3]))
        else:
            out2.append(it)
    v2 = render_chapter(out2, "Chapter 3. Sampling Along Transects", tabidx=False)
    E2 = S / "epub" / "vendor_rev2_2026-12"
    write_epub_dir(E2, v2, [(idmap.get(i, i), t) for i, t in nav_ids[:4]] + [(idmap["h3-5"], "3.5 Reporting change")],
                   "2026-12-04T14:30:00Z")
    r2 = parse(v2)
    newb = blocks(r2)
    ntext = {e.get("id"): raw_text(e) for e in newb}
    nimg = {e.get("id"): (e.find(f"{{{XH}}}img").get("src") if local(e) == "figure" else None) for e in newb}
    oldb = blocks(root)
    otext = {e.get("id"): raw_text(e) for e in oldb}
    opm = parent_map(root)
    partner = {}
    for e in oldb:
        if local(e) == "p" and e.get("class") == "cont":
            sib = [x for x in opm[e] if local(x) == "p" and x.get("id")]
            prev = sib[sib.index(e) - 1]
            partner[e.get("id")] = ("prev", prev.get("id"))
            partner[prev.get("id")] = ("next", e.get("id"))
    oimg = {e.get("id"): (e.find(f"{{{XH}}}img").get("src") if local(e) == "figure" else None) for e in oldb}
    nids = [e.get("id") for e in newb]
    mrows = []
    used = set()
    oids = [e.get("id") for e in oldb]
    for k, oid in enumerate(oids):
        t = otext[oid]
        if oimg[oid]:
            m = [x for x in nids if nimg[x] == oimg[oid]]
            mrows += [[oid, x, "same"] for x in m]
            continue
        same = [x for x in nids if ntext[x] == t and x not in used and not nimg[x] and t]
        if same:
            used.add(same[0])
            mrows.append([oid, same[0], "same"])
            continue
        hit = None
        for i in range(len(nids) - 1):
            if t and ntext[nids[i]] and (ntext[nids[i]] + " " + ntext[nids[i + 1]]) == t:
                hit = [nids[i], nids[i + 1]]
            if t and ntext[nids[i]] and (ntext[nids[i]] + " " + ntext[nids[i + 2]] if i + 2 < len(nids) else "") == t \
                    and ntext[nids[i + 1]].startswith("3."):
                hit = [nids[i], nids[i + 2]]
        if hit:
            mrows += [[oid, x, "split"] for x in hit]
            continue
        merged = []
        if oid in partner:
            side, other = partner[oid]
            joined = t + " " + otext[other] if side == "next" else otext[other] + " " + t
            merged = [x for x in nids if ntext[x] == joined]
        if merged:
            mrows.append([oid, merged[0], "merged"])
            continue
        best = max(((len(words(t) & words(ntext[x])) / max(1, len(words(t) | words(ntext[x]))), x) for x in nids
                    if not nimg[x]), default=(0, None))
        if best[0] >= 0.8:
            mrows.append([oid, best[1], "edited"])
        else:
            mrows.append([oid, "-", "gone"])
    write_csv(TR / "anchor_map_v1_rev2.csv", ["old_id", "new_id", "how"], mrows)
    amap = {}
    for o_, n_, h in mrows:
        amap.setdefault(o_, []).append((n_, h))

    # s8 move list logged against our (v1) anchors, applied to rev2
    P = S / "production"
    P.mkdir(exist_ok=True)
    moves = {"source": "ProdTrack export", "book": "Field Methods for Vegetation Monitoring", "chapter": "ch03",
             "anchors": "v1 (vendor_2026-11)", "requests": [
                 {"seq": 1, "op": "move", "block": "fig3-3", "after": "p3-3-3", "by": "copyeditor", "note": "figure after its first mention"},
                 {"seq": 2, "op": "move", "block": "tip-1", "after": "p3-4-1", "by": "production", "note": "tip before the long paragraph"},
                 {"seq": 3, "op": "move", "block": "p3-3-2", "after": "p3-3-1", "by": "author", "note": "keep bare ground with the method"},
                 {"seq": 4, "op": "move", "block": "p3-4-2", "after": "p3-4-3", "by": "author", "note": "table first"},
                 {"seq": 5, "op": "move", "block": "fieldnote-1", "after": "p3-2-1", "by": "production", "note": "field note near the start of 3.2"}]}
    (P / "moves_2026-12-08.json").write_text(json.dumps(moves, indent=2) + "\n")
    r8 = parse(v2)
    st = []
    for rq in moves["requests"]:
        b, ref = amap.get(rq["block"], [("-", "gone")]), amap.get(rq["after"], [("-", "gone")])
        if b[0][1] == "gone" or ref[0][1] == "gone":
            st.append([rq["seq"], rq["block"], "refused", "gone"])
        elif len(b) > 1 or len(ref) > 1:
            st.append([rq["seq"], rq["block"], "refused", "split"])
        else:
            move(r8, b[0][0], after=ref[0][0])
            st.append([rq["seq"], rq["block"], "applied", ""])
    write_csv(TR / "moves_status.csv", ["seq", "block", "status", "reason"], st)
    write_csv(TR / "moves_result_order.csv", ["pos", "id"], [(i + 1, e.get("id")) for i, e in enumerate(blocks(r8))])

    # s9 edits that would orphan a caption or a footnote are refused; zipped EPUB in and out
    cleanup = {"source": "ProdTrack export", "chapter": "ch03", "anchors": "rev2 (vendor_rev2_2026-12)", "requests": [
        {"seq": 1, "op": "delete", "block": idmap["fig3-2"], "note": "drop the old north-site plan"},
        {"seq": 2, "op": "delete", "block": idmap["p3-1-3"], "note": "cut for length"},
        {"seq": 3, "op": "delete", "block": idmap["p3-1-2"], "note": "cut for length"},
        {"seq": 4, "op": "move", "block": idmap["cap3-3"], "after": idmap["p3-3-3"], "note": "caption under the text"}]}
    (P / "moves_cleanup_2026-12-10.json").write_text(json.dumps(cleanup, indent=2) + "\n")
    st9 = [[1, idmap["fig3-2"], "refused", "caption"], [2, idmap["p3-1-3"], "applied", ""],
           [3, idmap["p3-1-2"], "refused", "footnote"], [4, idmap["cap3-3"], "refused", "caption"]]
    write_csv(TR / "cleanup_status.csv", ["seq", "block", "status", "reason"], st9)
    r9 = parse(v2)
    pm9 = parent_map(r9)
    e = find(r9, idmap["p3-1-3"])
    pm9[e].remove(e)
    write_csv(TR / "cleanup_result_order.csv", ["pos", "id"], [(i + 1, x.get("id")) for i, x in enumerate(blocks(r9))])
    zip_epub(E2, S / "epub" / "field-methods_rev2.epub")

    # s10 audit format note
    (P / "a11y_summary_request.txt").write_text(
        "From the accessibility lead (2026-12-09):\n\n"
        "For the accessibility summary and our own records I need, per chapter we touched, the reading sequence\n"
        "before and after our fixes: position, anchor, element, and the first few words, as plain text we can paste\n"
        "into the conformance report, plus the list of changes with who asked for them. It has to come out the same\n"
        "every time we run it, or the report diff is useless. No claims of conformance in it; Ace and the manual\n"
        "checks do that.\n")
    (P / "README_yusuf.txt").write_text(
        "Reading order rules for readorder (Yusuf, production)\n\n"
        "Book order: the spine, skipping itemrefs with linear=\"no\" (nav, appendix), then document order inside each\n"
        "content document. That is what NVDA and VoiceOver read when you just keep going.\n"
        "A block is an element with an id among h1-h4, p, figure, figcaption, aside, div, li, blockquote, table.\n"
        "Sections are containers, not blocks. Blocks inside an aside or a figure come right after it.\n"
        "Hidden: anything with the hidden attribute or aria-hidden=\"true\", and everything inside it, is not read\n"
        "and not a valid nav target.\n"
        "Interruption: a p whose text does not end a sentence (. ? ! : ) or a closing quote), followed by other blocks\n"
        "of the same parent before the next p of that parent.\n"
        "Moving a block that sits between a broken paragraph and its continuation (class=\"cont\") joins the two:\n"
        "the continuation's text goes onto the first paragraph (one space) and the continuation is removed.\n"
        "Captions: a figcaption belongs to its figure; a p referenced by a figure's aria-labelledby belongs to that\n"
        "figure and moves with it, right after it. Never match captions by text.\n"
        "Footnotes: every footnote needs at least one noteref pointing to it.\n"
        "Tab order: links (a with href) not hidden and without tabindex=-1; positive tabindex first in ascending order\n"
        "(ties in document order), then the rest in document order. Reading order of the same links is document order.\n"
        "Text of a block for comparisons: all its text, whitespace collapsed (hidden parts included when mapping).\n"
        "Mapping anchors to a vendor revision: same text (whitespace collapsed); or the old text is two new blocks\n"
        "joined with one space (split; a heading may sit between them); or an old paragraph and its continuation\n"
        "joined make one new block (merged); or at least 0.8 word-set overlap (lowercase words, intersection / union) for small edits;\n"
        "figures by image file. Otherwise gone.\n"
        "Move lists from ProdTrack name the anchors they were logged against; refuse requests whose block is gone or\n"
        "split, apply the rest in order, and report each.\n"
        "EPUB out: mimetype first and stored (not deflated), like the vendor's.\n")

    # hidden: another chapter for the s2/s5 order checks
    ch5 = render_chapter([("h1", "h5", {}, "5 Repeat Surveys"),
                          ("p", "p5-0-1", {}, "Repeat surveys need the same people or the same training, and"),
                          ("aside", "q5-1", {"epub:type": "sidebar", "role": "doc-pullquote", "class": "field-note",
                                             "h": ("q5-h", "Quote"), "p": ("q5-p", "Same line, same month, same pin.")}, None),
                          ("div", "ed-5", {"class": "ed-note", "hidden": "hidden"}, "ED: check survey year."),
                          ("p", "p5-0-2", {"class": "cont"}, "ideally both."),
                          ("p", "p5-0-3", {}, "Keep the sheets.")], "Chapter 5. Repeat Surveys", foot=False)
    (CI / "ch05.xhtml").write_text(ch5)
    r5 = parse(ch5)
    write_csv(TR / "ch05_order_visible.csv", ["pos", "id"], [(i + 1, e.get("id")) for i, e in enumerate(blocks(r5, True))])
    (TR / "checks.json").write_text(json.dumps(T, indent=1, sort_keys=True) + "\n")
    print("ok")


if __name__ == "__main__":
    main()
