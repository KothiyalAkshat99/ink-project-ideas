#!/usr/bin/env python3
"""Enrichment 2026-12-07: new fixtures + truth for the (new) and stretch checks of the enriched labelforge plan.
Additive only: never rewrites a file written by labelgen.py; reads the generated samples back where truth depends
on them, so truth is computed from the written bytes. Own randomness: random.Random(48062).

Usage (after gen/labelgen.py):  python3 -I gen/enrich.py --out samples --truth truth
Stdlib only (gen/dm200.py is the own ECC200 reference encoder/decoder).
"""
import argparse, csv, datetime as dt, io, json, os, random, sys
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dm200  # noqa: E402

GS = "\x1d"


def gs1_check(digits):
    s = sum(int(ch) * (3 if i % 2 == 0 else 1) for i, ch in enumerate(reversed(digits)))
    return str((10 - s % 10) % 10)


def wtext(path, text, enc="utf-8"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding=enc, newline="") as fh:
        fh.write(text)


def dmm(x, q="0.001"):
    return str(Decimal(x).quantize(Decimal(q), rounding=ROUND_HALF_UP))


def frac_round(fr, nd=3):
    """Fraction -> decimal string rounded half-up to nd places."""
    q = Decimal(fr.numerator) / Decimal(fr.denominator)
    return str(q.quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))


def round_half_up_int(fr):
    return int((Fraction(fr) + Fraction(1, 2)) // 1)


# ------------------------------------------------------------------ EAN / UPC tables (independent copy)
L = ["0001101", "0011001", "0010011", "0111101", "0100011", "0110001", "0101111", "0111011", "0110111", "0001011"]
G = ["0100111", "0110011", "0011011", "0100001", "0011101", "0111001", "0000101", "0010001", "0001001", "0010111"]
R = ["1110010", "1100110", "1101100", "1000010", "1011100", "1001110", "1010000", "1000100", "1001000", "1110100"]
PAR13 = ["LLLLLL", "LLGLGG", "LLGGLG", "LLGGGL", "LGLLGG", "LGGLLG", "LGGGLL", "LGLGLG", "LGLGGL", "LGGLGL"]
UPCE_NS0 = ["EEEOOO", "EEOEOO", "EEOOEO", "EEOOOE", "EOEEOO", "EOOEEO", "EOOOEE", "EOEOEO", "EOEOOE", "EOOEOE"]


def ean13_modules(c):
    p = PAR13[int(c[0])]
    return "101" + "".join((L if p[i] == "L" else G)[int(d)] for i, d in enumerate(c[1:7])) + "01010" + \
        "".join(R[int(d)] for d in c[7:]) + "101"


def upce_compress(a):
    """UPC-A (12 digits, NS 0/1) -> UPC-E (8 digits) or None if not zero-suppressible."""
    ns, mfr, prod, chk = a[0], a[1:6], a[6:11], a[11]
    if ns not in "01":
        return None
    if mfr[2:] in ("000", "100", "200") and prod[:2] == "00":
        e = mfr[:2] + prod[2:] + mfr[2]
    elif mfr[3:] == "00" and prod[:3] == "000":
        e = mfr[:3] + prod[3:] + "3"
    elif mfr[4] == "0" and prod[:4] == "0000":
        e = mfr[:4] + prod[4] + "4"
    elif prod[:4] == "0000" and prod[4] in "56789":
        e = mfr + prod[4]
    else:
        return None
    return ns + e + chk


def upce_expand(e8):
    ns, x, chk = e8[0], e8[1:7], e8[7]
    k = x[5]
    if k in "012":
        body = x[:2] + k + "0000" + x[2:5]
    elif k == "3":
        body = x[:3] + "00000" + x[3:5]
    elif k == "4":
        body = x[:4] + "00000" + x[4]
    else:
        body = x[:5] + "0000" + k
    return ns + body + chk


def upce_modules(e8):
    pat = UPCE_NS0[int(e8[7])]
    if e8[0] == "1":
        pat = "".join("O" if c == "E" else "E" for c in pat)
    return "101" + "".join((G if pat[i] == "E" else L)[int(d)] for i, d in enumerate(e8[1:7])) + "010101"


# ------------------------------------------------------------------ Code 39 / ITF
C39_CHARS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ-. $/+%"
BARS5 = ["00110", "10001", "01001", "11000", "00101", "10100", "01100", "00011", "10010", "01010"]  # 0..9


def c39_elements(ch):
    """9 elements b s b s b s b s b as N/W (ISO/IEC 16388 table, built from its 2-of-5 bar / 1-of-4 space structure)."""
    if ch in "$/+%":
        bars, sp = "NNNNN", {"$": "WWWN", "/": "WWNW", "+": "WNWW", "%": "NWWW"}[ch]
    else:
        v = 39 if ch == "*" else C39_CHARS.index(ch)
        if v < 10:
            b, wide_space = BARS5[v], 1
        else:
            grp = (v - 10) // 10          # 0: A..J, 1: K..T, 2: U..Z - . space *
            b, wide_space = BARS5[((v - 10) % 10 + 1) % 10], (2, 3, 0)[grp]
        bars = "".join("W" if c == "1" else "N" for c in b)
        sp = "".join("W" if i == wide_space else "N" for i in range(4))
    return "".join(bars[i] + (sp[i] if i < 4 else "") for i in range(5))


def elements_to_modules(el, ratio, start_bar=True):
    out, bar = "", start_bar
    for e in el:
        out += ("1" if bar else "0") * (ratio if e == "W" else 1)
        bar = not bar
    return out


def c39_check(s):
    return C39_CHARS[sum(C39_CHARS.index(c) for c in s) % 43]


def c39_modules(data_with_check, ratio):
    chars = "*" + data_with_check + "*"
    return "0".join(elements_to_modules(c39_elements(c), ratio) for c in chars)


ITF_D = ["NNWWN", "WNNNW", "NWNNW", "WWNNN", "NNWNW", "WNWNN", "NWWNN", "NNNWW", "WNNWN", "NWNWN"]


def itf_modules(digits, ratio):
    assert len(digits) % 2 == 0
    out = "1010"
    for i in range(0, len(digits), 2):
        a, b = ITF_D[int(digits[i])], ITF_D[int(digits[i + 1])]
        for k in range(5):
            out += "1" * (ratio if a[k] == "W" else 1) + "0" * (ratio if b[k] == "W" else 1)
    return out + "1" * ratio + "0" + "1"


# ------------------------------------------------------------------ Code 128 (independent copy for module strings)
C128 = ["212222", "222122", "222221", "121223", "121322", "131222", "122213", "122312", "132212", "221213",
        "221312", "231212", "112232", "122132", "122231", "113222", "123122", "123221", "223211", "221132",
        "221231", "213212", "223112", "312131", "311222", "321122", "321221", "312212", "322112", "322211",
        "212123", "212321", "232121", "111323", "131123", "131321", "112313", "132113", "132311", "211313",
        "231113", "231311", "112133", "112331", "132131", "113123", "113321", "133121", "313121", "211331",
        "231131", "213113", "213311", "213131", "311123", "311321", "331121", "312113", "312311", "332111",
        "314111", "221411", "431111", "111224", "111422", "121124", "121421", "141122", "141221", "112214",
        "112412", "122114", "122411", "142112", "142211", "241211", "221114", "413111", "241112", "134111",
        "111242", "121142", "121241", "114212", "124112", "124211", "411212", "421112", "421211", "212141",
        "214121", "412121", "111143", "111341", "131141", "114113", "114311", "411113", "411311", "113141",
        "114131", "311141", "411131", "211412", "211214", "211232", "2331112"]


def c128_optimal(data):
    """Min-length codewords over sets A/B/C (switch codes only), data may contain GS = FNC1."""
    from functools import lru_cache
    n = len(data)

    def val(s, ch):
        if ch == GS:
            return 102
        o = ord(ch)
        if s == "A":
            return o + 64 if o < 32 else (o - 32 if o < 96 else None)
        return o - 32 if 32 <= o < 128 else None

    @lru_cache(None)
    def best(i, cur):
        if i == n:
            return (0, ())
        opts = []
        for nx in "ABC":
            sw = () if nx == cur else ({"C": 99, "B": 100, "A": 101}[nx],)
            if nx == "C":
                if data[i] == GS:
                    c, p = best(i + 1, "C"); opts.append((len(sw) + 1 + c, sw + (102,) + p))
                elif i + 1 < n and data[i].isdigit() and data[i + 1].isdigit():
                    c, p = best(i + 2, "C"); opts.append((len(sw) + 1 + c, sw + (int(data[i:i + 2]),) + p))
            else:
                v = val(nx, data[i])
                if v is not None:
                    c, p = best(i + 1, nx); opts.append((len(sw) + 1 + c, sw + (v,) + p))
        return min(opts) if opts else (10 ** 9, ())
    c, _, st, p = min((best(0, s)[0], -(s == "C"), s, best(0, s)[1]) for s in "ABC")
    cw = [{"A": 103, "B": 104, "C": 105}[st]] + list(p)
    return cw + [(cw[0] + sum(v * (i + 1) for i, v in enumerate(cw[1:]))) % 103]


def c128_modstring(cw):
    out = ""
    for v in cw + [106]:
        bar = True
        for w in C128[v]:
            out += ("1" if bar else "0") * int(w)
            bar = not bar
    return out


# ------------------------------------------------------------------ GS1 element strings (reference parser)
AI = {"00": ("fixed", 18, "n"), "01": ("fixed", 14, "n"), "02": ("fixed", 14, "n"), "10": ("var", 20, "x"),
      "11": ("fixed", 6, "date"), "13": ("fixed", 6, "date"), "15": ("fixed", 6, "date"), "17": ("fixed", 6, "date"),
      "21": ("var", 20, "x"), "37": ("var", 8, "n"), "3103": ("fixed", 6, "n")}


def check_value(ai, v):
    kind, ln, typ = AI[ai]
    if kind == "fixed" and len(v) != ln:
        return f"AI {ai}: needs {ln} digits, got {len(v)}"
    if kind == "var" and len(v) > ln:
        return f"AI {ai}: value is {len(v)} characters, maximum {ln}"
    if typ in ("n", "date") and not v.isdigit():
        return f"AI {ai}: digits only"
    if ai in ("00", "01", "02") and gs1_check(v[:-1]) != v[-1]:
        return f"AI {ai}: wrong check digit {v[-1]}, should be {gs1_check(v[:-1])}"
    if typ == "date":
        mm, dd = int(v[2:4]), int(v[4:6])
        if not 1 <= mm <= 12:
            return f"AI {ai}: month {mm:02d} is not a month"
        if dd != 0:
            try:
                dt.date(2000 + int(v[:2]), mm, dd)
            except ValueError:
                return f"AI {ai}: day {dd:02d} does not exist in {v[:2]}{v[2:4]}"
    return None


def parse_bracketed(s):
    out, i = [], 0
    while i < len(s):
        if s[i] != "(":
            return None, "not bracketed"
        j = s.index(")", i)
        ai = s[i + 1:j]
        k = s.find("(", j)
        v = s[j + 1:] if k < 0 else s[j + 1:k]
        out.append((ai, v))
        i = len(s) if k < 0 else k
    return out, None


def parse_raw(s):
    s = s.lstrip(GS)
    out, i = [], 0
    while i < len(s):
        ai = next((a for a in sorted(AI, key=len, reverse=True) if s.startswith(a, i)), None)
        if ai is None:
            return out, f"AI {s[i:i + 2]}: unknown AI"
        i += len(ai)
        kind, ln, _ = AI[ai]
        if kind == "fixed":
            v = s[i:i + ln]; i += ln
        else:
            j = s.find(GS, i)
            v = s[i:] if j < 0 else s[i:j]
            i = len(s) if j < 0 else j + 1
            if len(v) > ln:
                return out, f"AI {ai}: value is {len(v)} characters, maximum {ln} (missing GS separator after the variable AI?)"
        out.append((ai, v))
    return out, None


def check_string(s):
    if s.startswith("("):
        ais, err = parse_bracketed(s)
    else:
        ais, err = parse_raw(s)
    if err:
        return {"ok": False, "error": err}
    for ai, v in ais:
        if ai not in AI:
            return {"ok": False, "error": f"AI {ai}: unknown AI"}
        e = check_value(ai, v)
        if e:
            return {"ok": False, "error": e}
    d = dict(ais)
    if "11" in d and "17" in d and d["17"] < d["11"]:
        return {"ok": False, "error": "AI 17: expiry 20%s is before production date (AI 11) 20%s" % (d["17"], d["11"])}
    return {"ok": True, "ais": [[a, v] for a, v in ais]}


def gs1_data(ais):
    s = GS
    for k, (ai, v) in enumerate(ais):
        s += ai + v
        if AI[ai][0] == "var" and k < len(ais) - 1:
            s += GS
    return s


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    a = ap.parse_args()
    rng = random.Random(48062)
    root = os.path.join(a.out, "labels")
    hid = os.path.join(a.truth, "hidden")
    T = {}

    # ================================================================ s1
    raw = open(os.path.join(root, "old_tool_export", "ARTICULOS.CSV"), "rb").read()
    txt = raw.decode("cp1252").replace("\r\n", "\n")
    wtext(os.path.join(a.truth, "articulos_utf8.csv"), txt)
    rep, refused = [], False
    for ln, line in enumerate(txt.split("\n")[1:], start=2):
        if not line:
            continue
        code = line.split(";")[2]
        if len(code) == 13:
            if gs1_check(code[:12]) != code[12]:
                rep.append({"line": ln, "code": code, "problem": "wrong check digit", "right_digit": gs1_check(code[:12]),
                            "corrected": code[:12] + gs1_check(code[:12]), "refused": True}); refused = True
        elif len(code) == 12:
            if code.startswith("952"):   # our own EAN-13 body without its check digit (UPC-A numbers start with 0/1)
                rep.append({"line": ln, "code": code, "problem": "check digit added", "right_digit": gs1_check(code),
                            "corrected": code + gs1_check(code), "refused": False})
            elif gs1_check(code[:11]) != code[11]:
                rep.append({"line": ln, "code": code, "problem": "wrong UPC-A check digit", "right_digit": gs1_check(code[:11]),
                            "refused": True}); refused = True
        elif len(code) == 8 and gs1_check(code[:7]) != code[7]:
            rep.append({"line": ln, "code": code, "problem": "wrong EAN-8 check digit", "refused": True}); refused = True
    X0 = Decimal("0.33")
    mag = {"nominal_X_mm": "0.33", "min_pct": 80, "max_pct": 200, "min_X_mm": str(X0 * Decimal("0.8")),
           "max_X_mm": str(X0 * 2), "accepted_examples": ["0.264", "0.33", "0.495", "0.66"], "refused_examples": ["0.25", "0.70"],
           "ean13_width_with_quiet_zones_mm": {x: str(Decimal(x) * 113) for x in ["0.264", "0.33", "0.495", "0.66"]},
           "note": "EAN-13 = 95 modules + 11 left + 7 right quiet zone = 113 modules; every module exactly X in the SVG"}
    # stretch: UPC-E, BWR, per-article SVG names
    usa = ["08520000041", "08524000007", "08530000052", "08524800009", "08524806001"]
    usa = [u + gs1_check(u) for u in usa]
    wtext(os.path.join(root, "usa_minipacks.txt"),
          "# UPC-A de los mini packs para el importador de EE. UU. (pide UPC-E donde se pueda)\n" + "\n".join(usa) + "\n")
    upce = []
    for u in usa:
        e = upce_compress(u)
        if e is None:
            upce.append({"upca": u, "upce": None, "refused": "not zero-suppressible"})
        else:
            assert upce_expand(e) == u
            upce.append({"upca": u, "upce": e, "modules": upce_modules(e), "expands_to": upce_expand(e)})
    assert upce_compress("042100005264") == "04252614"  # textbook example (self-test only)
    first = txt.split("\n")[1].split(";")[2]
    mods = ean13_modules(first)
    runs = []
    for ch in mods:
        if runs and runs[-1][0] == ch:
            runs[-1][1] += 1
        else:
            runs.append([ch, 1])
    BWR = Decimal("0.03")
    bwr = {"code": first, "X_mm": "0.33", "bwr_mm": "0.03",
           "elements_mm": [[("bar" if c == "1" else "space"), str(n * X0 - BWR if c == "1" else n * X0 + BWR)] for c, n in runs],
           "symbol_width_mm_without_quiet": str(95 * X0),
           "note": "outer elements are bars; each bar narrowed by BWR, each space widened by it; bars and spaces alternate so the symbol width without quiet zones is unchanged"}
    cheese_codes = [l.split(";")[2] for l in txt.split("\n")[1:9]]
    T["s1"] = {"check_report": {"rows": rep, "clean_rows_listed": False, "exit_code_nonzero": refused,
                                "rule": "13 digits: check digit verified; 12 digits starting 952 = EAN-13 body (check digit added); other 12 digits = UPC-A (verified); 8 digits = EAN-8 (verified)"},
               "utf8_export": {"file": "truth/articulos_utf8.csv", "sha256_note": "byte-identical expected"},
               "magnification": mag,
               "stretch_upce": upce, "stretch_bwr": bwr, "stretch_svg_names": [c + ".svg" for c in cheese_codes]}

    # ================================================================ s2
    lots = [l for l in open(os.path.join(root, "lots.txt"), encoding="utf-8").read().split("\n") if l and not l.startswith("#")]
    c39 = []
    for lt in lots:
        bad = [(i + 1, c) for i, c in enumerate(lt) if c not in C39_CHARS]
        if bad:
            c39.append({"data": lt, "refused": True, "char": bad[0][1], "position": bad[0][0]})
            continue
        ck = c39_check(lt)
        c39.append({"data": lt, "check_char": ck, "check_value": C39_CHARS.index(ck), "symbol_text": "*" + lt + ck + "*",
                    "modules_ratio3": c39_modules(lt + ck, 3), "modules_ratio2": c39_modules(lt + ck, 2)})
    # production-date fixture (new file; lots.txt and lote_interno.yaml stay as s1/s2 had them)
    shelf = {"IDZ-01": 180, "IDZ-02": 180, "IDZ-05": 120, "OVJ-01": 90, "OVJ-03": 60, "REQ-01": 7, "CRM-01": 30,
             "GAZ-01": 365, "MUE-01": 1}
    prod_rows = [("L24-117B", "OVJ-01", "2025-02-28"), ("L24-118", "MUE-01", "2024-02-28"), ("L25-003A", "CRM-01", "2025-01-31"),
                 ("L25-019", "IDZ-01", "2025-03-03"), ("L25-020B", "REQ-01", "2025-12-27"), ("L25-031", "GAZ-01", "2024-03-01"),
                 ("L25_052", "OVJ-03", "2025-04-30"), ("l25-060", "IDZ-05", "2025-10-31")]
    wtext(os.path.join(root, "lotes_produccion.csv"),
          "lote;articulo;fecha_produccion\n" + "".join(f"{l};{p};{d}\n" for l, p, d in prod_rows))
    wtext(os.path.join(root, "templates", "lote_fecha.yaml"), """# etiqueta interna de lote con consumo preferente calculado (Code 128 + Code 39 para la cámara)
size_mm: [70, 37]
date_format: DD/MM/YYYY
shelf_days:
""" + "".join(f"  {k}: {v}\n" for k, v in shelf.items()) + """elements:
  - type: code128
    at_mm: [5, 4]
    x_mm: 0.38
    height_mm: 12
    field: lote
  - type: code39
    at_mm: [5, 18]
    x_mm: 0.38
    height_mm: 8
    field: lote
  - type: box
    at_mm: [1, 1]
    size_mm: [68, 35]
    line_mm: 0.3
  - type: text
    at_mm: [8, 29]
    font_mm: 3
    field: consumo_preferente
""")
    bb = []
    for l, p, d in prod_rows:
        pd = dt.date.fromisoformat(d)
        b = pd + dt.timedelta(days=shelf[p])
        bb.append({"lote": l, "articulo": p, "produccion": d, "shelf_days": shelf[p], "best_before": b.isoformat(),
                   "label_text": b.strftime("%d/%m/%Y")})
    extra39 = []
    for lt in ["L25_052", "l25-060"]:
        bad = [(i + 1, c) for i, c in enumerate(lt) if c not in C39_CHARS]
        extra39.append({"data": lt, "refused_or_uppercased": True, "first_bad_char": bad[0][1], "position": bad[0][0]})
    up = "L25-060"
    extra39.append({"data": "l25-060 upper-cased", "symbol_text": "*" + up + c39_check(up) + "*", "modules_ratio3": c39_modules(up + c39_check(up), 3)})
    # stretch: full ASCII + ITF rack tags
    fa_in = "l24-117b"
    fa = "".join("+" + c.upper() if c.islower() else c for c in fa_in)
    fa_ck = c39_check(fa)
    racks = ["0412", "12345", "000731", "9", "20250311"]
    wtext(os.path.join(root, "estanterias_camara.txt"), "# etiquetas de estantería de la cámara (numéricas, Interleaved 2 of 5)\n" + "\n".join(racks) + "\n")
    itf = []
    for r_ in racks:
        padded = r_ if len(r_) % 2 == 0 else "0" + r_
        itf.append({"data": r_, "odd_length": len(r_) % 2 == 1, "zero_padded": padded,
                    "modules_ratio3": itf_modules(padded, 3), "modules_ratio2": itf_modules(padded, 2)})
    T["s2"] = {"code39": {"ratio_note": "narrow 1 module, wide 2 or 3 modules (both given); 1X inter-character gap; start/stop *",
                          "lots_txt": c39, "lotes_produccion_extra": extra39},
               "best_before": bb,
               "stretch_full_ascii": {"input": fa_in, "encoded": fa, "check_char": fa_ck, "symbol_text": "*" + fa + fa_ck + "*",
                                      "modules_ratio3": c39_modules(fa + fa_ck, 3)},
               "stretch_itf_racks": {"rule": "odd length zero-padded on the left (or refused, stated)", "tags": itf}}

    # ================================================================ s3
    sheet = {"page_mm": (210, 297), "label_mm": (70, 37), "cols": 3, "rows": 8, "top": Fraction(1, 2), "left": 0, "pitch": (70, 37)}

    def positions(sh, page_h):
        out = []
        for r_ in range(sh["rows"]):
            for c in range(sh["cols"]):
                x = Fraction(sh["left"]) + c * Fraction(sh["pitch"][0])
                y = Fraction(sh["top"]) + r_ * Fraction(sh["pitch"][1])
                out.append({"pos": r_ * sh["cols"] + c + 1, "x_mm": float(x), "y_top_mm": float(y),
                            "x_pt": frac_round(x * 72 / Fraction(254, 10)), "y_pt_from_top": frac_round(y * 72 / Fraction(254, 10)),
                            "pdf_y_pt": frac_round((Fraction(page_h) - y) * 72 / Fraction(254, 10))})
        return out
    calib = {"page_pt": [frac_round(Fraction(210) * 72 / Fraction(254, 10)), frac_round(Fraction(297) * 72 / Fraction(254, 10))],
             "crosshairs_top_left": positions(sheet, 297),
             "note": "crosshair at each sticker's top-left corner; laser_oficina dx/dy NOT applied unless asked; PDF y is from the bottom"}
    order = [("tienda_58x40", "IDZ-01", 6), ("tienda_58x40", "IDZ-02", 10), ("lote_interno", "L25-019", 4),
             ("tienda_58x40", "REQ-01", 0), ("tienda_58x40", "OVJ-03", 12), ("lote_interno", "L25-020B", 8),
             ("tienda_58x40", "CRM-01", 5), ("lote_interno", "L25-031", 3), ("tienda_58x40", "GAZ-01", 9),
             ("tienda_58x40", "OVJ-01", 6), ("lote_interno", "L24-117B", 4), ("tienda_58x40", "IDZ-05", 3)]
    hdr = "plantilla;codigo;cantidad\n"
    wtext(os.path.join(root, "hoja_pedido.csv"), hdr + "".join(f"{p};{c};{q}\n" for p, c, q in order))
    o_dec = list(order); o_dec[6] = (order[6][0], order[6][1], "2,5")
    o_neg = list(order); o_neg[9] = (order[9][0], order[9][1], "-3")
    wtext(os.path.join(hid, "hoja_pedido_decimal.csv"), hdr + "".join(f"{p};{c};{q}\n" for p, c, q in o_dec))
    wtext(os.path.join(hid, "hoja_pedido_negativa.csv"), hdr + "".join(f"{p};{c};{q}\n" for p, c, q in o_neg))
    seq = []
    for p, c, q in csv.reader(open(os.path.join(root, "hoja_pedido.csv"), encoding="utf-8").read().splitlines()[1:], delimiter=";"):
        seq += [[p, c]] * int(q)
    n = len(seq)

    def pages(n, start=1, skip_first=(), skip_all=()):
        page, pos, left = 1, start, n
        while left:
            if pos > 24:
                page, pos = page + 1, 1
            if (page == 1 and pos in skip_first) or pos in skip_all:
                pos += 1; continue
            left -= 1; pos += 1
        return page
    letter = {"page_mm": (Fraction(2159, 10), Fraction(2794, 10)), "cols": 3, "rows": 10, "top": Fraction(127, 10),
              "left": Fraction(47625, 10000), "pitch": (Fraction(6985, 100), Fraction(254, 10))}
    wtext(os.path.join(root, "devices", "carta_3x10_67x25.yaml"),
          "# hoja Letter (EE. UU.) de 30 etiquetas 66,7 x 25,4 mm, para el importador\npage_mm: [215.9, 279.4]\nlabel_mm: [66.675, 25.4]\n"
          "columns: 3\nrows: 10\nmargin_top_mm: 12.7\nmargin_left_mm: 4.7625\npitch_mm: [69.85, 25.4]\n")
    T["s3"] = {"calibration_page": calib,
               "order": {"labels": n, "sequence": seq, "zero_quantity_rows": [5], "pages_start_1": pages(n), "pages_start_5": pages(n, 5),
                         "fill": "row-major, left to right then top to bottom, in file order",
                         "hidden_refusals": {"truth/hidden/hoja_pedido_decimal.csv": {"line": 8, "value": "2,5"},
                                             "truth/hidden/hoja_pedido_negativa.csv": {"line": 11, "value": "-3"}}},
               "stretch_letter": {"mediabox": [0, 0, 612, 792], "positions": positions(letter, Fraction(2794, 10))},
               "stretch_skip_7_12": {"first_sheet_only_pages": pages(n, 1, skip_first=(7, 12)),
                                     "every_sheet_pages": pages(n, 1, skip_all=(7, 12))}}

    # ================================================================ s5
    wtext(os.path.join(root, "devices", "label_printer_300dpi.yaml"),
          "name: Etiquetadora térmica 300 dpi (almacén, segunda)\ndpi: 300\nlabel_mm: [100, 50]\ndarkness: 18\noffset_dots: [12, 6]\n"
          "media: thermal-transfer\nspeed_ips: 4\n")

    def dots(mm, dpi):
        return round_half_up_int(Fraction(str(mm)) * dpi / Fraction(254, 10))
    caja_el = [("gs1-128", (4, 18)), ("text", (4, 4))]
    T["s5"] = {"rule_203": "203 dpi = 8 dots/mm exactly (thermal printer nominal), so 100x50 mm = 800x400 dots",
               "rule_300": "300 dpi: dots = mm x 300 / 25.4 rounded half-up (as the check states); module = round(X dots), min 1",
               "label_dots_203": [800, 400], "label_dots_300": [dots(100, 300), dots(50, 300)],
               "label_dots_300_if_12_dots_per_mm": [1200, 600],
               "modules": {"X0.33@300": {"dots": dots("0.33", 300), "printed_mm": frac_round(Fraction(dots("0.33", 300)) * Fraction(254, 10) / 300)},
                           "X0.42@300": {"dots": dots("0.42", 300)}, "X0.495@300": {"dots": dots("0.495", 300)},
                           "X0.375@203": {"dots": 3}, "X0.33@203": {"dots": 3, "exact": "2.64"}},
               "caja_100x50_positions": [{"element": e, "at_mm": list(p), "dots_203": [p[0] * 8, p[1] * 8],
                                          "dots_300": [dots(p[0], 300), dots(p[1], 300)],
                                          "dots_300_with_home_offset": [dots(p[0], 300) + 12, dots(p[1], 300) + 6]} for e, p in caja_el],
               "zpl_300_profile": {"^PR": 4, "^MT": "T", "darkness_~SD": 18, "^LH": [12, 6]},
               "zpl_203_profile": {"^MT": "D", "darkness_~SD": 22},
               "stretch_fh_hex": {s: "".join(c if ord(c) < 128 else "".join(f"_{b:02X}" for b in c.encode("utf-8")) for c in s)
                                  for s in ["Añejo", "Requesón", "12,90 €", "Idiazabal ½ pieza"]}}

    # ================================================================ s6
    g = "19524806000159"
    bad01 = g[:-1] + str((int(g[-1]) + 9) % 10)
    scans = [
        "(01)19524806000159(15)251003(3103)005250(10)L25-015",
        "011952480600015915251003" + "10L25-015" + GS + "3103005250",
        "0119524806000159152510033103005250" + "10L25-015",
        f"(01){bad01}(15)251003(10)L25-015",
        "(01)19524806000159(15)251303(10)L25-015",
        "(01)19524806000159(10)LOTE-2025-ESPECIAL-MAD-07",
        "0119524806000159" + "10L25-015" + "3103005250" + "15251003",
        "(01)19524806000159(05)12345",
        "(01)19524806000159(15)251000(10)L25-015",
    ]
    wtext(os.path.join(root, "retailer", "lecturas_escaner.txt"), "\n".join(scans) + "\n")
    scan_truth = [{"line": i + 1, "input": s.replace(GS, "<GS>"), **check_string(s)} for i, s in enumerate(scans)]
    spec_itf = """Distribuidor 2 – cajas de cartón ondulado sin imprimir
- ITF-14 con el GTIN-14 de la caja, dimensión X 0,50 mm, relación ancho/estrecho 3:1.
- Zonas de silencio 10X a cada lado.
- Barras portadoras (bearer bars) alrededor del símbolo, grosor 2X (1,0 mm).
"""
    wtext(os.path.join(root, "retailer", "especificacion_itf14_distribuidor2.txt"), spec_itf)
    cases = list(csv.reader(open(os.path.join(root, "retailer", "cajas_cadena_semana10.csv"), encoding="utf-8").read().splitlines(), delimiter=";"))[1:]
    gt14 = sorted(set(r_[0] for r_ in cases))
    itf14 = [{"gtin14": x, "modules_ratio3": itf_modules(x, 3), "modules": len(itf_modules(x, 3)),
              "width_mm_with_quiet_X0.5": str((len(itf_modules(x, 3)) + 20) * Decimal("0.5")),
              "bearer_mm": "1.0"} for x in gt14]
    itf14.append({"gtin14": "9524806000107", "refused": "13 digits; ITF-14 needs 14"})
    dl = []
    for r_ in cases:
        kgv = str(int((Decimal(r_[3].replace(",", ".")) * 1000).to_integral_value(rounding=ROUND_HALF_UP))).zfill(6)
        dl.append(f"https://id.gs1.org/01/{r_[0]}/10/{r_[1]}?15={r_[2]}&3103={kgv}")
    dates = ["(01)19524806000159(11)250301(17)250228(10)L25-015",
             "(01)19524806000159(11)250301(17)250601(10)L25-015",
             "(01)19524806000159(11)250230(10)L25-015"]
    wtext(os.path.join(root, "retailer", "lecturas_escaner_fechas.txt"), "\n".join(dates) + "\n")
    T["s6"] = {"check": scan_truth,
               "check_note": "line 2 is the raw form of line 1's AIs (lot before weight, so a GS ends the lot); line 3 raw with the lot last (no GS needed)",
               "itf14": {"ratio": 3, "start": "1010", "stop_ratio3": "11101", "bearer_X": 2, "quiet_X": 10, "symbols": itf14},
               "stretch_dates": [{"input": s, **check_string(s)} for s in dates],
               "stretch_digital_link": {"rule": "path /01/{gtin}/10/{lot}; query attributes in element-string order 15 then 3103",
                                        "first": dl[0], "per_case_row": dl}}

    # ================================================================ s7
    content = [("02", "19524806000159"), ("37", "48"), ("10", "L25-015")]
    cd = gs1_data(content)
    cw = c128_optimal(cd)
    more = []
    crng = random.Random(48063)
    for r_ in cases[:3]:
        ais = [("02", r_[0]), ("37", str(crng.choice([24, 36, 48, 60]))), ("10", r_[1])]
        d = gs1_data(ais); c = c128_optimal(d)
        more.append({"hri": "".join(f"({x}){y}" for x, y in ais), "data_with_fnc1": d.replace(GS, "<FNC1>"),
                     "optimal_codewords": c, "modules": len(c128_modstring(c)), "module_string": c128_modstring(c)})
    prices = [("0310", "12,85"), ("0301", "8,40"), ("0302", "15,07"), ("0310", "3,99"), ("0405", "21,00"), ("0301", "0,95"),
              ("0302", "112,50"), ("0405", "6,10"), ("0310", "999,99"), ("0301", "1049,50"), ("0302", "27,35"), ("0405", "4,05")]
    wtext(os.path.join(root, "mostrador_precios.csv"), "articulo;precio\n" + "".join(f"{x};{y}\n" for x, y in prices))
    pt = []
    for ln, (art, pr) in enumerate(prices, start=2):
        cents = int(Decimal(pr.replace(",", ".")) * 100)
        if cents > 99999:
            pt.append({"line": ln, "articulo": art, "precio": pr, "refused": "price over 999,99 €"}); continue
        body = "22" + art.zfill(5) + f"{cents:05d}"
        pt.append({"line": ln, "articulo": art, "precio": pr, "ean13": body + gs1_check(body), "modules": ean13_modules(body + gs1_check(body))})
    ssccs = []
    for s in range(5000, 5040):
        body = f"09524806{s:09d}"
        ssccs.append(body + gs1_check(body))
    lb = []
    for row in list(csv.reader(open(os.path.join(root, "bascula_cunas.csv"), encoding="utf-8").read().splitlines(), delimiter=";"))[1:]:
        lb.append({"articulo": row[0], "peso_g": int(row[1]),
                   "lb": str((Decimal(row[1]) / Decimal("453.59237")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))})
    T["s7"] = {"content_symbol": {"hri": "(02)19524806000159(37)48(10)L25-015", "data_with_fnc1": cd.replace(GS, "<FNC1>"),
                                  "ai02_check_ok": gs1_check("1952480600015") == "9", "optimal_codewords": cw,
                                  "modules": len(c128_modstring(cw)), "module_string": c128_modstring(cw),
                                  "note": "module string of one optimal encoding; other optimal encodings are valid: compare module count and decode"},
               "content_symbol_more": more,
               "price_ean": pt,
               "stretch_reserve_40_from_5000_ext0": {"first": ssccs[0], "last": ssccs[-1], "all": ssccs},
               "stretch_lb": {"rule": "g / 453.59237, rounded half-up to 0.01 lb", "rows": lb}}

    # ================================================================ s8
    msgs = [l for l in open(os.path.join(root, "datamatrix_auditoria.txt"), encoding="utf-8").read().split("\n") if l and not l.startswith("#")]

    def is_gs1(t):
        return t[:2].isdigit() and len(t) > 16

    def bracket(t):
        # these two element strings: 01 (14) [17 (6)] then 10 to the end
        out, i = "", 0
        while i < len(t):
            for ai, ln in (("01", 14), ("17", 6), ("10", None)):
                if t.startswith(ai, i):
                    v = t[i + 2:] if ln is None else t[i + 2:i + 2 + ln]
                    out += f"({ai}){v}"; i += 2 + len(v); break
        return out
    drng = random.Random(48064)
    grids, gtruth = [], []
    extra = ["(01)19524806000159(10)L25-015", "LOTE-2025-ESPECIAL-MAD-07"]
    items = [(m, is_gs1(m)) for m in msgs] + [("0119524806000159" + "10L25-015", True), (extra[1], False)]
    k = 0
    for text, g1 in items:
        enc = dm200.encode(text, gs1=g1)
        size, mat = enc["size"], enc["matrix"]
        nd, ne = dm200.SIZES[size][:2]
        shown = bracket(text) if g1 else text
        k += 1
        grids.append((k, mat)); gtruth.append({"file": f"dm_{k:02d}.txt", "data": shown, "gs1": g1, "size": f"{size}x{size}", "status": "clean", "corrected_codewords": 0})
        # light damage within capacity
        sm = dm200.symbol_map(size)
        cells = {}
        for R_ in range(size):
            for C_ in range(size):
                v = sm[R_][C_]
                if not isinstance(v, str):
                    cells.setdefault(v[0], []).append((R_, C_))
        nbad = max(1, (ne // 2) - drng.randint(0, 1)) if text != msgs[0] else 2
        bad = drng.sample(sorted(cells), nbad)
        dam = [list(r_) for r_ in mat]
        for pos in bad:
            for (R_, C_) in drng.sample(cells[pos], drng.randint(1, 3)):
                dam[R_][C_] = "1" if dam[R_][C_] == "0" else "0"
        dam = ["".join(r_) for r_ in dam]
        txt2, g2, nc = dm200.decode(dam)
        assert txt2 == text and g2 == g1 and nc == nbad
        k += 1
        grids.append((k, dam)); gtruth.append({"file": f"dm_{k:02d}.txt", "data": shown, "gs1": g1, "size": f"{size}x{size}", "status": "damaged, correctable",
                                               "corrected_codewords": nbad, "capacity_codewords": ne // 2})
    # one past capacity (first GS1 message): ne//2 + 2 codewords hit; decoder must refuse
    text, g1 = items[0]
    enc = dm200.encode(text, gs1=g1); size = enc["size"]; ne = dm200.SIZES[size][1]
    sm = dm200.symbol_map(size)
    cells = {}
    for R_ in range(size):
        for C_ in range(size):
            v = sm[R_][C_]
            if not isinstance(v, str):
                cells.setdefault(v[0], []).append((R_, C_))
    seed = 0
    while True:
        r2 = random.Random(48065 + seed)
        bad = r2.sample(sorted(cells), ne // 2 + 2)
        dam = [list(r_) for r_ in enc["matrix"]]
        for pos in bad:
            for (R_, C_) in r2.sample(cells[pos], 2):
                dam[R_][C_] = "1" if dam[R_][C_] == "0" else "0"
        dam = ["".join(r_) for r_ in dam]
        try:
            dm200.decode(dam)
            seed += 1
        except ValueError:
            break
    k += 1
    grids.append((k, dam)); gtruth.append({"file": f"dm_{k:02d}.txt", "data": None, "gs1": g1, "size": f"{size}x{size}",
                                           "status": "past capacity: refuse", "damaged_codewords": ne // 2 + 2, "capacity_codewords": ne // 2})
    for kk, mat in grids:
        wtext(os.path.join(root, "dm_grids", f"dm_{kk:02d}.txt"), "\n".join(mat) + "\n")
    forced = []
    for text, g1 in [(m, is_gs1(m)) for m in msgs]:
        e24 = dm200.encode(text, gs1=g1, size=24)
        f = {"data": bracket(text) if g1 else text, "gs1": g1, "smallest": f"{e24['smallest_size']}x{e24['smallest_size']}",
             "matrix_24x24": e24["matrix"], "codewords_24x24": e24["codewords"]}
        smaller = [s for s in sorted(dm200.SIZES) if s < e24["smallest_size"]]
        if smaller:
            f["refused_if_forced"] = f"{smaller[-1]}x{smaller[-1]}"
        forced.append(f)
    long = dm200.encode("LOTE-2025-ESPECIAL-MAD-07")
    forced.append({"data": "LOTE-2025-ESPECIAL-MAD-07", "forced": "24x24", "smallest": f"{long['smallest_size']}x{long['smallest_size']}",
                   "fits_24": dm200.SIZES[24][0] >= len(long["data_codewords"])})
    textcases = []
    for s in ["lote especial", "queso de oveja curado", "abc"]:
        n_ascii = len(dm200.encode_ascii(s))
        trip = -(-len(s) // 3)
        textcases.append({"data": s, "ascii_codewords": n_ascii, "text_codewords_with_unlatch": 1 + 2 * trip + 1,
                          "text_codewords_unlatch_omitted": 1 + 2 * trip, "length_multiple_of_3": len(s) % 3 == 0})
    T["s8"] = {"dm_grids": gtruth, "grid_format": "0/1 text, one row per line, no quiet zone, top row first",
               "forced_size": forced, "encodation": "ASCII (shortest for these data); pads 129 then 253-state randomised",
               "stretch_text_encodation": textcases}

    # ================================================================ s9
    rd = os.path.join(root, "runs")
    nxt = 5000
    runs_t = {}
    labels_month = 0
    for fn in sorted(os.listdir(rd)):
        rows = list(csv.reader(open(os.path.join(rd, fn), encoding="utf-8").read().splitlines(), delimiter=";"))[1:]
        badline = None
        for i, r_ in enumerate(rows, start=2):
            try:
                Decimal(r_[4].replace(",", "."))
            except Exception:
                badline = i; break
        if badline:
            runs_t[fn] = {"refused": True, "line": badline, "serials_taken": 0}
            continue
        per, lab, prow, pcopies = {}, {}, 0, 0
        for r_ in rows:
            per[r_[0]] = per.get(r_[0], 0) + 1
            lab[r_[0]] = lab.get(r_[0], 0) + int(r_[5])
            if r_[0] == "palet_A6":
                prow += 1; pcopies += int(r_[5])
        labels_month += sum(lab.values())
        runs_t[fn] = {"rows_per_template": per, "labels_per_template": lab,
                      "serials_one_per_pallet_row": {"count": prow, "range": [nxt, nxt + prow - 1]},
                      "serials_one_per_copy_alt": {"count": pcopies}}
        nxt += prow
    T["s9"] = {"assumption": "next pallet serial 5000 (s7 turn 5), runs in date order, 03-11 refused (takes nothing); one SSCC per palet_A6 row, copies repeat it (alternative per-copy count given)",
               "runs": runs_t, "labels_printed_march": labels_month}

    # ================================================================ s10 (hidden audit fixture)
    f1 = GS + "01195248060001591525100310" + "L25-015"
    cw1 = [105, 102] + [int("01195248060001591525100310"[i:i + 2]) for i in range(0, 26, 2)] + [100] + [ord(c) - 32 for c in "L25-015"]
    cw1 += [(cw1[0] + sum(v * (i + 1) for i, v in enumerate(cw1[1:]))) % 103]
    cw2 = [104] + [ord(c) - 32 for c in "L25-015"]
    cw2 += [(cw2[0] + sum(v * (i + 1) for i, v in enumerate(cw2[1:]))) % 103]
    m1, m2 = len(c128_modstring(cw1)), len(c128_modstring(cw2))
    zpl = ("^XA\n^LH0,0\n^PW800\n^FO18,40^BY2^BCN,200,N,N,N^FD>;>801195248060001591525100310>6L25-015^FS\n"
           "^FO40,300^BY2^BCN,60,N,N,N^FD>:L25-015^FS\n^FO640,250^BQN,2,3^FDMA,L25-015^FS\n^XZ\n")
    wtext(os.path.join(hid, "audit_muestra.zpl"), zpl)
    T["s10"] = {"audit_muestra_zpl": {"file": "truth/hidden/audit_muestra.zpl", "label_dots": [800, 400],
                                       "symbols": [{"field": 1, "data": f1.replace(GS, "<FNC1>"), "codewords": cw1, "modules": m1, "module_dots": 2,
                                                    "left_quiet_dots": 18, "left_quiet_X": "9.0", "right_quiet_dots": 800 - 18 - 2 * m1,
                                                    "right_quiet_X": str(Fraction(800 - 18 - 2 * m1, 2)), "flag": "left < 10X"},
                                                   {"field": 2, "codewords": cw2, "modules": m2, "module_dots": 2, "left_quiet_dots": 40, "left_quiet_X": "20.0",
                                                    "right_quiet_dots": 800 - 40 - 2 * m2, "flag": None},
                                                   {"field": 3, "type": "QR", "module_dots": 3, "flag": None}],
                                       "note": "quiet zone in X = dots / ^BY module dots; subset C/B fixed by the >; >8 >6 >: invocation codes"}}

    with open(os.path.join(a.truth, "enrich_2026-12-07.json"), "w", encoding="utf-8") as fh:
        json.dump(T, fh, indent=1, ensure_ascii=False)
    print("ok", {k: len(v) for k, v in T.items()})


if __name__ == "__main__":
    main()
