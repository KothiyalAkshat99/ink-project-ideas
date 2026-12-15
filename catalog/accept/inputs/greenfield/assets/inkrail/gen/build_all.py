#!/usr/bin/env python3
"""Generate every inkrail asset (stdlib only, deterministic). Hand-written 2026-12-14 (next50 carding pass, w3).

Writes samples/ (stand-in bitmap font, Thai word list, layouts, departure feeds, images, Nattapong's notes),
check_inputs/ and truth/inkrail.json, using the reference rules in gen/inkref.py.
The operator, its staff and the sign vendor are fictional; station names are real places.
Usage: python3 -I gen/build_all.py
"""
import hashlib, json, random, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inkref as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
BKK = timezone(timedelta(hours=7))
ASCENT, DESCENT = 23, 9
LINE_H = ASCENT + DESCENT


def put(rel, data, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))


# --------------------------------------------------------------------------------------------------- the font
def glyph_rows(name, w, h):
    if w == 0 or h == 0:
        return []
    d = hashlib.shake_256(name.encode()).digest(h * 4)
    rows = []
    full = (1 << w) - 1
    for y in range(h):
        bits = int.from_bytes(d[y * 4:y * 4 + 4], "big") & full
        edge = 0
        if y in (0, h - 1):
            edge = full
        else:
            edge = (1 << (w - 1)) | 1
        rows.append((bits & (bits >> 1)) | edge)
    return rows


def make_font():
    g = {}

    def add(name, adv, w, h, xoff, yoff):
        g[name] = {"adv": adv, "w": w, "h": h, "xoff": xoff, "yoff": yoff, "rows": glyph_rows(name, w, h)}
    add("uni0020", 7, 0, 0, 0, 0)
    for c in range(0x21, 0x7F):
        ch = chr(c)
        if ch.isupper():
            add(R.gname(c), 12, 10, 16, 1, 0)
        elif ch.islower():
            tall = ch in "bdfhklt"
            desc = ch in "gjpqy"
            add(R.gname(c), 10, 8, 16 if tall else 11, 1, -4 if desc else 0)
            if desc:
                g[R.gname(c)]["h"] = 15
                g[R.gname(c)]["rows"] = glyph_rows(R.gname(c), 8, 15)
        elif ch.isdigit():
            add(R.gname(c), 10, 8, 16, 1, 0)
        elif ch in ".,:;!'|":
            add(R.gname(c), 6, 2, 4 if ch in ".," else 12, 2, 0)
        else:
            add(R.gname(c), 10, 8, 12, 1, 2)
    for c in range(0x0E01, 0x0E2F):
        if c in R.ASCENDER:
            add(R.gname(c), 14, 12, 20, 1, 0)
        elif c in R.DESC_CUT or c in R.DESC_KEEP:
            add(R.gname(c), 14, 12, 19, 1, -5)
            if c in R.DESC_CUT:
                add(R.gname(c, ".short"), 14, 12, 14, 1, 0)
        else:
            add(R.gname(c), 14, 12, 14, 1, 0)
    for c, adv in ((0x0E40, 8), (0x0E41, 14), (0x0E42, 8), (0x0E43, 8), (0x0E44, 8)):
        add(R.gname(c), adv, adv - 2, 20, 1, 0)
    for c, adv in ((0x0E30, 8), (0x0E32, 10), (0x0E45, 8), (0x0E2F, 10), (0x0E46, 12), (0x0E3F, 12)):
        add(R.gname(c), adv, adv - 2, 14, 1, 0)
    add(R.gname(0x0E33), 10, 8, 14, 1, 0)  # never drawn: SARA AM is decomposed
    for c in range(0x0E50, 0x0E5A):
        add(R.gname(c), 12, 10, 14, 1, 0)
    for c in R.ABOVE:
        add(R.gname(c), 0, 8, 4, -11, 15)
        add(R.gname(c, ".left"), 0, 8, 4, -14, 15)
    for c in R.TONE:
        add(R.gname(c), 0, 6, 3, -9, 20)
        add(R.gname(c, ".low"), 0, 6, 3, -9, 15)
        add(R.gname(c, ".left"), 0, 6, 3, -12, 20)
        add(R.gname(c, ".lowleft"), 0, 6, 3, -12, 15)
    for c in R.BELOW:
        add(R.gname(c), 0, 5, 4, -8, -5)
        add(R.gname(c, ".low"), 0, 5, 4, -8, -9)
    add(R.gname(R.DOTTED), 14, 12, 12, 1, 1)
    return g


def bdf(g):
    out = ["STARTFONT 2.1", "FONT -inkrail-test-medium-r-normal--24-240-75-75-p-120-iso10646-1",
           "SIZE 24 75 75", "FONTBOUNDINGBOX 16 32 -14 -9",
           "COMMENT stand-in test font for inkrail: generated, metrics follow the sign vendor's table; glyph shapes are",
           "COMMENT not letters. Variant glyphs (.low .left .lowleft .short) have ENCODING -1.",
           "STARTPROPERTIES 3", f"FONT_ASCENT {ASCENT}", f"FONT_DESCENT {DESCENT}", "DEFAULT_CHAR 9676",
           "ENDPROPERTIES", f"CHARS {len(g)}"]
    for name in sorted(g, key=lambda n: (n.split(".")[0], n)):
        e = g[name]
        enc = int(name[3:7], 16) if "." not in name else -1
        hexw = (e["w"] + 7) // 8
        out += [f"STARTCHAR {name}", f"ENCODING {enc}", f"SWIDTH {e['adv'] * 1000 // 24} 0", f"DWIDTH {e['adv']} 0",
                f"BBX {e['w']} {e['h']} {e['xoff']} {e['yoff']}", "BITMAP"]
        for r in e["rows"]:
            out.append("%0*X" % (hexw * 2, r << (hexw * 8 - e["w"])))
        out.append("ENDCHAR")
    out.append("ENDFONT")
    return "\n".join(out) + "\n"


# ----------------------------------------------------------------------------------------------- the word list
WORDS = """รถไฟ รถ ไฟ ขบวน ขบวนรถ ชานชาลา ล่าช้า ช้า นาที ออก เวลา ปลายทาง ปลาย ทาง สถานี ยกเลิก เปลี่ยน เที่ยว
ด่วน ด่วนพิเศษ พิเศษ ธรรมดา ขอ ขออภัย อภัย ใน ความ ไม่ สะดวก ความไม่สะดวก ผู้ ผู้โดยสาร โดยสาร โดย กรุณา รอ ที่
ขึ้น ลง ถึง จาก ไป มา วันนี้ วัน นี้ พรุ่งนี้ เนื่องจาก เนื่อง ซ่อม บำรุง ซ่อมบำรุง ราง รางรถไฟ ฝน ตก ฝนตก หนัก
น้ำ ท่วม น้ำท่วม เส้นทาง เส้น ให้ บริการ ให้บริการ ตาม ปกติ ตามปกติ ประกาศ ข่าว แจ้ง ทราบ เพื่อ ปลอดภัย
ความปลอดภัย ระวัง ช่อง ว่าง ช่องว่าง ระหว่าง ตั๋ว ซื้อ จำหน่าย จุด บัตร สำรอง ที่นั่ง นั่ง ยืน ห้าม สัมภาระ
กระเป๋า ลืม ของ เจ้าหน้าที่ ติดต่อ สอบถาม ข้อมูล เพิ่มเติม เพิ่ม ได้ ห้อง ห้องน้ำ ทางออก ทางเข้า ลิฟต์ บันได
บันไดเลื่อน เลื่อน ชั้น บน ล่าง สาย ตะวันออก ตะวันตก เหนือ ใต้ และ หรือ กับ แล้ว จะ กำลัง กำลังออก ตรง ตรงเวลา
ประมาณ ชั่วโมง ครึ่ง ก่อน หลัง ระยะ ระยะเวลา เดินทาง การเดินทาง การ ทำ ทำให้ เกิด ขัดข้อง เหตุ เหตุขัดข้อง
ระบบ อาณัติสัญญาณ สัญญาณ ไฟฟ้า ชั่วคราว จนกว่า จน กว่า มี คำสั่ง เพิ่ม ใหม่ เดิม ต่อ ต่อไป รถด่วน รถเร็ว เร็ว
ชลบุรี ศรีราชา พัทยา ฉะเชิงเทรา ลาดกระบัง หัวหมาก ปราจีนบุรี แหลมฉบัง กบินทร์บุรี อรัญประเทศ มักกะสัน
หัวตะเข้ บางพระ สัตหีบ คลองตัน อุรุพงษ์ พญาไท กรุงเทพ บ้าน พลู ตา หลวง ตาก ลม กลม มาก มากกว่า กว่า คน ขับ คนขับ
ตามเวลา จุดจอด จอด ห้ามจอด เปิด ปิด ประตู ประตูรถ ฝั่ง ซ้าย ขวา ด้าน ด้านหน้า หน้า หลัง ตู้ ตู้โดยสาร โบกี้ ท้าย
ท้ายขบวน หัว หัวขบวน ช่วง เข้า ทุก ทุกวัน วันหยุด ราชการ นักขัตฤกษ์ เทศกาล ปีใหม่ สงกรานต์ ลอยกระทง เพิ่มขบวน ขบวนพิเศษ""".split()


# ------------------------------------------------------------------------------------------------------- notes
FONT_NOTE = """The sign font -- what the vendor's Thai positioning table says (N. Srisuwan)

fonts/inkrail_test_24.bdf is a stand-in with exactly the metrics of the real panel font (which we cannot put in the
repo). Glyph shapes are meaningless; positions and advances are what matter. Standard BDF: a glyph's bitmap top-left
is at (pen_x + BBX xoff, baseline - BBX yoff - BBX height); DWIDTH is the advance. Variant glyphs have ENCODING -1 and
are found by name. Line height is FONT_ASCENT + FONT_DESCENT; the first baseline is FONT_ASCENT below the top of the
field. Pixels outside the field's box are not drawn. Text is black on white.

Thai is drawn cluster by cluster: a consonant and the marks that follow it.
  above vowels  U+0E31 U+0E34 U+0E35 U+0E36 U+0E37 U+0E47 U+0E4D
  tone marks    U+0E48 U+0E49 U+0E4A U+0E4B, and THANTHAKHAT U+0E4C counts as one
  below vowels  U+0E38 U+0E39 U+0E3A
Marks have no advance; they are drawn at the pen position after their consonant (their BBX xoff puts them back over
it). Inside a cluster the glyphs go in this order: consonant, below vowels, above vowels, tone marks.
  1. A tone mark on a consonant with no above vowel uses the '.low' glyph (e.g. uni0E48.low).
  2. On the tall consonants U+0E1B U+0E1D U+0E1F U+0E2C every above vowel and tone mark uses '.left'; a low tone
     mark there uses '.lowleft'.
  3. U+0E0D and U+0E10 with a below vowel use their '.short' glyph (descender removed).
  4. U+0E0E and U+0E0F keep their descender; the below vowel uses '.low'.
  5. SARA AM U+0E33 is drawn as NIKHAHIT U+0E4D (an above vowel of the cluster, so rules 1 and 2 see it) and then
     SARA AA U+0E32 with its normal advance, after the cluster's tone marks.
  6. A mark with no consonant before it is drawn on a dotted circle U+25CC.
Everything else (Latin, digits, leading and following vowels, Thai digits) is drawn as is with its advance.

To check us against the vendor's table I want a glyph dump for any string: one line, the glyphs in drawing order as
<glyph name>@<pen x>, separated by single spaces (pen x starts at 0), e.g. uni0E01@0 uni0E48.low@14 uni0E32@14.
"""

LAYOUT_V1 = """Layout files, version 1 (N. Srisuwan). One item per line, '#' comments.

  panel <name> <mono|tricolour> <width> <height>
  font <path to a BDF file>
  flip <seconds>                 (optional, see the board note)
  field <id> x=<px> y=<px> w=<px> h=<px> align=<left|right|center> lines=<n> [color=<black|red>] text=<template>
  image <id> x=<px> y=<px> w=<px> h=<px> src=<path to PGM or PPM>

text= runs to the end of the line. Templates hold literal text and placeholders in braces (see the board note).
A field with lines=1 never wraps. Coordinates are panel pixels from the top-left corner.
"""

BOARD_NOTE = """The departure board (N. Srisuwan, after the meeting with the operations desk)

Feed files (feeds/*.feed), one departure per line, '|' separated, '#' comments:
  train|destination in Thai|destination in English|scheduled departure UTC (ISO 8601, Z)|platform|delay minutes|status
  status is ON_TIME, DELAYED or CANCELLED. Lines starting NOTICE| carry a notice: NOTICE|Thai text|English text

The board shows the departures whose expected time (scheduled + delay) is not before the current minute, soonest
first (ties: train number), cancelled ones until their scheduled time. Everything on the signs is Bangkok time
(UTC+7). Placeholders:
  {clock}           HH:MM
  {date}            the date in the current language (see flip):
                    Thai: วัน<weekday>ที่ <day> <month> <Buddhist Era year>, e.g. วันจันทร์ที่ 15 ธันวาคม 2568
                    English: Mon 15 Dec 2025
  {date_th} {date_en}  always that language
  {rowN.train}      train number, N = 1, 2, ... in board order
  {rowN.time}       scheduled time HH:MM
  {rowN.dest} {rowN.status} {rowN.countdown}  in the current language; also _th and _en forms
                    status: ตรงเวลา / On time, ล่าช้า <d> นาที / Delayed <d> min, ยกเลิก / Cancelled
                    countdown: minutes to the expected time, rounded down: อีก <n> นาที / in <n> min, and
                    กำลังออก / departing when under a minute; empty for cancelled trains
  {notice}          the first notice in the current language
An empty row (fewer departures than rows) renders as nothing.

For checking a board without looking at pixels: a dump of every field's text as it would be drawn, one line per
drawn line, '<field id>: <text>' (a field with nothing to draw prints nothing).

Like the old LED signs, the platform panels alternate Thai and English: with 'flip 20' in the layout the language is
Thai when floor(seconds since 1970 / 20) is even, English when it is odd. Without flip it is Thai.
"""

LINES_NOTE = """Thai line breaking -- what Khun Ploy (our Thai editor) and I agreed (N. Srisuwan)

Thai has no spaces between words, so long notices and station names need word breaks from a dictionary
(dict/thai_words.txt, one word per line, ours to edit). A Thai run is split into words like this:
  - choose the split with the fewest characters not covered by dictionary words, then the fewest words;
  - if two splits tie, prefer the one whose first word is longer at the first place they differ;
  - a word may not end right before a mark (above, below, tone, SARA AM) or a following vowel (U+0E30 U+0E32
    U+0E33 U+0E45), and may not end with a leading vowel (U+0E40-U+0E44);
  - characters no word covers stay together as one piece (a consonant always keeps its marks).
Spaces separate pieces too; Latin text breaks only at spaces; a change between Thai and other text is a break point.

Lines are filled greedily: put pieces on the line while the drawn width (sum of advances) fits the field width;
a space between two pieces on a line is kept, a space at a break is dropped. A piece wider than the field on its own
is cut between clusters. If the text needs more lines than the field has, the last line that fits ends with "..."
(drop whole pieces from its end until it fits; if one piece is left, drop clusters).

Khun Ploy wants two small tools to check the dictionary: one prints the pieces of a text joined by '|' (spaces left
out), the other prints the lines for a given width and number of lines, one per output line.
"""

IMAGE_NOTE = """Images on the panels (N. Srisuwan)

The vendor's converter is what the operator's acceptance test compares against, byte for byte, so our dithering must
match it exactly:
  mono: 8-bit grey (PGM). Floyd-Steinberg, every row left to right, threshold: value >= 128 becomes white (255),
        else black (0); error = value - new value, plain integers; give 7/16 to the right, 3/16 below-left, 5/16 below,
        1/16 below-right, each share computed on its own as error * k / 16 truncated toward zero; no clamping of the
        accumulated values.
  tricolour: from colour (PPM). A pixel with R >= 160, G < 96 and B < 96 is red. Every other pixel takes the grey
        value (299 R + 587 G + 114 B) / 1000 (integer division) and is dithered as mono, except that no error is
        given to red pixels (that share is dropped).
"""

REFRESH_NOTE = """Partial refresh on the mono platform panels (N. Srisuwan, from the vendor datasheet)

The mono panels can refresh windows instead of the whole screen. A window's x and width must be multiples of 8
(the controller works in bytes). Each update produces a refresh plan for the driver, one line per action:
  full                      refresh the whole panel from the new frame
  window <x> <y> <w> <h>    copy that rectangle of the new frame to the panel
An empty plan means nothing changed. The panel after the plan must be exactly the new frame.

Cost model from the datasheet, in pixel-frames (what the waveform does to each pixel, times the frames it takes):
  mono full refresh       48 x width x height
  mono window             12 x w x h + 2000 (command overhead per window)
  tricolour full refresh  96 x width x height (tri-colour panels have no partial refresh)
"""

GHOST_NOTE = """Ghosting and the minute tick (N. Srisuwan, after the field visit to Chachoengsao)

Field finding: after ten or more partial refreshes in a row the mono panels show ghosts of old text. The vendor rule:
after 8 partial updates in a row a full refresh is due; never more than 12 in a row. A full refresh blanks the
screen for over a second, so it must not happen while a train is about to leave: a minute is busy if any departure
on the board is expected within the next 3 minutes (expected time - now of 0, 1 or 2 whole minutes).

The panels update once a minute on the minute. Budget from operations: an update that only changes the clock and the
countdowns must cost no more than drawing each changed field's box (byte-aligned) as its own window.

For testing I want a simulate mode: given a layout, a feed, a start time and a number of minutes, write the frame and
the refresh plan of every minute (frame_000 is the starting full refresh, then frame_001 + plan_001, ...).
"""

FIELD_REPORT = """Field report from the Chachoengsao and Si Racha stations (N. Srisuwan, 9 Jan 2569)

Photos of the signs from station staff and the notices the operations desk sent that week (feeds/notices_jan.feed):
  1. Some notices are typed on old keyboards: SARA AM comes as NIKHAHIT + SARA AA (U+0E4D U+0E32). The sign shows a
     floating circle and the word is not found in the dictionary, so the line breaks in the wrong place. Treat the
     pair as SARA AM.
  2. Copy-paste from a chat app put a tone mark at the very start of a notice. It must show on a dotted circle, not
     crash the renderer or land on the previous field.
  3. A doubled tone mark (the same mark typed twice) draws two marks on top of each other. Keep one.
"""

FLIP_NOTE = """Language flip -- decision (N. Srisuwan, operations meeting 3 Feb 2569)

The minute-tick figures show the flipping platform layouts redraw nearly the whole panel every minute, and the
ghosting rule then forces extra full refreshes. Passengers also said they miss the English half the time. From now on
platform panels are bilingual (Thai line + English line, platform_bilingual.layout). Flip goes: a layout that still
has a flip line loads with a warning and shows Thai; {date} {rowN.dest} {rowN.status} {rowN.countdown} {notice} mean
Thai.
"""

LAYOUT_V2_NOTE = """Layout files, version 2 (N. Srisuwan). We now have 140 layouts for 31 stations and three panel sizes, and
most of them are the same rows copied by hand.

  inkrail-layout 2                       (first line, required)
  panel id=<name> kind=<mono|tricolour|grey4> size=<w>x<h>
  font <path>
  row id=<name> h=<px>                   starts a row template; the following text/image lines up to 'end' are
                                         relative to the row's top-left and may use {n} for the row number
  end
  repeat row=<name> count=<n> x=<px> y=<px> step=<px>   places rows n = 1..count at (x, y + (n-1)*step)
  text id=<id> box=<x>,<y>,<w>,<h> align=<left|right|center> lines=<n> [color=<black|red>] text=<template>
  image id=<id> box=<x>,<y>,<w>,<h> src=<path>

Version 1 files must keep loading and render exactly as before; `migrate` turns a v1 file into v2 (a flip line is
dropped with a note). A file that says a version we do not know is refused with a message naming the version.
"""

GREY_NOTE = """The new 7.5-inch 4-grey platform panel (N. Srisuwan)

Kind grey4: four levels, white 255, light grey 170, dark grey 85, black 0. Text stays black. Images are dithered like
mono but to the nearest of the four levels (new = ((v' * 3 + 127) / 255) * 85 with v' = v clamped to 0..255 and
integer division; error = v - new with the unclamped v). Partial refresh works in windows whose x and width are
multiples of 4. Cost: full 64 x width x height, window 16 x w x h + 2000.
"""


# -------------------------------------------------------------------------------------------------- board model
TH_DAYS = ["จันทร์", "อังคาร", "พุธ", "พฤหัสบดี", "ศุกร์", "เสาร์", "อาทิตย์"]
TH_MONTHS = ["มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน", "กรกฎาคม", "สิงหาคม", "กันยายน",
             "ตุลาคม", "พฤศจิกายน", "ธันวาคม"]
EN_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
EN_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

DESTS = [("ฉะเชิงเทรา", "Chachoengsao"), ("ศรีราชา", "Si Racha"), ("พัทยา", "Pattaya"), ("ลาดกระบัง", "Lat Krabang"),
         ("ปราจีนบุรี", "Prachin Buri"), ("แหลมฉบัง", "Laem Chabang"), ("กบินทร์บุรี", "Kabin Buri"),
         ("อรัญประเทศ", "Aranyaprathet"), ("สัตหีบ", "Sattahip"), ("บ้านพลูตาหลวง", "Ban Phlu Ta Luang"),
         ("หัวตะเข้", "Hua Takhe"), ("ชลบุรี", "Chon Buri")]


def feed_rows(start_utc, n, seed):
    r = random.Random(seed)
    rows, t = [], start_utc
    for i in range(n):
        t += timedelta(minutes=r.choice([4, 5, 6, 7, 8]))
        th, en = r.choice(DESTS)
        st = r.choices(["ON_TIME", "DELAYED", "CANCELLED"], [7, 3, 1])[0]
        d = r.choice([2, 5, 10, 15]) if st == "DELAYED" else 0
        rows.append({"train": str(r.randint(100, 399)) if i % 3 else str(r.randint(1, 99)), "th": th, "en": en,
                     "sched": t, "plat": "2", "delay": d, "status": st})
    return rows


def feed_text(rows, notice=None):
    out = ["# departures, platform 2 -- generated test feed"]
    for x in rows:
        out.append(f"{x['train']}|{x['th']}|{x['en']}|{x['sched']:%Y-%m-%dT%H:%M:%SZ}|{x['plat']}|{x['delay']}|{x['status']}")
    if notice:
        out.append("NOTICE|" + notice[0] + "|" + notice[1])
    return "\n".join(out) + "\n"


NOTICE = ("ขอให้ผู้โดยสารระวังช่องว่างระหว่างขบวนรถกับชานชาลา", "Please mind the gap between the train and the platform")


def board(rows, now, lang, notice=NOTICE):
    """The values of the placeholders at a moment (now: aware UTC datetime)."""
    loc = now.astimezone(BKK)
    nm = now.replace(second=0)
    vis = []
    for x in rows:
        exp = x["sched"] + timedelta(minutes=x["delay"])
        if x["status"] == "CANCELLED":
            if x["sched"] >= nm:
                vis.append((x["sched"], x))
        elif exp >= nm:
            vis.append((exp, x))
    vis.sort(key=lambda p: (p[0], int(p[1]["train"])))
    v = {"clock": f"{loc:%H:%M}",
         "date_th": f"วัน{TH_DAYS[loc.weekday()]}ที่ {loc.day} {TH_MONTHS[loc.month - 1]} {loc.year + 543}",
         "date_en": f"{EN_DAYS[loc.weekday()]} {loc.day} {EN_MONTHS[loc.month - 1]} {loc.year}"}
    for i, (exp, x) in enumerate(vis, 1):
        mins = int((exp - now).total_seconds() // 60)
        v[f"row{i}.train"] = x["train"]
        v[f"row{i}.time"] = f"{x['sched'].astimezone(BKK):%H:%M}"
        v[f"row{i}.dest_th"], v[f"row{i}.dest_en"] = x["th"], x["en"]
        if x["status"] == "ON_TIME":
            s = ("ตรงเวลา", "On time")
        elif x["status"] == "DELAYED":
            s = (f"ล่าช้า {x['delay']} นาที", f"Delayed {x['delay']} min")
        else:
            s = ("ยกเลิก", "Cancelled")
        v[f"row{i}.status_th"], v[f"row{i}.status_en"] = s
        if x["status"] == "CANCELLED":
            c = ("", "")
        elif mins >= 1:
            c = (f"อีก {mins} นาที", f"in {mins} min")
        else:
            c = ("กำลังออก", "departing")
        v[f"row{i}.countdown_th"], v[f"row{i}.countdown_en"] = c
    v["notice_th"], v["notice_en"] = notice
    v["_visible"] = [(x["train"], int((e - now).total_seconds() // 60)) for e, x in vis]
    v["_lang"] = lang
    return v


def bilingual_fields(nrows=4):
    f = [("date_th", 8, 4, 520, 32, "left", "{date_th}"), ("clock", 640, 4, 152, 32, "right", "{clock}")]
    for n in range(1, nrows + 1):
        y = 48 + (n - 1) * 100
        f += [(f"r{n}_train", 8, y, 72, 32, "left", f"{{row{n}.train}}"),
              (f"r{n}_dest_th", 88, y, 448, 32, "left", f"{{row{n}.dest_th}}"),
              (f"r{n}_time", 544, y, 96, 32, "left", f"{{row{n}.time}}"),
              (f"r{n}_status", 648, y, 144, 32, "right", f"{{row{n}.status_th}}"),
              (f"r{n}_dest_en", 88, y + 34, 448, 32, "left", f"{{row{n}.dest_en}}"),
              (f"r{n}_cd", 544, y + 34, 248, 32, "right", f"{{row{n}.countdown_th}}")]
    f.append(("notice", 8, 448, 784, 32, "left", "{notice}"))
    return f


def fill(tpl, v):
    out = tpl
    for k, val in v.items():
        if not k.startswith("_"):
            out = out.replace("{" + k + "}", val)
    import re
    return re.sub(r"\{[^}]*\}", "", out)


def layout_v1(name, kind, W, H, fields, flip=None, extra=()):
    out = ["# inkrail layout v1", f"panel {name} {kind} {W} {H}", "font fonts/inkrail_test_24.bdf"]
    if flip:
        out.append(f"flip {flip}")
    for (fid, x, y, w, h, al, tpl, *rest) in fields:
        lines = rest[0] if rest else 1
        color = f" color={rest[1]}" if len(rest) > 1 else ""
        out.append(f"field {fid} x={x} y={y} w={w} h={h} align={al} lines={lines}{color} text={tpl}")
    out += list(extra)
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------------------------------------ images
def route_map(w=320, h=200):
    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            v = 40 + (x * 180) // w + ((y * 30) // h)
            if (x - 160) ** 2 + (y - 100) ** 2 < 40 ** 2:
                v = 230
            if abs(y - (60 + x // 4)) < 3:
                v = 10
            if 250 < x < 300 and 20 < y < 60:
                v = 128
            row.append(max(0, min(255, v)))
        rows.append(row)
    return rows


def logo(w=160, h=80):
    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            if (x - 40) ** 2 + (y - 40) ** 2 < 30 ** 2:
                row.append((200, 30, 40))
            elif 80 < x < 150 and 25 < y < 55:
                g = 60 + (x - 80) * 2
                row.append((g, g, g))
            else:
                row.append((235, 235, 230))
        rows.append(row)
    return rows


def pgm(rows):
    h, w = len(rows), len(rows[0])
    return f"P5\n{w} {h}\n255\n".encode() + bytes(v for r in rows for v in r)


def ppm(rows):
    h, w = len(rows), len(rows[0])
    return f"P6\n{w} {h}\n255\n".encode() + bytes(c for r in rows for p in r for c in p)


def grey4_dither(w, h, gray):
    v = [list(r) for r in gray]
    out = [[0] * w for _ in range(h)]

    def tdiv(a, b):
        q = abs(a) // b
        return q if a >= 0 else -q
    for y in range(h):
        for x in range(w):
            old = v[y][x]
            q = max(0, min(255, old))
            new = ((q * 3 + 127) // 255) * 85
            out[y][x] = 3 - new // 85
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


# --------------------------------------------------------------------------------------------------------- main
def main():
    truth = {}
    font = make_font()
    put("fonts/inkrail_test_24.bdf", bdf(font))
    put("dict/thai_words.txt", "\n".join(sorted(set(WORDS))) + "\n")
    words = set(WORDS)
    maxlen = max(len(w) for w in words)
    for name, text in (("font_and_thai.txt", FONT_NOTE), ("layout_v1.txt", LAYOUT_V1), ("board.txt", BOARD_NOTE),
                       ("thai_lines.txt", LINES_NOTE), ("images.txt", IMAGE_NOTE), ("partial_refresh.txt", REFRESH_NOTE),
                       ("ghosting_and_minute_tick.txt", GHOST_NOTE), ("field_report_jan.txt", FIELD_REPORT),
                       ("language_flip_decision.txt", FLIP_NOTE), ("layout_v2.txt", LAYOUT_V2_NOTE),
                       ("grey4_panel.txt", GREY_NOTE)):
        put("notes/" + name, text)

    # s1: a halt sign (static text) -- exact frame + glyph dumps
    halt = [("name_th", 8, 8, 384, 36, "center", "สถานีบ้านโป่ง"), ("name_en", 8, 48, 384, 32, "center", "Ban Pong"),
            ("plat", 8, 84, 384, 32, "center", "ชานชาลา 1 Platform 1")]
    put("layouts/halt_banpong.layout", layout_v1("halt", "mono", 400, 120, halt))
    fb = [[0] * 400 for _ in range(120)]
    for (fid, x, y, w, h, al, tpl) in halt:
        R.render_text(fb, font, ASCENT, LINE_H, x, y, w, h, [tpl], al)
    truth["halt_frame_sha256"] = R.canon_sha(fb)
    truth["halt_black_pixels"] = sum(map(sum, fb))
    gl = {}
    for s in ("สถานีบ้านโป่ง", "ป้ายรถไฟ", "น้ำท่วม", "ปั้น", "ญุ", "ฎุ", "ที่นั่ง", "ฟื้น", "ป่ำ", "กรุงเทพ"):
        g, wdt = R.shape(s, font)
        gl[s] = {"glyphs": " ".join(f"{n}@{x}" for n, x in g), "width": wdt}
    truth["glyphs"] = gl

    # s2: feed + flip layout
    start = datetime(2025, 12, 15, 0, 25, tzinfo=timezone.utc)
    rows = feed_rows(start, 22, 4)
    put("feeds/platform2_morning.feed", feed_text(rows, NOTICE))
    mono_fields = [("date", 8, 4, 520, 32, "left", "{date}"), ("clock", 640, 4, 152, 32, "right", "{clock}")]
    for n in range(1, 6):
        y = 48 + (n - 1) * 68
        mono_fields += [(f"r{n}_train", 8, y, 72, 32, "left", f"{{row{n}.train}}"),
                        (f"r{n}_dest", 88, y, 400, 32, "left", f"{{row{n}.dest}}"),
                        (f"r{n}_time", 496, y, 88, 32, "left", f"{{row{n}.time}}"),
                        (f"r{n}_status", 592, y, 200, 32, "right", f"{{row{n}.status}}"),
                        (f"r{n}_cd", 592, y + 34, 200, 32, "right", f"{{row{n}.countdown}}")]
    mono_fields.append(("notice", 8, 392, 784, 84, "left", "{notice}", 2))
    put("layouts/platform2_mono.layout", layout_v1("platform2", "mono", 800, 480, mono_fields, flip=20))
    tri = [f if not f[0].endswith("_status") else (*f, 1, "red") for f in mono_fields]
    put("layouts/concourse_tri.layout", layout_v1("concourse", "tricolour", 800, 480, tri,
                                                  extra=["image logo x=8 y=392 w=160 h=80 src=images/operator_logo.ppm"]))
    nows = {"th_slot": datetime(2025, 12, 15, 0, 30, 0, tzinfo=timezone.utc),     # 1765758600 / 20 even
            "en_slot": datetime(2025, 12, 15, 0, 30, 20, tzinfo=timezone.utc),
            "newyear": datetime(2025, 12, 31, 17, 5, 0, tzinfo=timezone.utc)}
    b2 = {}
    for k, now in nows.items():
        slot = int(now.timestamp()) // 20
        lang = "th" if slot % 2 == 0 else "en"
        v = board(rows, now.replace(second=0) if k != "en_slot" else now, lang)
        b2[k] = {"now": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "lang": lang, "clock": v["clock"],
                 "date": v["date_" + lang], "date_th": v["date_th"], "date_en": v["date_en"],
                 "rows": [{f: v.get(f"row{i}.{f}") for f in ("train", "time", "dest_" + lang, "status_" + lang,
                                                              "countdown_" + lang)} for i in range(1, 6)]}
    truth["board_s2"] = b2

    # s3: segmentation and lines
    notices = [
        ("ขอให้ผู้โดยสารระวังช่องว่างระหว่างขบวนรถกับชานชาลา", 300, 3),
        ("ขบวนรถด่วนพิเศษล่าช้าประมาณ 15 นาทีเนื่องจากเหตุขัดข้องของระบบอาณัติสัญญาณ", 360, 3),
        ("ประกาศ ปิดให้บริการห้องน้ำชั้นบนชั่วคราวเพื่อซ่อมบำรุง", 250, 4),
        ("สถานีบ้านทับช้างเปิดให้บริการวันนี้", 200, 2),
        ("ตากลมที่ชานชาลา", 140, 2),
        ("เพิ่มขบวนพิเศษช่วงเทศกาลปีใหม่ทุกวัน", 180, 2),
        ("Platform 2 closed for maintenance until 10:00 ชานชาลา 2 ปิดซ่อมบำรุงจนถึง 10:00", 260, 3),
        ("ขออภัยในความไม่สะดวกเนื่องจากฝนตกหนักทำให้น้ำท่วมรางรถไฟระหว่างสถานีหัวหมากและสถานีลาดกระบัง", 300, 2),
        ("กรุณาติดต่อเจ้าหน้าที่ที่จุดจำหน่ายตั๋ว", 120, 3),
        ("อรัญประเทศ", 60, 2),
        ("ขบวนพิเศษมากรุงเทพทุกวันหยุดราชการ", 220, 2),
    ]
    put("notices/notices_dec.txt", "\n".join(n for n, _, _ in notices) + "\n")
    seg, lines = {}, []
    for text, w, n in notices:
        seg[text] = "|".join(t for t in R.tokens(R.normalise(text), words, maxlen) if t != " ")
        lines.append({"text": text, "width": w, "lines": n, "out": R.break_lines(text, words, maxlen, font, w, n)})
    truth["segments"] = seg
    truth["lines"] = lines
    # greedy longest-match disagreements (evidence the DP matters)
    def greedy(run):
        i, out = 0, []
        while i < len(run):
            for j in range(min(len(run), i + maxlen), i, -1):
                if run[i:j] in words:
                    out.append(run[i:j]); i = j; break
            else:
                out.append(run[i]); i += 1
        return "|".join(out)
    truth["greedy_differs"] = [t for t in seg if " " not in t and greedy(R.normalise(t)) != seg[t]]

    # s4: images
    rm = route_map()
    put("images/route_map.pgm", pgm(rm))
    lg = logo()
    put("images/operator_logo.ppm", ppm(lg))
    truth["dither"] = {"route_map_mono": R.canon_sha(R.fs_dither(320, 200, rm)),
                       "logo_tricolour": R.canon_sha(R.tri_dither(160, 80, lg)),
                       "route_map_grey4": R.canon_sha(grey4_dither(320, 200, rm))}
    lg_red = sum(1 for r in R.tri_dither(160, 80, lg) for c in r if c == 2)
    truth["dither"]["logo_red_pixels"] = lg_red

    # s5: partial refresh scenarios on platform2_mono (Thai slot; minute steps keep the language when seconds = 0
    # and the minute is even -- the scenarios pick moments in the same language slot)
    def changed_fields(fields, v0, v1):
        ch = []
        for f in fields:
            fid, x, y, w, h, al, tpl = f[:7]
            if fill(tpl, v0) != fill(tpl, v1):
                ch.append(R.align8(x, y, w, h))
        return ch
    def lang_fields(fields, lang):
        out = []
        for f in fields:
            tpl = f[6]
            for k in ("date", "dest", "status", "countdown", "notice"):
                tpl = tpl.replace("." + k + "}", "." + k + "_" + lang + "}") if "." + k + "}" in tpl else tpl
            tpl = tpl.replace("{date}", "{date_" + lang + "}").replace("{notice}", "{notice_" + lang + "}")
            out.append((f[0], *f[1:6], tpl))
        return out
    sc = {}
    for key, (a, b) in {"one_minute": (datetime(2025, 12, 15, 0, 31, 0, tzinfo=timezone.utc),
                                       datetime(2025, 12, 15, 0, 33, 0, tzinfo=timezone.utc)),
                        "same_slot": (datetime(2025, 12, 15, 0, 34, 0, tzinfo=timezone.utc),
                                      datetime(2025, 12, 15, 0, 34, 10, tzinfo=timezone.utc))}.items():
        la = "th" if (int(a.timestamp()) // 20) % 2 == 0 else "en"
        lb = "th" if (int(b.timestamp()) // 20) % 2 == 0 else "en"
        va, vb = board(rows, a, la), board(rows, b, lb)
        fa, fb_ = lang_fields(mono_fields, la), lang_fields(mono_fields, lb)
        boxes = []
        for f0, f1 in zip(fa, fb_):
            if fill(f0[6], va) != fill(f1[6], vb):
                boxes.append(R.align8(*f0[1:5]))
        sc[key] = {"from": a.strftime("%Y-%m-%dT%H:%M:%SZ"), "to": b.strftime("%Y-%m-%dT%H:%M:%SZ"), "lang": [la, lb],
                   "changed_boxes": boxes, "budget": R.cost_windows(boxes),
                   "full_cost": R.cost_full("mono", 800, 480)}
    truth["refresh_s5"] = sc

    # s7: bilingual layout, minute tick
    bil = bilingual_fields()
    put("layouts/platform2_bilingual.layout", layout_v1("platform2", "mono", 800, 480, bil))
    t0 = datetime(2025, 12, 15, 0, 30, tzinfo=timezone.utc)
    ticks = []
    prev = None
    for m in range(0, 61):
        now = t0 + timedelta(minutes=m)
        v = board(rows, now, "th")
        busy = any(0 <= mins <= 2 for _, mins in v["_visible"])
        rec = {"minute": m, "local": f"{now.astimezone(BKK):%H:%M}", "busy": busy}
        if prev is not None:
            boxes = changed_fields(bil, prev, v)
            same_rows = prev["_visible"] and [t for t, _ in prev["_visible"][:4]] == [t for t, _ in v["_visible"][:4]]
            rec["changed_boxes"] = len(boxes)
            rec["budget"] = R.cost_windows(boxes)
            rec["countdown_only"] = bool(same_rows)
        ticks.append(rec)
        prev = v
    truth["tick_s7"] = {"start": t0.strftime("%Y-%m-%dT%H:%M:%SZ"), "minutes": 60,
                        "busy_minutes": [t["minute"] for t in ticks if t["busy"]],
                        "quiet_minutes": [t["minute"] for t in ticks if not t["busy"]],
                        "countdown_only": {str(t["minute"]): t["budget"] for t in ticks[1:] if t["countdown_only"]},
                        "union_bbox_cost_example": R.cost_windows([R.align8(544, 4, 248, 48 + 300 + 34 + 32 - 4)])}
    # longest busy run (a feasible schedule needs quiet minutes often enough)
    run = best = 0
    for t in ticks:
        run = run + 1 if t["busy"] else 0
        best = max(best, run)
    truth["tick_s7"]["longest_busy_run"] = best
    # s10: grey4 budget for one countdown-only minute (32 -> 33) on the bilingual fields
    va, vb = board(rows, t0 + timedelta(minutes=32), "th"), board(rows, t0 + timedelta(minutes=33), "th")
    g4 = []
    for f in bil:
        if fill(f[6], va) != fill(f[6], vb):
            x, y, w, h = f[1:5]
            x0 = x - x % 4
            x1 = x + w + (-(x + w)) % 4
            g4.append((x0, y, x1 - x0, h))
    truth["grey4_s10"] = {"from": (t0 + timedelta(minutes=32)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                          "to": (t0 + timedelta(minutes=33)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                          "boxes": g4, "budget": sum(16 * w * h + 2000 for (_, _, w, h) in g4),
                          "full_cost": 64 * 800 * 480}

    # s6: field report notices
    fr = [("ขอให้ผู้โดยสารรอที่ชานชาลา ๒ ขบวนรถจะเข้าในอีกประมาณ ๑๐ นาที", None),
          ("น้ําท่วมรางรถไฟระหว่างสถานีหัวหมากและสถานีลาดกระบัง", None),
          ("่ขบวนรถเร็วล่าช้า", None),
          ("ขบวนรถออกตรงเวลาแล้้ว", None),
          ("กรุณาซื้อตั๋วที่จุดจําหน่ายตั๋วก่อนขึ้นรถ", None)]
    put("feeds/notices_jan.feed", "# notices sent by the operations desk, week of 5 Jan 2569\n" +
        "\n".join("NOTICE|" + t + "|" for t, _ in fr) + "\n")
    f6 = []
    for t, _ in fr:
        g, wdt = R.shape(t, font)
        f6.append({"text": t, "glyphs": " ".join(f"{n}@{x}" for n, x in g), "width": wdt,
                   "segments": "|".join(x for x in R.tokens(R.normalise(t), words, maxlen) if x != " "),
                   "lines_300x3": R.break_lines(t, words, maxlen, font, 300, 3)})
    truth["field_report_s6"] = f6

    # s9: a v3 layout from a colleague's branch
    put("layouts/from_branch/platform5_v3.layout", "inkrail-layout 3\npanel id=platform5 kind=mono size=800x480\n"
        "font fonts/inkrail_test_24.bdf\nstyle id=big font-size=2\n")
    # s10: grey4 layout
    put("layouts/platform7_grey4.layout", layout_v1("platform7", "grey4", 800, 480, bil,
                                                     extra=["image map x=600 y=448 w=192 h=32 src=images/route_map.pgm"]).replace(
        "# inkrail layout v1", "# inkrail layout v1 (new 4-grey panel, platform 7)"))
    # hunt: a layout pointing outside the project, a giant field, a font with a broken glyph
    put("bad_layout.layout", "# inkrail layout v1\npanel x mono 800 480\nfont ../../../etc/passwd\n"
        "field a x=0 y=0 w=99999999 h=99999999 align=left lines=999999 text=xx\n", base=C)

    T.mkdir(parents=True, exist_ok=True)
    (T / "inkrail.json").write_text(json.dumps(truth, indent=1, ensure_ascii=False) + "\n")
    print("glyphs", len(font), "words", len(words), "greedy_differs", len(truth["greedy_differs"]),
          "busy", len(truth["tick_s7"]["busy_minutes"]), "countdown_only", len(truth["tick_s7"]["countdown_only"]),
          "longest_busy_run", best)


if __name__ == "__main__":
    main()
