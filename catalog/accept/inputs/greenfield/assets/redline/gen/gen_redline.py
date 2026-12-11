"""Contract .docx draft pairs for the redline idea (deterministic; original contract text written for this set).

Usage:
  python -I gen_redline.py --out ../samples --truth ../truth [--seed 3]
  python -I gen_redline.py --big 200 --out DIR --truth DIR    (s9 200-page SPA pair; generate at session time)

Every .docx is written with zipfile + hand-made WordprocessingML (no python-docx), the way Word lays files out:
styles/theme/settings/fontTable parts, mc:Ignorable w14/w15/wp14, rsid-fragmented runs ("Arren" + "datario"),
bold defined terms, a Garamond quote run, highlighted [●] placeholders, PAGE/REF fields, literal and automatic
numbering (numbering.xml with lvlRestart / startOverride / isLgl), tables with gridSpan/vMerge and a nested table,
footnotes, a header with the draft date, and drafts from the other side that carry their own w:ins/w:del and
comments. truth/ holds, per pair, the old and new paragraph texts (accept-all of a correct redline == new,
reject-all == old) and the planted change list with clause labels.
The parties, firms and people are fictional.
"""
import argparse, copy, json, os, random, struct, zipfile
from xml.sax.saxutils import escape

NS = ('xmlns:wpc="http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas" '
      'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
      'xmlns:o="urn:schemas-microsoft-com:office:office" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
      'xmlns:v="urn:schemas-microsoft-com:vml" '
      'xmlns:wp14="http://schemas.microsoft.com/office/word/2010/wordprocessingDrawing" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:w10="urn:schemas-microsoft-com:office:word" '
      'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml" '
      'xmlns:w15="http://schemas.microsoft.com/office/word/2012/wordml" '
      'xmlns:wpg="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup" '
      'xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape" '
      'mc:Ignorable="w14 w15 wp14"')
DT = (2026, 5, 12, 9, 30, 0)


# ------------------------------------------------------------------ model
class Run:
    def __init__(self, text, **rpr):
        self.text, self.rpr = text, rpr      # rpr keys: b, i, u, font, highlight, field (PAGE/REF:target)


class Para:
    def __init__(self, runs, style=None, num=None, label=None, rev=None):
        self.runs = runs if isinstance(runs, list) else [Run(runs)]
        self.style, self.num, self.label = style, num, label     # label: clause label for truth ("7.3(b)")
        self.rev = rev     # for other-side drafts: list of (kind, text, rpr, author) segments instead of runs
        self.comment = None

    def text(self):
        return "".join(r.text for r in self.runs if not r.rpr.get("field"))


class Cell:
    def __init__(self, paras, span=1, vmerge=None, nested=None):
        self.paras = paras if isinstance(paras, list) else [Para(paras)]
        self.span, self.vmerge, self.nested = span, vmerge, nested


class Table:
    def __init__(self, rows, label=None, widths=None):
        self.rows, self.label, self.widths = rows, label, widths


class Doc:
    def __init__(self, blocks, header=None, footnotes=None, numbering=None, title=""):
        self.blocks, self.header, self.footnotes, self.numbering, self.title = blocks, header, footnotes or {}, numbering, title


# ------------------------------------------------------------------ XML writer
def rpr_xml(rpr):
    x = ""
    if rpr.get("font"):
        f = rpr["font"]
        x += f'<w:rFonts w:ascii="{f}" w:hAnsi="{f}" w:cs="{f}"/>'
    if rpr.get("b"):
        x += "<w:b/><w:bCs/>"
    if rpr.get("i"):
        x += "<w:i/><w:iCs/>"
    if rpr.get("u"):
        x += '<w:u w:val="single"/>'
    if rpr.get("highlight"):
        x += f'<w:highlight w:val="{rpr["highlight"]}"/>'
    if rpr.get("lang"):
        x += f'<w:lang w:val="{rpr["lang"]}"/>'
    return f"<w:rPr>{x}</w:rPr>" if x else ""


class Writer:
    def __init__(self, rng, fragment=0.35):
        self.rng, self.fragment, self.id = rng, fragment, 0
        self.rsids = ["00A1" + "%04X" % rng.randrange(65536) for _ in range(6)]

    def nid(self):
        self.id += 1
        return self.id

    def runs(self, runs, deleted=False):
        out = []
        for r in runs:
            if r.rpr.get("field"):
                fld = r.rpr["field"]
                instr = f" {fld} " if fld == "PAGE" else f" REF {fld.split(':')[1]} \\r \\h "
                out.append(f'<w:r>{rpr_xml(r.rpr)}<w:fldChar w:fldCharType="begin"/></w:r>'
                           f'<w:r>{rpr_xml(r.rpr)}<w:instrText xml:space="preserve">{instr}</w:instrText></w:r>'
                           f'<w:r>{rpr_xml(r.rpr)}<w:fldChar w:fldCharType="separate"/></w:r>'
                           f'<w:r>{rpr_xml(r.rpr)}<w:t>{escape(r.text)}</w:t></w:r>'
                           f'<w:r>{rpr_xml(r.rpr)}<w:fldChar w:fldCharType="end"/></w:r>')
                continue
            pieces = [r.text]
            if self.fragment and len(r.text) > 8 and self.rng.random() < self.fragment:
                cuts = sorted(self.rng.sample(range(1, len(r.text)), min(3, len(r.text) - 1)))
                pieces, prev = [], 0
                for c in cuts + [len(r.text)]:
                    pieces.append(r.text[prev:c]); prev = c
            for p in pieces:
                if not p:
                    continue
                tag = "w:delText" if deleted else "w:t"
                rs = self.rng.choice(self.rsids)
                out.append(f'<w:r w:rsidR="{rs}">{rpr_xml(r.rpr)}<{tag} xml:space="preserve">{escape(p)}</{tag}></w:r>')
        return "".join(out)

    def para(self, p, comments):
        ppr = ""
        if p.style:
            ppr += f'<w:pStyle w:val="{p.style}"/>'
        if p.num:
            ppr += f'<w:numPr><w:ilvl w:val="{p.num[1]}"/><w:numId w:val="{p.num[0]}"/></w:numPr>'
        body = ""
        cid = None
        if p.comment:
            cid = len(comments)
            comments.append((cid, p.comment))
            body += f'<w:commentRangeStart w:id="{cid}"/>'
        if p.rev:
            for kind, text, rpr, author in p.rev:
                rr = [Run(text, **rpr)]
                if kind == "=":
                    body += self.runs(rr)
                elif kind == "+":
                    body += f'<w:ins w:id="{self.nid() + 900}" w:author="{author}" w:date="2026-05-18T10:12:00Z">{self.runs(rr)}</w:ins>'
                elif kind == "-":
                    body += f'<w:del w:id="{self.nid() + 900}" w:author="{author}" w:date="2026-05-18T10:12:00Z">{self.runs(rr, True)}</w:del>'
                elif kind == "-+":   # their insertion that they deleted again: ins nested inside del
                    body += (f'<w:del w:id="{self.nid() + 900}" w:author="{author}" w:date="2026-05-18T11:40:00Z">'
                             f'<w:ins w:id="{self.nid() + 900}" w:author="{author}" w:date="2026-05-18T10:12:00Z">'
                             f'{self.runs(rr, True)}</w:ins></w:del>')
        else:
            body += self.runs(p.runs)
        if cid is not None:
            body += (f'<w:commentRangeEnd w:id="{cid}"/><w:r><w:rPr><w:rStyle w:val="CommentReference"/></w:rPr>'
                     f'<w:commentReference w:id="{cid}"/></w:r>')
        rs = self.rng.choice(self.rsids)
        return f'<w:p w:rsidR="{rs}" w:rsidRDefault="{rs}">' + (f"<w:pPr>{ppr}</w:pPr>" if ppr else "") + body + "</w:p>"

    def table(self, t, comments):
        ncol = max(sum(c.span for c in row) for row in t.rows)
        widths = t.widths or [9000 // ncol] * ncol
        x = ('<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="0" w:type="auto"/></w:tblPr><w:tblGrid>'
             + "".join(f'<w:gridCol w:w="{w}"/>' for w in widths) + "</w:tblGrid>")
        for row in t.rows:
            x += "<w:tr>"
            for c in row:
                tcpr = f'<w:tcW w:w="{widths[0] * c.span}" w:type="dxa"/>'
                if c.span > 1:
                    tcpr += f'<w:gridSpan w:val="{c.span}"/>'
                if c.vmerge:
                    tcpr += '<w:vMerge w:val="restart"/>' if c.vmerge == "restart" else "<w:vMerge/>"
                inner = "".join(self.para(p, comments) for p in c.paras)
                if c.nested:
                    inner = self.table(c.nested, comments) + inner
                x += f"<w:tc><w:tcPr>{tcpr}</w:tcPr>{inner}</w:tc>"
            x += "</w:tr>"
        return x + "</w:tbl>"

    def document(self, d, comments):
        body = "".join(self.para(b, comments) if isinstance(b, Para) else self.table(b, comments) for b in d.blocks)
        sect = ('<w:sectPr><w:headerReference w:type="default" r:id="rId8"/><w:footerReference w:type="default" r:id="rId9"/>'
                '<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1417" w:right="1701" w:bottom="1417" w:left="1701" '
                'w:header="708" w:footer="708" w:gutter="0"/><w:cols w:space="708"/></w:sectPr>')
        return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
                f"<w:document {NS}><w:body>{body}{sect}</w:body></w:document>")


STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<w:styles xmlns:w="http://schemas.openxmlformats.org/'
          'wordprocessingml/2006/main"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" '
          'w:hAnsi="Times New Roman"/><w:sz w:val="22"/><w:lang w:val="en-GB"/></w:rPr></w:rPrDefault></w:docDefaults>'
          '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>'
          '<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:rPr><w:b/><w:sz w:val="28"/></w:rPr></w:style>'
          '<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:rPr><w:b/></w:rPr></w:style>'
          '<w:style w:type="paragraph" w:styleId="ClauseBody"><w:name w:val="Clause Body"/><w:pPr><w:ind w:left="567"/></w:pPr></w:style>'
          '<w:style w:type="character" w:styleId="CommentReference"><w:name w:val="annotation reference"/></w:style>'
          '<w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/></w:style></w:styles>')
THEME = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<a:theme xmlns:a="http://schemas.openxmlformats.org/'
         'drawingml/2006/main" name="Office Theme"><a:themeElements><a:clrScheme name="Office"/><a:fontScheme name="Office">'
         '<a:majorFont><a:latin typeface="Calibri Light"/></a:majorFont><a:minorFont><a:latin typeface="Calibri"/>'
         '</a:minorFont></a:fontScheme><a:fmtScheme name="Office"/></a:themeElements></a:theme>')
SETTINGS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<w:settings xmlns:w="http://schemas.openxmlformats.org/'
            'wordprocessingml/2006/main"><w:zoom w:percent="100"/><w:defaultTabStop w:val="708"/>'
            '<w:characterSpacingControl w:val="doNotCompress"/><w:compat><w:compatSetting w:name="compatibilityMode" '
            'w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>')
FONTS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<w:fonts xmlns:w="http://schemas.openxmlformats.org/'
         'wordprocessingml/2006/main"><w:font w:name="Times New Roman"/><w:font w:name="Garamond"/></w:fonts>')
WNS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def numbering_xml(kind):
    if not kind:
        return None
    lv = ('<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%1."/></w:lvl>'
          '<w:lvl w:ilvl="1"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%1.%2"/>'
          + ('<w:isLgl/>' if kind == "legal" else "") + '</w:lvl>'
          '<w:lvl w:ilvl="2"><w:start w:val="1"/><w:numFmt w:val="lowerLetter"/><w:lvlText w:val="(%3)"/></w:lvl>'
          '<w:lvl w:ilvl="3"><w:start w:val="1"/><w:numFmt w:val="lowerRoman"/><w:lvlText w:val="(%4)"/>'
          '<w:lvlRestart w:val="2"/></w:lvl>')
    over = '<w:num w:numId="2"><w:abstractNumId w:val="0"/><w:lvlOverride w:ilvl="0"><w:startOverride w:val="5"/></w:lvlOverride></w:num>'
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<w:numbering {WNS}><w:abstractNum w:abstractNumId="0">'
            f'<w:multiLevelType w:val="multilevel"/>{lv}</w:abstractNum><w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'
            f'{over if kind == "override" else ""}</w:numbering>')


def save(path, d, rng, fragment=0.35, extra_parts=None, writer_cls=Writer, hook=None):
    wtr = writer_cls(rng, fragment)
    comments = []
    doc = wtr.document(d, comments)
    has_num = d.numbering is not None
    rels = ['<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>',
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>',
            '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/fontTable" Target="fontTable.xml"/>',
            '<Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="theme/theme1.xml"/>',
            '<Relationship Id="rId8" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>',
            '<Relationship Id="rId9" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>']
    ct = ['<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>',
          '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>',
          '<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>',
          '<Override PartName="/word/fontTable.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.fontTable+xml"/>',
          '<Override PartName="/word/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>',
          '<Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>',
          '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>',
          '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>',
          '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>']
    parts = {"word/document.xml": doc, "word/styles.xml": STYLES, "word/settings.xml": SETTINGS,
             "word/fontTable.xml": FONTS, "word/theme/theme1.xml": THEME}
    hdr = d.header or "Draft"
    parts["word/header1.xml"] = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<w:hdr {WNS}><w:p><w:r><w:t xml:space="preserve">'
                                 f'{escape(hdr)}</w:t></w:r></w:p></w:hdr>')
    parts["word/footer1.xml"] = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<w:ftr {WNS}><w:p><w:r><w:fldChar '
                                 'w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
                                 '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r><w:r><w:fldChar '
                                 'w:fldCharType="end"/></w:r></w:p></w:ftr>')
    if has_num:
        parts["word/numbering.xml"] = numbering_xml(d.numbering)
        rels.append('<Relationship Id="rId5" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>')
        ct.append('<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>')
    if d.footnotes:
        fx = "".join(f'<w:footnote w:id="{k}"><w:p><w:r><w:t xml:space="preserve">{escape(v)}</w:t></w:r></w:p></w:footnote>'
                     for k, v in d.footnotes.items())
        parts["word/footnotes.xml"] = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<w:footnotes {WNS}>'
                                       '<w:footnote w:type="separator" w:id="-1"><w:p><w:r><w:separator/></w:r></w:p></w:footnote>'
                                       '<w:footnote w:type="continuationSeparator" w:id="0"><w:p><w:r><w:continuationSeparator/></w:r></w:p></w:footnote>'
                                       f"{fx}</w:footnotes>")
        rels.append('<Relationship Id="rId6" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footnotes" Target="footnotes.xml"/>')
        ct.append('<Override PartName="/word/footnotes.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml"/>')
    if comments:
        cx = "".join(f'<w:comment w:id="{cid}" w:author="{escape(a)}" w:date="2026-05-18T10:20:00Z" w:initials="AP"><w:p><w:r>'
                     f'<w:t xml:space="preserve">{escape(t)}</w:t></w:r></w:p></w:comment>' for cid, (a, t) in comments)
        parts["word/comments.xml"] = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<w:comments {WNS}>{cx}</w:comments>'
        rels.append('<Relationship Id="rId7" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments" Target="comments.xml"/>')
        ct.append('<Override PartName="/word/comments.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml"/>')
    if hook:   # enrichment 2026-12-07: lets new fixtures add parts/rels (default None keeps older files byte-identical)
        hook(wtr, comments, parts, rels, ct)
    parts["word/_rels/document.xml.rels"] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<Relationships xmlns='
                                             '"http://schemas.openxmlformats.org/package/2006/relationships">' + "".join(rels) + "</Relationships>")
    parts["[Content_Types].xml"] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<Types xmlns="http://schemas.'
                                    'openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType='
                                    '"application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" '
                                    'ContentType="application/xml"/>' + "".join(ct) + "</Types>")
    parts["_rels/.rels"] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<Relationships xmlns="http://schemas.'
                            'openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.'
                            'openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
                            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/'
                            'metadata/core-properties" Target="docProps/core.xml"/><Relationship Id="rId3" Type="http://schemas.'
                            'openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
                            '</Relationships>')
    parts["docProps/core.xml"] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<cp:coreProperties xmlns:cp='
                                  '"http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://'
                                  'purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:dcmitype="http://purl.org/dc/'
                                  'dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>' + escape(d.title) +
                                  '</dc:title><dc:creator>Despacho</dc:creator><cp:lastModifiedBy>Despacho</cp:lastModifiedBy>'
                                  '<cp:revision>%d</cp:revision><dcterms:created xsi:type="dcterms:W3CDTF">2026-04-27T08:41:00Z'
                                  '</dcterms:created><dcterms:modified xsi:type="dcterms:W3CDTF">%04d-%02d-%02dT%02d:%02d:00Z'
                                  '</dcterms:modified></cp:coreProperties>' % ((2 + sum(map(ord, d.title)) % 17,) + DT[:5]))
    nwords = sum(len(x.split()) for x in para_texts(d))
    parts["docProps/app.xml"] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<Properties xmlns="http://schemas.'
                                 'openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.'
                                 'openxmlformats.org/officeDocument/2006/docPropsVTypes"><Template>Normal.dotm</Template>'
                                 '<TotalTime>%d</TotalTime><Pages>%d</Pages><Words>%d</Words><Application>Microsoft Office Word'
                                 '</Application><DocSecurity>0</DocSecurity><Lines>%d</Lines><Paragraphs>%d</Paragraphs>'
                                 '<ScaleCrop>false</ScaleCrop><Company></Company><LinksUpToDate>false</LinksUpToDate>'
                                 '<SharedDoc>false</SharedDoc><HyperlinksChanged>false</HyperlinksChanged><AppVersion>16.0000'
                                 '</AppVersion></Properties>' % (nwords // 9 + 3, max(1, nwords // 420 + 1), nwords,
                                                                 max(1, nwords // 11), len(d.blocks)))
    parts.update(extra_parts or {})
    order = ["[Content_Types].xml", "_rels/.rels", "word/document.xml"] + sorted(k for k in parts if k not in
                                                                              ("[Content_Types].xml", "_rels/.rels", "word/document.xml"))
    with zipfile.ZipFile(path, "w") as z:
        for k in order:
            zi = zipfile.ZipInfo(k, DT)
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, parts[k])


def para_texts(d, accept=True):
    out = []
    for b in d.blocks:
        if isinstance(b, Para):
            out.append(rev_text(b, accept))
        else:
            for row in b.rows:
                for c in row:
                    if c.nested:
                        for r2 in c.nested.rows:
                            for c2 in r2:
                                out += [rev_text(p, accept) for p in c2.paras]
                    out += [rev_text(p, accept) for p in c.paras]
    return out


def rev_text(p, accept=True):
    if not p.rev:
        return p.text()
    keep = {"=", "+"} if accept else {"=", "-"}
    return "".join(t for k, t, _, _ in p.rev if k in keep)


# ------------------------------------------------------------------ contract text (original, fictional parties)
LANDLORD = "Inmuebles Ribera Chamberí, S.L."
TENANT = "Lumbre Diseño Interior, S.L."


def lease_clauses(months="doce (12)", rent="2.450", deposit="dos (2)", city="Madrid"):
    return [
        ("Title", "CONTRATO DE ARRENDAMIENTO DE LOCAL — COMMERCIAL LEASE AGREEMENT"),
        (None, f"In {city}, on the twelfth day of May 2026."),
        ("Heading1", "PARTIES"),
        (None, f"On the one part, {LANDLORD}, with registered office at Calle de Ponzano 61, 28003 Madrid (the \"Landlord\")."),
        (None, f"On the other part, {TENANT}, with registered office at Calle de Fernández de la Hoz 22, 28010 Madrid (the \"Tenant\")."),
        ("Heading1", "1. PREMISES"),
        (None, "1.1 The Landlord lets to the Tenant the ground-floor commercial premises at Calle de Ponzano 61, local 2, with a usable area of 118 square metres (the \"Premises\")."),
        (None, "1.2 The Premises are let as a showroom and design studio and for no other purpose without the prior written consent of the Landlord."),
        ("Heading1", "2. TERM"),
        (None, f"2.1 The lease is granted for a term of {months} meses (months) starting on 1 June 2026."),
        (None, "2.2 The Tenant may terminate the lease on three months' written notice after the first anniversary."),
        ("Heading1", "3. RENT"),
        (None, f"3.1 The monthly rent is EUR {rent} plus VAT, payable in advance within the first five working days of each month."),
        (None, "3.2 The rent shall be updated each year in line with the Índice de Garantía de Competitividad published by the Instituto Nacional de Estadística."),
        ("Heading1", "4. DEPOSIT AND GUARANTEE"),
        (None, f"4.1 On signing, the Tenant shall pay a deposit equal to {deposit} months' rent, as required by Article 36 of the Ley de Arrendamientos Urbanos."),
        (None, "4.2 The Tenant shall deliver a first-demand bank guarantee for six months' rent within fifteen days of signing."),
        ("Heading1", "5. WORKS"),
        (None, "5.1 The Tenant may carry out fit-out works that do not affect the structure of the building, subject to the Landlord's approval of the plans, which shall not be unreasonably withheld."),
        (None, "5.2 On expiry the Tenant shall leave the Premises in good condition, fair wear and tear excepted."),
        ("Heading1", "6. ASSIGNMENT"),
        (None, "6.1 The Tenant may not assign the lease or sublet the Premises without the Landlord's prior written consent."),
        ("Heading1", "7. NOTICES"),
        (None, "7.1 Notices shall be sent by burofax or by e-mail to legal@example.org with acknowledgement of receipt."),
        ("Heading1", "8. GOVERNING LAW"),
        (None, "8.1 This agreement is governed by Spanish law. The parties submit to the courts of the city of Madrid."),
    ]


def doc_from(clauses, header="Borrador 1 – 12.05.2026", title="Lease"):
    blocks = []
    for style, text in clauses:
        label = text.split(" ")[0].rstrip(".") if (text[:1].isdigit() and style is None) else None
        blocks.append(Para([Run(text)], style=style, label=label))
    return Doc(blocks, header=header, title=title)


def set_text(d, idx, new):
    d.blocks[idx].runs = [Run(new)]


def gen_s1(out, tr, rng):
    dd = os.path.join(out, "s1"); os.makedirs(dd, exist_ok=True)
    pairs = {}
    variants = [
        ("lease_local2", dict(), dict(months="seis (6)"), "term 12 -> 6 months"),
        ("lease_rent", dict(), dict(rent="2.600"), "rent amount"),
        ("lease_deposit", dict(), dict(deposit="tres (3)"), "deposit months"),
        ("lease_city", dict(), dict(city="Madrid"), "whitespace-only change + appended clause"),
        ("lease_delete", dict(), dict(), "paragraph deleted in the middle"),
        ("lease_empty", dict(), dict(), "empty paragraph inserted + word changes"),
    ]
    for name, ka, kb, what in variants:
        a = doc_from(lease_clauses(**ka)); b = doc_from(lease_clauses(**kb), header="Borrador 2 – 19.05.2026")
        if name == "lease_city":
            t = b.blocks[18].runs[0].text; b.blocks[18].runs = [Run(t.replace("plans, which", "plans,  which"))]
            b.blocks.append(Para("8.2 Each party shall bear its own costs of preparing this agreement.", label="8.2"))
        if name == "lease_delete":
            del b.blocks[16]
        if name == "lease_empty":
            b.blocks.insert(10, Para([Run("")]))
            set_text(b, 7, b.blocks[7].text().replace("showroom and design studio", "showroom, design studio and small events venue"))
        sa, sb = os.path.join(dd, f"{name}_v1.docx"), os.path.join(dd, f"{name}_v2.docx")
        save(sa, a, random.Random(rng.random())); save(sb, b, random.Random(rng.random()))
        pairs[name] = {"old": para_texts(a), "new": para_texts(b), "what": what}
    json.dump(pairs, open(os.path.join(tr, "truth_s1.json"), "w"), indent=0, ensure_ascii=False)


SPA = [
    ("Title", "SHARE PURCHASE AGREEMENT"), ("Heading1", "RECITALS"),
    (None, "(A) The Sellers are the legal and beneficial owners of all the issued shares of Talleres Cierzo Robótica, S.L. (the \"Company\")."),
    (None, "(B) The Buyer wishes to acquire the Shares on the terms of this Agreement."),
    ("Heading1", "1. DEFINITIONS"),
    (None, "1.1 \"Completion Date\" means the date falling ten Business Days after the last Condition is satisfied."),
    (None, "1.2 \"Business Day\" means a day other than a Saturday, Sunday or public holiday in Madrid."),
    (None, "1.3 \"Accounts\" means the audited accounts of the Company for the year ended 31 December 2025."),
    ("Heading1", "2. SALE AND PURCHASE"),
    (None, "2.1 The Sellers shall sell and the Buyer shall buy the Shares free from all encumbrances."),
    ("Heading1", "3. PRICE"),
    (None, "3.1 The price for the Shares is 1.200.000 € (the \"Price\")."),
    (None, "3.2 The Price shall be paid by bank transfer on the Completion Date."),
    (None, "3.3 An amount of 120.000 € shall be retained in escrow for eighteen months."),
    ("Heading1", "4. CONDITIONS"),
    (None, "4.1 Completion is conditional on the approval of the competition authority, if required."),
    (None, "4.2 The Buyer may waive any Condition by written notice."),
    ("Heading1", "5. COMPLETION"),
    (None, "5.1 Completion shall take place at the offices of the Buyer's lawyers."),
    ("Heading1", "7. WARRANTIES"),
    (None, "7.1 The Sellers give the Warranties as at the date of this Agreement."),
    (None, "7.2 The Warranties are qualified by matters fairly disclosed."),
    (None, "7.3 The Sellers' total liability shall not exceed:"),
    (None, "(a) for the Fundamental Warranties, the Price;"),
    (None, "(b) for all other claims, thirty per cent of the Price."),
    ("Heading1", "9. RESTRICTIVE COVENANTS"),
    (None, "9.1 For two years after Completion no Seller shall compete with the Company within Spain."),
    ("Heading1", "11. COSTS"),
    (None, "11.1 Each party shall pay its own costs."),
    (None, "11.2 Notarial costs shall be borne by the Buyer."),
    ("Heading1", "14. CONFIDENTIALITY"),
    (None, "14.1 Each party shall keep confidential the terms of this Agreement and all information received about the other party, save as required by law or by any stock exchange."),
    (None, "14.2 This clause survives termination for three years."),
    ("Heading1", "15. GOVERNING LAW"),
    (None, "15.1 This Agreement is governed by Spanish law."),
]


def spa_doc(header="Draft 3 – 12.05.2026", clauses=None):
    d = doc_from(clauses or SPA, header=header, title="SPA")
    last = None
    for b in d.blocks:
        t = b.text()
        if t[:1].isdigit() and b.style is None:
            last = t.split(" ")[0]; b.label = last
        elif t.startswith("(") and b.style is None and last:
            b.label = (last + t.split(" ")[0]) if t[1] in "ab" else "Recitals"
            if t.startswith("(A)") or t.startswith("(B)"):
                b.label = "Recitals"
    return d


def find(d, prefix):
    for i, b in enumerate(d.blocks):
        if isinstance(b, Para) and b.text().startswith(prefix):
            return i
    raise KeyError(prefix)


def gen_s2(out, tr, rng):
    dd = os.path.join(out, "s2"); os.makedirs(dd, exist_ok=True)
    a, b = spa_doc(), spa_doc("Draft 4 – 19.05.2026")
    ch = []

    def edit(prefix, old, new, label):
        i = find(b, prefix); t = b.blocks[i].text(); assert old in t, (old, t)
        set_text(b, i, t.replace(old, new)); ch.append({"label": label, "kind": "changed", "old": old, "new": new})
    edit("(B)", "wishes to acquire", "wishes to acquire, directly or through a subsidiary,", "Recitals")
    edit("1.1", "ten Business Days", "fifteen Business Days", "1.1")
    edit("1.3", "31 December 2025", "31 December 2025 and the management accounts to 31 March 2026", "1.3")
    edit("3.1", "1.200.000 €", "1.250.000 €", "3.1")
    edit("3.3", "120.000 €", "150.000 €", "3.3")
    edit("3.3", "eighteen months", "twenty-four months", "3.3")
    edit("4.2", "by written notice", "by written notice to the Sellers", "4.2")
    edit("5.1", "Buyer's lawyers", "Sellers' lawyers or remotely by exchange of signatures", "5.1")
    edit("(b) for all", "thirty per cent", "twenty per cent", "7.3(b)")
    edit("9.1", "two years", "three years", "9.1")
    edit("9.1", "within Spain", "within Spain and Portugal", "9.1")
    edit("14.1", "by any stock exchange", "by any regulatory authority", "14.1")
    i = find(b, "4.2"); b.blocks.insert(i + 1, Para("4.3 If the Conditions are not satisfied by 30 September 2026 either party may terminate this Agreement.", label="4.3"))
    ch.append({"label": "4.3", "kind": "inserted"})
    i = find(b, "11.2"); del b.blocks[i]; ch.append({"label": "11.2", "kind": "deleted"})
    save(os.path.join(dd, "spa_v3.docx"), a, random.Random(21)); save(os.path.join(dd, "spa_v4.docx"), b, random.Random(22))
    json.dump({"old": para_texts(a), "new": para_texts(b), "changes": ch, "n_changes": len(ch)},
              open(os.path.join(tr, "truth_s2.json"), "w"), indent=0, ensure_ascii=False)


def price_table(rows, extra_col=False):
    hdr = [Cell("Zone"), Cell("Product line"), Cell("Price (EUR/unit)")] + ([Cell("Minimum order")] if extra_col else [])
    t = [hdr]
    for z, pl, pr in rows:
        t.append([Cell(z), Cell(pl), Cell(pr)] + ([Cell("200")] if extra_col else []))
    return Table(t, label="Schedule 1")


def gen_s3(out, tr, rng):
    dd = os.path.join(out, "s3"); os.makedirs(dd, exist_ok=True)
    base_rows = [("Zona Norte", "Lámparas de pie", "14,20"), ("Zona Norte", "Apliques", "9,80"), ("Zona Centro", "Lámparas de pie", "13,90"),
                 ("Zona Centro", "Apliques", "9,60"), ("Zona Sur", "Lámparas de pie", "14,60")]
    intro = [Para("DISTRIBUTION AGREEMENT — SCHEDULE 1 (PRICES)", style="Title"),
             Para("The Distributor shall buy the Products at the following prices, exclusive of VAT:")]
    truth = {}
    mk = lambda rows, extra=False, move=False: Doc(([Para("Recital text before the schedule."), Para("Second recital.")] if move else [])
                                                   + intro + [price_table(rows, extra)] + ([] if move else [Para("Recital text before the schedule."), Para("Second recital.")])
                                                   + [Para("Prices are reviewed every January.")], title="Distribution")
    cases = {
        "dist_prices": (mk(base_rows), mk([(z, p, "14,90" if (z, p) == ("Zona Norte", "Lámparas de pie") else pr) for z, p, pr in base_rows]
                                          + [("Islas Canarias", "Apliques", "11,40")]), "cell change + row inserted"),
        "dist_rowdel": (mk(base_rows), mk(base_rows[:2] + base_rows[3:]), "row deleted"),
        "dist_column": (mk(base_rows), mk(base_rows, extra=True), "column added (stated fallback)"),
        "dist_moved": (mk(base_rows), mk(base_rows, move=True), "table moved down by two paragraphs, unchanged"),
    }
    # warranty table with merged cells and a nested table
    def wt(v):
        nested = Table([[Cell("Model"), Cell("Months")], [Cell("Serie Alba"), Cell(v)]])
        return Doc([Para("WARRANTY TABLE", style="Heading1"),
                    Table([[Cell("Category", span=2), Cell("Terms")],
                           [Cell("Lighting", vmerge="restart"), Cell("Indoor"), Cell("24 months parts and labour", nested=nested)],
                           [Cell("", vmerge="cont"), Cell("Outdoor"), Cell("12 months parts only")]], label="Schedule 2")],
                   title="Warranty")
    cases["warranty_merged"] = (wt("24"), wt("36"), "nested table cell change; gridSpan/vMerge kept")
    for name, (a, b, what) in cases.items():
        save(os.path.join(dd, f"{name}_v1.docx"), a, random.Random(31)); save(os.path.join(dd, f"{name}_v2.docx"), b, random.Random(32))
        truth[name] = {"old": para_texts(a), "new": para_texts(b), "what": what}
    json.dump(truth, open(os.path.join(tr, "truth_s3.json"), "w"), indent=0, ensure_ascii=False)


def gen_s4(out, tr, rng):
    dd = os.path.join(out, "s4"); os.makedirs(dd, exist_ok=True)

    def firm(v):
        bl = [Para("SHARE PURCHASE AGREEMENT", style="Title"),
              Para([Run("1.1 "), Run("\"Completion Date\"", b=(v == 2)), Run(" means the date on which Completion occurs.")], label="1.1"),
              Para([Run("1.2 "), Run("\"Accounts\"", b=True), Run(" means the audited accounts of the "), Run("Company", b=True), Run(" for 2025.")], label="1.2"),
              Para([Run("3.1 The "), Run("Price", b=True), Run(" is "), Run("[●]" if v == 1 else "1.250.000 €", highlight="yellow" if v == 1 else None),
                    Run(" payable on the "), Run("Completion Date", b=True), Run(".")], label="3.1"),
              Para([Run("7.4 As the parties agreed, "), Run("“pacta sunt servanda”", i=True, font="Garamond", lang="es-ES"),
                    Run(", and the Sellers' liability is limited as set out in clause "), Run("7.3", field="REF:_Ref7_3"),
                    Run(" and " + ("not otherwise" if v == 1 else "in no case otherwise") + ".")], label="7.4"),
              Para([Run("Page "), Run("1", field="PAGE"), Run(" of the execution version.")])]
        for p in bl:
            for r in p.runs:
                if r.rpr.get("highlight") is None:
                    r.rpr.pop("highlight", None)
        return Doc(bl, title="SPA firm")
    a, b = firm(1), firm(2)
    save(os.path.join(dd, "spa_firm_v4.docx"), a, random.Random(41)); save(os.path.join(dd, "spa_firm_v5.docx"), b, random.Random(42))
    truth = {"spa_firm": {"old": para_texts(a), "new": para_texts(b),
                          "format_only": [{"label": "1.1", "text": "\"Completion Date\"", "change": "bold added -> w:rPrChange only"}],
                          "placeholder": {"label": "3.1", "old": "[●] (highlight yellow)", "new": "1.250.000 €"},
                          "garamond_run": "“pacta sunt servanda”", "fields": ["REF _Ref7_3", "PAGE"]}}
    for k in (1, 2):
        aa, bb = spa_doc(), spa_doc("Draft 5")
        for blk in aa.blocks + bb.blocks:
            if isinstance(blk, Para) and blk.text().startswith("1."):
                t = blk.text(); q = t.split("\"")
                if len(q) >= 3:
                    blk.runs = [Run(q[0]), Run("\"" + q[1] + "\"", b=True), Run("\"".join(q[2:]))]
        i = find(bb, "9.1" if k == 1 else "14.1"); t = bb.blocks[i].text()
        set_text(bb, i, t.replace("Company", "Group").replace("confidential", "strictly confidential"))
        save(os.path.join(dd, f"spa_terms{k}_v1.docx"), aa, random.Random(43 + k)); save(os.path.join(dd, f"spa_terms{k}_v2.docx"), bb, random.Random(45 + k))
        truth[f"spa_terms{k}"] = {"old": para_texts(aa), "new": para_texts(bb)}
    json.dump(truth, open(os.path.join(tr, "truth_s4.json"), "w"), indent=0, ensure_ascii=False)


def gen_s5(out, tr, rng):
    dd = os.path.join(out, "s5"); os.makedirs(dd, exist_ok=True)
    truth = {}
    a = spa_doc(); b = spa_doc("Draft 5 – 26.05.2026")
    i = find(b, "14.1"); conf = b.blocks[i - 1:i + 2]; del b.blocks[i - 1:i + 2]
    conf[1].runs = [Run(conf[1].text().replace("keep confidential", "keep strictly confidential").replace("by law", "by applicable law"))]
    j = find(b, "9.1")
    b.blocks[j - 1:j - 1] = conf
    save(os.path.join(dd, "spa_moved_v4.docx"), a, random.Random(51)); save(os.path.join(dd, "spa_moved_v5.docx"), b, random.Random(52))
    truth["spa_moved"] = {"old": para_texts(a), "new": para_texts(b), "move": {"from": "14", "to": "9", "paragraphs": 3, "words_changed": 2}}
    a = doc_from(lease_clauses()); b = doc_from(lease_clauses())
    i = find(b, "6.1"); blk = b.blocks[i - 1:i + 1]; del b.blocks[i - 1:i + 1]
    b.blocks[find(b, "4.1") - 1:find(b, "4.1") - 1] = blk
    b.blocks.insert(find(b, "8.1"), Para("Not used."))
    a.blocks.insert(find(a, "2.1"), Para("Not used."))
    save(os.path.join(dd, "lease_moved_v1.docx"), a, random.Random(53)); save(os.path.join(dd, "lease_moved_v2.docx"), b, random.Random(54))
    truth["lease_moved"] = {"old": para_texts(a), "new": para_texts(b), "move": {"clause": "6", "paragraphs": 2},
                            "not_moves": ["Not used."]}
    a = spa_doc(); b = spa_doc()
    i = find(b, "11.1"); h = b.blocks[i - 1]; del b.blocks[i - 1]
    b.blocks.insert(find(b, "15.1") - 1, h)   # a 2-word heading moves: must NOT be reported as a move
    save(os.path.join(dd, "spa_heading_v1.docx"), a, random.Random(55)); save(os.path.join(dd, "spa_heading_v2.docx"), b, random.Random(56))
    truth["spa_heading"] = {"old": para_texts(a), "new": para_texts(b), "short_paragraph_not_move": "11. COSTS"}
    json.dump(truth, open(os.path.join(tr, "truth_s5.json"), "w"), indent=0, ensure_ascii=False)


def auto_doc(clauses, kind="plain", header="Draft"):
    """clauses: list of (level, text); level 0 = heading clause, 1 = sub-clause, 2 = (a), 3 = (i)"""
    bl = [Para("AGREEMENT", style="Title")]
    for lvl, text in clauses:
        bl.append(Para(text, num=(2 if kind == "override" else 1, lvl)))
    return Doc(bl, header=header, numbering=kind, title="Auto-numbered")


def compute_labels(clauses, start0=1):
    c = [start0 - 1, 0, 0, 0]
    out = []
    for lvl, _ in clauses:
        c[lvl] += 1
        for k in range(lvl + 1, 4):
            c[k] = 0
        if lvl == 0:
            out.append(f"{c[0]}.")
        elif lvl == 1:
            out.append(f"{c[0]}.{c[1]}")
        elif lvl == 2:
            out.append(f"({'abcdefghijklmnopqrstuvwxyz'[c[2] - 1]})")
        else:
            out.append("(" + ["i", "ii", "iii", "iv", "v", "vi"][c[3] - 1] + ")")
    return out


def gen_s6(out, tr, rng):
    dd = os.path.join(out, "s6"); os.makedirs(dd, exist_ok=True)
    base = [(0, "DEFINITIONS"), (1, "Terms defined in the Disclosure Letter have the same meaning here."),
            (0, "PRICE"), (1, "The Price is payable in cash."), (1, "Deferred consideration is payable in two instalments."),
            (0, "CONDITIONS"), (1, "Completion is conditional on merger clearance."), (2, "the clearance is unconditional; or"),
            (3, "given subject to remedies the Buyer accepts;"), (3, "deemed given by expiry of the waiting period;"),
            (2, "the Buyer waives the Condition."),
            (0, "COVENANTS"), (1, "The Sellers shall run the business in the ordinary course."), (1, "No dividends shall be paid."),
            (1, "No new hires above EUR 80.000 per year."), (1, "No change to the auditors."), (1, "No capital expenditure above EUR 50.000."),
            (1, "No new borrowing."), (1, "No settlement of litigation."), (1, "No amendment of material contracts."),
            (0, "GOVERNING LAW"), (1, "Spanish law applies.")]
    truth = {}
    for name, kind, start in (("conditions", "plain", 1), ("legal", "legal", 1), ("override", "override", 5)):
        new = list(base)
        k = [i for i, (l, t) in enumerate(new) if t.startswith("The Sellers shall run")][0]
        new.insert(k + 1, (1, "The Sellers shall give the Buyer access to the books on reasonable notice."))
        if name == "legal":
            new[[i for i, (l, t) in enumerate(new) if t.startswith("No new borrowing")][0]] = (1, "No new borrowing above EUR 25.000.")
        a, b = auto_doc(base, kind, "Draft 6"), auto_doc(new, kind, "Draft 7")
        save(os.path.join(dd, f"{name}_v6.docx"), a, random.Random(61)); save(os.path.join(dd, f"{name}_v7.docx"), b, random.Random(62))
        truth[name] = {"old": para_texts(a), "new": para_texts(b), "old_labels": compute_labels(base, start),
                       "new_labels": compute_labels(new, start), "inserted": "The Sellers shall give the Buyer access",
                       "numbering": kind}
    json.dump(truth, open(os.path.join(tr, "truth_s6.json"), "w"), indent=0, ensure_ascii=False)


THEIRS = "Bufete Arenal Pons (A. Pons)"


def gen_s7(out, tr, rng):
    dd = os.path.join(out, "s7"); os.makedirs(dd, exist_ok=True)
    truth = {}
    for k in (1, 2, 3):
        ours = spa_doc("Draft 4 – 19.05.2026")
        theirs = spa_doc("Draft 5 (BAP) – 26.05.2026")
        i = find(theirs, "3.1")
        theirs.blocks[i].rev = [("=", "3.1 The price for the Shares is ", {}, THEIRS), ("-", "1.200.000 €", {}, THEIRS),
                                ("+", "1.180.000 €", {}, THEIRS), ("=", " (the \"Price\").", {}, THEIRS)]
        j = find(theirs, "9.1")
        theirs.blocks[j].rev = [("=", "9.1 For ", {}, THEIRS), ("-", "two", {}, THEIRS), ("+", "one", {}, THEIRS),
                                ("=", " year", {}, THEIRS), ("-", "s", {}, THEIRS),
                                ("=", " after Completion no Seller shall compete with the Company", {}, THEIRS),
                                ("-+", " in any market", {}, THEIRS), ("=", " within Spain.", {}, THEIRS)]
        m = find(theirs, "7.2")
        theirs.blocks[m].comment = (THEIRS, "We cannot accept general disclosure; please list specific matters.")
        if k >= 2:
            n = find(theirs, "11.2")
            theirs.blocks[n].rev = [("-", theirs.blocks[n].text(), {}, THEIRS)]
            theirs.blocks[n].comment = (THEIRS, "Deleted: notarial costs to be shared, see email.")
        if k == 3:
            q = find(theirs, "14.2")
            t = theirs.blocks[q].text()
            set_text(theirs, q, t.replace("three years", "five years"))   # a plain (untracked) edit hidden among tracked ones
        save(os.path.join(dd, f"spa_ours_v4_{k}.docx"), ours, random.Random(71))
        save(os.path.join(dd, f"spa_BAP_v5_{k}.docx"), theirs, random.Random(72), fragment=0.2)
        truth[f"pair{k}"] = {"ours": para_texts(ours), "theirs_accepted": para_texts(theirs, True),
                             "theirs_rejected": para_texts(theirs, False), "their_author": THEIRS,
                             "comments": 2 if k >= 2 else 1, "untracked_edit": "14.2 three -> five years" if k == 3 else None}
    json.dump(truth, open(os.path.join(tr, "truth_s7.json"), "w"), indent=0, ensure_ascii=False)


def gen_s8(out, tr, rng):
    dd = os.path.join(out, "s8"); os.makedirs(dd, exist_ok=True)
    truth = {}
    defs_a = SPA[:5] + [(None, "1.1 \"Completion Date\" means the date falling ten Business Days after the last Condition is satisfied."),
                        (None, "1.2 \"Business Day\" means a day other than a Saturday, Sunday or public holiday in Madrid."),
                        (None, "1.3 \"Accounts\" means the audited accounts of the Company for the year ended 31 December 2025."),
                        (None, "1.4 \"Locked Box Date\" means 31 December 2025.")] + SPA[8:]
    defs_b = SPA[:5] + [(None, "1.1 \"Completion Date\" means the date falling fifteen Business Days after the last Condition is satisfied."),
                        (None, "1.2 \"Business Day\" means a day other than a Saturday, Sunday or public holiday in Madrid."),
                        (None, "1.3 \"Accounts\" means the audited accounts of the Company for the year ended 31 December 2025."),
                        (None, "1.4 \"Leakage\" means any payment to the Sellers after the Locked Box Date.")] + SPA[8:]
    a, b = spa_doc("Draft 3 – 12.05.2026", defs_a), spa_doc("Draft 4 – 19.05.2026", defs_b)
    for d in (a, b):
        for blk in d.blocks:
            t = blk.text()
            if t.startswith("1.") and "\"" in t:
                q = t.split("\"")
                blk.runs = [Run(q[0]), Run("\"" + q[1] + "\"", b=True), Run("\"".join(q[2:]))]
    i = find(b, "7.2"); set_text(b, i, "7.2 The Warranties are qualified by matters fairly disclosed in the Disclosure Letter.")
    a.footnotes = {1: "Subject to confirmation of the escrow agent's fees.", 2: "Text agreed on the call of 8 May."}
    b.footnotes = {1: "Subject to confirmation of the escrow agent's fees and of the release mechanics.", 2: "Text agreed on the call of 8 May.",
                   3: "New: Buyer to confirm the Portuguese entities."}
    for d, refs in ((a, (1, 2)), (b, (1, 2, 3))):
        for r_, pre in zip(refs, ("3.3", "5.1", "9.1")):
            k = find(d, pre)
            d.blocks[k].runs.append(Run(f"[fn{r_}]"))
    a.blocks.append(Table([[Cell("Term"), Cell("Meaning")], [Cell("\"Escrow Agent\""), Cell("Banco Fiduciario Ejemplo, S.A.")]]))
    b.blocks.append(Table([[Cell("Term"), Cell("Meaning")], [Cell("\"Escrow Agent\""), Cell("Banco Fiduciario Ejemplo, S.A., Madrid branch")]]))
    save(os.path.join(dd, "spa_defs_v3.docx"), a, random.Random(81)); save(os.path.join(dd, "spa_defs_v4.docx"), b, random.Random(82))
    truth["spa_defs"] = {"old": para_texts(a), "new": para_texts(b), "header": ["Draft 3 – 12.05.2026", "Draft 4 – 19.05.2026"],
                         "terms": {"added": ["Leakage"], "removed": ["Locked Box Date"], "redefined": ["Completion Date", "Escrow Agent"],
                                   "used_not_defined": ["Disclosure Letter"]},
                         "footnotes": {"changed": [1], "added": [3]},
                         "note": "footnote references are written as literal [fnN] markers in the body text of this pair (stated)"}
    a2, b2 = doc_from(lease_clauses(), header="Borrador 2 – 19.05.2026"), doc_from(lease_clauses(rent="2.500"), header="Borrador 3 – 02.06.2026")
    save(os.path.join(dd, "lease_hdr_v2.docx"), a2, random.Random(83)); save(os.path.join(dd, "lease_hdr_v3.docx"), b2, random.Random(84))
    truth["lease_hdr"] = {"old": para_texts(a2), "new": para_texts(b2), "header": ["Borrador 2 – 19.05.2026", "Borrador 3 – 02.06.2026"]}
    json.dump(truth, open(os.path.join(tr, "truth_s8.json"), "w"), indent=0, ensure_ascii=False)


# ------------------------------------------------------------------ s9 broken files + big pair
def cfb(streams):
    """minimal Compound File Binary (v3, 512-byte sectors) with the given small streams in the root storage"""
    sec = 512
    names = ["Root Entry"] + [n for n, _ in streams]
    data_secs, blob = [], b""
    for _, d in streams:
        n = max(1, (len(d) + sec - 1) // sec)
        data_secs.append((len(blob) // sec, n, len(d)))
        blob += d.ljust(n * sec, b"\0")
    ndata = len(blob) // sec
    dir_sec = ndata
    fat_sec = ndata + 1
    fat = []
    for start, n, _ in data_secs:
        fat += [start + k + 1 for k in range(n - 1)] + [0xFFFFFFFE]
    fat += [0xFFFFFFFE, 0xFFFFFFFD]
    fat += [0xFFFFFFFF] * (128 - len(fat))
    ents = b""
    for i, nm in enumerate(names):
        u = nm.encode("utf-16-le") + b"\0\0"
        typ = 5 if i == 0 else 2
        child = 1 if i == 0 and len(names) > 1 else 0xFFFFFFFF
        right = i + 1 if 0 < i < len(names) - 1 else 0xFFFFFFFF
        start, size = (0xFFFFFFFE, 0) if i == 0 else (data_secs[i - 1][0], data_secs[i - 1][2])
        if size < 4096 and i > 0:
            pass  # streams < 4096 would normally live in the mini stream; this file uses regular sectors (readers accept it)
        e = u.ljust(64, b"\0") + struct.pack("<HBBIII", len(u), typ, 1, 0xFFFFFFFF, right, child)
        e += b"\0" * 16 + struct.pack("<I", 0) + b"\0" * 16 + struct.pack("<III", start, size, 0)
        ents += e
    ents = ents.ljust(sec, b"\0")
    hdr = (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 16 + struct.pack("<HHHHH", 0x3E, 3, 0xFFFE, 9, 6) + b"\0" * 6
           + struct.pack("<IIIIIIIII", 0, 1, dir_sec, 0, 4096, 0xFFFFFFFE, 0, 0xFFFFFFFE, 0))
    difat = [fat_sec] + [0xFFFFFFFF] * 108
    hdr += struct.pack("<109I", *difat)
    return hdr + blob + ents + struct.pack("<128I", *fat)


def gen_s9(out, tr, rng, big_pages=0):
    dd = os.path.join(out, "s9"); os.makedirs(dd, exist_ok=True)
    if big_pages:
        clauses = []
        r = random.Random(91)
        for n in range(1, big_pages * 3 + 1):
            clauses.append(("Heading1", f"{n}. SCHEDULE ITEM {n}"))
            for k in range(1, 6):
                clauses.append((None, f"{n}.{k} The Sellers warrant that the asset register entry {n}-{k} is accurate and that no "
                                      f"encumbrance affects it, save as disclosed in folder {r.randint(1, 40)} of the data room."))
        a = spa_doc("Draft 9", SPA[:5] + clauses)
        b = copy.deepcopy(a)
        changes = []
        for _ in range(60):
            i = r.randrange(6, len(b.blocks))
            t = b.blocks[i].text()
            if "data room" in t:
                set_text(b, i, t.replace("accurate", "complete and accurate")); changes.append(b.blocks[i].label)
        k = find(b, "18.")
        set_text(b, k, b.blocks[k].text().replace("asset register", "fixed-asset register")); changes.append(b.blocks[k].label)
        save(os.path.join(dd, "spa_big_v8.docx"), a, random.Random(92)); save(os.path.join(dd, "spa_big_v9.docx"), b, random.Random(93))
        json.dump({"old": para_texts(a), "new": para_texts(b), "changed_labels": changes},
                  open(os.path.join(tr, "truth_s9_big.json"), "w"), ensure_ascii=False)
        return
    bd = os.path.join(dd, "broken"); os.makedirs(bd, exist_ok=True)
    open(os.path.join(bd, "Contrato arrendamiento ANTIGUO.doc"), "wb").write(cfb([("WordDocument", b"\xec\xa5" + b"\0" * 1534),
                                                                                  ("1Table", b"\0" * 512)]))
    open(os.path.join(bd, "SPA_protegido.docx"), "wb").write(cfb([("EncryptionInfo", b"\x04\x00\x04\x00\x40\x00\x00\x00" + b"\0" * 504),
                                                                   ("EncryptedPackage", os.urandom(0) or bytes(r % 251 for r in range(3000)))]))
    good = os.path.join(out, "s1", "lease_rent_v2.docx")
    raw = open(good, "rb").read()
    open(os.path.join(bd, "lease_from_email.docx"), "wb").write(raw[: len(raw) * 2 // 3])
    with zipfile.ZipFile(good) as z:
        parts = {n: z.read(n) for n in z.namelist()}
    lol = ('<?xml version="1.0"?>\n<!DOCTYPE w:document [\n <!ENTITY a "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAA">\n'
           + "".join(f' <!ENTITY {c} "{("&" + p + ";") * 10}">\n' for p, c in zip("abcdefgh", "bcdefghi")) + "]>\n")
    doc = parts["word/document.xml"].decode("utf-8").split("\r\n", 1)[1]
    for name, dtd, inject in (("unknown_sender_offer.docx", lol, "&i;"),
                              ("unknown_sender_offer2.docx", '<?xml version="1.0"?>\n<!DOCTYPE w:document [\n <!ENTITY x SYSTEM "file:///etc/hostname">\n]>\n', "&x;")):
        d2 = dtd + doc.replace("Notices shall be sent", "Notices shall be sent " + inject, 1)
        with zipfile.ZipFile(os.path.join(bd, name), "w") as z:
            for n, v in parts.items():
                zi = zipfile.ZipInfo(n, DT); zi.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(zi, d2 if n == "word/document.xml" else v)
    json.dump({"broken": {"Contrato arrendamiento ANTIGUO.doc": "OLE2 .doc -> 'old Word format, save as .docx', exit 2",
                          "SPA_protegido.docx": "OLE2 with EncryptedPackage -> 'password protected', exit 2",
                          "lease_from_email.docx": "truncated zip -> clear error, exit 2",
                          "unknown_sender_offer.docx": "nested entity expansion -> refused < 2 s, RSS < 200 MB",
                          "unknown_sender_offer2.docx": "external entity file:///etc/hostname -> refused, nothing from the file system in output"}},
              open(os.path.join(tr, "truth_s9.json"), "w"), indent=1, ensure_ascii=False)


def gen_s10(out, tr, rng):
    ours = os.path.join(out, "s10", "closing_ours"); theirs = os.path.join(out, "s10", "closing_theirs")
    os.makedirs(ours, exist_ok=True); os.makedirs(theirs, exist_ok=True)
    names = [("SPA_v7.docx", "SPA_v8 FINAL.docx", True), ("Disclosure Letter.docx", "Disclosure Letter (2).docx", True),
             ("Escritura de compraventa.docx", "Escritura de compraventa_v2.docx", True), ("Side Letter SPA.docx", "Side Letter SPA_v3.docx", True),
             ("Escrow Agreement.docx", "Escrow Agreement.docx", False), ("Board minutes Cierzo.docx", "Board minutes Cierzo_FINAL.docx", True),
             ("Resignation letter director.docx", "Resignation letter director (clean).docx", True),
             ("Funds flow.docx", "Funds Flow v4.docx", True), ("Power of attorney Buyer.docx", None, False),
             ("Shareholder register extract.docx", "Shareholder register extract.docx", False),
             ("Completion checklist.docx", "Completion checklist_v12.docx", True), (None, "Transitional services letter.docx", False)]
    truth = {"pairs": [], "unmatched_ours": [], "unmatched_theirs": []}
    for k, (o, t, changed) in enumerate(names):
        cl = lease_clauses() if k % 2 else SPA
        a = spa_doc("Closing", cl) if not k % 2 else doc_from(cl)
        b = copy.deepcopy(a)
        if changed:
            i = 3 if len(b.blocks) > 3 else 0
            set_text(b, i, b.blocks[i].text() + " (as amended at closing)")
        if o:
            save(os.path.join(ours, o), a, random.Random(100 + k))
        if t:
            save(os.path.join(theirs, t), b, random.Random(100 + k))
        if o and t:
            truth["pairs"].append({"ours": o, "theirs": t, "changed": changed})
        elif o:
            truth["unmatched_ours"].append(o)
        else:
            truth["unmatched_theirs"].append(t)
    truth["trap"] = "'SPA_v8 FINAL.docx' must pair with 'SPA_v7.docx', not 'Side Letter SPA.docx'; identical files -> 'no changes'"
    json.dump(truth, open(os.path.join(tr, "truth_s10.json"), "w"), indent=1, ensure_ascii=False)

# ================================================================== enrichment 2026-12-07 (additive)
# New fixtures and truth for the enriched idea plan. Nothing above this line changes its output: every new file uses
# its own random.Random(<new seed>) and WriterX/hooks, and new truth goes to truth/truth_sN_enrich.json.
import datetime, io, re, shutil, zlib
from decimal import Decimal, ROUND_HALF_UP

SPECIAL = {"\t": "<w:tab/>", "\n": "<w:br/>", "‑": "<w:noBreakHyphen/>"}
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
CTW = "application/vnd.openxmlformats-officedocument.wordprocessingml."
W14 = 'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml"'
W15 = 'xmlns:w15="http://schemas.microsoft.com/office/word/2012/wordml"'
XHDR = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
STYLES_X = STYLES.replace("</w:styles>",
    '<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Heading1"/></w:style>'
    '<w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:rPr><w:b/><w:i/></w:rPr></w:style>'
    '<w:style w:type="character" w:styleId="Hyperlink"><w:name w:val="Hyperlink"/><w:rPr><w:u w:val="single"/></w:rPr></w:style>'
    '<w:style w:type="character" w:styleId="EndnoteReference"><w:name w:val="endnote reference"/><w:rPr>'
    '<w:vertAlign w:val="superscript"/></w:rPr></w:style></w:styles>')


def rpr_x(rpr, change=None):
    x = ""
    if rpr.get("rstyle"):
        x += f'<w:rStyle w:val="{rpr["rstyle"]}"/>'
    if rpr.get("font"):
        f = rpr["font"]; x += f'<w:rFonts w:ascii="{f}" w:hAnsi="{f}" w:cs="{f}"/>'
    if rpr.get("b"):
        x += "<w:b/><w:bCs/>"
    if rpr.get("i"):
        x += "<w:i/><w:iCs/>"
    if rpr.get("smallcaps"):
        x += "<w:smallCaps/>"
    if rpr.get("highlight"):
        x += f'<w:highlight w:val="{rpr["highlight"]}"/>'
    if rpr.get("u"):
        x += '<w:u w:val="single"/>'
    if rpr.get("lang"):
        x += f'<w:lang w:val="{rpr["lang"]}"/>'
    if change:
        cid, author, old = change
        inner = rpr_x(old) or "<w:rPr/>"
        x += f'<w:rPrChange w:id="{cid}" w:author="{escape(author)}" w:date="2026-05-18T10:14:00Z">{inner}</w:rPrChange>'
    return f"<w:rPr>{x}</w:rPr>" if x else ""


class WriterX(Writer):
    """Writer plus: w:tab/w:br/w:noBreakHyphen, smallCaps, hyperlinks, endnote references, bookmarks, pPr ind/jc,
    w:tblHeader rows, their formatting revisions (kind 'f' -> w:rPrChange) and comment replies."""
    def __init__(self, rng, fragment=0.35):
        super().__init__(rng, fragment)
        self.replies = []     # (reply_id, parent_id)

    def piece(self, text, rs, rprs, deleted):
        tag = "w:delText" if deleted else "w:t"
        inner, buf = "", ""
        for ch in text:
            if ch in SPECIAL:
                if buf:
                    inner += f'<{tag} xml:space="preserve">{escape(buf)}</{tag}>'; buf = ""
                inner += SPECIAL[ch]
            else:
                buf += ch
        if buf:
            inner += f'<{tag} xml:space="preserve">{escape(buf)}</{tag}>'
        return f'<w:r w:rsidR="{rs}">{rprs}{inner}</w:r>'

    def runs(self, runs, deleted=False, change=None):
        out = []
        for r in runs:
            if r.rpr.get("field"):
                out.append(Writer.runs(self, [r], deleted)); continue
            if r.rpr.get("endnote"):
                out.append(f'<w:r><w:rPr><w:rStyle w:val="EndnoteReference"/></w:rPr><w:endnoteReference w:id="{r.rpr["endnote"]}"/></w:r>')
                continue
            pieces = [r.text]
            if self.fragment and len(r.text) > 8 and self.rng.random() < self.fragment:
                cuts = sorted(self.rng.sample(range(1, len(r.text)), min(3, len(r.text) - 1)))
                pieces, prev = [], 0
                for c in cuts + [len(r.text)]:
                    pieces.append(r.text[prev:c]); prev = c
            rprs = rpr_x(r.rpr, change)
            x = "".join(self.piece(p, self.rng.choice(self.rsids), rprs, deleted) for p in pieces if p)
            if r.rpr.get("link"):
                x = f'<w:hyperlink r:id="{r.rpr["link"]}" w:history="1">{x}</w:hyperlink>'
            out.append(x)
        return "".join(out)

    def para(self, p, comments):
        ppr = ""
        if p.style:
            ppr += f'<w:pStyle w:val="{p.style}"/>'
        if p.num:
            ppr += f'<w:numPr><w:ilvl w:val="{p.num[1]}"/><w:numId w:val="{p.num[0]}"/></w:numPr>'
        if getattr(p, "ind", None):
            ppr += f'<w:ind w:left="{p.ind}"/>'
        if getattr(p, "jc", None):
            ppr += f'<w:jc w:val="{p.jc}"/>'
        body, cids = "", []
        bm = getattr(p, "bookmark", None)
        if bm:
            body += f'<w:bookmarkStart w:id="{bm[1]}" w:name="{bm[0]}"/>'
        if p.comment:
            cid = len(comments); comments.append((cid, p.comment)); cids.append(cid)
            for rep in getattr(p, "replies", []):
                rid = len(comments); comments.append((rid, rep)); cids.append(rid); self.replies.append((rid, cid))
            body += "".join(f'<w:commentRangeStart w:id="{c}"/>' for c in cids)
        if p.rev:
            for kind, text, rpr, author in p.rev:
                rr = [Run(text, **{k: v for k, v in rpr.items() if k != "_old"})]
                if kind == "=":
                    body += self.runs(rr)
                elif kind == "+":
                    body += f'<w:ins w:id="{self.nid() + 900}" w:author="{author}" w:date="2026-05-18T10:12:00Z">{self.runs(rr)}</w:ins>'
                elif kind == "-":
                    body += f'<w:del w:id="{self.nid() + 900}" w:author="{author}" w:date="2026-05-18T10:12:00Z">{self.runs(rr, True)}</w:del>'
                elif kind == "f":
                    body += self.runs(rr, change=(self.nid() + 900, author, rpr["_old"]))
        else:
            body += self.runs(p.runs)
        if bm:
            body += f'<w:bookmarkEnd w:id="{bm[1]}"/>'
        for c in cids:
            body += (f'<w:commentRangeEnd w:id="{c}"/><w:r><w:rPr><w:rStyle w:val="CommentReference"/></w:rPr>'
                     f'<w:commentReference w:id="{c}"/></w:r>')
        rs = self.rng.choice(self.rsids)
        return f'<w:p w:rsidR="{rs}" w:rsidRDefault="{rs}">' + (f"<w:pPr>{ppr}</w:pPr>" if ppr else "") + body + "</w:p>"

    def table(self, t, comments):
        ncol = max(sum(c.span for c in row) for row in t.rows)
        widths = t.widths or [9000 // ncol] * ncol
        x = ('<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="0" w:type="auto"/></w:tblPr><w:tblGrid>'
             + "".join(f'<w:gridCol w:w="{w}"/>' for w in widths) + "</w:tblGrid>")
        for ri, row in enumerate(t.rows):
            x += "<w:tr>" + ("<w:trPr><w:tblHeader/></w:trPr>" if ri < getattr(t, "header_rows", 0) else "")
            for c in row:
                tcpr = f'<w:tcW w:w="{widths[0] * c.span}" w:type="dxa"/>'
                if c.span > 1:
                    tcpr += f'<w:gridSpan w:val="{c.span}"/>'
                inner = "".join(self.para(p, comments) for p in c.paras)
                if c.nested:
                    inner = self.table(c.nested, comments) + inner
                x += f"<w:tc><w:tcPr>{tcpr}</w:tcPr>{inner}</w:tc>"
            x += "</w:tr>"
        return x + "</w:tbl>"


def mk_hook(styles=None, footer=None, endnotes=None, links=None, numbering=None):
    """Returns a save() hook adding the given parts. footer: text placed before the PAGE field."""
    def hook(wtr, comments, parts, rels, ct):
        if styles:
            parts["word/styles.xml"] = styles
        if numbering:
            parts["word/numbering.xml"] = numbering
        if footer is not None:
            parts["word/footer1.xml"] = (f'{XHDR}<w:ftr {WNS}><w:p><w:r><w:t xml:space="preserve">{escape(footer)} – page </w:t></w:r>'
                                         '<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> PAGE '
                                         '</w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r>'
                                         '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>')
        if endnotes:
            ex = "".join(f'<w:endnote w:id="{k}"><w:p><w:r><w:rPr><w:rStyle w:val="EndnoteReference"/></w:rPr><w:endnoteRef/></w:r>'
                         f'<w:r><w:t xml:space="preserve"> {escape(v)}</w:t></w:r></w:p></w:endnote>' for k, v in endnotes.items())
            parts["word/endnotes.xml"] = (f'{XHDR}<w:endnotes {WNS}><w:endnote w:type="separator" w:id="-1"><w:p><w:r><w:separator/>'
                                          '</w:r></w:p></w:endnote><w:endnote w:type="continuationSeparator" w:id="0"><w:p><w:r>'
                                          f'<w:continuationSeparator/></w:r></w:p></w:endnote>{ex}</w:endnotes>')
            rels.append(f'<Relationship Id="rId10" Type="{REL}endnotes" Target="endnotes.xml"/>')
            ct.append(f'<Override PartName="/word/endnotes.xml" ContentType="{CTW}endnotes+xml"/>')
        for rid, target in (links or {}).items():
            rels.append(f'<Relationship Id="{rid}" Type="{REL}hyperlink" Target="{escape(target)}" TargetMode="External"/>')
        if getattr(wtr, "replies", None):
            pid = lambda c: "1A2B3C%02X" % (c + 1)
            cx = "".join(f'<w:comment w:id="{cid}" w:author="{escape(a)}" w:date="2026-05-18T10:20:00Z" w:initials="AP">'
                         f'<w:p w14:paraId="{pid(cid)}" w14:textId="77777777"><w:r><w:t xml:space="preserve">{escape(t)}</w:t></w:r></w:p>'
                         '</w:comment>' for cid, (a, t) in comments)
            parts["word/comments.xml"] = f'{XHDR}<w:comments {WNS} {W14}>{cx}</w:comments>'
            par = dict(wtr.replies)
            ex = "".join(f'<w15:commentEx w15:paraId="{pid(cid)}"' + (f' w15:paraIdParent="{pid(par[cid])}"' if cid in par else "")
                         + ' w15:done="0"/>' for cid, _ in comments)
            parts["word/commentsExtended.xml"] = f'{XHDR}<w15:commentsEx {W15}>{ex}</w15:commentsEx>'
            rels.append('<Relationship Id="rId11" Type="http://schemas.microsoft.com/office/2011/relationships/commentsExtended" '
                        'Target="commentsExtended.xml"/>')
            ct.append(f'<Override PartName="/word/commentsExtended.xml" ContentType="{CTW}commentsExtended+xml"/>')
    return hook


def savex(path, d, seed, hook=None, fragment=0.35):
    save(path, d, random.Random(seed), fragment, writer_cls=WriterX, hook=hook or mk_hook(STYLES_X))


def ptext(p, accept=True, fields=False):
    """paragraph text of the accepted (or rejected) view; w:noBreakHyphen -> '-', w:tab -> \\t, w:br -> \\n"""
    if p.rev:
        keep = {"=", "+", "f"} if accept else {"=", "-", "f"}
        t = "".join(x[1] for x in p.rev if x[0] in keep)
    else:
        t = "".join(r.text for r in p.runs if fields or not r.rpr.get("field"))
    return t.replace("‑", "-")


def texts_x(d, accept=True, fields=False):
    out = []
    def tbl(t):
        for row in t.rows:
            for c in row:
                if c.nested:
                    tbl(c.nested)
                out.extend(ptext(p, accept, fields) for p in c.paras)
    for b in d.blocks:
        if isinstance(b, Para):
            out.append(ptext(b, accept, fields))
        else:
            tbl(b)
    return out


def table_rows(t):
    return [[{"text": "\n".join(ptext(p) for p in c.paras), **({"nested": table_rows(c.nested)} if c.nested else {})}
             for c in row] for row in t.rows]


def lcs_len(a, b):
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[j]))
        prev = cur
    return prev[-1]


def lcs_pairs(a, b):
    """exact LCS alignment (index pairs) of two sequences"""
    n, m = len(a), len(b)
    T = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            T[i][j] = T[i + 1][j + 1] + 1 if a[i] == b[j] else max(T[i + 1][j], T[i][j + 1])
    i = j = 0; out = []
    while i < n and j < m:
        if a[i] == b[j]:
            out.append((i, j)); i += 1; j += 1
        elif T[i + 1][j] >= T[i][j + 1]:
            i += 1
        else:
            j += 1
    return out


TOK = {"ws": lambda s: s.split(), "words": lambda s: re.findall(r"\d+(?:[.,]\d+)*|\w+", s)}
TOK_NOTE = ("token counts = minimal insert/delete edit script (exact LCS) over the document's token stream; 'ws' = "
            "whitespace-separated tokens, 'words' = regex \\d+(?:[.,]\\d+)*|\\w+ (a number like 2.450 is one token, punctuation ignored)")


def tok_counts(old, new):
    res = {}
    for k, f in TOK.items():
        a = [t for p in old for t in f(p)]; b = [t for p in new for t in f(p)]
        L = lcs_len(a, b); res[k] = {"inserted": len(b) - L, "deleted": len(a) - L}
    return res


def es_num(v, places=2, sign=False):
    q = Decimal(v).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    s = f"{abs(q):,.{places}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return (("+" if q >= 0 else "-") if sign else ("-" if q < 0 else "")) + s


def es_amount(s):   # "1.250.000" / "14,90" -> Decimal
    return Decimal(s.replace(".", "").replace(",", "."))


def dump(tr, name, obj):
    with open(os.path.join(tr, name), "w") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)


# ------------------------------------------------------------------ s1 enrichment
S1_ROWS = {   # paragraph-level change rows by construction (0-based body paragraph index on each side)
    "lease_local2": [("changed", 9, 9)], "lease_rent": [("changed", 12, 12)], "lease_deposit": [("changed", 15, 15)],
    "lease_city": [("changed", 18, 18), ("inserted", None, 26)], "lease_delete": [("deleted", 16, None)],
    "lease_empty": [("changed", 7, 7), ("inserted", None, 10)],
}


def enrich_s1(out, tr):
    s1 = json.load(open(os.path.join(tr, "truth_s1.json")))
    res = {"note": "rows: kind, old_index, new_index (0-based paragraph index in document order on that side), old, new. "
                   "lease_city's row 18 is whitespace-only (double space) and disappears with the ignore-whitespace option. "
                   + TOK_NOTE, "pairs": {}}
    for name, rows in S1_ROWS.items():
        old, new = s1[name]["old"], s1[name]["new"]
        al = lcs_pairs(old, new)
        um_o = sorted(set(range(len(old))) - {i for i, _ in al}); um_n = sorted(set(range(len(new))) - {j for _, j in al})
        exp_o = sorted(o for _, o, _ in rows if o is not None); exp_n = sorted(n for _, _, n in rows if n is not None)
        assert (um_o, um_n) == (exp_o, exp_n), (name, um_o, um_n)
        rr = [{"kind": k, "old_index": o, "new_index": n, "old": old[o] if o is not None else "",
               "new": new[n] if n is not None else ""} for k, o, n in rows]
        res["pairs"][name] = {"rows": rr, "n_rows": len(rr), "n_rows_ignore_whitespace": len([r for r in rr if not (
            r["kind"] == "changed" and r["old"].split() == r["new"].split())]), "tokens": tok_counts(old, new)}
    res["identical_pair"] = "any file against itself (e.g. lease_rent_v1.docx vs lease_rent_v1.docx): exit 0, CSV header only"
    res["exit_codes"] = {"identical": 0, "changed": 1, "missing file / non-zip (e.g. s9/broken/Contrato arrendamiento ANTIGUO.doc)": 2}
    # stretch: lease pair 7 with w:tab, w:br and w:noBreakHyphen inside changed paragraphs
    dd = os.path.join(out, "s1")
    a = doc_from(lease_clauses()); b = doc_from(lease_clauses(), header="Borrador 2 – 19.05.2026")
    for d, v in ((a, 1), (b, 2)):
        set_text(d, 9, "2.1\tThe lease is granted for a term of " + ("doce (12)" if v == 1 else "dieciocho (18)")
                 + " meses (months) starting on 1 June 2026.")
        set_text(d, 16, "4.2 The Tenant shall deliver a first‑demand bank guarantee for " + ("six" if v == 1 else "four")
                 + " months' rent within fifteen days of signing.")
        set_text(d, 23, "7.1 Notices shall be sent by burofax or by e-mail to:\nlegal@example.org" + ("" if v == 1 else
                 "\nnotificaciones@example.org") + " with acknowledgement of receipt.")
    savex(os.path.join(dd, "lease_special_v1.docx"), a, 1101); savex(os.path.join(dd, "lease_special_v2.docx"), b, 1102)
    old, new = texts_x(a), texts_x(b)
    res["lease_special"] = {"pair": 7, "old": old, "new": new, "rows": [
        {"kind": "changed", "old_index": i, "new_index": i, "old": old[i], "new": new[i]} for i in (9, 16, 23)],
        "tokens": tok_counts(old, new),
        "specials": {"9": "w:tab after '2.1' (offset 3)", "16": "w:noBreakHyphen in 'first-demand' -> '-'",
                     "23": "w:br before each address -> '\\n'"},
        "offsets_new": {str(i): {"tab": [k for k, c in enumerate(new[i]) if c == "\t"], "br": [k for k, c in enumerate(new[i]) if c == "\n"],
                                 "hyphen": [k for k, c in enumerate(new[i]) if c == "-"]} for i in (9, 16, 23)}}
    dump(tr, "truth_s1_enrich.json", res)


# ------------------------------------------------------------------ s2 enrichment
def spa_v4_doc():
    """rebuilds spa_v4 exactly as gen_s2 does (checked against truth_s2['new'])"""
    b = spa_doc("Draft 4 – 19.05.2026")
    for prefix, old, new in (("(B)", "wishes to acquire", "wishes to acquire, directly or through a subsidiary,"),
                             ("1.1", "ten Business Days", "fifteen Business Days"),
                             ("1.3", "31 December 2025", "31 December 2025 and the management accounts to 31 March 2026"),
                             ("3.1", "1.200.000 €", "1.250.000 €"), ("3.3", "120.000 €", "150.000 €"),
                             ("3.3", "eighteen months", "twenty-four months"), ("4.2", "by written notice", "by written notice to the Sellers"),
                             ("5.1", "Buyer's lawyers", "Sellers' lawyers or remotely by exchange of signatures"),
                             ("(b) for all", "thirty per cent", "twenty per cent"), ("9.1", "two years", "three years"),
                             ("9.1", "within Spain", "within Spain and Portugal"), ("14.1", "by any stock exchange", "by any regulatory authority")):
        i = find(b, prefix); set_text(b, i, b.blocks[i].text().replace(old, new))
    i = find(b, "4.2"); b.blocks.insert(i + 1, Para("4.3 If the Conditions are not satisfied by 30 September 2026 either party may terminate this Agreement.", label="4.3"))
    del b.blocks[find(b, "11.2")]
    return b


def clause_match(label, wanted):
    return any(label == w or re.fullmatch(re.escape(w) + r"(\.\d+)+(\([a-z]+\))?|" + re.escape(w) + r"\(\w+\)", label or "")
               for w in wanted)


def block_label(d, i):
    return d.blocks[i].label


def enrich_s2(out, tr):
    s2 = json.load(open(os.path.join(tr, "truth_s2.json")))
    v3 = spa_doc(); v4 = spa_v4_doc()
    assert para_texts(v4) == s2["new"] and para_texts(v3) == s2["old"]
    res = {"note": ("spa_v4.docx contains no dd.mm.yyyy date, no Spanish long-form date and no percentage, so the planted "
                    "v4 -> v5 date/percentage changes need them on the old side: spa_v4A.docx is spa_v4 re-issued with five "
                    "added paragraphs (4.4, 5.2, 7.4, 17./17.1, Schedule 7) and spa_v5.docx carries the 8 planted changes "
                    "against spa_v4A. Compare spa_v4A -> spa_v5 for the v4 -> v5 checks. " + TOK_NOTE)}
    # v3 -> v4: amounts, clause order, filters
    amts = []
    for lab, o, n in (("3.1", "1.200.000", "1.250.000"), ("3.3", "120.000", "150.000")):
        ov, nv = es_amount(o), es_amount(n); dv = nv - ov
        amts.append({"label": lab, "old_text": o + " €", "new_text": n + " €", "old": int(ov), "new": int(nv), "delta": int(dv),
                     "pct": float((dv / ov * 100).quantize(Decimal("0.01"), ROUND_HALF_UP)),
                     "delta_text": f"{es_num(dv, 0, True)} € ({es_num(dv / ov * 100, 2, True)} %)"})
    order = []
    lab_pos = {}
    for k, blk in enumerate(v3.blocks):
        if blk.label and blk.label not in lab_pos:
            lab_pos[blk.label] = k
    lab_pos["4.3"] = lab_pos["4.2"] + 0.5
    lab_pos["Recitals"] = find(v3, "(B)")
    for c in sorted(s2["changes"], key=lambda c: lab_pos[c["label"]]):
        if c["label"] not in order:
            order.append(c["label"])
    rows = s2["changes"]
    res["v3_v4"] = {"amounts": amts, "clause_order": order,
                    "filter": {f: {"labels": [c["label"] for c in rows if clause_match(c["label"], f.split(","))],
                                   "n_rows": len([c for c in rows if clause_match(c["label"], f.split(","))])} for f in ("7", "7,11")}}
    # v4A (re-issue) and v5
    v4a = copy.deepcopy(v4); v4a.header = "Draft 4A – 22.05.2026"
    def ins_after(d, prefix, text, label, style=None):
        i = find(d, prefix); d.blocks.insert(i + 1, Para(text, style=style, label=label))
    ins_after(v4a, "4.3", "4.4 The merger control filing shall be made no later than 15.03.2026.", "4.4")
    ins_after(v4a, "5.1", "5.2 The notarial deed of transfer shall be granted on 15 de marzo de 2026 before a notary of Madrid.", "5.2")
    ins_after(v4a, "(b) for all", "7.4 No claim may be brought for an amount below 5 % of the Price.", "7.4")
    ins_after(v4a, "15.1", "17. NOTICES", None, "Heading1")
    ins_after(v4a, "17. NOTICES", "17.1 Notices to the Sellers shall be sent to sellers@example.org.", "17.1")
    ins_after(v4a, "17.1", "SCHEDULE 7 — DATA ROOM INDEX", None, "Heading1")
    ins_after(v4a, "SCHEDULE 7", "The Disclosed Documents are those in folders 1 to 40 of the data room as at 8 May 2026.", "Schedule 7")
    v5 = copy.deepcopy(v4a); v5.header = "Draft 5 – 02.06.2026"
    ch = []
    def edit(prefix, old, new, label, typ, **kw):
        i = find(v5, prefix); t = v5.blocks[i].text(); assert t.count(old) == 1, (old, t)
        set_text(v5, i, t.replace(old, new)); ch.append(dict(label=label, kind="changed", type=typ, old=old, new=new, **kw))
    d0, d1 = datetime.date(2026, 3, 15), datetime.date(2026, 4, 30)
    edit("1.2", "Saturday, Sunday or", "Saturday, Sunday, or", "1.2", "punctuation")
    edit("4.4", "15.03.2026", "30.04.2026", "4.4", "date", old_value=str(d0), new_value=str(d1), delta_days=(d1 - d0).days)
    edit("5.2", "15 de marzo de 2026", "30 de abril de 2026", "5.2", "date", old_value=str(d0), new_value=str(d1), delta_days=(d1 - d0).days)
    edit("(b) for all", "claims, twenty", "claims twenty", "7.3(b)", "punctuation")
    po, pn = Decimal("5"), Decimal("7.5")
    edit("7.4", "5 %", "7,5 %", "7.4", "percentage", old_value=float(po), new_value=float(pn), delta_points=float(pn - po),
         delta_text=f"{es_num(pn - po, 1, True)} points")
    edit("11.1", "its own costs.", "its own costs, including the fees of its advisers.", "11.1", "wording")
    edit("17.1", "sellers@example.org", "notices.sellers@example.org", "17.1", "wording")
    edit("The Disclosed Documents", "folders 1 to 40", "folders 1 to 42", "Schedule 7", "number", old_value=40, new_value=42)
    assert len(ch) == 8
    dd = os.path.join(out, "s2")
    savex(os.path.join(dd, "spa_v4A.docx"), v4a, 1201, mk_hook(STYLES_X)); savex(os.path.join(dd, "spa_v5.docx"), v5, 1202, mk_hook(STYLES_X))
    # per-clause words changed (exact LCS per clause paragraph)
    wpc = {}
    for blk_old, blk_new in zip(v4a.blocks, v5.blocks):
        if blk_old.text() != blk_new.text():
            wpc[blk_old.label] = tok_counts([blk_old.text()], [blk_new.text()])
    lab_order = [b_.label for b_ in v4a.blocks if b_.label]
    order5 = [l for l in lab_order if l in {c["label"] for c in ch}]
    res["v4A_v5"] = {"old": texts_x(v4a), "new": texts_x(v5), "changes": ch, "n_changes": len(ch), "clause_order": order5,
                     "punctuation_only": [c["label"] for c in ch if c["type"] == "punctuation"],
                     "material_rows": len([c for c in ch if c["type"] != "punctuation"]),
                     "filter": {f: {"labels": [c["label"] for c in ch if clause_match(c["label"], f.split(","))]} for f in ("7", "7,11")},
                     "filter_traps": ["17.1 (not clause 7)", "Schedule 7 (not clause 7)"],
                     "words_per_clause": wpc}
    res["v4_v4A"] = {"inserted_paragraphs": [t for t in texts_x(v4a) if t not in para_texts(v4)]}
    dump(tr, "truth_s2_enrich.json", res)


# ------------------------------------------------------------------ s3 enrichment
def enrich_s3(out, tr):
    dd = os.path.join(out, "s3")
    res = {"note": "tables: rows -> list of cells {text, nested?}; 'old'/'new' = flattened paragraph texts as in truth_s3.json"}
    # existing pairs: row structure + the price delta
    base_rows = [("Zona Norte", "Lámparas de pie", "14,20"), ("Zona Norte", "Apliques", "9,80"), ("Zona Centro", "Lámparas de pie", "13,90"),
                 ("Zona Centro", "Apliques", "9,60"), ("Zona Sur", "Lámparas de pie", "14,60")]
    o, n = es_amount("14,20"), es_amount("14,90")
    res["dist_prices_delta"] = {"row": ["Zona Norte", "Lámparas de pie"], "old": "14,20", "new": "14,90",
                                "pct": float(((n - o) / o * 100).quantize(Decimal("0.01"), ROUND_HALF_UP)),
                                "text": f"14,20 → 14,90 ({es_num((n - o) / o * 100, 2, True)} %)"}
    res["existing_tables"] = {
        "dist_prices": {"old": table_rows(price_table(base_rows)), "new": table_rows(price_table(
            [(z, p, "14,90" if (z, p) == ("Zona Norte", "Lámparas de pie") else pr) for z, p, pr in base_rows] + [("Islas Canarias", "Apliques", "11,40")]))},
        "dist_rowdel": {"old": table_rows(price_table(base_rows)), "new": table_rows(price_table(base_rows[:2] + base_rows[3:]))},
        "dist_column": {"old": table_rows(price_table(base_rows)), "new": table_rows(price_table(base_rows, True))}}
    intro = lambda title: [Para(title, style="Title"), Para("The Distributor shall buy the Products at the following prices, exclusive of VAT:")]
    # pair 6: Total row 0,50 off in the new draft (stretch)
    units = 100
    prices1 = [Decimal(p.replace(",", ".")) for _, _, p in base_rows]
    prices2 = [Decimal("14.90")] + prices1[1:]
    def total_doc(prices, written_total):
        rows = [[Cell("Zone"), Cell("Product line"), Cell("Units"), Cell("Amount (EUR)")]]
        for (z, pl, _), pr in zip(base_rows, prices):
            rows.append([Cell(z), Cell(pl), Cell(str(units)), Cell(es_num(pr * units))])
        rows.append([Cell("Total"), Cell(""), Cell(str(units * len(prices))), Cell(es_num(written_total))])
        t = Table(rows, label="Schedule 1"); t.header_rows = 1
        return Doc(intro("DISTRIBUTION AGREEMENT — SCHEDULE 1 (ORDER 2026)") + [t, Para("Amounts exclude VAT.")], title="Distribution")
    s1_, s2_ = sum(p * units for p in prices1), sum(p * units for p in prices2)
    a, b = total_doc(prices1, s1_), total_doc(prices2, s2_ + Decimal("0.50"))
    savex(os.path.join(dd, "dist_total_v1.docx"), a, 1301); savex(os.path.join(dd, "dist_total_v2.docx"), b, 1302)
    res["dist_total"] = {"pair": 6, "old": texts_x(a), "new": texts_x(b), "old_rows": table_rows(a.blocks[2]), "new_rows": table_rows(b.blocks[2]),
                         "total_check": {"old": [], "new": [{"row": "Total", "column": "Amount (EUR)", "written": es_num(s2_ + Decimal("0.50")),
                                                             "column_sum": es_num(s2_), "difference": "0,50"}]},
                         "units_total_ok": str(units * 5), "tblHeader_rows": [0],
                         "changes": [{"row": "Zona Norte / Lámparas de pie", "column": "Amount (EUR)", "old": es_num(prices1[0] * units), "new": es_num(prices2[0] * units)},
                                     {"row": "Total", "column": "Amount (EUR)", "old": es_num(s1_), "new": es_num(s2_ + Decimal("0.50"))}]}
    # reorder-only pair (unique key cell in column 1)
    items = [("LP-01", "Lámpara de pie Alba", "14,20"), ("AP-02", "Aplique Brisa", "9,80"), ("LP-03", "Lámpara de pie Cierzo", "13,90"),
             ("AP-04", "Aplique Duna", "9,60"), ("LP-05", "Lámpara de pie Estela", "14,60")]
    def code_doc(rows):
        t = Table([[Cell("Code"), Cell("Product"), Cell("Price (EUR/unit)")]] + [[Cell(c), Cell(p), Cell(pr)] for c, p, pr in rows], label="Schedule 1")
        t.header_rows = 1
        return Doc(intro("DISTRIBUTION AGREEMENT — SCHEDULE 1 (CODES)") + [t, Para("Prices are reviewed every January.")], title="Distribution")
    sw = [items[0], items[2], items[1]] + items[3:]
    a, b = code_doc(items), code_doc(sw)
    savex(os.path.join(dd, "dist_reorder_v1.docx"), a, 1303); savex(os.path.join(dd, "dist_reorder_v2.docx"), b, 1304)
    res["dist_reorder"] = {"old": texts_x(a), "new": texts_x(b), "old_rows": table_rows(a.blocks[2]), "new_rows": table_rows(b.blocks[2]),
                           "swapped_keys": ["AP-02", "LP-03"], "row_inserts": 0, "row_deletes": 0, "cell_changes": 0, "tblHeader_rows": [0]}
    # inserted empty row
    def zone_doc(rows):
        t = Table([[Cell("Zone"), Cell("Product line"), Cell("Price (EUR/unit)")]] + [[Cell(z), Cell(p), Cell(pr)] for z, p, pr in rows], label="Schedule 1")
        return Doc(intro("DISTRIBUTION AGREEMENT — SCHEDULE 1 (PRICES)") + [t, Para("Prices are reviewed every January.")], title="Distribution")
    a, b = zone_doc(base_rows), zone_doc(base_rows[:3] + [("", "", "")] + base_rows[3:])
    savex(os.path.join(dd, "dist_emptyrow_v1.docx"), a, 1305); savex(os.path.join(dd, "dist_emptyrow_v2.docx"), b, 1306)
    res["dist_emptyrow"] = {"old": texts_x(a), "new": texts_x(b), "new_rows": table_rows(b.blocks[2]),
                            "inserted_row_index": 4, "changes": 1, "note": "row index counts the header row as 0"}
    dump(tr, "truth_s3_enrich.json", res)


# ------------------------------------------------------------------ s4 enrichment
def enrich_s4(out, tr):
    dd = os.path.join(out, "s4")
    def firm2(v):
        bl = [Para("SHARE PURCHASE AGREEMENT", style="Title"),
              Para([Run("1.1 "), Run("\"Completion Date\"", b=(v == 2)), Run(" means the date on which Completion occurs.")], label="1.1"),
              Para([Run("3.1 The "), Run("Price", b=True), Run(" is "), Run("[●]", highlight="yellow") if v == 1 else Run("1.250.000 €"),
                    Run(" payable on the "), Run("Completion Date", b=True), Run(".")], label="3.1"),
              Para("5. COMPLETION", style="Heading2" if v == 1 else "Heading3", label="5"),
              Para([Run("5.1 Completion shall take place at the offices of the Sellers' lawyers on the "), Run("Completion Date", b=True), Run(".")], label="5.1"),
              Para("5.2 At Completion the Sellers shall deliver the documents listed in Schedule 3.", label="5.2"),
              Para([Run("SCHEDULE 3 — " + ("DISCLOSED" if v == 1 else "COMPLETION") + " DOCUMENTS", smallcaps=True)], style="Heading1", label="Schedule 3"),
              Para("Resignation letters of the directors, board minutes approving the transfer and the updated share register.", label="Schedule 3")]
        if v == 2:
            bl[4].jc = "both"; bl[5].ind = 720
        return Doc(bl, title="SPA firm")
    a, b = firm2(1), firm2(2)
    savex(os.path.join(dd, "spa_firm2_v5.docx"), a, 1401); savex(os.path.join(dd, "spa_firm2_v6.docx"), b, 1402)
    fmt = [{"label": "1.1", "text": "\"Completion Date\"", "change": "bold added", "markup": "w:rPrChange (old rPr without w:b)"},
           {"label": "5", "text": "5. COMPLETION", "change": "style Heading2 -> Heading3", "markup": "w:pPrChange with old pStyle Heading2"},
           {"label": "5.1", "change": "alignment left (no w:jc) -> justified (w:jc both)", "markup": "w:pPrChange, old pPr has no w:jc"},
           {"label": "5.2", "change": "left indent none -> 720 twips", "markup": "w:pPrChange, old pPr has no w:ind"}]
    res = {"note": ("spa_firm_v4/v5 are unchanged; the alignment, indent and heading-style changes the s4 checks need are in the "
                    "new pair spa_firm2_v5.docx -> spa_firm2_v6.docx (styles.xml adds Heading2/Heading3)."),
           "spa_firm2": {"old": texts_x(a), "new": texts_x(b), "format_only": fmt,
                         "wording": [{"label": "3.1", "deleted": "[●]", "inserted": "1.250.000 €", "deleted_rpr": {"highlight": "yellow"}},
                                     {"label": "Schedule 3", "deleted": "DISCLOSED", "inserted": "COMPLETION",
                                      "rpr_both": {"smallCaps": True}, "note": "inserted text keeps w:smallCaps (stretch)"}],
                         "ignore_formatting": {"w:rPrChange": 0, "w:pPrChange": 0, "deleted_texts": ["[●]", "DISCLOSED"],
                                               "inserted_texts": ["1.250.000 €", "COMPLETION"]}}}
    # hyperlink pair (stretch)
    def link(v):
        return Doc([Para("SHARE PURCHASE AGREEMENT", style="Title"),
                    Para([Run("8.1 The Sellers have made the Disclosed Documents available in the "),
                          Run("virtual data room", link="rId20", rstyle="Hyperlink"),
                          Run(" until " + ("the date of this Agreement." if v == 1 else "two Business Days before the date of this Agreement."))], label="8.1"),
                    Para("8.2 The Buyer confirms it has reviewed the Disclosed Documents.", label="8.2")], title="SPA")
    hk = mk_hook(STYLES_X, links={"rId20": "https://dataroom.example.org/cierzo"})
    a, b = link(1), link(2)
    savex(os.path.join(dd, "spa_link_v1.docx"), a, 1403, hk); savex(os.path.join(dd, "spa_link_v2.docx"), b, 1404, hk)
    res["spa_link"] = {"old": texts_x(a), "new": texts_x(b), "hyperlink": {"label": "8.1", "text": "virtual data room", "r:id": "rId20",
                       "target": "https://dataroom.example.org/cierzo", "TargetMode": "External"},
                       "change": {"label": "8.1", "inserted": "two Business Days before ", "note": "word-level insert after the hyperlink"},
                       "rels_identical_both_sides": True}
    dump(tr, "truth_s4_enrich.json", res)


# ------------------------------------------------------------------ s5 enrichment
def sim_ratios(old_paras, new_paras):
    import difflib
    a = " ".join(old_paras).split(); b = " ".join(new_paras).split()
    tok = 2 * lcs_len(a, b) / (len(a) + len(b))
    ch = difflib.SequenceMatcher(None, "\n".join(old_paras), "\n".join(new_paras), autojunk=False).ratio()
    return {"token_ratio": round(tok, 4), "char_ratio": round(ch, 4)}


def enrich_s5(out, tr):
    dd = os.path.join(out, "s5")
    s5 = json.load(open(os.path.join(tr, "truth_s5.json")))
    res = {"note": ("similarity = 2*LCS/(len_old+len_new) over whitespace tokens of the moved block ('token_ratio'); "
                    "'char_ratio' = difflib.SequenceMatcher(autojunk=False) on the block text joined by newlines.")}
    # spa_moved: the existing edited 3-paragraph move
    a = spa_doc(); i = find(a, "14.1"); blk_old = [b_.text() for b_ in a.blocks[i - 1:i + 2]]
    blk_new = [blk_old[0], blk_old[1].replace("keep confidential", "keep strictly confidential").replace("by law", "by applicable law"), blk_old[2]]
    assert all(t in s5["spa_moved"]["new"] for t in blk_new)
    r_existing = sim_ratios(blk_old, blk_new)
    res["spa_moved"] = {"csv_rows": [{"kind": "moved", "from": "14", "to": "9", "paragraphs": 3},
                                     {"kind": "changed", "clause": "9", "literal_label": "14.1", "old": "keep confidential", "new": "keep strictly confidential", "inserted_words": ["strictly"]},
                                     {"kind": "changed", "clause": "9", "literal_label": "14.1", "old": "by law", "new": "by applicable law", "inserted_words": ["applicable"]}],
                        "attribution_note": "the idea attributes the inner changes to 9 (new position); the moved paragraph's literal number stays 14.1",
                        "similarity": r_existing,
                        "threshold_note": ("with only 2 inserted words the block similarity is above 0.95 on both measures, so "
                                           "--move-threshold 0.95 still gives a move here; the 0.95/0.8 stretch check uses spa_moved_edit")}
    # spa_moved_edit: heavier edits, similarity between 0.8 and 0.95
    b = spa_doc("Draft 5 – 26.05.2026"); i = find(b, "14.1"); conf = b.blocks[i - 1:i + 2]; del b.blocks[i - 1:i + 2]
    conf[1].runs = [Run("14.1 Each party shall keep strictly confidential the terms of this Agreement and all information received about the "
                        "other party and its advisers, save as required by applicable law or by any competent regulatory authority.")]
    conf[2].runs = [Run("14.2 This clause survives termination for five years.")]
    j = find(b, "9.1"); b.blocks[j - 1:j - 1] = conf
    savex(os.path.join(dd, "spa_moved_edit_v4.docx"), a, 1501); savex(os.path.join(dd, "spa_moved_edit_v5.docx"), b, 1502)
    blk_e = [p.text() for p in conf]
    r = sim_ratios(blk_old, blk_e)
    assert 0.8 < r["token_ratio"] < 0.95 and 0.8 < r["char_ratio"] < 0.95, r
    res["spa_moved_edit"] = {"old": texts_x(a), "new": texts_x(b), "move": {"from": "14", "to": "9", "paragraphs": 3},
                             "similarity": r, "threshold": {"0.95": "delete + insert", "0.8": "move"},
                             "inner_changes": tok_counts(blk_old, blk_e)}
    # swap pair: clauses 8 and 9 exchanged, no text change
    cl = list(SPA); k = cl.index(("Heading1", "9. RESTRICTIVE COVENANTS"))
    cl[k:k] = [("Heading1", "8. INDEMNITIES"), (None, "8.1 The Sellers shall indemnify the Buyer against any tax liability of the Company arising before Completion.")]
    a = spa_doc("Draft 4 – 19.05.2026", cl); b = spa_doc("Draft 5 – 26.05.2026", cl)
    i8 = find(b, "8. INDEMNITIES"); blk8 = b.blocks[i8:i8 + 2]; blk9 = b.blocks[i8 + 2:i8 + 4]
    b.blocks[i8:i8 + 4] = blk9 + blk8
    savex(os.path.join(dd, "spa_swap_v4.docx"), a, 1503); savex(os.path.join(dd, "spa_swap_v5.docx"), b, 1504)
    res["spa_swap"] = {"old": texts_x(a), "new": texts_x(b), "move_pairs": 1,
                       "accepted_answers": [{"moved": "8", "paragraphs": 2, "now_after": "9"}, {"moved": "9", "paragraphs": 2, "now_before": "8"}],
                       "text_changes": 0}
    # paragraph moved into a table cell (stretch)
    def cellmove(v):
        d = doc_from(lease_clauses(), header="Borrador 2 – 19.05.2026" if v == 2 else "Borrador 1 – 12.05.2026")
        p52 = d.blocks[19].text(); assert p52.startswith("5.2")
        notes = [Para("Three sets of keys handed over at signing.")]
        if v == 2:
            del d.blocks[19]; notes.append(Para(p52))
        d.blocks.append(Para("ANNEX 1 — INVENTORY", style="Heading1"))
        d.blocks.append(Table([[Cell("Item"), Cell("Notes")], [Cell("Keys and condition"), Cell(notes)]]))
        return d, p52
    (a, p52), (b, _) = cellmove(1), cellmove(2)
    savex(os.path.join(dd, "lease_cellmove_v1.docx"), a, 1505); savex(os.path.join(dd, "lease_cellmove_v2.docx"), b, 1506)
    res["lease_cellmove"] = {"old": texts_x(a), "new": texts_x(b), "paragraph": p52, "expected": "delete in body + insert in table cell (stated), invariants hold"}
    # moves section order (by old position)
    res["moves_by_old_position"] = {"spa_moved": ["14"], "spa_moved_edit": ["14"], "lease_moved": ["6"], "spa_swap": ["8 or 9 (one move)"],
                                    "spa_heading": [], "lease_cellmove": []}
    dump(tr, "truth_s5_enrich.json", res)


# ------------------------------------------------------------------ s6 enrichment
def roman(n):
    out = ""
    for v, s in ((1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"), (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= v:
            out += s; n -= v
    return out


def upper_letter(n):    # ECMA-376 / Word: A..Z, AA..ZZ, AAA.. (letter repeated)
    return chr(65 + (n - 1) % 26) * ((n - 1) // 26 + 1)


def enrich_s6(out, tr):
    dd = os.path.join(out, "s6")
    res = {"note": ("labels computed by the generator's reference numbering; 'new_labelled' = label + ' ' + text for numbered paragraphs "
                    "(unnumbered paragraphs as plain text). Texts exclude field results, as in truth_s6.json/truth_s4.json; "
                    "'new_with_fields' includes them.")}
    s6 = json.load(open(os.path.join(tr, "truth_s6.json")))
    for name, t in s6.items():
        res.setdefault("labelled", {})[name] = {
            "old": [t["old"][0]] + [f"{l} {x}" for l, x in zip(t["old_labels"], t["old"][1:])],
            "new": [t["new"][0]] + [f"{l} {x}" for l, x in zip(t["new_labels"], t["new"][1:])]}
    # legal_xref pair: typed stale reference + broken REF field
    head = [(0, "DEFINITIONS"), (1, "Terms defined in the Disclosure Letter have the same meaning here."),
            (0, "PRICE"), (1, "The Price is payable in cash."), (1, "Deferred consideration is payable in two instalments."),
            (0, "CONDITIONS"), (1, "Completion is conditional on merger clearance."), (2, "the clearance is unconditional; or"),
            (3, "given subject to remedies the Buyer accepts;"), (3, "deemed given by expiry of the waiting period;"),
            (2, "the Buyer waives the Condition."),
            (0, "COVENANTS"), (1, "The Sellers shall run the business in the ordinary course."), (1, "No dividends shall be paid."),
            (1, "No new hires above EUR 80.000 per year."), (1, "No change to the auditors."), (1, "No capital expenditure above EUR 50.000."),
            (1, "No new borrowing."), (1, "No settlement of litigation."), (1, "No amendment of material contracts.")]
    tail = [(0, "WARRANTIES"), (1, "The Sellers give the Warranties in Schedule 4."), (0, "LIMITATIONS"), (1, "Claims must be notified within eighteen months."),
            (0, "INDEMNITIES"), (1, "The Sellers indemnify the Buyer against pre-Completion tax."), (0, "TERMINATION"), (1, "REF"),
            (0, "NOTICES"), (1, "Notices are given in writing to the addresses in Schedule 1."), (0, "ASSIGNMENT"), (1, "No party may assign this Agreement."),
            (0, "COSTS"), (1, "Each party bears its own costs."), (0, "MISCELLANEOUS"),
            (1, "The Buyer's consent under clause 4.7 shall not be unreasonably withheld, and nothing in this clause affects clause 4.1 or clause 2.2."),
            (0, "GOVERNING LAW"), (1, "Spanish law applies.")]
    old = head + tail
    new = list(old)
    k = [i for i, (l, t) in enumerate(new) if t.startswith("The Sellers shall run")][0]
    new.insert(k + 1, (1, "The Sellers shall give the Buyer access to the books on reasonable notice."))
    new.remove((1, "No amendment of material contracts."))
    def build(cl, hdr):
        bl = [Para("AGREEMENT", style="Title")]
        for lvl, text in cl:
            if text == "REF":
                p = Para([Run("A breach of clause "), Run("4.8", field="REF:_Ref_MatContracts"), Run(" entitles the Buyer to terminate before Completion.")], num=(1, lvl))
            else:
                p = Para(text, num=(1, lvl))
                if text == "No amendment of material contracts.":
                    p.bookmark = ("_Ref_MatContracts", 0)
            bl.append(p)
        return Doc(bl, header=hdr, numbering="legal", title="Auto-numbered")
    a, b = build(old, "Draft 6"), build(new, "Draft 7")
    savex(os.path.join(dd, "legal_xref_v6.docx"), a, 1601); savex(os.path.join(dd, "legal_xref_v7.docx"), b, 1602)
    ol, nl = compute_labels(old), compute_labels(new)
    lab_of = lambda cl, labs, prefix: [l for (lv, t), l in zip(cl, labs) if t.startswith(prefix)][0]
    assert lab_of(old, ol, "No settlement") == "4.7" and lab_of(new, nl, "No settlement") == "4.8"
    assert lab_of(new, nl, "The Buyer's consent") == "12.1" and lab_of(new, nl, "REF") == "8.1"
    res["legal_xref"] = {"old": texts_x(a), "new": texts_x(b), "new_with_fields": texts_x(b, fields=True), "old_labels": ol, "new_labels": nl,
                         "stale_typed_refs": [{"in": "12.1", "text": "clause 4.7", "target_text": "No settlement of litigation.", "old_label": "4.7", "new_label": "4.8"}],
                         "typed_refs_not_flagged": [{"in": "12.1", "text": "clause 4.1"}, {"in": "12.1", "text": "clause 2.2"}],
                         "broken_ref_fields": [{"in": "8.1", "field": "REF _Ref_MatContracts \\r \\h", "bookmark": "_Ref_MatContracts",
                                                "bookmarked_text_old": "No amendment of material contracts.", "old_label": "4.8", "cached_result": "4.8"}],
                         "outline_new": [f"{l} " + " ".join(t.split()[:8]) for (lv, t), l in zip(new, nl)]}
    # lists pair (stretch): lowerRoman past ten, upperLetter past Z, two nums on one abstractNum with startOverride on the second
    numx = (f'{XHDR}<w:numbering {WNS}>'
            '<w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/>'
            '<w:numFmt w:val="decimal"/><w:lvlText w:val="%1."/></w:lvl></w:abstractNum>'
            '<w:abstractNum w:abstractNumId="1"><w:multiLevelType w:val="multilevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/>'
            '<w:numFmt w:val="upperLetter"/><w:lvlText w:val="%1."/></w:lvl><w:lvl w:ilvl="1"><w:start w:val="1"/>'
            '<w:numFmt w:val="lowerRoman"/><w:lvlText w:val="(%2)"/></w:lvl></w:abstractNum>'
            '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'
            '<w:num w:numId="2"><w:abstractNumId w:val="0"/><w:lvlOverride w:ilvl="0"><w:startOverride w:val="5"/></w:lvlOverride></w:num>'
            '<w:num w:numId="3"><w:abstractNumId w:val="1"/></w:num></w:numbering>')
    assets = ["Alba", "Brisa", "Cierzo", "Duna", "Estela", "Faro", "Garbí", "Hiedra", "Isla", "Jara", "Kira", "Lumbre", "Malva", "Niebla",
              "Olmo", "Pino", "Quimera", "Roble", "Sauce", "Tejo", "Umbría", "Vela", "Xara", "Yedra", "Zarza", "Abedul", "Brezo"]
    def lists(v):
        a_items = ["Resignation letters of the directors.", "Board minutes approving the transfer.", "Updated share register."]
        if v == 2:
            a_items.insert(1, "Certificate of no tax debts.")
        b_items = ["Keys to the Ponzano premises.", "Passwords to the design server.", "Original lease of local 2."]
        c_items = [f"Asset register entries for the {x} product line." for x in assets[:27 if v == 1 else 26]] + (["Asset register entries for the Abedul product line.", "Asset register entries for the Brezo product line."] if v == 2 else [])
        romans = [f"mould set {n} for the Cierzo line;" for n in range(1, 12 if v == 1 else 13)]
        bl = [Para("SCHEDULE OF TRANSFERRED ASSETS", style="Title"), Para("Part 1 — Completion deliverables:")]
        lab = []
        for n, t in enumerate(a_items, 1):
            bl.append(Para(t, num=(1, 0))); lab.append(f"{n}.")
        bl.append(Para("Part 2 — Items delivered after Completion (numbering continues at 5 as agreed):"))
        for n, t in enumerate(b_items, 5):
            bl.append(Para(t, num=(2, 0))); lab.append(f"{n}.")
        bl.append(Para("Part 3 — Product lines:"))
        for n, t in enumerate(c_items, 1):
            bl.append(Para(t, num=(3, 0))); lab.append(f"{upper_letter(n)}.")
            if n == 3:
                for m, rt in enumerate(romans, 1):
                    bl.append(Para(rt, num=(3, 1))); lab.append(f"({roman(m)})")
        return Doc(bl, header=f"Draft {5 + v}", numbering="plain", title="Schedule"), lab
    (a, la), (b, lb) = lists(1), lists(2)
    hk = mk_hook(STYLES_X, numbering=numx)
    savex(os.path.join(dd, "lists_v6.docx"), a, 1603, hk); savex(os.path.join(dd, "lists_v7.docx"), b, 1604, hk)
    assert "AA." in la and "BB." in lb and "(xi)" in la and "(xii)" in lb
    res["lists"] = {"old": texts_x(a), "new": texts_x(b), "old_labels": la, "new_labels": lb,
                    "labels_note": "labels in order of numbered paragraphs; upperLetter after Z repeats the letter (AA, BB) per ECMA-376 / Word",
                    "checks": {"list1_new": lb[:4], "list2_new": lb[4:7], "list2_old": la[3:6], "item27": "AA.", "item28": "BB.", "roman11": "(xi)", "roman12": "(xii)"}}
    dump(tr, "truth_s6_enrich.json", res)


# ------------------------------------------------------------------ s7 enrichment
def enrich_s7(out, tr):
    dd = os.path.join(out, "s7")
    res = {"note": ("open changes = their w:ins/w:del elements in document order; the nested ins-inside-del (their insertion they "
                    "deleted again) is listed once as kind 'delete' with nested_ins true. Comment anchored text = text inside "
                    "commentRangeStart/End (w:delText for deleted text).")}
    for k in (1, 2, 3):
        ch = [{"author": THEIRS, "kind": "delete", "clause": "3.1", "text": "1.200.000 €"},
              {"author": THEIRS, "kind": "insert", "clause": "3.1", "text": "1.180.000 €"},
              {"author": THEIRS, "kind": "delete", "clause": "9.1", "text": "two"},
              {"author": THEIRS, "kind": "insert", "clause": "9.1", "text": "one"},
              {"author": THEIRS, "kind": "delete", "clause": "9.1", "text": "s"},
              {"author": THEIRS, "kind": "delete", "clause": "9.1", "text": " in any market", "nested_ins": True}]
        cm = [{"author": THEIRS, "clause": "7.2", "anchored": "7.2 The Warranties are qualified by matters fairly disclosed.",
               "comment": "We cannot accept general disclosure; please list specific matters."}]
        if k >= 2:
            ch.append({"author": THEIRS, "kind": "delete", "clause": "11.2", "text": "11.2 Notarial costs shall be borne by the Buyer."})
            cm.append({"author": THEIRS, "clause": "11.2", "anchored": "11.2 Notarial costs shall be borne by the Buyer.",
                       "comment": "Deleted: notarial costs to be shared, see email.", "on_deleted_text": True})
        res[f"pair{k}"] = {"open_changes": ch, "n_open": len(ch), "by_kind": {"insert": sum(c["kind"] == "insert" for c in ch),
                           "delete": sum(c["kind"] == "delete" for c in ch)}, "comments": cm,
                           "untracked": [{"clause": "14.2", "old": "three years", "new": "five years", "inserted_word": "five", "deleted_word": "three"}] if k == 3 else []}
    # pair 4 (stretch): comment reply (commentsExtended) + their w:rPrChange
    ours = spa_doc("Draft 4 – 19.05.2026"); theirs = spa_doc("Draft 5 (BAP) – 26.05.2026")
    i = find(theirs, "3.1")
    theirs.blocks[i].rev = [("=", "3.1 The price for the Shares is 1.200.000 € (the \"", {}, THEIRS),
                            ("f", "Price", {"b": True, "_old": {}}, THEIRS), ("=", "\").", {}, THEIRS)]
    j = find(theirs, "9.1")
    theirs.blocks[j].rev = [("=", "9.1 For two years after Completion no Seller shall compete with the Company within Spain", {}, THEIRS),
                            ("+", " and Andorra", {}, THEIRS), ("=", ".", {}, THEIRS)]
    m = find(theirs, "7.2")
    theirs.blocks[m].comment = (THEIRS, "We cannot accept general disclosure; please list specific matters.")
    theirs.blocks[m].replies = [("Bufete Arenal Pons (L. Vidal)", "Agreed with A. Pons; a list of matters will follow.")]
    savex(os.path.join(dd, "spa_ours_v4_4.docx"), ours, 1701)
    savex(os.path.join(dd, "spa_BAP_v5_4.docx"), theirs, 1702, fragment=0.2)
    res["pair4"] = {"ours": texts_x(ours), "theirs_accepted": texts_x(theirs, True), "theirs_rejected": texts_x(theirs, False),
                    "open_changes": [{"author": THEIRS, "kind": "format", "clause": "3.1", "text": "Price", "accepted_rpr": {"b": True}, "rejected_rpr": {}},
                                     {"author": THEIRS, "kind": "insert", "clause": "9.1", "text": " and Andorra"}],
                    "accepted_runs_3_1": [["3.1 The price for the Shares is 1.200.000 € (the \"", {}], ["Price", {"b": True}], ["\").", {}]],
                    "comments": [{"id": 0, "author": THEIRS, "clause": "7.2", "anchored": "7.2 The Warranties are qualified by matters fairly disclosed.",
                                  "comment": "We cannot accept general disclosure; please list specific matters."},
                                 {"id": 1, "parent": 0, "author": "Bufete Arenal Pons (L. Vidal)", "clause": "7.2",
                                  "comment": "Agreed with A. Pons; a list of matters will follow."}],
                    "commentsExtended": {"1A2B3C02": {"paraIdParent": "1A2B3C01"}},
                    "strip_comments": "no word/comments.xml, no commentsExtended.xml, no commentRangeStart/End or commentReference; text unchanged"}
    dump(tr, "truth_s7_enrich.json", res)


# ------------------------------------------------------------------ s8 enrichment
def defs_pair():
    """rebuilds spa_defs v3/v4 exactly as gen_s8 does (checked against truth_s8)"""
    defs_a = SPA[:5] + [(None, "1.1 \"Completion Date\" means the date falling ten Business Days after the last Condition is satisfied."),
                        (None, "1.2 \"Business Day\" means a day other than a Saturday, Sunday or public holiday in Madrid."),
                        (None, "1.3 \"Accounts\" means the audited accounts of the Company for the year ended 31 December 2025."),
                        (None, "1.4 \"Locked Box Date\" means 31 December 2025.")] + SPA[8:]
    defs_b = SPA[:5] + [(None, "1.1 \"Completion Date\" means the date falling fifteen Business Days after the last Condition is satisfied."),
                        (None, "1.2 \"Business Day\" means a day other than a Saturday, Sunday or public holiday in Madrid."),
                        (None, "1.3 \"Accounts\" means the audited accounts of the Company for the year ended 31 December 2025."),
                        (None, "1.4 \"Leakage\" means any payment to the Sellers after the Locked Box Date.")] + SPA[8:]
    a, b = spa_doc("Draft 3 – 12.05.2026", defs_a), spa_doc("Draft 4 – 19.05.2026", defs_b)
    for d in (a, b):
        for blk in d.blocks:
            t = blk.text()
            if t.startswith("1.") and "\"" in t:
                q = t.split("\""); blk.runs = [Run(q[0]), Run("\"" + q[1] + "\"", b=True), Run("\"".join(q[2:]))]
    i = find(b, "7.2"); set_text(b, i, "7.2 The Warranties are qualified by matters fairly disclosed in the Disclosure Letter.")
    a.footnotes = {1: "Subject to confirmation of the escrow agent's fees.", 2: "Text agreed on the call of 8 May."}
    b.footnotes = {1: "Subject to confirmation of the escrow agent's fees and of the release mechanics.", 2: "Text agreed on the call of 8 May.",
                   3: "New: Buyer to confirm the Portuguese entities."}
    for d, refs in ((a, (1, 2)), (b, (1, 2, 3))):
        for r_, pre in zip(refs, ("3.3", "5.1", "9.1")):
            d.blocks[find(d, pre)].runs.append(Run(f"[fn{r_}]"))
    a.blocks.append(Table([[Cell("Term"), Cell("Meaning")], [Cell("\"Escrow Agent\""), Cell("Banco Fiduciario Ejemplo, S.A.")]]))
    b.blocks.append(Table([[Cell("Term"), Cell("Meaning")], [Cell("\"Escrow Agent\""), Cell("Banco Fiduciario Ejemplo, S.A., Madrid branch")]]))
    return a, b


def term_report(d):
    """reference: terms = bold quoted text in 1.x paragraphs + first cell of the definitions table; a use = case-sensitive
    whole-word match (optional plural s) in a body paragraph other than the term's own definition; label = clause label"""
    defs, paras = {}, []
    for b in d.blocks:
        if isinstance(b, Para):
            for r in b.runs:
                if r.rpr.get("b") and r.text.startswith("\"") and (b.label or "").startswith("1."):
                    defs.setdefault(r.text.strip("\""), []).append(b.label)
            paras.append((b.label, b.text()))
        else:
            for row in b.rows[1:]:
                t = row[0].paras[0].text()
                if t.startswith("\""):
                    defs.setdefault(t.strip("\""), []).append("definitions table")
    uses = {}
    for term in defs:
        pat = re.compile(r"(?<!\w)" + re.escape(term) + r"s?(?!\w)")
        uses[term] = [lab for lab, t in paras if pat.search(t) and not t.split(" ", 1)[-1].startswith(f"\"{term}\"")]
    return defs, uses


def enrich_s8(out, tr):
    dd = os.path.join(out, "s8")
    s8 = json.load(open(os.path.join(tr, "truth_s8.json")))
    a, b = defs_pair()
    assert para_texts(a) == s8["spa_defs"]["old"] and para_texts(b) == s8["spa_defs"]["new"]
    for d in (a, b):
        d.blocks[find(d, "4.1")].runs.append(Run("", endnote=1))
    ha = mk_hook(STYLES_X, footer="Confidential", endnotes={1: "Merger control thresholds checked on 8 May 2026."})
    hb = mk_hook(STYLES_X, footer="Strictly Confidential", endnotes={1: "Merger control thresholds checked on 8 May 2026 and confirmed by local counsel."})
    savex(os.path.join(dd, "spa_defs_en_v3.docx"), a, 1801, ha); savex(os.path.join(dd, "spa_defs_en_v4.docx"), b, 1802, hb)
    defs, uses = term_report(b)
    unused = sorted(t for t in defs if not uses[t])
    res = {"note": ("spa_defs_v3/v4 are unchanged; spa_defs_en_v3/v4 = the same pair plus a real endnote (w:endnoteReference in "
                    "4.1, endnotes.xml) and a footer text change. " + term_report.__doc__.replace("\n    ", " ")),
           "spa_defs_en": {"old": texts_x(a), "new": texts_x(b), "endnotes": {"changed": [1], "old": "Merger control thresholds checked on 8 May 2026.",
                           "new": "Merger control thresholds checked on 8 May 2026 and confirmed by local counsel.", "inserted": "and confirmed by local counsel"},
                           "footer": {"summary_label": "Footer", "old": "Confidential", "new": "Strictly Confidential", "inserted": "Strictly",
                                      "note": "footer paragraph also holds ' – page ' and a PAGE field (unchanged)"},
                           "header": ["Draft 3 – 12.05.2026", "Draft 4 – 19.05.2026"],
                           "terms_new": {t: v for t, v in sorted(defs.items())}, "uses_new": uses, "unused_new": unused,
                           "redefined_uses": {t: {"clauses": uses[t], "count": len(uses[t])} for t in ("Completion Date", "Escrow Agent")}}}
    assert "Escrow Agent" in unused
    # pair 2 (stretch): lower-case use, double definition, misordered definition
    def lint(v):
        defs_ = [("Accounts", "the audited accounts of the Company for the year ended 31 December 2025"),
                 ("Business Day", "a day other than a Saturday, Sunday or public holiday in Madrid"),
                 ("Completion Date", "the date falling ten Business Days after the last Condition is satisfied"),
                 ("Disclosure Letter", "the letter from the Sellers to the Buyer dated the date of this Agreement"),
                 ("Leakage", "any payment to the Sellers after the Locked Box Date"),
                 ("Locked Box Date", "31 December 2025"),
                 ("Warranties", "the statements in Schedule 4")]
        if v == 2:
            defs_.insert(4, defs_.pop(6))
        bl = [Para("SHARE PURCHASE AGREEMENT", style="Title"), Para("1. DEFINITIONS", style="Heading1")]
        for n, (t, m) in enumerate(defs_, 1):
            bl.append(Para([Run(f"1.{n} "), Run(f"\"{t}\"", b=True), Run(f" means {m}.")], label=f"1.{n}"))
        body = [("3. PRICE", None), ("3.1 The Price shall be paid on the Completion Date, less any Leakage.", "3.1"),
                ("3.2 The Accounts show no Leakage before the Locked Box Date.", "3.2"),
                ("5. COMPLETION", None), ("5.1 Completion shall take place on the Completion Date.", "5.1"),
                ("7. WARRANTIES", None), ("7.1 The Warranties are qualified by the Disclosure Letter.", "7.1"),
                ("9. RESTRICTIVE COVENANTS", None),
                ("9.1 For two years after the " + ("Completion Date" if v == 1 else "completion date") + " no Seller shall compete with the Company.", "9.1")]
        for t, lab in body:
            bl.append(Para(t, style=None if lab else "Heading1", label=lab))
            if v == 2 and lab == "5.1":
                bl.append(Para([Run("5.2 "), Run("\"Completion Date\"", b=True), Run(" means, for this clause 5, the date on which the deed is granted.")], label="5.2"))
        return Doc(bl, header=f"Draft {3 + v}", title="SPA")
    a, b = lint(1), lint(2)
    savex(os.path.join(dd, "spa_defs_lint_v4.docx"), a, 1803); savex(os.path.join(dd, "spa_defs_lint_v5.docx"), b, 1804)
    order = [p.runs[1].text.strip("\"") for p in b.blocks if isinstance(p, Para) and (p.label or "").startswith("1.")]
    misplaced = [t for t in order if (lambda r: r == sorted(r, key=str.lower))([x for x in order if x != t])]
    assert misplaced == ["Warranties"], misplaced
    res["spa_defs_lint"] = {"old": texts_x(a), "new": texts_x(b),
                            "lowercase_uses": [{"term": "Completion Date", "text": "completion date", "clause": "9.1"}],
                            "defined_twice": [{"term": "Completion Date", "clauses": ["1.3", "5.2"]}],
                            "definition_order_new": order, "misplaced_definition": "Warranties",
                            "note": "all lint findings are in the new draft (v5); the old draft (v4) is clean (sorted, single definitions, no lower-case uses)"}
    dump(tr, "truth_s8_enrich.json", res)


# ------------------------------------------------------------------ s9 enrichment
BOMB_DECLARED = 1_100_000_000


def zip_entry(name, data, comp, crc, usize):
    """local header + data, plus the central-directory record (deflate, fixed date)"""
    dt = ((DT[0] - 1980) << 9 | DT[1] << 5 | DT[2], DT[3] << 11 | DT[4] << 5 | DT[5] // 2)
    n = name.encode()
    loc = struct.pack("<IHHHHHIIIHH", 0x04034B50, 20, 0, 8, dt[1], dt[0], crc, len(comp), usize, len(n), 0) + n + comp
    cen = struct.pack("<IHHHHHHIIIHHHHHII", 0x02014B50, 20, 20, 0, 8, dt[1], dt[0], crc, len(comp), usize, len(n), 0, 0, 0, 0, 0, 0) + n
    return loc, cen


def raw_deflate(data):
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    return c.compress(data) + c.flush()


def write_zip_manual(path, entries):
    """entries: (name, real_data, declared_usize or None) -> stored as deflate; declared size overrides the real one"""
    out, cens = b"", []
    for name, data, declared in entries:
        comp = raw_deflate(data)
        loc, cen = zip_entry(name, data, comp, zlib.crc32(data), declared if declared is not None else len(data))
        cens.append(cen[:42] + struct.pack("<I", len(out)) + cen[46:])
        out += loc
    cd = b"".join(cens)
    out += cd + struct.pack("<IHHHHIIH", 0x06054B50, 0, 0, len(cens), len(cens), len(cd), len(out), 0)
    with open(path, "wb") as f:
        f.write(out)


MIN_CT = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
          'content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType='
          '"application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
MIN_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<Relationships xmlns="http://schemas.openxmlformats.org/'
            'package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
            'relationships/officeDocument" Target="word/document.xml"/></Relationships>')


def min_document(texts):
    body = "".join(f'<w:p><w:r><w:t xml:space="preserve">{escape(t)}</w:t></w:r></w:p>' if t else "<w:p/>" for t in texts)
    return f'{XHDR}<w:document {WNS}><w:body>{body}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/></w:sectPr></w:body></w:document>'


def write_zip(path, parts):
    with zipfile.ZipFile(path, "w") as z:
        for k, v in parts:
            zi = zipfile.ZipInfo(k, DT); zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, v)


def write_real_bomb(path, usize=BOMB_DECLARED):
    """session-time option --zipbomb: a truthful docx whose document.xml really inflates to usize bytes (~1.1 MB file)"""
    head = f'{XHDR}<w:document {WNS}><w:body><w:p><w:r><w:t>'.encode()
    tail = b"</w:t></w:r></w:p></w:body></w:document>"
    fill = usize - len(head) - len(tail)
    c = zlib.compressobj(9, zlib.DEFLATED, -15); crc = zlib.crc32(head); comp = [c.compress(head)]
    chunk = b"A" * (1 << 20)
    left = fill
    while left:
        piece = chunk if left >= len(chunk) else b"A" * left
        comp.append(c.compress(piece)); crc = zlib.crc32(piece, crc); left -= len(piece)
    comp.append(c.compress(tail)); crc = zlib.crc32(tail, crc); comp.append(c.flush())
    comp = b"".join(comp)
    out, cens = b"", []
    for name, data in (("[Content_Types].xml", MIN_CT.encode()), ("_rels/.rels", MIN_RELS.encode())):
        cdata = raw_deflate(data); loc, cen = zip_entry(name, data, cdata, zlib.crc32(data), len(data))
        cens.append(cen[:42] + struct.pack("<I", len(out)) + cen[46:]); out += loc
    loc, cen = zip_entry("word/document.xml", None, comp, crc, usize)
    cens.append(cen[:42] + struct.pack("<I", len(out)) + cen[46:]); out += loc
    cd = b"".join(cens)
    out += cd + struct.pack("<IHHHHIIH", 0x06054B50, 0, 0, len(cens), len(cens), len(cd), len(out), 0)
    with open(path, "wb") as f:
        f.write(out)


def enrich_s9(out, tr):
    bd = os.path.join(out, "s9", "broken")
    s1 = json.load(open(os.path.join(tr, "truth_s1.json")))["lease_rent"]
    for v, texts in ((1, s1["old"]), (2, s1["new"])):
        write_zip(os.path.join(bd, f"minimal_v{v}.docx"), [("[Content_Types].xml", MIN_CT), ("_rels/.rels", MIN_RELS),
                                                           ("word/document.xml", min_document(texts))])
    xl = [("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<Types xmlns="http://schemas.openxmlformats.org/'
           'package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
           '<Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/'
           'vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" '
           'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>'),
          ("_rels/.rels", MIN_RELS.replace("word/document.xml", "xl/workbook.xml")),
          ("xl/workbook.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<workbook xmlns="http://schemas.openxmlformats.org/'
           'spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
           '<sheet name="Precios" sheetId="1" r:id="rId1"/></sheets></workbook>'),
          ("xl/_rels/workbook.xml.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<Relationships xmlns="http://schemas.'
           'openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/'
           '2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>'),
          ("xl/worksheets/sheet1.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<worksheet xmlns="http://schemas.'
           'openxmlformats.org/spreadsheetml/2006/main"><sheetData>' + "".join(
               f'<row r="{n}"><c r="A{n}" t="inlineStr"><is><t>{z}</t></is></c><c r="B{n}"><v>{p}</v></c></row>'
               for n, (z, p) in enumerate((("Zona Norte", 14.2), ("Zona Centro", 13.9), ("Zona Sur", 14.6)), 1)) + '</sheetData></worksheet>')]
    write_zip(os.path.join(bd, "Lista de precios cliente.docx"), xl)
    doc = min_document(["CONTRATO DE ARRENDAMIENTO — OFERTA"] + ["A" * 200]).encode()
    write_zip_manual(os.path.join(bd, "oferta_comprimida.docx"), [("[Content_Types].xml", MIN_CT.encode(), None),
                                                                 ("_rels/.rels", MIN_RELS.encode(), None),
                                                                 ("word/document.xml", doc, BOMB_DECLARED)])
    with zipfile.ZipFile(os.path.join(bd, "oferta_comprimida.docx")) as z:
        declared = z.getinfo("word/document.xml").file_size
    assert declared == BOMB_DECLARED
    res = {"broken_new": {
        "minimal_v1.docx": "only [Content_Types].xml, _rels/.rels, word/document.xml (no styles/numbering/settings/header); text == truth_s1 lease_rent old",
        "minimal_v2.docx": "same, text == truth_s1 lease_rent new; minimal_v1 -> minimal_v2: accept-all == new, reject-all == old, one changed paragraph (index 12)",
        "Lista de precios cliente.docx": "an .xlsx renamed: zip with xl/workbook.xml, no word/document.xml -> 'not a Word document', exit 2",
        "oferta_comprimida.docx": (f"central directory (and local header) declare word/document.xml = {BOMB_DECLARED} bytes uncompressed, "
                                   "compressed data is tiny -> refused from the directory sizes before extraction, < 2 s, RSS < 200 MB; "
                                   "a tool that extracts anyway hits a size/CRC mismatch (stated: the declaration is the trap)")},
        "minimal_pair": {"old": s1["old"], "new": s1["new"], "changed_index": 12},
        "declared_uncompressed": BOMB_DECLARED,
        "session_time": {"big_200": "python -I gen/gen_redline.py --big 200 --out <dir> --truth <dir>",
                         "big_400": "python -I gen/gen_redline.py --big 400 --out <dir> --truth <dir> (stretch)",
                         "real_bomb": "python -I gen/gen_redline.py --zipbomb <dir>/oferta_real.docx --out <dir> --truth <dir> (truthful 1.1 GB inflate, ~1.1 MB file)"},
        "distinct_messages": {"SPA_protegido.docx": "encrypted (EncryptedPackage)", "lease_from_email.docx": "corrupt / truncated zip"},
        "identical_short_circuit": "spa_big_v8.docx against itself -> exit 0 in < 1 s"}
    dump(tr, "truth_s9_enrich.json", res)


# ------------------------------------------------------------------ s10 enrichment
def enrich_s10(out, tr):
    base = os.path.join(out, "s10")
    theirs, resent, caps = (os.path.join(base, x) for x in ("closing_theirs", "closing_theirs_resent", "closing_theirs_caps"))
    os.makedirs(resent, exist_ok=True); os.makedirs(caps, exist_ok=True)
    s10 = json.load(open(os.path.join(tr, "truth_s10.json")))
    for f in sorted(os.listdir(theirs)):
        shutil.copyfile(os.path.join(theirs, f), os.path.join(resent, f))
    a = spa_doc("Closing", SPA); b = copy.deepcopy(a)
    set_text(b, 3, b.blocks[3].text() + " (as amended at closing)")
    buf = io.BytesIO(); save(buf, b, random.Random(1001)); raw = buf.getvalue()
    open(os.path.join(resent, "Power of attorney Buyer_v2.docx"), "wb").write(raw[: len(raw) * 2 // 3])
    with open(os.path.join(base, "pairing.csv"), "w", newline="") as f:
        f.write("ours,theirs\r\nSPA_v7.docx,SPA_v8 FINAL.docx\r\nPower of attorney Seller.docx,Power of attorney Seller_v2.docx\r\n")
    for src, dst in (("Escritura de compraventa_v2.docx", "ESCRITURA DE COMPRAVENTA_v2.docx"),
                     ("Board minutes Cierzo_FINAL.docx", "BOARD MINUTES CIERZO_FINAL.docx")):
        shutil.copyfile(os.path.join(theirs, src), os.path.join(caps, dst))
    def index(extra_err=None):
        rows = []
        for p in s10["pairs"]:
            rows.append({"ours": p["ours"], "theirs": p["theirs"], "status": "changed" if p["changed"] else "no changes",
                         "changes": 1 if p["changed"] else 0})
        for o in s10["unmatched_ours"]:
            if extra_err and o == extra_err[0]:
                rows.append({"ours": o, "theirs": extra_err[1], "status": "error", "changes": None})
            else:
                rows.append({"ours": o, "theirs": None, "status": "unmatched", "changes": None})
        for t in s10["unmatched_theirs"]:
            rows.append({"ours": None, "theirs": t, "status": "unmatched", "changes": None})
        return rows
    changed = [p for p in s10["pairs"] if p["changed"]]
    res = {"note": ("change counts are paragraph-level rows (each changed pair has exactly one changed paragraph: block 3 gains "
                    "' (as amended at closing)'). closing_theirs_resent/ = byte copies of closing_theirs/ plus "
                    "'Power of attorney Buyer_v2.docx' truncated to 2/3 (it pairs with the otherwise unmatched ours file)."),
           "closing_theirs": {"index": index(), "redlines_written": len(changed), "exit": 1},
           "closing_theirs_resent": {"index": index(("Power of attorney Buyer.docx", "Power of attorney Buyer_v2.docx")),
                                  "redlines_written": len(changed), "exit": 2, "error_file": "Power of attorney Buyer_v2.docx"},
           "pairing_file": {"path": "s10/pairing.csv", "format": "CSV, header ours,theirs, CRLF",
                            "applied": [{"ours": "SPA_v7.docx", "theirs": "SPA_v8 FINAL.docx", "source": "pairing file"}],
                            "reported_missing": [{"line": 3, "ours": "Power of attorney Seller.docx", "theirs": "Power of attorney Seller_v2.docx",
                                                  "missing": ["Power of attorney Seller.docx", "Power of attorney Seller_v2.docx"]}],
                            "note": ("the name matcher already pairs SPA_v7 with 'SPA_v8 FINAL' (truth_s10), so 'pairing file wins' is "
                                     "only observable as the row's source; the trap 'Side Letter SPA' must not take SPA_v8 FINAL")},
           "closing_theirs_caps": {"pairs": [{"ours": "Escritura de compraventa.docx", "theirs": "ESCRITURA DE COMPRAVENTA_v2.docx"},
                                             {"ours": "Board minutes Cierzo.docx", "theirs": "BOARD MINUTES CIERZO_FINAL.docx"}],
                                   "note": "stretch, case-insensitive pairing; byte copies of the closing_theirs files; the other 9 ours files are unmatched here"}}
    dump(tr, "truth_s10_enrich.json", res)


def enrich(out, tr):
    for f in (enrich_s1, enrich_s2, enrich_s3, enrich_s4, enrich_s5, enrich_s6, enrich_s7, enrich_s8, enrich_s9, enrich_s10):
        f(out, tr)



def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True); ap.add_argument("--truth", required=True)
    ap.add_argument("--seed", type=int, default=3); ap.add_argument("--big", type=int, default=0)
    ap.add_argument("--zipbomb", help="write only a truthful ~1.1 GB-inflating docx to this path (session time)")
    a = ap.parse_args()
    if a.zipbomb:
        write_real_bomb(a.zipbomb); return
    os.makedirs(a.out, exist_ok=True); os.makedirs(a.truth, exist_ok=True)
    rng = random.Random(a.seed)
    if a.big:
        gen_s9(a.out, a.truth, rng, big_pages=a.big); return
    for f in (gen_s1, gen_s2, gen_s3, gen_s4, gen_s5, gen_s6, gen_s7, gen_s8, gen_s9, gen_s10):
        f(a.out, a.truth, rng)
    enrich(a.out, a.truth)     # 2026-12-07 additions; independent seeds, runs after (and never alters) the files above


if __name__ == "__main__":
    main()
