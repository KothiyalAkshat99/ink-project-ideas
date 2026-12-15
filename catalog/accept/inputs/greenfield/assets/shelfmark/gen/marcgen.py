#!/usr/bin/env python3
"""Generate the village library's leftovers: ISO 2709 exports (MARC21 in MARC-8, UNIMARC in ISO 5426 with some UTF-8
records), patron list, the Excel loan list, opening calendar, re-shelving cote list, stocktake scans; plus truth.

Usage: <python with openpyxl> -I gen/marcgen.py --seed 6760 --out samples --truth truth
(openpyxl only for loans_excel.xlsx; everything else is stdlib.)
Titles: ~45 real classic works (bibliographic facts) + generated French/German/Alsatian titles. People, barcodes,
ISBN publisher blocks and all loans are invented.
"""
import argparse, csv, datetime as dt, json, os, random, unicodedata

FT, SD, RT = b"\x1e", b"\x1f", b"\x1d"
# combining marks -> MARC-8 (ANSEL) and ISO 5426 bytes
MARC8_COMB = {"́": 0xE2, "̀": 0xE1, "̂": 0xE3, "̃": 0xE4, "̈": 0xE8, "̧": 0xF0, "̊": 0xEA}
ISO5426_COMB = {"́": 0xC2, "̀": 0xC1, "̂": 0xC3, "̃": 0xC4, "̈": 0xC8, "̧": 0xD0, "̊": 0xCA}
MARC8_SPEC = {"Œ": 0xA6, "œ": 0xB6, "ß": 0xC7, "Æ": 0xA5, "æ": 0xB5, "Ø": 0xA2, "ø": 0xB2}
ISO5426_SPEC = {"Œ": 0xEA, "œ": 0xFA, "ß": 0xFB, "Æ": 0xE1, "æ": 0xF1, "Ø": 0xE9, "ø": 0xF9}


def enc(text, scheme):
    if scheme == "utf8":
        return unicodedata.normalize("NFC", text).encode("utf-8")
    comb, spec = (MARC8_COMB, MARC8_SPEC) if scheme == "marc8" else (ISO5426_COMB, ISO5426_SPEC)
    out = bytearray()
    for ch in text:
        if ch in spec:
            out.append(spec[ch]); continue
        d = unicodedata.normalize("NFD", ch)
        base, marks = d[0], d[1:]
        if ord(base) > 127:
            raise ValueError(f"no mapping for {ch!r}")
        for m in marks:  # marks precede the base letter
            out.append(comb[m])
        out.append(ord(base))
    return bytes(out)


def field(tag, ind, subs, scheme):
    if tag < "010":
        return subs.encode("ascii") + FT
    b = ind.encode("ascii")
    for code, val in subs:
        b += SD + code.encode("ascii") + enc(val, scheme)
    return b + FT


def record(fields, scheme, leader9=" ", lie_len=None, drop_ft=None, uni=False):
    data, dirs, pos = b"", b"", 0
    for i, (tag, ind, subs) in enumerate(fields):
        f = field(tag, ind, subs, scheme)
        if drop_ft == tag:
            f = f[:-1]
        dirs += tag.encode() + f"{len(f):04d}{pos:05d}".encode()
        data += f
        pos += len(f)
    base = 24 + len(dirs) + 1
    total = base + len(data) + 1
    L = lie_len if lie_len else total
    leader = f"{L:05d}nam {leader9}22{base:05d}   450 " if uni else f"{L:05d}nam {leader9}22{base:05d} i 4500"
    assert len(leader) == 24
    return leader.encode() + dirs + FT + data + RT


def isbn10(rng, group):
    pub = str(rng.randint(10, 9999)).zfill(rng.choice([2, 3, 4]))
    body = group + pub
    body += "".join(str(rng.randint(0, 9)) for _ in range(9 - len(body)))
    s = sum((10 - i) * int(c) for i, c in enumerate(body))
    c = (11 - s % 11) % 11
    chk = "X" if c == 10 else str(c)
    return f"{group}-{pub}-{body[len(group) + len(pub):]}-{chk}"


def isbn13_from10(i10):
    d = "978" + i10.replace("-", "")[:9]
    s = sum(int(c) * (1 if k % 2 == 0 else 3) for k, c in enumerate(d))
    return d + str((10 - s % 10) % 10)


CLASSICS = [  # author, title, subtitle, year, lang, dewey
    ("Saint-Exupéry, Antoine de", "Le petit prince", "", 1999, "fre", "843.912"), ("Hugo, Victor", "Les misérables", "roman", 1995, "fre", "843.7"),
    ("Camus, Albert", "L'étranger", "", 1972, "fre", "843.914"), ("Pagnol, Marcel", "La gloire de mon père", "", 1988, "fre", "843.912"),
    ("Zola, Émile", "Germinal", "", 1993, "fre", "843.8"), ("Verne, Jules", "Vingt mille lieues sous les mers", "", 2001, "fre", "843.8"),
    ("Flaubert, Gustave", "Madame Bovary", "mœurs de province", 1990, "fre", "843.8"), ("Goscinny, René", "Astérix le Gaulois", "", 1999, "fre", "741.5"),
    ("Hergé", "Le secret de la Licorne", "", 1993, "fre", "741.5"), ("Ungerer, Tomi", "Les trois brigands", "", 2008, "fre", "843.914"),
    ("Goethe, Johann Wolfgang von", "Die Leiden des jungen Werther", "", 2001, "ger", "833.6"), ("Kafka, Franz", "Der Prozess", "Roman", 1998, "ger", "833.912"),
    ("Mann, Thomas", "Buddenbrooks", "Verfall einer Familie", 1989, "ger", "833.912"), ("Grimm, Jacob", "Kinder- und Hausmärchen", "", 1997, "ger", "398.2"),
    ("Süskind, Patrick", "Das Parfum", "die Geschichte eines Mörders", 1994, "ger", "833.914"), ("Schiller, Friedrich", "Wilhelm Tell", "", 2000, "ger", "832.6"),
    ("Stoskopf, Gustave", "D'r Herr Maire", "Komedi in drei Akt", 1980, "gsw", "839.2"), ("Stöber, August", "Elsässisches Sagenbuch", "", 1985, "ger", "398.2"),
    ("Molière", "Le malade imaginaire", "", 1996, "fre", "842.4"), ("Maupassant, Guy de", "Bel-Ami", "", 1999, "fre", "843.8"),
    ("Dumas, Alexandre", "Les trois mousquetaires", "", 1995, "fre", "843.7"), ("Proust, Marcel", "Du côté de chez Swann", "", 1988, "fre", "843.912"),
    ("Colette", "Le blé en herbe", "", 1991, "fre", "843.912"), ("Giono, Jean", "Regain", "", 1990, "fre", "843.912"),
    ("Nguyễn, Du", "Kim Vân Kiều", "traduction française", 1984, "fre", "895.92"), ("Fontane, Theodor", "Effi Briest", "", 1996, "ger", "833.8"),
]
WORDS_FR = ["jardin", "forêt", "rivière", "vigne", "cigogne", "école", "village", "Noël", "cuisine", "montagne", "histoire",
            "été", "hiver", "château", "secret", "voyage", "mémoire", "fête", "lumière", "pêcheur", "boulanger", "chemin"]
ADJ_FR = ["petit", "grand", "vieux", "dernier", "premier", "beau", "étrange", "oublié", "perdu", "doux"]
WORDS_DE = ["Weg", "Wald", "Dorf", "Garten", "Haus", "Kinder", "Sommer", "Winter", "Rhein", "Storch", "Küche", "Märchen", "Brücke"]
SUBJ = [("Alsace -- Histoire", "944.38"), ("Cuisine alsacienne", "641.594438"), ("Romans policiers", "843.0872"),
        ("Jardinage", "635"), ("Vosges (France) -- Randonnée", "914.438"), ("Contes", "398.2"), ("Bandes dessinées", "741.5"),
        ("Vin -- Alsace", "641.22"), ("Cigognes", "598.34"), ("Dialecte alsacien", "437.944")]
AUTH_SN = ["Muller", "Schmitt", "Meyer", "Weber", "Klein", "Wolff", "Fischer", "Hoffmann", "Koehler", "Lefèvre", "Dubois",
           "Bernard", "Roth", "Œhler", "Groß", "Strauß", "Zimmermann", "Bœuf"]
AUTH_FN = ["Marie", "Jean", "Hélène", "François", "Odile", "Lucien", "Anne", "René", "Thérèse", "Jürgen", "Margot", "Joseph"]
PUB = [("Paris", "Gallimard"), ("Paris", "Le Livre de poche"), ("Strasbourg", "La Nuée bleue"), ("Colmar", "Éd. du Rhin"),
       ("Stuttgart", "Reclam"), ("München", "dtv"), ("Strasbourg", "Oberlin"), ("Paris", "Flammarion")]
# 2026-12-11 realism: the publisher drawn from PUB is mapped by index to one that publishes in the book's language
# (same rng draw, so every other value stays put); the classics get the edition a library really holds.
PUB_LANG = {
    "fre": PUB[:4] + [("Paris", "J'ai lu"), ("Paris", "Pocket"), ("Strasbourg", "Oberlin"), ("Paris", "Flammarion")],
    "ger": [("Frankfurt am Main", "Fischer Taschenbuch"), ("München", "dtv"), ("Zürich", "Diogenes"), ("Kehl", "Morstadt"),
            ("Stuttgart", "Reclam"), ("München", "dtv"), ("Reinbek bei Hamburg", "Rowohlt"), ("Frankfurt am Main", "Suhrkamp")],
    "gsw": [("Strasbourg", "Oberlin"), ("Colmar", "Alsatia"), ("Strasbourg", "La Nuée bleue"), ("Colmar", "Éd. du Rhin"),
            ("Strasbourg", "Oberlin"), ("Colmar", "Alsatia"), ("Strasbourg", "La Nuée bleue"), ("Colmar", "Éd. du Rhin")],
}
CLASSIC_ED = [  # place, publisher, pages (index-aligned with CLASSICS)
    ("Paris", "Gallimard", 97), ("Paris", "Le Livre de poche", 958), ("Paris", "Gallimard", 186), ("Paris", "Éd. de Fallois", 285),
    ("Paris", "Le Livre de poche", 598), ("Paris", "Le Livre de poche", 634), ("Paris", "Gallimard", 512), ("Paris", "Hachette", 48),
    ("Tournai", "Casterman", 62), ("Paris", "L'École des loisirs", 40), ("Stuttgart", "Reclam", 151), ("Frankfurt am Main", "Fischer Taschenbuch", 280),
    ("Frankfurt am Main", "Fischer Taschenbuch", 759), ("Stuttgart", "Reclam", 352), ("Zürich", "Diogenes", 320), ("Stuttgart", "Reclam", 112),
    ("Colmar", "Alsatia", 95), ("Strasbourg", "Oberlin", 412), ("Paris", "Larousse", 190), ("Paris", "Le Livre de poche", 445),
    ("Paris", "Le Livre de poche", 862), ("Paris", "Gallimard", 527), ("Paris", "Le Livre de poche", 180), ("Paris", "Le Livre de poche", 190),
    ("Paris", "Gallimard", 284), ("Paris", "Le Livre de poche", 382),
]


def mk_book(rng, i):
    if i < len(CLASSICS):
        a, t, st, y, lang, dw = CLASSICS[i]
    else:
        if rng.random() < 0.7:
            t = f"{rng.choice(['Le', 'La', 'Les', 'Un', 'Une'])} {rng.choice(ADJ_FR)} {rng.choice(WORDS_FR)}"
            if t.startswith("La") or t.startswith("Une"):
                pass
            lang = "fre"
        else:
            t = f"{rng.choice(['Der', 'Die', 'Das'])} {rng.choice(WORDS_DE)} am {rng.choice(WORDS_DE)}"
            lang = "ger"
        st = rng.choice(["", "", "roman", "récits", "souvenirs d'Alsace", "Erzählungen"])
        a = f"{rng.choice(AUTH_SN)}, {rng.choice(AUTH_FN)}"
        y = rng.randint(1962, 2021)
        subj, dw = rng.choice(SUBJ)
        if dw.startswith("84"):
            dw = rng.choice(["843.914", "843.92", "843.0872"])
    k_pub = PUB.index(rng.choice(PUB))
    place, pub = PUB_LANG.get(lang, PUB_LANG["fre"])[k_pub]
    pages = None
    if i < len(CLASSICS):
        place, pub, pages = CLASSIC_ED[i]
    isbn = isbn10(rng, "2" if lang == "fre" else "3") if y >= 1972 and rng.random() < 0.85 else ""
    sect = "J" if rng.random() < 0.2 else ("BD" if dw.startswith("741") else ("ALS" if lang == "gsw" or "Alsace" in dw else ("R" if dw.startswith("843") or dw.startswith("833") else "")))
    cutter = unicodedata.normalize("NFD", a.split(",")[0].replace("Œ", "OE").replace("ß", "SS")).encode("ascii", "ignore").decode().upper().replace(" ", "")[:3]
    cote = f"{sect + ' ' if sect else ''}{dw if sect not in ('R', 'BD') else ''} {cutter}".replace("  ", " ").strip()
    return {"author": a, "title": t, "subtitle": st, "year": y, "lang": lang, "dewey": dw, "place": place, "pub": pub,
            "isbn": isbn, "cote": cote, "corporate": False, "pages": pages}


def marc21_fields(b, n, rng, barcodes, yearstyle):
    f = [("001", "", f"CG68{n:07d}"), ("008", "", f"{b['year'] % 100:02d}0101s{b['year']}    fr            000 1 {b['lang']} d")]
    if b["isbn"]:
        q = rng.choice(["", " (br.)", " (rel.)", " : 12 EUR"])
        f.append(("020", "  ", [("a", b["isbn"] + q)]))
    f.append(("040", "  ", [("a", "FR-CG68"), ("b", "fre")]))
    f.append(("082", "04", [("a", b["dewey"])]))
    tag = "110" if b["corporate"] else "100"
    f.append((tag, "1 ", [("a", b["author"] + ".")]))
    subs = [("a", b["title"] + (" :" if b["subtitle"] else " /"))]
    if b["subtitle"]:
        subs.append(("b", b["subtitle"] + " /"))
    subs.append(("c", b["author"].split(", ")[-1] + " " + b["author"].split(",")[0] + "."))
    f.append(("245", "13" if b["title"].startswith("Le ") else "10", subs))
    yr = {0: str(b["year"]), 1: f"c{b['year']}", 2: f"[{b['year']}?]", 3: f"{b['year']}."}[yearstyle]
    f.append(("264" if rng.random() < 0.2 else "260", " 1" if rng.random() < 0.2 else "  ", [("a", b["place"] + " :"), ("b", b["pub"] + ","), ("c", yr)]))
    pg = rng.randint(48, 620)
    f.append(("300", "  ", [("a", f"{b.get('pages') or pg} p. ;"), ("c", f"{rng.choice([18, 21, 24])} cm")]))
    for bc in barcodes:
        f.append(("852", "  ", [("h", b["cote"]), ("p", bc)]))
    return f


def _pages(b, drawn):
    return b.get("pages") or drawn


def unimarc_fields(b, n, rng, barcodes, utf8):
    cs = "50  " if utf8 else "0103"
    f = [("001", "", f"FRBNF{n:08d}"), ("010", "  ", [("a", b["isbn"])] + ([("b", "br.")] if rng.random() < .3 else [])) if b["isbn"] else None,
         ("100", "  ", [("a", f"{1990 + n % 30}0101d{b['year']}    m  y0frey{cs}    ba")]), ("101", "0 ", [("a", b["lang"])]),
         ("200", "1 ", [("a", b["title"])] + ([("e", b["subtitle"])] if b["subtitle"] else []) + [("f", b["author"].split(", ")[-1] + " " + b["author"].split(",")[0])]),
         ("210", "  ", [("a", b["place"]), ("c", b["pub"]), ("d", str(b["year"]))]), ("215", "  ", [("a", f"{_pages(b, rng.randint(48, 620))} p.")]),
         ("676", "  ", [("a", b["dewey"])]), ("700", " 1", [("a", b["author"].split(",")[0]), ("b", b["author"].split(", ")[-1])])]
    f = [x for x in f if x]
    for bc in barcodes:
        f.append(("995", "  ", [("f", bc), ("k", b["cote"])]))
    return f


CORE_XML = ('<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"><dc:creator xmlns:dc="http://purl.org/dc/elements/1.1/">openpyxl</dc:creator><dcterms:created xmln'
            's:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:type="dcterms:W3CDTF">2026-12-07T08:51:33Z</dcterms:created><dcterms:modified xmlns:dcterms="http://purl.org/dc/terms/" xmln'
            's:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:type="dcterms:W3CDTF">2026-12-07T08:51:33Z</dcterms:modified></cp:coreProperties>')


def save_xlsx_fixed(wb, path):
    """Save an openpyxl workbook reproducibly (2026-12-07 addition). openpyxl stamps the wall clock into
    docProps/core.xml and every zip member; we pin both to the values of the first stored run, so the stored
    prets_en_cours.xlsx is reproduced byte for byte and repeated runs are identical."""
    import io, zipfile
    buf = io.BytesIO()
    wb.save(buf)
    src = zipfile.ZipFile(io.BytesIO(buf.getvalue()))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as out:
        for k, zi in enumerate(src.infolist()):
            ni = zipfile.ZipInfo(zi.filename, date_time=(2026, 12, 7, 3, 51, 32 if k < 3 else 34))
            ni.compress_type, ni.create_system, ni.external_attr = zi.compress_type, zi.create_system, zi.external_attr
            data = src.read(zi.filename)
            if zi.filename == "docProps/core.xml":  # openpyxl re-stamps 'modified' at save time
                data = CORE_XML.encode("utf-8")
            out.writestr(ni, data)


# ======================================================================================================================
# Enrichment 2026-12-07: new inputs + truth for the (new) and stretch checks. Every stream here is a separate
# random.Random(seed + k); nothing below touches the main `rng`, so all earlier outputs stay byte-identical.
# Earlier files are never rewritten with new content: the variants go to NEW file names.
# ======================================================================================================================
import re
from fractions import Fraction

SUBJ_650 = ["Cuisine alsacienne", "Romans policiers", "Jardinage", "Contes", "Bandes dessinées", "Vin", "Cigognes",
            "Dialecte alsacien", "Randonnée", "Fêtes et coutumes", "Noël", "Mémoires", "Enfance", "Forêts", "Pêche",
            "Boulangerie", "Châteaux", "Märchen", "Familie", "Œnologie", "Histoire locale", "Vie rurale"]
SUBJ_651 = ["Alsace (France)", "Vosges (France)", "Strasbourg (Bas-Rhin)", "Rhin (cours d'eau)", "Colmar (Haut-Rhin)",
            "Forêt-Noire (Allemagne)", "Sundgau (France)"]
PLANTED_TITLES = ['Pain, vin et fromage', 'Cigognes, vignes et villages', 'Le "Storch" du village', 'Oui, non, peut-être',
                  'Le jardin de "Mamema"', 'Hiver, été, automne', 'Les "Wackes", souvenirs, récits', 'Das "Haus" am Rhein']
CODE39 = {"0": "000110100", "1": "100100001", "2": "001100001", "3": "101100000", "4": "000110001", "5": "100110000",
          "6": "001110000", "7": "000100101", "8": "100100100", "9": "001100100", "*": "010010100"}  # bar/space x9, 1 = wide
UMLAUT_NAMES = ["MÜLLER", "SCHÄFER", "BÖHM", "FRÖHLICH", "HÉBERT", "LEFÈVRE", "KŒNIG", "GÖTZ", "MÉNARD", "JÄGER"]


def fold(s):
    """Reference search folding: NFD, drop combining marks, casefold, ligatures/ß spelled out."""
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).casefold()
    return s.replace("œ", "oe").replace("æ", "ae").replace("ß", "ss")


def toks(s):
    return set(re.findall(r"[0-9a-z]+", fold(s)))


def isbn_check(isbn):
    """Independent ISBN check: returns (valid, expected_check_char)."""
    d = isbn.replace("-", "").upper()
    if len(d) == 10:
        s = sum((10 - i) * int(c) for i, c in enumerate(d[:9]))
        e = (11 - s % 11) % 11
        e = "X" if e == 10 else str(e)
    else:
        s = sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(d[:12]))
        e = str((10 - s % 10) % 10)
    return d[-1] == e, e


def mnemonic(rec_bytes, fields):
    """MarcEdit-style mnemonic view: blanks in leader/indicators/control fields shown as '\\'."""
    out = ["=LDR  " + rec_bytes[:24].decode("ascii").replace(" ", "\\")]
    for tag, ind, subs in fields:
        if tag < "010":
            out.append(f"={tag}  " + subs.replace(" ", "\\"))
        else:
            out.append(f"={tag}  " + ind.replace(" ", "\\") + "".join(f"${c}" + unicodedata.normalize("NFC", v) for c, v in subs))
    return out


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def enrich_2026_12(a, D, books, fls, truth_rows, dinfo, groups, xi, badi, utruth, udewey, cross, t7, plines, cotes, SEC,
                   cal, closed, shelf_log):
    T = {}
    all_bcs = {bc for _, bcs in books for bc in bcs} | {u["barcode"] for u in utruth}
    # ---------------- s1: county export WITH subjects (650/651) + 8 titles with commas / double quotes -> new file
    rs = random.Random(a.seed + 650)
    used = {d["bi"] for d in dinfo} | {100, 101} | {int(c["marc21"][4:]) - 1 for c in cross}
    used |= {int(x["record"][4:]) - 1 for x in t7["third_copies"] + t7["sets"]} | {int(t7["series"]["record"][4:]) - 1}
    planted = rs.sample([i for i in range(26, 1499) if i not in used and i not in (411, 902)], len(PLANTED_TITLES))
    recs2, rows2, subj_of = [], [], {}
    for i, fl in enumerate(fls):
        n = rs.choice([1, 1, 2, 2, 3])
        heads = []
        while len(heads) < n:
            h = ("651", rs.choice(SUBJ_651)) if rs.random() < 0.3 else ("650", rs.choice(SUBJ_650))
            if h[1] not in [x[1] for x in heads]:
                heads.append(h)
        fl2 = []
        for tag, ind, subs in fl:
            if tag == "245" and i in planted:
                b = books[i][0]
                t = PLANTED_TITLES[planted.index(i)]
                subs = [("a", t + (" :" if b["subtitle"] else " /"))] + subs[1:]
                ind = "13" if t.startswith("Le ") else "10"
            if tag == "852" and heads:
                fl2.extend((ht, " 4", [("a", hv)]) for ht, hv in heads)
                heads_done, heads = heads, []
            fl2.append((tag, ind, subs))
        r2 = record(fl2, "marc8")
        if i == 411:
            r2 = f"{len(r2) + 14:05d}".encode() + r2[5:]
        if i == 902:
            r2 = record(fl2, "marc8", drop_ft="300")
        recs2.append((r2, fl2))
        row = dict(truth_rows[i])
        if i in planted:
            b = books[i][0]
            row["title"] = PLANTED_TITLES[planted.index(i)] + (" : " + b["subtitle"] if b["subtitle"] else "")
        row["dewey"] = books[i][0]["dewey"]
        row["subjects"] = " | ".join(v for _, v in heads_done)
        row["subject_tags"] = " ".join(t for t, _ in heads_done)
        row["decade"] = f"{row['year'] // 10 * 10}s"
        row["nfc_title_hex"] = unicodedata.normalize("NFC", row["title"]).encode("utf-8").hex()
        rows2.append(row)
        subj_of[i] = [v for _, v in heads_done]
    blob2 = b"".join(r for r, _ in recs2)
    blob2 = blob2[: len(blob2) - 120]  # same truncation as export_marc21.mrc
    with open(os.path.join(D, "donnees", "export_marc21_sujets.mrc"), "wb") as fh:
        fh.write(blob2)
    write_csv(os.path.join(a.truth, "marc21_sujets_records.csv"), rows2)
    ok = range(1499)  # record 1500 is truncated (subjects/852 cut): excluded from search truth
    fields = {i: {"title": toks(rows2[i]["title"]), "author": toks(rows2[i]["author"]), "subject": set().union(*[toks(s) for s in subj_of[i]])} for i in ok}
    raw = {i: {"title": fold(rows2[i]["title"]), "author": fold(rows2[i]["author"]), "subject": " | ".join(fold(s) for s in subj_of[i])} for i in ok}

    def hits(q, fld):
        tok = {rows2[i]["id"] for i in ok if toks(q) <= fields[i][fld]}
        sub = {rows2[i]["id"] for i in ok if all(t in raw[i][fld] for t in toks(q))}
        return tok, sub
    field_q = []
    for q in ["alsace", "jardin", "cuisine", "Noël", "vigne", "Muller", "cigognes", "contes", "forêt", "Strauß", "village", "vin"]:
        per = {f: hits(q, f) for f in ("title", "author", "subject")}
        if all(t == s for t, s in per.values()) and sum(bool(t) for t, _ in per.values()) >= 1:
            field_q.append({"query": q, "match": "every folded query word equals a word of the field (substring match gives the same sets)",
                            **{f: sorted(per[f][0]) for f in per}, "any_field": sorted(set().union(*[per[f][0] for f in per]))})
        if len(field_q) == 5:
            break
    assert len(field_q) == 5, field_q
    alsace = sorted(rows2[i]["id"] for i in ok if any("alsace" in toks(s) for s in subj_of[i]))
    order_q = []
    for fq in field_q[:3]:
        q = fq["query"]
        seen, res = set(), []
        for f in ("title", "author", "subject"):
            for i in sorted((i for i in ok if rows2[i]["id"] in fq[f]), key=lambda i: (fold(rows2[i]["title"]), i)):
                if rows2[i]["id"] not in seen:
                    seen.add(rows2[i]["id"]); res.append(rows2[i]["id"])
        order_q.append({"query": q, "first_10": res[:10], "total": len(res)})
    decades = {}
    for i in ok:
        decades[rows2[i]["decade"]] = decades.get(rows2[i]["decade"], 0) + 1
    T["s1"] = {
        "file": "bibliotheque/donnees/export_marc21_sujets.mrc (same 1,500 records as export_marc21.mrc, same 3 defects; adds 650/651 "
                "subject headings $a, 1-3 per record, placed before 852; 8 titles carry commas / double quotes)",
        "records_table": "truth/marc21_sujets_records.csv (subjects joined with ' | ', subject_tags in the same order, dewey, decade)",
        "search_scope": "records 1-1499; record 1500 is truncated (its subjects/852 are cut off) and is excluded from these sets",
        "subject_search_alsace": {"query": "Alsace", "ids": alsace, "count": len(alsace)},
        "field_restricted_queries": field_q,
        "record_view": {str(n): mnemonic(recs2[n - 1][0], recs2[n - 1][1]) for n in (1, 412, 777)},
        "record_view_note": "MarcEdit mnemonic form; leader as stored (record 412 keeps its 14-byte-too-long length); text NFC",
        "stretch_year_1990_1999_count": sum(1 for i in ok if 1990 <= rows2[i]["year"] <= 1999),
        "stretch_csv_quoting_titles": {rows2[i]["id"]: rows2[i]["title"] for i in sorted(planted)},
        "stretch_result_order": {"rule": "title hits, then author hits, then subject hits (each record once, first group wins), "
                                         "each group by folded title then record number", "queries": order_q},
        "stretch_per_decade": dict(sorted(decades.items())),
    }
    # ---------------- s2: reason per group, bad check digits, 979-10 records (new file)
    by_bi = {}
    for g, d in enumerate(dinfo):
        by_bi.setdefault(d["bi"], []).append(g)
    s2g = []
    for g, d in enumerate(dinfo):
        i1, i2 = d["b1"]["isbn"], d["b2"]["isbn"]
        if d["kind"] == "pocket_not_dup":
            reason = None
        elif d["kind"] == "edition_maybe":
            reason = "edition differs"
        elif i1 and i2 and i1 == i2:
            reason = "same ISBN"
        elif i1 and i2 and i2 == isbn13_from10(i1):
            reason = "ISBN-10 vs 13"
        elif not i1 and not i2:
            reason = "title+author+year"
        else:
            raise AssertionError(d)
        s2g.append({"group": g, "ids": d["ids"], "kind": d["kind"], "reason": reason, "verdict": groups[g]["expected"],
                    "author": d["b1"]["author"], "same_book_as_export_marc21": f"CG68{d['bi'] + 1:07d}",
                    "shares_source_with_groups": [h for h in by_bi[d["bi"]] if h != g]})
    # bad check digits over every ISBN written in the four county/BnF files
    isbns = [("export_marc21.mrc", r["id"], r["isbn"]) for r in truth_rows if r["isbn"]]
    for d in dinfo:
        isbns += [("export_dups.mrc", d["ids"][0], d["b1"]["isbn"]), ("export_dups.mrc", d["ids"][1], d["b2"]["isbn"])]
    isbns += [("export_dups.mrc", "CG680005999", xi), ("export_dups.mrc", "CG680005998", badi)]
    isbns += [("export_unimarc.mrc", u["id"], u["isbn"]) for u in utruth]
    bad = [{"file": f, "record": rid, "isbn_as_given": s, "expected_check_digit": isbn_check(s)[1]} for f, rid, s in isbns if s and not isbn_check(s)[0]]
    # 979-10 records: new file export_dups_979.mrc
    r9 = random.Random(a.seed + 979)
    have = {(fold(r["title"]), fold(r["author"]), r["year"]) for r in truth_rows}
    recs9, t9, bc9 = [], [], [70000000]
    while len(t9) < 10:
        b = mk_book(r9, 999)
        if (fold(b["title"] + (" : " + b["subtitle"] if b["subtitle"] else "")), fold(b["author"]), b["year"]) in have or b["year"] < 2010:
            continue
        have.add((fold(b["title"] + (" : " + b["subtitle"] if b["subtitle"] else "")), fold(b["author"]), b["year"]))
        body = "97910" + f"{r9.randint(0, 9999):04d}" + f"{r9.randint(0, 999):03d}"
        i13 = f"979-10-{body[5:9]}-{body[9:]}-{isbn_check(body + '0')[1]}"
        b["isbn"] = i13
        bc9[0] += r9.randint(1, 3)
        bc = f"{bc9[0]:08d}"
        assert bc not in all_bcs
        n = 6001 + len(t9)
        recs9.append(record(marc21_fields(b, n, r9, [bc], 0), "marc8"))
        t9.append({"id": f"CG68{n:07d}", "isbn13": i13, "isbn13_digits": i13.replace("-", ""), "isbn10": None,
                   "title": b["title"] + (" : " + b["subtitle"] if b["subtitle"] else ""), "author": b["author"], "year": b["year"], "barcode": bc})
    with open(os.path.join(D, "donnees", "export_dups_979.mrc"), "wb") as fh:
        fh.write(b"".join(recs9))
    assert all(isbn_check(t["isbn13"])[0] for t in t9)
    verdicts = {}
    for x in s2g:
        if x["reason"]:
            v = "maybe" if x["reason"] == "edition differs" else "sure"
            verdicts[v] = verdicts.get(v, 0) + 1
    T["s2"] = {"groups": s2g, "reason_values": ["same ISBN", "ISBN-10 vs 13", "title+author+year", "edition differs", None],
               "reason_note": "reason is from the ISBNs actually written: an isbn13_vs_10/same_isbn group whose source book has no ISBN is "
                              "matched by title+author+year; pocket_not_dup decoys have reason null and must never appear. "
                              "Groups listing shares_source_with_groups are copies of the same book (one larger double set).",
               "bad_check_digits": bad, "bad_check_digits_scope": "every ISBN in export_marc21, export_dups, export_unimarc",
               "stretch_979_10_file": "bibliotheque/donnees/export_dups_979.mrc", "stretch_979_10_records": t9,
               "stretch_counts_per_verdict": verdicts}
    # ---------------- s3: counts, Dewey per record, complement file with 3 unmapped ISO 5426 codes
    cs = {}
    for u in utruth:
        cs[u["charset"]] = cs.get(u["charset"], 0) + 1
    dew = [{"id": r["id"], "source": "county", "dewey": books[i][0]["dewey"]} for i, r in enumerate(truth_rows)]
    dew += [{"id": u["id"], "source": "bnf", "dewey": udewey[k]} for k, u in enumerate(utruth)]
    write_csv(os.path.join(a.truth, "dewey_by_record.csv"), dew)
    rc = random.Random(a.seed + 5426)
    crecs, ctruth, off = [], [], 0
    bad_pos = rc.sample(range(12), 3)
    codes = [0xFF, 0xFE, 0xFD]
    bcc = [71000000]
    for k in range(12):
        b = mk_book(rc, 999)
        if k in bad_pos:
            w = b["title"].split(" ")
            b["title"] = " ".join(w[:-1]) + " \x01" + w[-1]  # placeholder, swapped for an unmapped byte below
        bcc[0] += rc.randint(1, 3)
        bc = f"{bcc[0]:08d}"
        assert bc not in all_bcs
        fl = unimarc_fields(b, 1801 + k, rc, [bc], False)
        rr = record(fl, "iso5426", uni=True)
        row = {"id": f"FRBNF{1801 + k:08d}", "title": b["title"].replace("\x01", ""), "author": b["author"], "charset": "ISO 5426", "barcode": bc}
        if k in bad_pos:
            p = rr.index(b"\x01")
            code = codes[bad_pos.index(k)]
            rr = rr[:p] + bytes([code]) + rr[p + 1:]
            base = int(rr[12:17])
            # field start of 200 from the directory
            dirs = rr[24:base - 1]
            fstart = next(base + int(dirs[j + 7:j + 12]) for j in range(0, len(dirs), 12) if dirs[j:j + 3] == b"200")
            row.update({"unmapped_byte": f"0x{code:02X}", "field": "200$a", "offset_in_record": p, "offset_in_file": off + p,
                        "offset_in_field": p - fstart, "title_around": b["title"].replace("\x01", "<?>")})
        crecs.append(rr)
        ctruth.append(row)
        off += len(rr)
    with open(os.path.join(D, "donnees", "export_unimarc_complement.mrc"), "wb") as fh:
        fh.write(b"".join(crecs))
    T["s3"] = {"bnf_records": len(utruth), "charset_summary": cs,
               "charset_note": "idea file says 147 UTF-8 / 1,653 ISO 5426; the stored export_unimarc.mrc has 143 / 1,657 (per record in "
                               "unimarc_records.csv). Use these numbers.",
               "county_records": {"in_file": 1500, "well_formed": 1498, "readable_if_903_repaired": 1499,
                                  "note": "1,498 = 1,500 minus record 903 (field terminator missing) and 1500 (truncated); record 412 is "
                                          "read via its directory. If the build repairs 903, --source county gives 1,499 (say so)."},
               "dewey_table": "truth/dewey_by_record.csv",
               "stretch_dewey_84": {"county": sum(1 for d in dew if d["source"] == "county" and d["dewey"].startswith("84")),
                                    "bnf": sum(1 for d in dew if d["source"] == "bnf" and d["dewey"].startswith("84"))},
               "stretch_unmapped_file": "bibliotheque/donnees/export_unimarc_complement.mrc (12 BnF records FRBNF00001801-1812, "
                                        "all ISO 5426; 3 carry a byte outside the ISO 5426 table in 200$a)",
               "stretch_unmapped_records": ctruth}
    # ---------------- s4: lecteurs with umlauts/accents (new file version)
    rl = random.Random(a.seed + 404)
    pick = set(rl.sample(range(len(plines)), 45))
    out4, lect = [], []
    for k, line in enumerate(plines):
        c = line.rstrip("\n").split("\t")
        if k in pick:
            c[1] = rl.choice(UMLAUT_NAMES)
            loc = c[6].split("@")[0]
            fnpart = loc.split(".")[0]
            c[6] = f"{fnpart}.{fold(c[1]).replace(' ', '')}{k}@example.org"
        out4.append("\t".join(c) + "\n")
        lect.append(c)
    with open(os.path.join(D, "donnees", "lecteurs_v2.tsv"), "w", encoding="utf-8", newline="") as fh:
        fh.write("carte\tnom\tprénom\tcatégorie\tnaissance\ttéléphone\tcourriel\n")
        fh.write("".join(out4))
    lq = []
    for q in ["muller", "Schafer", "lefevre", "koenig", "lea", "Bohm", "GOTZ"]:
        tok = sorted(c[0] for c in lect if toks(q) <= toks(c[1] + " " + c[2]))
        sub = sorted(c[0] for c in lect if all(t in fold(c[1] + " " + c[2]) for t in toks(q)))
        lq.append({"query": q, "cards": tok, "count": len(tok), "substring_gives_same": tok == sub})
    T["s4"] = {"file": "bibliotheque/donnees/lecteurs_v2.tsv (same 420 cards, categories, births, phones as lecteurs.tsv; 45 surnames "
                       "replaced with umlaut/accent names, e-mail local part follows)", "lecteur_search": lq}
    # ---------------- s6: per-item barcode list with 40 torn stickers (new file), Code 39 truth
    r6 = random.Random(a.seed + 39)
    items, extra_n = [], [50000]
    by_cote = {}
    for bk, bcs in books:
        by_cote.setdefault(bk["cote"], []).extend(bcs)
    for c in cotes:  # same order as cotes_a_ranger.tsv
        bl = by_cote.get(c)
        if not bl:  # trap cotes with no record: one new item each
            extra_n[0] += r6.randint(1, 5)
            bl = [f"{extra_n[0]:08d}"]
            assert bl[0] not in all_bcs
        items.extend((c, bc) for bc in bl)
    torn = set(r6.sample(range(len(items)), 40))
    with open(os.path.join(D, "reetiquetage", "cotes_a_ranger_codes.tsv"), "w", encoding="utf-8") as fh:
        fh.write("cote\tcode_barre\tétiquette\n")
        fh.write("".join(f"{c}\t{bc}\t{'déchirée' if k in torn else ''}\n" for k, (c, bc) in enumerate(items)))
    for ch, p in CODE39.items():
        assert p.count("1") == 3 and sum(p[j] == "1" for j in (0, 2, 4, 6, 8)) == 2, ch

    def c39(s):
        return "0".join(CODE39[ch] for ch in "*" + s + "*")  # narrow inter-character gap
    sec_of = lambda c: c.split()[0] if c.split()[0] in SEC and c.split()[0] else "adulte (Dewey)"
    per_sec, per_sec_items = {}, {}
    for c in cotes:
        per_sec[sec_of(c)] = per_sec.get(sec_of(c), 0) + 1
    for c, _ in items:
        per_sec_items[sec_of(c)] = per_sec_items.get(sec_of(c), 0) + 1
    T["s6"] = {"file": "bibliotheque/reetiquetage/cotes_a_ranger_codes.tsv (one row per item, cotes in the cotes_a_ranger.tsv order; "
                       "column étiquette = 'déchirée' for the 40 torn stickers)",
               "items": len(items), "cotes": len(cotes),
               "torn": [{"cote": items[k][0], "barcode": items[k][1], "code39_elements": c39(items[k][1])} for k in sorted(torn)],
               "code39_note": "elements alternate bar/space starting with a bar, 1 = wide, 0 = narrow; 9 elements per character, a narrow "
                              "space between characters; start/stop '*'. Leading zeros are encoded.",
               "stretch_count_per_section_cotes": per_sec, "stretch_count_per_section_items": per_sec_items,
               "count_note": "idea file says ~500 cotes; cotes_a_ranger.tsv has 383 distinct cotes (1,9xx items in the new file)"}
    # ---------------- s8: calendar with two exceptional openings (new file version) + truth
    exc = {dt.date(2027, 6, 18): "vendredi, bourse aux livres", dt.date(2027, 9, 26): "dimanche, fête du livre"}
    with open(os.path.join(D, "calendrier_2027_v2.txt"), "w", encoding="utf-8") as fh:
        fh.write(cal + "ouverture exceptionnelle: " + ", ".join(f"{d} ({t})" for d, t in exc.items()) + "\n")

    def is_open(d):
        if d in exc:
            return True
        return d.weekday() in (2, 5) and d not in closed and not (dt.date(2027, 7, 14) <= d <= dt.date(2027, 8, 20))

    def nxt(d, strict):
        d = d + dt.timedelta(days=1) if strict else d
        while not is_open(d):
            d += dt.timedelta(days=1)
        return d
    months = {}
    d = dt.date(2027, 1, 1)
    while d.year == 2027:
        if is_open(d):
            months.setdefault(f"{d:%Y-%m}", []).append(str(d))
        d += dt.timedelta(days=1)
    due2, prochain = [], []
    d = dt.date(2027, 6, 1)
    while d <= dt.date(2027, 9, 30):
        if is_open(d):
            due2.append({"loan_date": str(d), "raw_due": str(d + dt.timedelta(days=21)), "due_on_open_day": str(nxt(d + dt.timedelta(days=21), False))})
        prochain.append({"date": str(d), "open": is_open(d), "next_open_on_or_after": str(nxt(d, False)), "next_open_after": str(nxt(d, True))})
        d += dt.timedelta(days=1)
    around = [{"loan_date": str(x - dt.timedelta(days=21)), "raw_due": str(x), "due_on_open_day": str(nxt(x, False))} for x in exc]
    T["s8"] = {"file": "bibliotheque/calendrier_2027_v2.txt (calendrier_2027.txt + one 'ouverture exceptionnelle' line)",
               "exceptional_openings": {str(k): v for k, v in exc.items()}, "opening_days_by_month": months,
               "july_listing": months["2027-07"], "due_dates_jun_sep": due2,
               "due_dates_landing_on_exceptional_days": around,
               "stretch_prochain": prochain}
    # ---------------- s9: per-shelf progress
    T["s9"] = {"stretch_shelf_progress": [{"file": s["file"], "expected": len(s["expected"]), "scanned_lines": len(s["lines"]),
                                           "scanned_expected": len(set(s["lines"]) & set(s["expected"]))} for s in shelf_log],
               "note": "expected = items whose cote puts them on that shelf segment (incl. items out on loan); scanned_expected = "
                       "distinct scanned barcodes that belong to that segment"}
    with open(os.path.join(a.truth, "truth_enrich.json"), "w", encoding="utf-8") as fh:
        json.dump(T, fh, indent=1, ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=6760)
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    D = os.path.join(a.out, "bibliotheque")
    for d in ("donnees", "inventaire_2026", "reetiquetage"):
        os.makedirs(os.path.join(D, d), exist_ok=True)
    os.makedirs(a.truth, exist_ok=True)
    bc_n = [1000]

    def new_bc():
        bc_n[0] += rng.randint(1, 3)
        return f"{bc_n[0]:08d}"

    # ---------------- MARC21 county half: 1,500 records, 3 broken
    books, recs, truth_rows, fls = [], [], [], []
    for i in range(1500):
        b = mk_book(rng, i if i < len(CLASSICS) and i != 24 else 999)  # Nguyễn goes to the UNIMARC half
        if i == 7:
            b["corporate"] = True; b["author"] = "Éditions Albert René"
        bcs = [new_bc() for _ in range(rng.choice([1, 1, 1, 2]))]
        ys = rng.choice([0, 0, 0, 1, 2, 3])
        fl = marc21_fields(b, i + 1, rng, bcs, ys)
        fls.append(fl)
        kw = {}
        if i == 411:
            kw["lie_len"] = None
        r = record(fl, "marc8", **kw)
        if i == 411:  # leader says 14 bytes more than the real record
            r = f"{len(r) + 14:05d}".encode() + r[5:]
        if i == 902:
            r = record(fl, "marc8", drop_ft="300")
        recs.append(r)
        books.append((b, bcs))
        truth_rows.append({"rec": i + 1, "id": f"CG68{i + 1:07d}", "title": b["title"] + (" : " + b["subtitle"] if b["subtitle"] else ""),
                           "author": b["author"], "year": b["year"], "isbn": b["isbn"], "isbn13": isbn13_from10(b["isbn"]) if b["isbn"] else "",
                           "cote": b["cote"], "barcodes": " ".join(bcs), "broken": {411: "leader length 14 too long (directory ok)", 902: "missing field terminator after 300"}.get(i, "")})
    blob = b"".join(recs)
    blob = blob[: len(blob) - 120]  # truncated last record
    truth_rows[-1]["broken"] = "truncated (export cut off)"
    with open(os.path.join(D, "donnees", "export_marc21.mrc"), "wb") as fh:
        fh.write(blob)
    # ---------------- duplicates file for s2: 140 groups
    dup_recs, groups, dinfo = [], [], []
    for g in range(140):
        bi = rng.randrange(60, 1400)
        b, bcs = books[bi]
        kind = rng.choice(["same_isbn", "same_isbn", "isbn13_vs_10", "no_isbn", "edition_maybe", "pocket_not_dup"])
        b2 = dict(b)
        if kind == "isbn13_vs_10" and b["isbn"]:
            b2["isbn"] = isbn13_from10(b["isbn"])
        elif kind == "no_isbn":
            b["isbn"] = b2["isbn"] = ""
            b2["title"] = b["title"].upper() if rng.random() < .5 else b["title"].replace("é", "e")
        elif kind == "edition_maybe":
            b2["subtitle"] = (b["subtitle"] + " " if b["subtitle"] else "") + "2e éd."
            b2["year"] = b["year"] + rng.randint(2, 9)
            b2["isbn"] = isbn10(rng, "2")
        elif kind == "pocket_not_dup":
            b2["place"], b2["pub"] = ("München", "dtv") if b["lang"] == "ger" else ("Paris", "Le Livre de poche")
            b2["pages"] = None
            b2["isbn"] = isbn10(rng, "2")
            b2["year"] = b["year"] + 3
        n1, n2 = 5000 + 2 * g, 5001 + 2 * g
        dinfo.append({"bi": bi, "kind": kind, "b1": dict(b), "b2": dict(b2), "ids": [f"CG68{n1:07d}", f"CG68{n2:07d}"]})
        dup_recs.append(record(marc21_fields(b, n1, rng, [new_bc()], 0), "marc8"))
        dup_recs.append(record(marc21_fields(b2, n2, rng, [new_bc()], rng.choice([0, 1])), "marc8"))
        groups.append({"ids": [f"CG68{n1:07d}", f"CG68{n2:07d}"], "kind": kind,
                       "expected": {"same_isbn": "sure", "isbn13_vs_10": "sure", "no_isbn": "sure (title+author+year)",
                                    "edition_maybe": "maybe (not auto-merged)", "pocket_not_dup": "not a duplicate"}[kind]})
    # bad ISBN check digit and an X check digit
    xi = None
    while not xi:
        c = isbn10(rng, "2")
        xi = c if c.endswith("X") else None
    good = books[101][0]["isbn"] or isbn10(rng, "2")
    badi = good[:-1] + ("0" if good[-1] != "0" else "1")
    bx = dict(books[100][0]); bx["isbn"] = xi
    by = dict(books[101][0]); by["isbn"] = badi
    dup_recs.append(record(marc21_fields(bx, 5999, rng, [new_bc()], 0), "marc8"))
    dup_recs.append(record(marc21_fields(by, 5998, rng, [new_bc()], 0), "marc8"))
    with open(os.path.join(D, "donnees", "export_dups.mrc"), "wb") as fh:
        fh.write(b"".join(dup_recs))
    # ---------------- UNIMARC BnF half: 1,800 records, ISO 5426, ~8 % UTF-8 records
    urecs, utruth, cross, udewey = [], [], [], []
    rx = random.Random(a.seed + 3)
    for i in range(1800):
        b = mk_book(rng, 24 if i == 0 else 999)
        if i in (5, 6):
            b["author"] = rng.choice(["Œhler, Thérèse", "Strauß, Jürgen"])
        if i % 60 == 30:  # also in the county half (same edition): cross-half doubles for s3
            src_i = 0 if i == 30 else rx.randrange(30, 1400)
            if src_i in (411, 902):
                src_i += 1
            sb = books[src_i][0]
            for k in ("title", "subtitle", "author", "year", "isbn", "cote", "lang"):
                if k in sb:
                    b[k] = sb[k]
            cross.append({"unimarc": f"FRBNF{i + 1:08d}", "marc21": f"CG68{src_i + 1:07d}", "title": sb["title"]})
        utf8 = rng.random() < 0.08
        udewey.append(b["dewey"])
        bcs = [new_bc()]
        fl = unimarc_fields(b, i + 1, rng, bcs, utf8)
        rr = record(fl, "utf8" if utf8 else "iso5426", leader9="a" if utf8 else " ", uni=True)
        urecs.append(rr)
        utruth.append({"rec": i + 1, "id": f"FRBNF{i + 1:08d}", "title": b["title"], "subtitle": b["subtitle"], "author": b["author"],
                       "year": b["year"], "isbn": b["isbn"], "cote": b["cote"], "barcode": bcs[0], "charset": "UTF-8" if utf8 else "ISO 5426",
                       "nfc_title_hex": unicodedata.normalize("NFC", b["title"]).encode("utf-8").hex()})
    with open(os.path.join(D, "donnees", "export_unimarc.mrc"), "wb") as fh:
        fh.write(b"".join(urecs))
    # ---------------- patrons, Excel loans
    SN = ["Muller", "Schmitt", "Meyer", "Weber", "Klein", "Wolff", "Fischer", "Hoffmann", "Koehler", "Ritter", "Haas", "Jung", "Bauer", "Kieffer"]
    FN = ["Marie", "Lucas", "Léa", "Hugo", "Chloé", "Louis", "Emma", "Jules", "Inès", "Nathan", "Odile", "Gérard", "Monique", "Bernard"]
    patrons, plines = [], []
    with open(os.path.join(D, "donnees", "lecteurs.tsv"), "w", encoding="utf-8", newline="") as fh:
        fh.write("carte\tnom\tprénom\tcatégorie\tnaissance\ttéléphone\tcourriel\n")
        for p in range(420):
            cat = rng.choices(["adulte", "enfant", "collectivité"], [70, 28, 2])[0]
            born = dt.date(rng.randint(1940, 2006) if cat == "adulte" else rng.randint(2012, 2021), rng.randint(1, 12), rng.randint(1, 28))
            fn, sn = rng.choice(FN), rng.choice(SN)
            patrons.append(f"L{p + 1:04d}")
            d1, d2 = rng.randint(0, 99), rng.randint(0, 99)
            # 2026-12-11 realism: some mobiles (still ARCEP fiction ranges); no rng draw added, the prefix comes from the card number
            tel = ("03 53 01" if p % 3 else "06 39 98") + f" {d1:02d} {d2:02d}"   # ARCEP fiction ranges (landline Est / mobile)
            line = (f"L{p + 1:04d}\t{sn.upper()}\t{fn}\t{cat}\t{born:%d/%m/%Y}\t{tel}\t"
                    f"{fn.lower().replace('é', 'e').replace('è', 'e').replace('ï', 'i')}.{sn.lower()}{p}@example.org\n")
            fh.write(line)
            plines.append(line)
    all_items = [bc for _, bcs in books[:1499] for bc in bcs] + [t["barcode"] for t in utruth]
    on_loan = rng.sample(all_items, 160)
    loans = []
    for bc in on_loan:
        out = dt.date(2026, 9, 1) + dt.timedelta(days=rng.randint(0, 60))
        loans.append((rng.choice(patrons), bc, out))
    with open(os.path.join(D, "donnees", "loans_excel.csv"), "w", encoding="cp1252", newline="") as fh:
        fh.write("Carte;Code-barre;Date prêt;Remarque\r\n")
        for p, bc, out in loans:
            fh.write(f"{p};{bc};{out:%d/%m/%y};{rng.choice(['', '', 'prolongé', 'abîmé'])}\r\n")
    try:
        import openpyxl
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Prêts en cours"
        ws.append(["Carte", "Code-barre", "Date prêt", "Remarque"])
        for p, bc, out in loans:
            ws.append([p, int(bc), out, ""])  # Excel stored the barcode as a number: leading zeros gone
        save_xlsx_fixed(wb, os.path.join(D, "donnees", "prets_en_cours.xlsx"))
    except ImportError:
        print("openpyxl missing: xlsx skipped")
    # ---------------- s7 copies added since the export: extra copies, a BD series in volumes, book + CD sets
    r7 = random.Random(a.seed + 7)
    bc7 = [90000000]
    def bc_s7():
        bc7[0] += r7.randint(1, 4)
        return f"{bc7[0]:08d}"
    rows7, t7 = [], {"third_copies": [], "series": None, "sets": []}
    ok = [(i, b, bcs) for i, (b, bcs) in enumerate(books[:1499]) if i not in (411, 902)]
    for i, b, bcs in r7.sample([x for x in ok if len(x[2]) == 2], 3):
        nb = bc_s7(); rows7.append([nb, f"CG68{i + 1:07d}", b["cote"], "3", "", ""]); t7["third_copies"].append({"record": f"CG68{i + 1:07d}", "barcode": nb})
    i, b, bcs = r7.choice([x for x in ok if x[1]["cote"].startswith("BD")])
    vols = {"1": bcs[0]}
    for v in range(2, 13):
        nb = bc_s7(); vols[str(v)] = nb; rows7.append([nb, f"CG68{i + 1:07d}", b["cote"], "1", f"t. {v}", ""])
    t7["series"] = {"record": f"CG68{i + 1:07d}", "title": b["title"], "volumes": vols, "note": "existing barcode(s) = t. 1"}
    for k, (i, b, bcs) in enumerate(r7.sample([x for x in ok if not x[1]["cote"].startswith(("BD", "J"))], 4)):
        nb = bc_s7(); rows7.append([nb, f"CG68{i + 1:07d}", b["cote"], "1", "CD", f"LOT-{k + 1}"])
        rows7.append([bcs[0], f"CG68{i + 1:07d}", b["cote"], "1", "livre", f"LOT-{k + 1}"])
        t7["sets"].append({"record": f"CG68{i + 1:07d}", "book": bcs[0], "cd": nb, "lot": f"LOT-{k + 1}"})
    with open(os.path.join(D, "donnees", "exemplaires_ajoutes.tsv"), "w", encoding="utf-8") as fh:
        fh.write("# exemplaires ajoutés depuis l'export (cahier de Brigitte)\ncode_barre\tnotice\tcote\texemplaire\tvolume\tlot\n")
        fh.write("".join("\t".join(r) + "\n" for r in rows7))
    # ---------------- opening calendar (s8) and its truth
    cal = """# Bibliothèque municipale – jours d'ouverture 2027
ouvert: mercredi 14:00-18:00, samedi 9:30-12:00
fermé: 2027-07-14 au 2027-08-20 (été)
fermé: 2027-01-01, 2027-03-26 (Vendredi saint), 2027-03-29, 2027-05-01, 2027-05-08, 2027-05-06, 2027-05-17, 2027-07-14,
       2027-08-15, 2027-11-01, 2027-11-11, 2027-12-25, 2027-12-26 (Saint-Étienne, Alsace-Moselle)
"""
    with open(os.path.join(D, "calendrier_2027.txt"), "w", encoding="utf-8") as fh:
        fh.write(cal)
    closed = {dt.date(2027, m, d) for m, d in [(1, 1), (3, 26), (3, 29), (5, 1), (5, 8), (5, 6), (5, 17), (7, 14), (8, 15), (11, 1), (11, 11), (12, 25), (12, 26)]}
    def is_open(d):
        return d.weekday() in (2, 5) and d not in closed and not (dt.date(2027, 7, 14) <= d <= dt.date(2027, 8, 20))
    due = []
    d0 = dt.date(2027, 6, 2)
    while d0 <= dt.date(2027, 9, 30):
        if is_open(d0):
            raw = d0 + dt.timedelta(days=21)
            dd = raw
            while not is_open(dd):
                dd += dt.timedelta(days=1)
            due.append({"loan_date": str(d0), "raw_due": str(raw), "due_on_open_day": str(dd)})
        d0 += dt.timedelta(days=1)
    # ---------------- cotes for re-shelving (s6) + truth order
    cotes = sorted({bk["cote"] for bk, _ in books} | {"840.9 FAB", "840.914 GRA", "841 HUG", "R ALB", "R ALBE", "J 398.2 GRI", "BD ALB",
                    "ALS 839.2 STO", "944.38 KLE", "944.383 MEY", "944.3 ROT", "R ZOL", "R ŒHL"})
    rng.shuffle(cotes)
    with open(os.path.join(D, "reetiquetage", "cotes_a_ranger.tsv"), "w", encoding="utf-8") as fh:
        fh.write("cote\n" + "\n".join(cotes) + "\n")
    SEC = {"": 0, "R": 1, "BD": 2, "J": 3, "ALS": 4}
    def key(c):
        parts = c.split()
        sec = parts[0] if parts[0] in SEC and parts[0] else ""
        rest = parts[1:] if sec else parts
        num = rest[0] if rest and rest[0][0].isdigit() else ""
        cut = rest[-1] if rest and not rest[-1][0].isdigit() else ""
        nk = (int(num.split(".")[0]), num.split(".")[1] if "." in num else "") if num else (-1, "")
        ck = unicodedata.normalize("NFD", cut).encode("ascii", "ignore").decode()
        return (SEC[sec], nk, ck.replace("OE", "OE"))
    # ---------------- stocktake scans (s9): 24 shelves, CRLF, from the handheld
    shelf_items = {}
    for bk, bcs in books[:1499]:
        shelf_items.setdefault(bk["cote"].split()[0] if bk["cote"].split()[0] in SEC else "ADU", []).extend((bc, bk["cote"]) for bc in bcs)
    scans, st_truth = [], {"missing": [], "on_shelf_but_on_loan": [], "wrong_section": [], "unknown_barcode": []}
    loaned = set(on_loan)
    seen = set()
    k = 0
    shelf_log = []
    for sec, items in sorted(shelf_items.items()):
        rng.shuffle(items)
        for chunk in range(0, len(items), max(1, len(items) // 5 + 1)):
            k += 1
            lines = []
            for bc, cote in items[chunk: chunk + len(items) // 5 + 1]:
                if bc in loaned and rng.random() < 0.9:
                    continue
                if rng.random() < 0.02:
                    st_truth["missing"].append(bc)
                    continue
                lines.append(bc)
                seen.add(bc)
                if bc in loaned:
                    st_truth["on_shelf_but_on_loan"].append(bc)
            if rng.random() < 0.5 and lines:
                # misplaced item from another section
                other = rng.choice([s for s in shelf_items if s != sec])
                bc, _ = rng.choice(shelf_items[other])
                lines.insert(rng.randrange(len(lines)), bc)
                st_truth["wrong_section"].append({"barcode": bc, "scanned_on": f"rayon_{k:02d}_{sec}", "belongs": other})
            if rng.random() < 0.3:
                ub = f"{rng.randint(90000000, 99999999)}"
                lines.append(ub)
                st_truth["unknown_barcode"].append(ub)
            shelf_log.append({"file": f"rayon_{k:02d}_{sec}.txt", "expected": [bc for bc, _ in items[chunk: chunk + len(items) // 5 + 1]], "lines": list(lines)})
            with open(os.path.join(D, "inventaire_2026", f"rayon_{k:02d}_{sec}.txt"), "w", encoding="ascii", newline="") as fh:
                fh.write("".join(l + "\r\n" for l in lines))
    with open(os.path.join(a.truth, "marc21_records.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(truth_rows[0])); w.writeheader(); w.writerows(truth_rows)
    with open(os.path.join(a.truth, "unimarc_records.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(utruth[0])); w.writeheader(); w.writerows(utruth)
    searches = [("petit prince", ["CG680000001"]), ("misérables", ["CG680000002"]), ("miserables", ["CG680000002"]),
                ("ETRANGER", ["CG680000003"]), (books[0][0]["isbn"], ["CG680000001"]), (books[0][0]["isbn"].replace("-", ""), ["CG680000001"]), (isbn13_from10(books[0][0]["isbn"]), ["CG680000001"]), ("Mörders", ["CG680000015"]), ("Morders", ["CG680000015"])]
    json.dump({"s1_searches_examples": searches, "s2_dup_groups": groups,
               "s2_isbn_checks": {xi: "valid (X check digit), record CG680005999", badi: "invalid check digit (flag, keep searchable), record CG680005998",
                                  "pairs_10_13": [[b["isbn"], isbn13_from10(b["isbn"])] for b, _ in books[:40] if b["isbn"]]},
               "s6_shelf_order": sorted(cotes, key=key), "s6_rules": "sections: adult Dewey, R (romans), BD, J (jeunesse), ALS (dialecte); Dewey numeric then decimal digits as string (840.9 < 840.914 < 841); Cutter letters A-Z ignoring accents, Œ as OE; shorter Cutter first (ALB < ALBE)",
               "s3_cross_half_doubles": cross, "s7_holdings_added": t7, "s8_due_dates": due, "s9_stocktake": st_truth, "loans_on_import": len(loans)},
              open(os.path.join(a.truth, "truth.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    enrich_2026_12(a, D, books=books, fls=fls, truth_rows=truth_rows, dinfo=dinfo, groups=groups, xi=xi, badi=badi,
                   utruth=utruth, udewey=udewey, cross=cross, t7=t7, plines=plines, cotes=cotes, SEC=SEC, cal=cal,
                   closed=closed, shelf_log=shelf_log)
    print("marc21", len(recs), "dups", len(dup_recs), "unimarc", len(urecs), "scan files", k)


if __name__ == "__main__":
    main()
