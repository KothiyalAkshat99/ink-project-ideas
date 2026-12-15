#!/usr/bin/env python3
"""Generate the dairy's label folder (product lists, templates, device profiles, case/pallet/run CSVs)
and 1-D barcode truth (EAN/UPC module strings, optimal Code 128 / GS1-128 codewords, SSCC check digits).

Usage: python3 -I gen/labelgen.py --seed 4806 --out samples --truth truth
Stdlib only. All GTINs/SSCCs use GS1 prefix 952 (reserved by GS1 for demonstrations and examples),
so no real company's numbers appear.
"""
import argparse, csv, datetime as dt, io, json, os, random

# ---------------------------------------------------------------- check digits
def gs1_check(digits):
    s = 0
    for i, ch in enumerate(reversed(digits)):
        s += int(ch) * (3 if i % 2 == 0 else 1)
    return str((10 - s % 10) % 10)


# ---------------------------------------------------------------- EAN/UPC
L = ["0001101", "0011001", "0010011", "0111101", "0100011", "0110001", "0101111", "0111011", "0110111", "0001011"]
G = ["0100111", "0110011", "0011011", "0100001", "0011101", "0111001", "0000101", "0010001", "0001001", "0010111"]
R = ["1110010", "1100110", "1101100", "1000010", "1011100", "1001110", "1010000", "1000100", "1001000", "1110100"]
PARITY = ["LLLLLL", "LLGLGG", "LLGGLG", "LLGGGL", "LGLLGG", "LGGLLG", "LGGGLL", "LGLGLG", "LGLGGL", "LGGLGL"]


def ean13_modules(code13):
    p = PARITY[int(code13[0])]
    s = "101"
    for i, d in enumerate(code13[1:7]):
        s += (L if p[i] == "L" else G)[int(d)]
    s += "01010"
    for d in code13[7:]:
        s += R[int(d)]
    return s + "101"


def ean8_modules(code8):
    return "101" + "".join(L[int(d)] for d in code8[:4]) + "01010" + "".join(R[int(d)] for d in code8[4:]) + "101"


def upca_modules(code12):
    return ean13_modules("0" + code12)


# ---------------------------------------------------------------- Code 128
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
START = {"A": 103, "B": 104, "C": 105}
FNC1 = "\x1d"  # marker for FNC1 in data


def val_in(set_, ch):
    if ch == FNC1:
        return 102
    o = ord(ch)
    if set_ == "A":
        if o < 32:
            return o + 64
        if o < 96:
            return o - 32
        return None
    if set_ == "B":
        if 32 <= o < 128:
            return o - 32
        return None
    return None


def code128_optimal(data):
    """Minimum codeword encoding (sets A/B/C, shifts ignored for simplicity: switching only).
    Returns list of codeword values including start, data, check, excluding stop."""
    n = len(data)
    INF = 10 ** 9
    # dp[i][set] = (cost, path) encoding data[i:] while currently in set
    from functools import lru_cache

    @lru_cache(None)
    def best(i, cur):
        if i == n:
            return 0, ()
        options = []
        for nxt in "ABC":
            sw = () if nxt == cur else ((99 if nxt == "C" else 100 if nxt == "B" else 101),)
            if nxt == "C":
                if data[i] == FNC1:
                    c, p = best(i + 1, "C")
                    options.append((len(sw) + 1 + c, sw + (102,) + p))
                elif i + 1 < n and data[i].isdigit() and data[i + 1].isdigit():
                    c, p = best(i + 2, "C")
                    options.append((len(sw) + 1 + c, sw + (int(data[i:i + 2]),) + p))
            else:
                v = val_in(nxt, data[i])
                if v is not None:
                    c, p = best(i + 1, nxt)
                    options.append((len(sw) + 1 + c, sw + (v,) + p))
        return min(options) if options else (INF, ())

    cands = []
    for st in "ABC":
        c, p = best(0, st)
        cands.append((c, -(st == "C"), st, p))
    c, _, st, p = min(cands)
    cw = [START[st]] + list(p)
    chk = (cw[0] + sum(v * (i + 1) for i, v in enumerate(cw[1:]))) % 103
    return cw + [chk]


def code128_setB(data):
    cw = [104] + [ord(c) - 32 for c in data]
    return cw + [(cw[0] + sum(v * (i + 1) for i, v in enumerate(cw[1:]))) % 103]


def c128_modules(cw):
    return sum(sum(int(x) for x in C128[v]) for v in cw) + 13  # + stop (13 modules)


# ---------------------------------------------------------------- GS1 element strings
FIXED = {"00": 18, "01": 14, "02": 14, "11": 6, "13": 6, "15": 6, "17": 6, "3103": 6, "3102": 6, "3922": None}


def gs1_data(ais):
    """ais: list of (ai, value). FNC1 after variable-length AIs except the last."""
    s = FNC1
    for k, (ai, v) in enumerate(ais):
        s += ai + v
        if ai not in FIXED and k < len(ais) - 1:
            s += FNC1
    return s


def hri(ais):
    return "".join(f"({a}){v}" for a, v in ais)


CHEESES = [
    ("IDZ-01", "Idiazabal D.O. curado 1 kg", "Idiazabal"), ("IDZ-02", "Idiazabal Ahumado 1 kg", "Idiazabal ahumado"),
    ("IDZ-05", "Idiazabal ½ pieza 500 g", "Idiazabal medio"), ("OVJ-01", "Oveja tierno 1 kg", "Tierno"),
    ("OVJ-03", "Oveja semicurado cuña 250 g", "Cuña semi"), ("REQ-01", "Requesón de oveja 300 g", "Requesón"),
    ("CRM-01", "Crema de queso Idiazabal 150 g", "Crema"), ("GAZ-01", "Gazta zaharra (añejo) 2 kg", "Añejo"),
]


PVP = {"IDZ-01": 29.50, "IDZ-02": 31.20, "IDZ-05": 15.40, "OVJ-01": 16.90, "OVJ-03": 5.95, "REQ-01": 3.40,
       "CRM-01": 4.85, "GAZ-01": 64.00}


def gtin13(rng, item):
    base = "952" + "4806" + f"{item:05d}"
    return base + gs1_check(base)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=4806)
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    root = os.path.join(a.out, "labels")
    for d in ("", "templates", "devices", "runs", "retailer", "old_tool_export"):
        os.makedirs(os.path.join(root, d), exist_ok=True)
    os.makedirs(a.truth, exist_ok=True)
    truth = {"ean13": [], "ean8": [], "upca": [], "code128": [], "gs1_128": [], "sscc": [], "refused": []}

    # --- products.csv from the old Windows label tool: cp1252, ';', decimal comma, € in the price column
    prows = []
    for i, (code, desc, short) in enumerate(CHEESES):
        g = gtin13(rng, 10 + i)
        rng.choice([8.5, 12.9, 18.75, 24.0, 3.95, 6.2, 31.5, 15.4])   # draw kept so the rest of the stream is unchanged
        price = f"{PVP[code]:.2f}".replace(".", ",") + " €"   # shop prices that fit the product and its weight
        prows.append([code, desc, g, price, short])
        truth["ean13"].append({"gtin": g, "modules": ean13_modules(g)})
    # traps: 12-digit (check digit to add), 13-digit with WRONG check digit, an EAN-8 and a UPC-A for the US importer
    g12 = "952480600099"
    prows.append(["MUE-01", "Muestra feria (sin dígito)", g12, "0,00 €", "Muestra"])
    full = g12 + gs1_check(g12)
    truth["ean13"].append({"gtin": full, "from_12_digits": g12, "modules": ean13_modules(full)})
    good = gtin13(rng, 31)
    bad = good[:-1] + str((int(good[-1]) + 3) % 10)
    prows.append(["IDZ-09", "Idiazabal Gran Reserva 3 kg", bad, "59,00 €", "Gran Reserva"])
    truth["refused"].append({"gtin": bad, "reason": f"check digit should be {good[-1]}"})
    e8 = "9524806"
    e8 += gs1_check(e8)
    prows.append(["MIN-01", "Mini Idiazabal 100 g", e8, "2,40 €", "Mini"])
    truth["ean8"].append({"code": e8, "modules": ean8_modules(e8)})
    upc = "08524806001"
    upc += gs1_check(upc)
    prows.append(["USA-01", "Idiazabal 1 kg (export USA)", upc, "16,00 €", "USA"])
    truth["upca"].append({"code": upc, "modules": upca_modules(upc)})
    with open(os.path.join(root, "old_tool_export", "ARTICULOS.CSV"), "w", encoding="cp1252", newline="") as fh:
        fh.write("Código;Descripción;EAN;PVP;Texto etiqueta\r\n")
        for r in prows:
            fh.write(";".join(r) + "\r\n")

    # --- internal lot labels (Code 128): lot codes, one with ñ, one with ^ and a long one
    lots = ["L24-117B", "L24-118", "L25-003A", "L25-019", "L25-020B", "L25-031", "LAÑO-25-07", "L25-^044", "LOTE-2025-ESPECIAL-MAD-07"]
    with open(os.path.join(root, "lots.txt"), "w", encoding="utf-8") as fh:
        fh.write("# lotes para etiqueta interna (Code 128)\n" + "\n".join(lots) + "\n")
    for lt in lots:
        if any(ord(c) > 127 for c in lt):
            truth["refused"].append({"code128": lt, "reason": "non-ASCII (Ñ) not encodable in Code 128 without ECI"})
            continue
        cw = code128_setB(lt)
        cwo = code128_optimal(lt)
        truth["code128"].append({"data": lt, "setB_codewords": cw, "setB_modules": c128_modules(cw),
                                 "optimal_codewords": cwo, "optimal_modules": c128_modules(cwo)})

    # --- case labels (GS1-128): GTIN-14 of the case, lot, best before (some DD=00), net weight kg 3 decimals
    crow = []
    base_day = dt.date(2025, 3, 3)
    for i in range(24):
        item = rng.randrange(len(CHEESES))
        g14 = "1" + gtin13(rng, 10 + item)[:-1]
        g14 += gs1_check(g14)
        lot = rng.choice(["L25-0", "L25-1", "25"]) + f"{rng.randint(10, 99)}" + rng.choice(["", "A", "B"])
        bb = base_day + dt.timedelta(days=rng.randint(60, 300))
        bbs = bb.strftime("%y%m%d") if rng.random() > 0.2 else bb.strftime("%y%m") + "00"
        kg = rng.uniform(5.5, 12.0)
        kgs = f"{kg:.3f}"
        crow.append([g14, lot, bbs, kgs.replace(".", ",")])
        kgv = f"{round(kg * 1000):06d}"
        X = 0.42
        def sym(ais):
            d = gs1_data(ais)
            cw = code128_optimal(d)
            cb = [104] + [102 if c == FNC1 else ord(c) - 32 for c in d]
            cb = cb + [(cb[0] + sum(v * (i + 1) for i, v in enumerate(cb[1:]))) % 103]
            return {"ais": ais, "hri": hri(ais), "data_with_fnc1": d.replace(FNC1, "<FNC1>"),
                    "optimal_codewords": cw, "optimal_modules": c128_modules(cw),
                    "optimal_width_mm": round((c128_modules(cw) + 20) * X, 2),
                    "setB_modules": c128_modules(cb), "setB_width_mm": round((c128_modules(cb) + 20) * X, 2)}
        one = sym([("01", g14), ("15", bbs), ("10", lot), ("3103", kgv)])
        s1 = sym([("01", g14), ("15", bbs)])
        s2 = sym([("3103", kgv), ("10", lot)])
        s2_lot_first = sym([("10", lot), ("3103", kgv)])
        truth["gs1_128"].append({"case_row": i + 2, "X_mm": X, "max_width_mm": 100, "single_symbol": one,
                                 "symbol1": s1, "symbol2_lot_last": s2, "symbol2_lot_first_needs_fnc1": s2_lot_first})
    with open(os.path.join(root, "retailer", "cajas_cadena_semana10.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["GTIN caja", "Lote", "Consumo preferente (AAMMDD)", "Peso neto kg"])
        w.writerows(crow)

    # --- SSCC pallets: extension digit + company prefix 9524806 + serial, check digit
    with open(os.path.join(root, "retailer", "palets_ejemplo.txt"), "w", encoding="utf-8") as fh:
        fh.write("# Ejemplos que nos mandó el almacén (SSCC correctos, para comprobar)\n")
        for ext, serial in [(0, 1), (3, 457), (9, 99999)]:
            body = f"{ext}9524806{serial:09d}"
            sscc = body + gs1_check(body)
            truth["sscc"].append({"extension": ext, "serial": serial, "sscc": sscc})
            fh.write(f"(00){sscc}\n")

    # --- weighed wedges: grams + price per kg; outer EAN-13 check digit truth only
    with open(os.path.join(root, "bascula_cunas.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["articulo", "peso_g", "precio_kg"])
        for i in range(30):
            w.writerow([rng.choice(["0301", "0302", "0310"]), rng.choice([248, 251, 262, 299, 300, 1004, 87, 3125]) if i < 8 else rng.randint(180, 1300),
                        rng.choice(["21,90", "24,50", "32,00"])])

    # --- production runs: one CSV per morning; one with a bad row; one big (5,000 rows)
    for day, nrow, bad_row in [("2025-03-10", 180, None), ("2025-03-11", 220, 117), ("2025-03-12", 5000, None),
                               ("2025-03-13", 95, None)]:
        with open(os.path.join(root, "runs", f"run-{day}.csv"), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter=";")
            w.writerow(["plantilla", "articulo", "lote", "consumo_pref", "peso_kg", "copias"])
            for i in range(nrow):
                item = rng.randrange(8)
                row = [rng.choice(["caja_100x50", "tienda_58x40", "palet_A6"]), CHEESES[item][0],
                       f"L25-{rng.randint(10, 99)}", (dt.date(2025, 3, 10) + dt.timedelta(days=rng.randint(90, 240))).strftime("%d/%m/%Y"),
                       f"{rng.uniform(5.5, 12):.3f}".replace(".", ","), str(rng.choice([1, 1, 1, 2, 4]))]
                if bad_row is not None and i + 2 == bad_row:
                    row[4] = "9,8,1"  # typed twice
                w.writerow(row)
    truth["runs"] = {"run-2025-03-11.csv": {"bad_line": 117, "reason": "peso_kg '9,8,1' is not a number"}}

    # --- templates (YAML) and device profiles
    T = {
        "tienda_58x40.yaml": """# etiqueta de tienda 58 x 40 mm
size_mm: [58, 40]
elements:
  - type: text
    at_mm: [3, 3]
    font_mm: 3.2
    field: texto_etiqueta
  - type: ean13
    at_mm: [4, 9]
    x_mm: 0.33
    height_mm: 18
    field: ean
  - type: text
    at_mm: [40, 33]
    font_mm: 4
    field: pvp
""",
        "lote_interno.yaml": """# etiqueta interna de lote (Code 128)
size_mm: [70, 37]
elements:
  - type: code128
    at_mm: [5, 6]
    x_mm: 0.38
    heigth_mm: 15        # (sic) typo kept: the loader must reject it with a line number
    field: lote
  - type: box
    at_mm: [1, 1]
    size_mm: [68, 35]
    line_mm: 0.3
""",
        "caja_100x50.yaml": """# etiqueta de caja GS1-128 para la cadena (100 x 50 mm)
size_mm: [100, 50]
elements:
  - type: gs1-128
    at_mm: [4, 18]
    x_mm: 0.495
    height_mm: 25
    ais: ["01", "15", "10", "3103"]
  - type: text
    at_mm: [4, 4]
    font_mm: 3
    field: descripcion
""",
        "palet_A6.yaml": """# etiqueta logística de palé A6
size_mm: [105, 148]
elements:
  - type: gs1-128
    at_mm: [5, 100]
    x_mm: 0.495
    height_mm: 32
    ais: ["00"]
""",
        "pack_qr.yaml": """# envase con QR de la cooperativa + EAN
size_mm: [58, 40]
elements:
  - type: ean13
    at_mm: [3, 12]
    x_mm: 0.33
    height_mm: 18
    field: ean
  - type: qr
    at_mm: [38, 12]
    module_mm: 0.5
    ecc: M
    field: qr_texto
""",
    }
    for k, v in T.items():
        with open(os.path.join(root, "templates", k), "w", encoding="utf-8") as fh:
            fh.write(v)
    D = {
        "zebra_gk420d.yaml": "name: Zebra GK420d (almacén)\ndpi: 203\nlabel_mm: [100, 50]\ndarkness: 22\noffset_dots: [8, -4]\nmedia: thermal-direct\n",
        "laser_oficina.yaml": "name: HP LaserJet oficina\nsheet: apli_70x37_3x8\ncalibration_mm: {dx: 0.8, dy: -1.2}\n",
        "apli_70x37_3x8.yaml": "# hoja A4 de 24 etiquetas 70 x 37 mm (sin márgenes laterales)\npage_mm: [210, 297]\nlabel_mm: [70, 37]\ncolumns: 3\nrows: 8\nmargin_top_mm: 0.5\nmargin_left_mm: 0\npitch_mm: [70, 37]\n",
    }
    for k, v in D.items():
        with open(os.path.join(root, "devices", k), "w", encoding="utf-8") as fh:
            fh.write(v)
    # --- QR / DataMatrix contents (2-D truth made by gen/ref2d.py)
    qr = [f"https://coop.example.org/p/{CHEESES[i][0]}?lote=L25-{10+i}" for i in range(4)] + \
         ["IDZ01L2503A", "0123456789012345678901234567890", "Gazta zaharra – añejo, lote L25-031", "L25-020B"]
    g1 = "1" + gtin13(rng, 10)[:-1]; g1 += gs1_check(g1)
    g2 = "1" + gtin13(rng, 14)[:-1]; g2 += gs1_check(g2)
    dm = ["01" + g1 + "10L25-031", "01" + g2 + "17251031" + "10L25020B", "IDZ-01", "L24-117B"]
    with open(os.path.join(root, "qr_textos.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(qr) + "\n")
    with open(os.path.join(root, "datamatrix_auditoria.txt"), "w", encoding="utf-8") as fh:
        fh.write("# GS1 DataMatrix para la auditoría (FNC1 al principio, como en GS1-128)\n" + "\n".join(dm) + "\n")
    # --- warehouse rejection note (s6 context) and the s10 scanner verification report
    with open(os.path.join(root, "retailer", "especificacion_etiqueta_caja.txt"), "w", encoding="utf-8") as fh:
        fh.write("""Especificación de etiqueta de caja (cadena), versión 2025
- GS1-128, dimensión X 0,42 mm, altura de barras mínima 25 mm, zonas de silencio 10X a cada lado.
- Ancho máximo de cada símbolo, zonas de silencio incluidas: 100 mm (etiqueta de 100 x 50 mm).
- Si los datos no caben en un símbolo, dos símbolos uno encima del otro, como en la etiqueta logística GS1:
  arriba (01)+(15), abajo (3103)+(10). El lote, de longitud variable, va al final.
- Texto legible debajo, con los AI entre paréntesis.
""")
    with open(os.path.join(root, "retailer", "rechazo_almacen_2025-02.txt"), "w", encoding="utf-8") as fh:
        fh.write("""Asunto: Palé rechazado – etiqueta de caja ilegible
De: recepcion@almacen.example.org

Buenos días,
el palé del 24/02 se ha rechazado en muelle. El escáner lee el código de la caja como
'01195248060001041525063010L25-0313103007850' sin separar el lote del peso; según la norma, después de un
AI de longitud variable (10) tiene que ir FNC1 si sigue otro AI. Además el código mide unos 150 mm y no
cabe en la etiqueta de 100 mm con las zonas de silencio (ver especificación).
Por favor revisen antes del próximo envío.
""")
    with open(os.path.join(root, "retailer", "informe_verificador_2025-06.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["etiqueta", "simbologia", "grado ISO", "incidencia"])
        w.writerow(["caja_100x50", "GS1-128", "C", "quiet zone izquierda 8,9X (< 10X)"])
        w.writerow(["tienda_58x40", "EAN-13", "A", ""])
        w.writerow(["pack_qr", "QR", "B", "module 0,375 mm a 203 dpi: 3 dots, no 2,96"])
        w.writerow(["palet_A6", "GS1-128", "F", "digito de control SSCC incorrecto tras reimpresión"])
        w.writerow(["auditoria_dm", "GS1 DataMatrix", "D", "FNC1 inicial ausente (lee como DataMatrix normal)"])
    with open(os.path.join(a.truth, "barcodes_1d.json"), "w", encoding="utf-8") as fh:
        json.dump(truth, fh, indent=1, ensure_ascii=False)
    print("ok", {k: len(v) for k, v in truth.items()})


if __name__ == "__main__":
    main()
