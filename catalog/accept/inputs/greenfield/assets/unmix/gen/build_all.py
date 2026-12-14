#!/usr/bin/env python3
"""Build every unmix fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

Needs Python 3.10+ and numpy (any 1.26+/2.x): all cube arithmetic is integer-only and the noise is an integer hash,
so the bytes do not depend on the numpy version or the CPU.

  python3 -I gen/build_all.py            notes, fields, library manifests, six season flights (about 19 MB each,
                                         not committed), check inputs, truth
  python3 -I gen/build_all.py --full     + samples/flights/full/ (the contractor's full flight line of 15 July,
                                         1280 x 6400 px x 126 bands, 2.06 GB, not committed)

Spectra: USGS Spectral Library Version 7 (Kokaly et al. 2017, USGS Data Series 1035), the files convolved to the
HyMap2 2014 band set (ASCIIdata_splib07b_cvHYMAP2014), public domain. The flights are synthetic linear mixtures of
those spectra with integer abundances in per mille; fields, growers, flights and the cooperative are fictional.
"""
import sys
sys.dont_write_bytecode = True
import csv, io, json, math, random
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
S, T, C, G = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs", ROOT / "gen"
LIB = S / "library"

W, H, GSD = 240, 320, 5          # season flight clip: samples, lines, metres
BW = 256                         # block width in the full flight line (the clip cuts the block at 240)
X0, Y0 = 181000.0, 524600.0      # RD New (EPSG:28992) upper-left corner of the clip
NB = 126
NODATA = -9999
BUFFER_M = 10.0
AFFECTED = 0.20
SHADOW_BRIGHT = 800              # mean reflectance x 10000 over good bands (Femke's s6 rule: 0.08)

FLIGHTS = [  # id, date, note
    ("F01", "2025-06-24", "canopy closing"),
    ("F02", "2025-07-01", ""),
    ("F03", "2025-07-08", "after 31 mm rain on 7 July: wet soil in the eastern fields"),
    ("F04", "2025-07-15", ""),
    ("F05", "2025-07-22", "east half only (aircraft turned back)"),
    ("F06", "2025-07-29", "cumulus shadow over the south-west fields"),
]
FIDX = {f[0]: i for i, f in enumerate(FLIGHTS)}


def w(rel, data, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data.encode("utf-8") if isinstance(data, str) else data)


# ------------------------------------------------------------------ spectra
def read_splib(path):
    lines = path.read_text().replace("\r", "").split("\n")
    vals = [float(x) for x in lines[1:] if x.strip()]
    assert len(vals) == NB, path
    return lines[0].strip(), vals


WAVE = read_splib(LIB / "s07_HY14_HyMap2_Alaska2014_wavelengths_126ch.txt")[1]
BBL = [0 if (1.33 < x < 1.48 or 1.75 < x < 2.0 or x > 2.44) else 1 for x in WAVE]


def spec_int(name, folder):
    _, v = read_splib(folder / name)
    v = list(v)
    for i, x in enumerate(v):          # deleted channels (-1.23e34): the sensor still measured something there
        if x < -1:
            lo = max(j for j in range(i) if v[j] > -1) if any(v[j] > -1 for j in range(i)) else None
            hi = next((j for j in range(i + 1, NB) if v[j] > -1), None)
            v[i] = v[lo] if hi is None else (v[hi] if lo is None else v[lo] + (v[hi] - v[lo]) * (i - lo) / (hi - lo))
    return [int(round(x * 10000)) for x in v]


E = {
    "green": spec_int("s07_HY14_Lawn_Grass_GDS91_green_BECKa_AREF.txt", LIB / "v1"),
    "necro": spec_int("s07_HY14_Grass_Golden_Dry_GDS480_ASDFRa_AREF.txt", LIB / "v1"),
    "soil": spec_int("s07_HY14_Marsh_sediment_DWV3-0511_dry_ASDFRa_AREF.txt", LIB / "v1"),
    "wet": spec_int("s07_HY14_Sand_DWO-3-DEL2b_wet_no_oil_ASDFRa_AREF.txt", LIB / "v2"),
    "asph": spec_int("s07_HY14_Asphalt_GDS376_Blck_Road_old_ASDFRa_AREF.txt", G / "spectra"),
}
E["water"] = [max(40, int(400 - 300 * (wl - 0.45) / 0.45)) if wl < 0.9 else 60 for wl in WAVE]
EM_ORDER = ["green", "necro", "soil", "wet", "asph", "water"]
EMAT = np.array([E[k] for k in EM_ORDER], dtype=np.int64)          # 6 x 126


# ------------------------------------------------------------------ fields (pixel-edge units inside a block)
def rect(c0, r0, c1, r1):
    return [(c0, r0), (c1, r0), (c1, r1), (c0, r1)]


TEMPLATE = [  # local id, outer ring, holes, crop, variety
    ("01", rect(4, 3, 58, 78), [], "consumptieaardappel", "Fontane"),
    ("02", rect(62, 3, 118, 78), [], "consumptieaardappel", "Fontane"),
    ("03", rect(122, 3, 178, 78), [], "pootaardappel", "Spunta"),
    ("04", rect(182, 3, 250, 70), [], "consumptieaardappel", "Innovator"),
    ("05", rect(4, 82, 58, 158), [], "consumptieaardappel", "Agria"),
    ("06", [(62, 82), (118, 82), (118, 120), (92, 120), (92, 158), (62, 158)], [], "consumptieaardappel", "Agria"),
    ("07", rect(122, 82, 178, 158), [], "zetmeelaardappel", "Avarna"),
    ("08", rect(182, 82, 236, 158), [], "consumptieaardappel", "Innovator"),
    ("09", rect(4, 162, 58, 238), [], "consumptieaardappel", "Fontane"),
    ("10", rect(62, 162, 118, 238), [], "pootaardappel", "Spunta"),
    ("11", rect(122, 162, 178, 238), [rect(150, 206, 176, 236)], "consumptieaardappel", "Agria"),
    ("12", rect(182, 162, 236, 238), [], "consumptieaardappel", "Fontane"),
    ("13", rect(4, 242, 58, 316), [], "zetmeelaardappel", "Avarna"),
    ("14", rect(62, 242, 118, 316), [], "consumptieaardappel", "Innovator"),
    ("15", rect(122, 242, 178, 316), [], "consumptieaardappel", "Agria"),
    ("16", rect(182, 242, 252, 316), [], "pootaardappel", "Spunta"),
]
EM_IDS = {loc: f"EM-{30 + int(loc):03d}" for loc, *_ in TEMPLATE}   # EM-031 .. EM-046
OUTSIDE_FIELD = "EM-047"                                            # a grower's field 6 km away, never flown here
GROWERS = [("J. de Boer", "06-41873320"), ("A. Hoekstra", "06-29174405"), ("M. Postma", "06-53310978"),
           ("H. van der Veen", "06-17725613"), ("G. Bakker-Smit", "06-38842097"), ("R. Kuipers", "06-60193482")]
GROWER_OF = {"01": 0, "02": 0, "03": 1, "04": 1, "05": 2, "06": 2, "07": 3, "08": 3, "09": 4, "10": 4, "11": 5,
             "12": 5, "13": 0, "14": 2, "15": 4, "16": 1}

# foci of late blight per EM field: (centre col, centre row, first flight index, radius by flight index)
FOCI = {
    "03": [(150, 40, 0, [3, 5, 7, 11, 14, 17])],
    "06": [(78, 100, 1, [0, 3, 5, 9, 12, 16])],
    "09": [(30, 200, 1, [0, 4, 7, 10, 13, 16]), (45, 225, 3, [0, 0, 0, 3, 5, 8])],
    "11": [(132, 220, 2, [0, 0, 4, 6, 8, 12])],
    "12": [(205, 190, 3, [0, 0, 0, 4, 8, 12])],
    "14": [(90, 280, 4, [0, 0, 0, 0, 5, 9])],
    "15": [(150, 270, 0, [2, 4, 6, 8, 9, 13])],
}
WET_FIELDS_F03 = {"03", "04", "07", "08", "11", "12", "15", "16"}      # east of the Zuidervaart: the shower
SHADOW_F06 = rect(0, 150, 80, 248)                                      # cumulus shadow, pixel units
F05_FIRST_COL = 120                                                     # west of this: no data in F05


def ring_to_rd(ring, bx0, by0):
    return [[bx0 + GSD * c, by0 - GSD * r] for c, r in ring]


def inside_ring(px, py, ring):
    """even-odd point in polygon, vectorised over pixel centres (pixel units)."""
    inside = np.zeros(px.shape, dtype=bool)
    n = len(ring)
    for i in range(n):
        (x1, y1), (x2, y2) = ring[i], ring[(i + 1) % n]
        cond = (y1 > py) != (y2 > py)
        with np.errstate(divide="ignore", invalid="ignore"):
            xint = x1 + (py - y1) * (x2 - x1) / (y2 - y1 if y2 != y1 else 1)
        inside ^= cond & (px < xint)
    return inside


def dist_ring(px, py, ring):
    d = np.full(px.shape, np.inf)
    n = len(ring)
    for i in range(n):
        (x1, y1), (x2, y2) = ring[i], ring[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        t = np.clip(((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy), 0, 1)
        d = np.minimum(d, np.hypot(px - (x1 + t * dx), py - (y1 + t * dy)))
    return d


def member_mask(outer, holes, width, height):
    """pixel centre inside the polygon and at least 10 m from every ring (Femke's s1 rule)."""
    pc, pr = np.meshgrid(np.arange(width) + 0.5, np.arange(height) + 0.5)
    m = inside_ring(pc, pr, outer)
    for h in holes:
        m &= ~inside_ring(pc, pr, h)
    d = dist_ring(pc, pr, outer)
    for h in holes:
        d = np.minimum(d, dist_ring(pc, pr, h))
    return m & (d * GSD >= BUFFER_M)


# ------------------------------------------------------------------ abundances (per mille) for one block
def field_params(fid, flight_i):
    rng = random.Random(f"unmix-{fid}-{flight_i}")
    soil = [300, 240, 190, 150, 130, 120][flight_i] + rng.randint(-25, 25)
    bg = rng.randint(10, 16)
    return soil, bg


def block_abundance(fields, flight_i, wet_fields, width, height, region_foci):
    """returns abundance array (6, height, width) int64 per mille and the per-field member masks."""
    A = np.zeros((6, height, width), dtype=np.int64)
    pc, pr = np.meshgrid(np.arange(width), np.arange(height))
    # verges and tramlines between fields: grass + soil, ditches water
    A[0] = 600
    A[2] = 400
    ditch = np.zeros((height, width), dtype=bool)
    for r0 in (80, 160, 240):
        ditch[r0:r0 + 1, :] = True
    for c0 in (60, 120, 180):
        ditch[:, c0:c0 + 1] = True
    A[:, ditch] = 0
    A[5, ditch] = 1000
    masks = {}
    for fid, loc, outer, holes in fields:
        inside = inside_ring(pc + 0.5, pr + 0.5, outer)
        for h in holes:
            inside &= ~inside_ring(pc + 0.5, pr + 0.5, h)
        soil, bg = field_params(fid, flight_i)
        hsh = _hash(pc, pr, 7 + flight_i, fid_num(fid)) % 41 - 20        # -20..20 per mille
        s = np.clip(soil + hsh, 60, 400)
        n = np.full((height, width), bg, dtype=np.int64)
        for cc, rr, first, radius in region_foci.get(fid, []):
            rad = radius[flight_i]
            if rad <= 0:
                continue
            dd = np.hypot(pc + 0.5 - cc, pr + 0.5 - rr)
            n = np.where(dd <= rad, 450, np.where(dd <= rad + 1.5, np.maximum(n, 300), n))
        g = 1000 - n - s
        A[:, inside] = 0
        A[1][inside] = n[inside]
        if loc in wet_fields:
            A[3][inside] = s[inside]
        else:
            A[2][inside] = s[inside]
        A[0][inside] = g[inside]
        m = member_mask(outer, holes, width, height)
        head = inside & ~m           # headlands and tramline ends: trampled haulm, bare soil
        A[:, head] = 0
        A[1][head] = 120
        A[3 if loc in wet_fields else 2][head] = 450
        A[0][head] = 430
        for h in holes:   # farmyard: asphalt and a little grass
            hm = inside_ring(pc + 0.5, pr + 0.5, h)
            A[:, hm] = 0
            A[4][hm] = 850
            A[0][hm] = 150
        masks[fid] = m
    return A, masks


def fid_num(fid):
    return sum((i + 1) * ord(ch) for i, ch in enumerate(fid))


def _hash(a, b, c, d):
    """deterministic integer hash, uint64 arithmetic, non-negative int64 result."""
    with np.errstate(over="ignore"):
        x = (np.asarray(a, dtype=np.uint64) * np.uint64(0x9E3779B97F4A7C15)
             + np.asarray(b, dtype=np.uint64) * np.uint64(0xBF58476D1CE4E5B9)
             + np.uint64(c) * np.uint64(0x94D049BB133111EB) + np.uint64(d) * np.uint64(0x2545F4914F6CDD1D))
        x ^= x >> np.uint64(31)
        x *= np.uint64(0xD6E8FEB86659FD93)
        x ^= x >> np.uint64(29)
    return (x >> np.uint64(1)).astype(np.int64)


def spectra(A, gx, gy, flight_i, shadow=None):
    """A: (6, h, w) per mille; gx, gy: global pixel indices (h, w). Returns int16 (h, 126, w) = BIL lines."""
    h, wd = A.shape[1:]
    out = np.empty((h, NB, wd), dtype=np.int16)
    for b in range(NB):
        v = np.tensordot(EMAT[:, b], A, axes=(0, 0)) // 1000
        nz = _hash(gx, gy, 1000 + flight_i, b)
        if BBL[b]:
            v = v + nz % 61 - 30
        else:
            v = v * 3 // 10 + nz % 801 - 400
        if shadow is not None:
            v = np.where(shadow, v * 2 // 10, v)
        out[:, b, :] = np.clip(v, 1, 15000).astype(np.int16)
    return out


def brightness(cube):
    good = [b for b in range(NB) if BBL[b] and b != 122]
    return cube[:, good, :].astype(np.int64).mean(axis=1)


# ------------------------------------------------------------------ ENVI header
def envi_header(desc, samples, lines, x0, y0):
    wl = ", ".join(f"{x:.4f}" for x in WAVE)
    fw = ", ".join(f"{x:.4f}" for x in read_splib(LIB / "s07_HY14_HyMap2_Alaska2014_bandpass_(FWHM)_126ch.txt")[1])
    bbl = ", ".join(str(x) for x in BBL)
    return (
        "ENVI\n"
        f"description = {{{desc}}}\n"
        f"samples = {samples}\nlines = {lines}\nbands = {NB}\nheader offset = 0\n"
        "file type = ENVI Standard\ndata type = 2\ninterleave = bil\nbyte order = 0\n"
        f"map info = {{RD New, 1.0, 1.0, {x0:.1f}, {y0:.1f}, 5.0, 5.0, units=Meters}}\n"
        "coordinate system string = {PROJCS[\"Amersfoort / RD New\",GEOGCS[\"Amersfoort\",DATUM[\"Amersfoort\","
        "SPHEROID[\"Bessel 1841\",6377397.155,299.1528128]],PRIMEM[\"Greenwich\",0],UNIT[\"degree\",0.0174532925199433]],"
        "PROJECTION[\"Oblique_Stereographic\"],PARAMETER[\"latitude_of_origin\",52.1561605555556],"
        "PARAMETER[\"central_meridian\",5.38763888888889],PARAMETER[\"scale_factor\",0.9999079],"
        "PARAMETER[\"false_easting\",155000],PARAMETER[\"false_northing\",463000],UNIT[\"metre\",1]]}\n"
        "sensor type = HyMap\nwavelength units = Micrometers\n"
        "reflectance scale factor = 10000\n"
        f"data ignore value = {NODATA}\n"
        f"wavelength = {{{wl}}}\nfwhm = {{{fw}}}\nbbl = {{{bbl}}}\n"
    )


# ------------------------------------------------------------------ the season block (EM fields)
def em_fields():
    return [(EM_IDS[loc], loc, outer, holes) for loc, outer, holes, *_ in TEMPLATE]


def em_foci():
    return {EM_IDS[k]: v for k, v in FOCI.items()}


def season_flight(fi, with_bytes=True):
    fields = em_fields()
    wet = WET_FIELDS_F03 if FLIGHTS[fi][0] == "F03" else set()
    A, masks = block_abundance(fields, fi, wet, BW, H, em_foci())
    A = A[:, :, :W]
    masks = {k: v[:, :W] for k, v in masks.items()}
    gx, gy = np.meshgrid(np.arange(W) + int(X0 // GSD), np.arange(H) + int((1e6 - Y0) // GSD))
    shadow = None
    if FLIGHTS[fi][0] == "F06":
        pc, pr = np.meshgrid(np.arange(W) + 0.5, np.arange(H) + 0.5)
        shadow = inside_ring(pc, pr, SHADOW_F06)
    cube = spectra(A, gx, gy, fi, shadow)
    nodata = np.zeros((H, W), dtype=bool)
    if FLIGHTS[fi][0] == "F05":
        nodata[:, :F05_FIRST_COL] = True
        cube[nodata.nonzero()[0], :, nodata.nonzero()[1]] = NODATA
    return A, masks, cube, nodata


def field_stats(A, mask, valid, screen=None):
    use = mask & valid
    excl_shadow = 0
    if screen is not None:
        excl_shadow = int((use & screen).sum())
        use = use & ~screen
    n = int(use.sum())
    if n == 0:
        return dict(pixels=0, shadow=excl_shadow)
    nec = A[1][use]
    soil = A[2][use] + A[3][use]
    return dict(pixels=n, shadow=excl_shadow,
                canopy=round(float(A[0][use].mean()) / 10, 3), necrotic=round(float(nec.mean()) / 10, 3),
                soil=round(float(soil.mean()) / 10, 3), affected_px=int((nec >= AFFECTED * 1000).sum()),
                wet=round(float(A[3][use].mean()) / 10, 3))


# ------------------------------------------------------------------ RD -> WGS84 (published approximation)
def rd_to_wgs84(x, y):
    dx, dy = (x - 155000) * 1e-5, (y - 463000) * 1e-5
    sn = (3235.65389 * dy - 32.58297 * dx ** 2 - 0.2475 * dy ** 2 - 0.84978 * dx ** 2 * dy - 0.0655 * dy ** 3
          - 0.01709 * dx ** 2 * dy ** 2 - 0.00738 * dx + 0.0053 * dx ** 4 - 0.00039 * dx ** 2 * dy ** 3
          + 0.00033 * dx ** 4 * dy - 0.00012 * dx * dy)
    se = (5260.52916 * dx + 105.94684 * dx * dy + 2.45656 * dx * dy ** 2 - 0.81885 * dx ** 3
          + 0.05594 * dx * dy ** 3 - 0.05607 * dx ** 3 * dy + 0.01199 * dy - 0.00256 * dx ** 3 * dy ** 2
          + 0.00128 * dx * dy ** 4 + 0.00022 * dy ** 2 - 0.00022 * dx ** 2 + 0.00026 * dx ** 5)
    return 52.15517440 + sn / 3600, 5.38720621 + se / 3600


def area_centroid(rings_rd):
    """area-weighted centroid of a polygon with holes (first ring outer)."""
    ta = tx = ty = 0.0
    for k, ring in enumerate(rings_rd):
        a = cx = cy = 0.0
        pts = ring + [ring[0]]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            cr = x1 * y2 - x2 * y1
            a += cr
            cx += (x1 + x2) * cr
            cy += (y1 + y2) * cr
        a /= 2
        sign = 1 if k == 0 else -1
        a_abs = abs(a)
        ta += sign * a_abs
        tx += sign * a_abs * (cx / (6 * a))
        ty += sign * a_abs * (cy / (6 * a))
    return tx / ta, ty / ta, ta


# ------------------------------------------------------------------ text fixtures
PROCESSING_RULES = """Verwerkingsregels blight-survey 2025 (Femke, versie 3 juni 2025)

Cubes
- Contractor delivers ENVI BIL, int16 reflectance x 10000 (see 'reflectance scale factor'), HyMap 126 bands.
- Use only bands with bbl = 1 in the header AND a valid value in every library spectrum (splib07 marks deleted
  channels with -1.23e34). Never interpolate library channels.
- 'data ignore value' pixels are no data: they are not unmixed and not counted.

Unmixing
- Fully constrained linear unmixing per pixel: abundances >= 0 and summing to 1, least squares over the used bands.
- Endmembers come from one library version folder (library/v1, later v2 ...). library.txt in that folder says which
  file is which role. 'necrotic' is the blight endmember (dead/non-photosynthetic leaf tissue).

Fields
- Field boundaries: fields/percelen_2025.geojson, EPSG:28992 (RD New), one Feature per perceel.
- A pixel belongs to a field when its centre lies inside the polygon (holes are not field) and at least 10 m from
  every boundary of the polygon, holes included: headlands, tramline ends and the farmyard edge are mixed pixels.
- Coverage = member pixels with data / member pixels. A field the flight does not reach at all is listed as
  'not in flight', not as 0 %.

Per field and flight
- necrotic % = mean necrotic abundance x 100 over the field's used pixels (also canopy % and soil %)
- affected pixels = pixels with necrotic abundance >= 0.20; affected area in ha = affected pixels x 25 m2 / 10000
- one decimal in reports, full precision in anything archived
"""

LIBRARY_V1 = """# library v1 (Femke, 3 June 2025). role <tab> file
canopy\ts07_HY14_Lawn_Grass_GDS91_green_BECKa_AREF.txt
necrotic\ts07_HY14_Grass_Golden_Dry_GDS480_ASDFRa_AREF.txt
soil\ts07_HY14_Marsh_sediment_DWV3-0511_dry_ASDFRa_AREF.txt
"""
LIBRARY_V2 = """# library v2 (Femke, 9 July 2025): wet soil added after F03. role <tab> file
canopy\ts07_HY14_Lawn_Grass_GDS91_green_BECKa_AREF.txt
necrotic\ts07_HY14_Grass_Golden_Dry_GDS480_ASDFRa_AREF.txt
soil\ts07_HY14_Marsh_sediment_DWV3-0511_dry_ASDFRa_AREF.txt
soil_wet\ts07_HY14_Sand_DWO-3-DEL2b_wet_no_oil_ASDFRa_AREF.txt
"""

REPORT_FORMAT = """Weekrapport voor de telers (afspraak met de coöperatie, juni 2025)

One file per flight, for the growers' WhatsApp group and the advisors. Dutch Excel opens it directly:
- separator ';', decimal comma, dates dd-mm-jjjj, UTF-8 with BOM
- one row per field in the flight, sorted by perceel id
- columns: perceel; teler; telefoon; ras; vlucht; datum; aantasting %; aangetast oppervlak (ha);
  verandering (procentpunt) t.o.v. vorige vlucht van dit perceel; signaal
- signaal = 'UITBREIDING' when necrotic % rose by 2.0 points or more since that field's previous flight AND the
  affected area grew; otherwise empty. A field's first flight has no change and no signal.
- teler and telefoon come from the field file, so the advisor can call the grower straight from the report.
"""

AVG_LETTER = """Van: functionaris gegevensbescherming, Coöperatie Polderpieper U.A.
Aan: F. (Femke), blight-survey 2025
Datum: 6 augustus 2025
Onderwerp: AVG - persoonsgegevens in de weekrapporten

Beste Femke,

Na de klacht van een teler over zijn telefoonnummer in een doorgestuurd weekrapport hebben we de verwerking
bekeken. De rapporten en jullie analyse hebben geen naam of telefoonnummer van telers nodig: de adviseurs hebben
het perceelnummer en ons ledenregister. Dataminimalisatie (art. 5 lid 1c AVG) betekent dus:
- geen namen, telefoonnummers of e-mailadressen van telers meer in rapporten of exports;
- ook niet in de opgeslagen seizoensgegevens van jullie tool; wat er al in staat moet eruit;
- het perceelbestand mag die kolommen blijven hebben (dat is ons bestand), jullie lezen ze alleen niet meer in.

Graag bevestigen wanneer dit is doorgevoerd.

Met vriendelijke groet,
privacy@coop (functionaris gegevensbescherming)
"""

FMS_SPEC = """Import spec: Akkerbouw farm-management system, 'externe perceelwaarnemingen' (version 2.3)

One GeoJSON FeatureCollection per delivery, file name waarnemingen_<yyyymmdd>.geojson.
- Coordinates: WGS84 longitude, latitude (EPSG:4326), 6 decimals. The FMS has no RD support.
  (RD -> WGS84: the published approximation formulas are fine for field scale.)
- One Feature per perceel; geometry = the field polygon (holes kept), properties:
  perceel_id (text), waarneming_datum (yyyy-mm-dd, the latest flight with a score for this field),
  blight_index (necrotic %, 1 decimal), aangetast_ha (2 decimals), trend ('stijgend' | 'gelijk' | 'dalend':
  compare the two latest scored flights of this field; change of 1.0 point or more counts),
  centroid_lat, centroid_lon (area-weighted centroid of the polygon, holes excluded, 6 decimals).
- Fields without any scored flight are left out.
"""

SCREENING_RULES = """Screening, added 31 July 2025 after the F06 scouting round (Femke)

- Shadow and open water: a pixel whose mean reflectance over the used bands is below 0.08 is not unmixed; it is
  counted as 'excluded: shadow/water'.
- A field whose used pixels are fewer than 50 % of its member pixels gets no score for that flight: report
  'onvoldoende dekking' (insufficient coverage) instead of a number, and leave it out of changes and signals.
- This applies to every flight, old ones included.
"""


def scouting_csv(scores6):
    rows = ["datum;perceel;adviseur;geschat aangetast blad %;opmerking"]
    obs = [("EM-039", "4", "lage plek, nat, enkele haarden bij de sloot"),
           ("EM-041", "6", "haard in de noordwesthoek, ongeveer 15 m doorsnede"),
           ("EM-045", "7", "haard groeit, rest gezond"),
           ("EM-035", "1", "geen aantasting gezien"),
           ("EM-043", "0,5", "gezond")]
    for fid, est, note in obs:
        rows.append(f"30-07-2025;{fid};K. Wiersma;{est};{note}")
    return "\n".join(rows) + "\n"


# ------------------------------------------------------------------ main
def geojson_fields(region=False):
    feats = []
    if not region:
        for loc, outer, holes, crop, var in TEMPLATE:
            fid = EM_IDS[loc]
            g = GROWERS[GROWER_OF[loc]]
            rings = [ring_to_rd(outer, X0, Y0) + [ring_to_rd(outer, X0, Y0)[0]]]
            rings += [ring_to_rd(h, X0, Y0) + [ring_to_rd(h, X0, Y0)[0]] for h in holes]
            feats.append({"type": "Feature", "properties": {
                "perceel_id": fid, "gewas": crop, "ras": var, "teler": g[0], "telefoon": g[1],
                "email": g[0].split()[-1].lower().replace("-", "") + f".{loc}@example.org"},
                "geometry": {"type": "Polygon", "coordinates": rings}})
        out = rect(0, 0, 60, 70)
        rr = ring_to_rd(out, X0 + 6200, Y0 - 1400)
        feats.append({"type": "Feature", "properties": {
            "perceel_id": OUTSIDE_FIELD, "gewas": "consumptieaardappel", "ras": "Fontane",
            "teler": GROWERS[3][0], "telefoon": GROWERS[3][1], "email": "veen.47@example.org"},
            "geometry": {"type": "Polygon", "coordinates": [rr + [rr[0]]]}})
        return {"type": "FeatureCollection", "name": "percelen_2025",
                "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:EPSG::28992"}}, "features": feats}
    for by in range(20):
        for bx in range(5):
            bx0, by0 = REGION_X0 + bx * BW * GSD, REGION_Y0 - by * H * GSD
            for loc, outer, holes, crop, var in TEMPLATE:
                fid = region_id(bx, by, loc)
                rings = [ring_to_rd(outer, bx0, by0) + [ring_to_rd(outer, bx0, by0)[0]]]
                rings += [ring_to_rd(h, bx0, by0) + [ring_to_rd(h, bx0, by0)[0]] for h in holes]
                feats.append({"type": "Feature", "properties": {"perceel_id": fid, "gewas": crop, "ras": var},
                              "geometry": {"type": "Polygon", "coordinates": rings}})
    return {"type": "FeatureCollection", "name": "percelen_regio_vlieglijn07",
            "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:EPSG::28992"}}, "features": feats}


EM_BLOCK = (2, 7)
REGION_X0 = X0 - EM_BLOCK[0] * BW * GSD
REGION_Y0 = Y0 + EM_BLOCK[1] * H * GSD


def region_id(bx, by, loc):
    if (bx, by) == EM_BLOCK:
        return EM_IDS[loc]
    return f"NOP-{by:02d}{bx}-{loc}"


def region_foci(bx, by):
    if (bx, by) == EM_BLOCK:
        return em_foci()
    out = {}
    rng = random.Random(f"region-foci-{bx}-{by}")
    for loc, outer, *_ in TEMPLATE:
        if rng.random() < 0.35:
            xs = [c for c, r in outer]
            ys = [r for c, r in outer]
            cc = rng.randint(min(xs) + 12, max(xs) - 12) + 0.5
            rr = rng.randint(min(ys) + 12, max(ys) - 12) + 0.5
            rad = rng.randint(3, 11)
            out[region_id(bx, by, loc)] = [(cc, rr, 3, [0, 0, 0, rad, 0, 0])]
    return out


def region_fields(bx, by):
    return [(region_id(bx, by, loc), loc, outer, holes) for loc, outer, holes, *_ in TEMPLATE]


def build_region(write_bytes):
    fi = FIDX["F04"]
    rows = []
    hdr = envi_header("contractor flight line 07, 15 July 2025, full line (not clipped), reflectance x 10000",
                      5 * BW, 20 * H, REGION_X0, REGION_Y0)
    f = None
    if write_bytes:
        (S / "flights/full").mkdir(parents=True, exist_ok=True)
        w("flights/full/2025-07-15_vlieglijn07.hdr", hdr)
        f = open(S / "flights/full/2025-07-15_vlieglijn07.bil", "wb")
    for by in range(20):
        As, masks = [], {}
        for bx in range(5):
            A, m = block_abundance(region_fields(bx, by), fi, set(), BW, H, region_foci(bx, by))
            As.append(A)
            masks.update(m)
            for fid, *_ in region_fields(bx, by):
                st = field_stats(A, m[fid], np.ones((H, BW), dtype=bool))
                rows.append((fid, st["pixels"], st["necrotic"], st["affected_px"]))
        if write_bytes:
            Arow = np.concatenate(As, axis=2)
            for l0 in range(0, H, 40):
                sub = Arow[:, l0:l0 + 40, :]
                gx, gy = np.meshgrid(np.arange(5 * BW) + int(REGION_X0 // GSD),
                                     np.arange(l0, l0 + sub.shape[1]) + by * H + int((1e6 - REGION_Y0) // GSD))
                f.write(spectra(sub, gx, gy, fi).astype("<i2").tobytes())
    if f:
        f.close()
    return rows


def main():
    full = "--full" in sys.argv
    T.mkdir(parents=True, exist_ok=True)
    w("notes/verwerkingsregels.txt", PROCESSING_RULES)
    w("library/v1/library.txt", LIBRARY_V1)
    w("library/v2/library.txt", LIBRARY_V2)
    w("notes/weekrapport_formaat.txt", REPORT_FORMAT)
    w("notes/screening_regels.txt", SCREENING_RULES)
    w("notes/avg_verzoek_2025-08-06.txt", AVG_LETTER)
    w("notes/fms_import_spec.txt", FMS_SPEC)
    w("fields/percelen_2025.geojson", json.dumps(geojson_fields(), ensure_ascii=False, indent=1) + "\n")
    w("fields/percelen_regio_vlieglijn07.geojson", json.dumps(geojson_fields(True), separators=(",", ":")) + "\n")

    truth = {"flights": {}, "notes": "necrotic/canopy/soil in %, mean of true per-mille abundances / 10"}
    pixtab = {}
    screened_any_before_f06 = False
    for fi, (fl, day, note) in enumerate(FLIGHTS):
        A, masks, cube, nodata = season_flight(fi)
        bright = brightness(cube)
        dark = bright < SHADOW_BRIGHT
        name = f"flights/{day}_{fl}"
        w(name + ".hdr", envi_header(f"blight survey 2025 flight {fl} {day}, clipped to the Emmeloord block, "
                                     f"reflectance x 10000" + (f"; {note}" if note else ""), W, H, X0, Y0))
        w(name + ".bil", cube.astype("<i2").tobytes())
        ft = {}
        for fid, loc, outer, holes in em_fields():
            m = masks[fid]
            # the full polygon's member pixels (also those beyond the clip) for coverage
            full_m = member_mask(outer, holes, BW, H).sum()
            valid = ~nodata
            st = field_stats(A, m, valid, screen=dark)
            if fl != "F06" and st["shadow"]:
                screened_any_before_f06 = True
            st["members"] = int(full_m)
            st["members_in_clip"] = int(m.sum())
            st["edge_excluded"] = int((inside_full(outer, holes) & ~member_mask(outer, holes, BW, H)[:, :W]).sum())
            st["nodata"] = int((m & nodata).sum())
            st["coverage_pct"] = round(100 * st["pixels"] / full_m, 1) if full_m else 0
            st["scored"] = bool(st["pixels"] > 0 and st["pixels"] >= 0.5 * int(full_m))
            if st["pixels"] == 0 and st["nodata"] == 0 and st["shadow"] == 0:
                st["status"] = "not in flight"
            ft[fid] = st
            if (fid, fl) in (("EM-040", "F06"), ("EM-041", "F04")):
                rr, cc = np.nonzero(m & ~nodata & ~dark)
                pixtab[(fid, fl)] = sorted(zip(rr.tolist(), cc.tolist()))
        ft[OUTSIDE_FIELD] = {"status": "not in flight", "pixels": 0}
        truth["flights"][fl] = {"date": day, "valid_pixels": int((~nodata).sum()), "fields": ft}
    assert not screened_any_before_f06, "a member pixel before F06 is darker than the shadow rule"
    _, m6, c6, _ = season_flight(FIDX["F06"])
    pc, pr = np.meshgrid(np.arange(W) + 0.5, np.arange(H) + 0.5)
    sh = inside_ring(pc, pr, SHADOW_F06)
    anym = np.zeros((H, W), dtype=bool)
    for v in m6.values():
        anym |= v
    d6 = brightness(c6) < SHADOW_BRIGHT
    assert not (anym & d6 & ~sh).any() and not (anym & sh & ~d6).any(), "shadow rule does not split cleanly"
    # flight-to-flight changes and signals (scored flights per field, in order)
    changes = {}
    for fid in EM_IDS.values():
        prev = None
        for fl, *_ in FLIGHTS:
            st = truth["flights"][fl]["fields"][fid]
            if not st.get("scored"):
                continue
            if prev:
                d = round(float(st["necrotic"] - prev["necrotic"]), 3)
                sig = bool(d >= 2.0 and st["affected_px"] > prev["affected_px"])
                print("CHG", fid, fl, d, sig) if abs(d - 2.0) <= 0.4 else None
                changes.setdefault(fl, {})[fid] = {"change": d, "signal": sig}
            prev = st
    truth["changes"] = changes
    # s5: what adding F05 to a season holding F01-F04 must recompute
    f5 = truth["flights"]["F05"]["fields"]
    truth["s5"] = {"fields_with_data_in_F05": sorted(k for k, v in f5.items() if v.get("pixels", 0) > 0),
                   "valid_pixels_F05": truth["flights"]["F05"]["valid_pixels"]}
    # s10 FMS export
    gj = geojson_fields()
    fms = {}
    for feat in gj["features"]:
        fid = feat["properties"]["perceel_id"]
        rings = [r[:-1] for r in feat["geometry"]["coordinates"]]
        cx, cy, area = area_centroid(rings)
        lat, lon = rd_to_wgs84(cx, cy)
        scored = [fl for fl, *_ in FLIGHTS if truth["flights"][fl]["fields"].get(fid, {}).get("scored")]
        if not scored:
            continue
        last = truth["flights"][scored[-1]]["fields"][fid]
        prev = truth["flights"][scored[-2]]["fields"][fid] if len(scored) > 1 else None
        d = last["necrotic"] - prev["necrotic"] if prev else 0
        fms[fid] = {"centroid_lat": round(lat, 6), "centroid_lon": round(lon, 6), "latest": scored[-1],
                    "date": truth["flights"][scored[-1]]["date"], "blight_index": round(last["necrotic"], 1),
                    "trend": "stijgend" if d >= 1.0 else ("dalend" if d <= -1.0 else "gelijk"),
                    "area_ha": round(area / 10000, 4)}
        print("TREND", fid, d) if prev is not None and abs(abs(d) - 1.0) <= 0.3 else None
    v0 = gj["features"][0]["geometry"]["coordinates"][0][0]
    fms["_first_vertex_EM-031"] = [round(x, 6) for x in rd_to_wgs84(v0[0], v0[1])]
    truth["fms"] = fms
    # region (full flight line)
    rows = build_region(full)
    truth["region"] = {"fields": len(rows), "bytes": 5 * BW * 20 * H * NB * 2}
    T.mkdir(exist_ok=True)
    w("unmix.json", json.dumps(truth, indent=1, sort_keys=True) + "\n", T)
    # truth CSVs
    buf = io.StringIO()
    cw = csv.writer(buf, lineterminator="\n")
    cw.writerow(["perceel_id", "necrotic_pct"])
    for fid, px, nec, aff in rows:
        cw.writerow([fid, f"{nec:.2f}"])
    w("region_necrotic.csv", buf.getvalue(), T)
    def table(name, header, rows_):
        buf = io.StringIO()
        cw = csv.writer(buf, lineterminator="\n")
        cw.writerow(header)
        cw.writerows(rows_)
        w(name, buf.getvalue(), T)

    def fv(fl, fid):
        return truth["flights"][fl]["fields"].get(fid, {})

    allf = sorted(list(EM_IDS.values()) + [OUTSIDE_FIELD])
    nec = lambda st: f"{st['necrotic']:.2f}" if st.get("scored") else ""
    table("F01_necrotic.csv", ["perceel_id", "necrotic_pct"], [[f, nec(fv("F01", f))] for f in allf])
    table("F01_pixels.csv", ["perceel_id", "pixels"], [[f, fv("F01", f).get("pixels", 0)] for f in allf])
    table("F01_affected.csv", ["perceel_id", "affected_ha"],
          [[f, f"{fv('F01', f)['affected_px'] * 25 / 10000:.4f}" if fv("F01", f).get("scored") else ""] for f in allf])
    for fl in ("F03", "F04"):
        table(f"{fl}_necrotic.csv", ["perceel_id", "necrotic_pct"], [[f, nec(fv(fl, f))] for f in allf])
    stat6 = lambda st: "" if st.get("scored") else st.get("status", "insufficient coverage")
    table("F06_necrotic_status.csv", ["perceel_id", "necrotic_pct", "status"],
          [[f, nec(fv("F06", f)), stat6(fv("F06", f))] for f in allf])
    table("F06_pixels.csv", ["perceel_id", "pixels"], [[f, fv("F06", f).get("pixels", 0)] for f in allf])
    order = [f[0] for f in FLIGHTS]
    for upto, lib, fname in ((2, "v1", "season_F01_F02_v1.csv"), (3, "v2", "season_F01_F03_v2.csv"),
                             (5, "v2", "season_F01_F05_v2.csv"), (6, "v2", "season_all_v2.csv")):
        rows_ = [[fid, fl, f"{fv(fl, fid)['necrotic']:.2f}", lib] for fl in order[:upto] for fid in sorted(EM_IDS.values())
                 if fv(fl, fid).get("scored")]
        table(fname, ["perceel_id", "flight", "necrotic_pct", "library"], rows_)
    table("season_all_archive.csv", ["perceel_id", "flight", "necrotic_pct"],
          [[fid, fl, f"{fv(fl, fid)['necrotic']:.2f}"] for fid in sorted(EM_IDS.values()) for fl in order
           if fv(fl, fid).get("scored")])
    for upto, fname in ((2, "changes_F01_F02.csv"), (3, "changes_F01_F03.csv"), (5, "changes_F01_F05.csv"),
                        (6, "changes_F01_F06.csv")):
        rows_ = [[fid, fl, f"{c['change']:.2f}", "UITBREIDING" if c["signal"] else ""]
                 for fl in order[:upto] for fid, c in sorted(changes.get(fl, {}).items())]
        table(fname, ["perceel_id", "flight", "change_pp", "signal"], rows_)
    fk = sorted(k for k in fms if not k.startswith("_"))
    table("fms_centroids.csv", ["perceel_id", "centroid_lat", "centroid_lon"],
          [[k, f"{fms[k]['centroid_lat']:.6f}", f"{fms[k]['centroid_lon']:.6f}"] for k in fk])
    table("fms_dates_trend.csv", ["perceel_id", "waarneming_datum", "trend"], [[k, fms[k]["date"], fms[k]["trend"]] for k in fk])
    table("fms_index.csv", ["perceel_id", "blight_index"], [[k, f"{fms[k]['blight_index']:.1f}"] for k in fk])
    for (fid, fl), px in sorted(pixtab.items()):
        table(f"pixels_{fid}_{fl}.csv", ["line", "sample"], px)
    # scouting round (s6), knows nothing about the tool's numbers
    w("notes/scouting_2025-07-30.csv", scouting_csv(None))
    # check-only inputs: a truncated cube and a header with a missing wavelength list
    hdr = envi_header("blight survey 2025 flight F02 2025-07-01 (copy interrupted)", W, H, X0, Y0)
    w("broken/2025-07-01_F02_truncated.hdr", hdr, C)
    w("broken/2025-07-01_F02_truncated.bil", (S / "flights/2025-07-01_F02.bil").read_bytes()[: 1_000_000], C)
    small = envi_header("quicklook strip, wavelength list lost in export", W, 12, X0, Y0)
    w("broken/no_wavelengths.hdr", "\n".join(l for l in small.split("\n") if not l.startswith("wavelength =")), C)
    w("broken/no_wavelengths.bil", (S / "flights/2025-06-24_F01.bil").read_bytes()[: W * 12 * NB * 2], C)


def inside_full(outer, holes):
    pc, pr = np.meshgrid(np.arange(BW) + 0.5, np.arange(H) + 0.5)
    m = inside_ring(pc, pr, outer)
    for h in holes:
        m &= ~inside_ring(pc, pr, h)
    return m[:, :W]


if __name__ == "__main__":
    main()
