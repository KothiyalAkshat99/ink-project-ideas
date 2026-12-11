# labelforge assets — the dairy's labels/ folder

Everything is generated. All GTINs, GTIN-14 case codes and SSCCs use GS1 prefix **952** (GS1's reserved prefix for
demonstrations and examples) with a made-up company number 4806, so no real company's numbers appear. Retailer and
warehouse are unnamed ("la cadena", `almacen.example.org`).

Regenerate:
```
python3 -I gen/labelgen.py --seed 4806 --out samples --truth truth          # stdlib only
python3 -I gen/enrich.py --out samples --truth truth                         # stdlib only (enrichment 2026-12-07, after labelgen)
<venv with segno 1.6.6 + ppf-datamatrix 0.2>/bin/python -I gen/ref2d.py --out samples --truth truth
<same venv>/bin/python -I gen/ref2d_enrich.py --out samples --truth truth    # after enrich.py
```
(venv offline: `uv venv venv && VIRTUAL_ENV=$PWD/venv uv pip install --offline segno==1.6.6 ppf-datamatrix==0.2`.)

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/labels/old_tool_export/ARTICULOS.CSV` | product list from the expired Windows label tool: cp1252, `;`, CRLF, decimal comma, `€` in the price column, ½/ñ in names; 8 cheeses + a 12-digit code (add check digit), a 13-digit code with a wrong check digit (refuse), an EAN-8 and a UPC-A for the US importer | s1 | generated (seed 4806) | own (CC0) | 1 KB | |
| `samples/labels/lots.txt` | internal lot codes: normal, `LAÑO-25-07` (non-ASCII → refuse/transliterate), `L25-^044`, a 25-char lot | s2 | generated | CC0 | <1 KB | |
| `samples/labels/templates/*.yaml` (5) | label templates in mm; `lote_interno.yaml` has the typo `heigth_mm` (KnownFields error with line number); case, pallet A6, shop, QR pack | s1–s6 | generated | CC0 | 3 KB | |
| `samples/labels/devices/*.yaml` (3) | thermal label printer 203 dpi profile (darkness, dot offsets), office laser with calibration dx/dy, Apli-style A4 3×8 70×37 mm sheet | s3, s5 | generated | CC0 | 1 KB | |
| `samples/labels/retailer/especificacion_etiqueta_caja.txt` | retailer spec: GS1-128 at X 0.42 mm, 10X quiet zones, ≤ 100 mm per symbol, two stacked symbols (01)+(15) / (3103)+(10) with the lot last | s6 (X2) | generated | CC0 | 1 KB | |
| `samples/labels/retailer/rechazo_almacen_2025-02.txt` | warehouse rejection: missing FNC1 after the lot, symbol too wide | s6 context | generated | CC0 | 1 KB | |
| `samples/labels/retailer/cajas_cadena_semana10.csv` | 24 case rows: GTIN-14, lot (variable), best-before YYMMDD (≈ 20 % with DD=00), net kg with 3 decimals (decimal comma) | s6 | generated | CC0 | 1 KB | |
| `samples/labels/retailer/palets_ejemplo.txt` | 3 correct SSCCs from the warehouse (extension digits 0/3/9) | s7 | generated | CC0 | <1 KB | |
| `samples/labels/bascula_cunas.csv` | weighed wedges (grams, €/kg) from the scale | s7 | generated | CC0 | 1 KB | |
| `samples/labels/qr_textos.txt` | 8 QR payloads: URL (byte), numeric-only, alnum, UTF-8 with `–`/ñ, mixed | s4 | generated | CC0 | <1 KB | |
| `samples/labels/datamatrix_auditoria.txt` | 2 GS1 DataMatrix element strings (FNC1 first) + 2 plain | s8 | generated | CC0 | <1 KB | |
| `samples/labels/runs/run-2025-03-1{0..3}.csv` | morning production runs (template, article, lot, best-before dd/mm/yyyy, kg, copies); the 03-11 file has `9,8,1` on line 117; 03-12 has 5,000 rows | s9 | generated | CC0 | 330 KB | |
| `samples/labels/retailer/informe_verificador_2025-06.csv` | scanner-verifier grades (C quiet zone, B 203-dpi module rounding, F SSCC after reprint, D missing FNC1 in DataMatrix) | s10 audit week | generated | CC0 | <1 KB | |
| `truth/barcodes_1d.json` | EAN-13/EAN-8/UPC-A module strings; Code 128 set-B and optimal codewords + module counts (SHIFT not used; none of the data has lower case/control chars, so SHIFT never helps); per case row the single 4-AI symbol, symbol 1 (01+15), symbol 2 lot-last and lot-first, each with set-B and optimal widths at X 0.42 (set B never fits 100 mm, optimal always does); SSCC check digits; refused inputs with reasons; the bad run line | s1, s2, s6, s7, s9 | generator | — | 35 KB | own GS1 mod-10 and a DP over sets A/B/C |
| `truth/barcodes_2d.json` | QR matrices (ECC M, version, mask) and plain DataMatrix matrices | s4, s8 | segno 1.6.6 (BSD), ppf-datamatrix 0.2 (MIT), QA side only | — | 30 KB | `gen/ref2d.py` |

| `samples/labels/usa_minipacks.txt` | 5 UPC-A numbers for the US mini pack: 4 zero-suppressible, 1 not (USA-01) | s1 stretch (UPC-E) | generated | CC0 | <1 KB | enrich.py |
| `samples/labels/lotes_produccion.csv` | lot; article; production date: 2025-02-28 (+90), 2024-02-28 (+1), 2025-01-31 (+30), a year-end and a leap-span row; `L25_052` (`_` refused by Code 39) and lowercase `l25-060` | s2 (new) | generated | CC0 | <1 KB | enrich.py |
| `samples/labels/templates/lote_fecha.yaml` | lot label with `shelf_days` per article, `date_format: DD/MM/YYYY`, Code 128 + Code 39 + date text (valid YAML; `lote_interno.yaml` keeps its typo untouched) | s2 (new) | generated | CC0 | <1 KB | enrich.py |
| `samples/labels/estanterias_camara.txt` | 5 numeric rack tags, 2 of odd length | s2 stretch (ITF) | generated | CC0 | <1 KB | enrich.py |
| `samples/labels/hoja_pedido.csv` | Friday order: 12 rows plantilla;codigo;cantidad, EAN + lot templates mixed, one 0 quantity (line 5); 70 labels | s3 (new) | generated | CC0 | <1 KB | enrich.py |
| `samples/labels/devices/carta_3x10_67x25.yaml` | US Letter 3×10 sheet, 66.675×25.4 mm, pitch 69.85×25.4 (inch-exact) | s3 stretch | generated | CC0 | <1 KB | enrich.py |
| `samples/labels/devices/label_printer_300dpi.yaml` | 300-dpi label printer, 100×50 mm, darkness 18, offset [12, 6], thermal-transfer, 4 ips | s5 (new) | generated | CC0 | <1 KB | enrich.py |
| `samples/labels/retailer/lecturas_escaner.txt` | 9 scanner reads for `check`: bracketed, raw with GS (0x1D byte), raw lot-last, wrong GTIN check, month 13, lot > 20, raw missing GS, unknown AI (05), DD=00 ok | s6 (new) | generated | CC0 | <1 KB | enrich.py |
| `samples/labels/retailer/lecturas_escaner_fechas.txt` | AI 11/17 reads: 17 before 11, valid pair, 30 Feb | s6 stretch | generated | CC0 | <1 KB | enrich.py |
| `samples/labels/retailer/especificacion_itf14_distribuidor2.txt` | 2nd distributor: ITF-14, X 0.50 mm, ratio 3:1, 10X quiet, 2X bearer | s6 (new) | generated | CC0 | <1 KB | enrich.py |
| `samples/labels/mostrador_precios.csv` | deli prices: 12 rows article;price (decimal comma), 999,99 at the limit, 1049,50 over it | s7 (new) | generated | CC0 | <1 KB | enrich.py |
| `samples/labels/dm_grids/dm_01..13.txt` | 0/1 grids from the audit app: 6 clean (4 GS1, 2 plain), 6 damaged within RS capacity, 1 past capacity (dm_13) | s8 (new) | own ECC200 encoder `gen/dm200.py`, damage seeds 48064/48065 | CC0 | 4 KB | enrich.py |
| `truth/articulos_utf8.csv` | expected UTF-8 export of ARTICULOS.CSV (cp1252 decoded, CRLF→LF) | s1 (new) | decoded from the written file | — | 1 KB | enrich.py |
| `truth/enrich_2026-12-07.json` | keys s1 (check_report, utf8_export, magnification, stretch_upce/bwr/svg_names), s2 (code39, best_before, stretch_full_ascii, stretch_itf_racks), s3 (calibration_page, order, stretch_letter, stretch_skip_7_12), s5 (dots 203/300, positions, profile ZPL values, stretch_fh_hex), s6 (check, itf14, stretch_dates, stretch_digital_link), s7 (content_symbol(+more), price_ean, stretch_reserve_40, stretch_lb), s8 (dm_grids, forced_size, stretch_text_encodation), s9 (dry-run per run), s10 (audit_muestra_zpl) | s1–s10 (new + stretch) | generator reference code (Decimal/Fraction, own parsers/encoders) | — | 55 KB | enrich.py |
| `truth/barcodes_2d_enrich.json` | QR at L/Q/H (matrices; M stays in barcodes_2d.json), `--info` per level (version, mode, mask, modules, mm at 0.5), smallest version / forced-version refusal, ECI "Idiazábal", Micro QR `L25-031-0412` (M3-L), dm200 ↔ ppf cross-check | s4 (new + stretch), s8 | segno 1.6.6, ppf-datamatrix 0.2 | — | 37 KB | ref2d_enrich.py |
| `truth/hidden/hoja_pedido_{decimal,negativa}.csv` | hidden variants: `2,5` on line 8, `-3` on line 11 → refused with line | s3 (new) | generated | — | <1 KB | enrich.py |
| `truth/hidden/audit_muestra.zpl` | ZPL with a 9.0X left quiet zone (flag), a 20X one and a QR, for `audit` | s10 (new) | hand-built, quiet zones by construction | — | <1 KB | enrich.py |

Totals: samples 0.35 MB (21 files), truth 70 KB (before enrichment); after: samples 0.37 MB (46 files), truth 0.19 MB.

### Enrichment 2026-12-07
Added by `gen/enrich.py` (own seeds 48062–48065, stdlib) + `gen/dm200.py` (own ECC200 encoder/decoder: ASCII
encodation, 253-state pads, RS over GF(256)/301, Annex F placement, bounded-distance BM decoder) + `gen/ref2d_enrich.py`.
Every file from before is byte-identical (sha256 checked) and two full regenerations are identical. No earlier input was
edited: the plan's s2 fixture line asks for `shelf_days` in `lote_interno.yaml` and a date column in `lots.txt`; those
went into the new `templates/lote_fecha.yaml` and `lotes_produccion.csv` instead (s2 prompt should name them).
dm200 matches ppf-datamatrix bit for bit on all plain grids (and was fuzzed: 300 random strings, injected ≤ t errors all
corrected); GS1 grids are FNC1 (232) first.

Hand-checked: Code 39 check of L24-117B = `/` (21+2+4+36+1+1+7+11 = 83, 83 mod 43 = 40); price EAN 0310 @ 12,85 →
2200310012856 (weighted sum 44 → 6); IDZ-09 right digit 2 (952480600031 → sum 58 → 2), MUE-01 → 9524806000992;
2025-02-28+90 = 2025-05-29, 2024-02-28+1 = 2024-02-29, 2025-01-31+30 = 2025-03-02; 70 mm = 198.425 pt; X 0.33 at
300 dpi = 3.898 → 4 dots = 0.339 mm; QR `IDZ01L2503A` at H = version 2 → 33 modules with quiet → 16.5 mm; UPC-E
085200000418 → 08504128 (rule "mfr ends 200, product 00041").

Notes for checkers: 203 dpi uses the thermal printer's 8 dots/mm (800×400, as the check says) while the 300-dpi check uses
mm × 300/25.4 (1181×591; 1200×600 if 12 dots/mm is used, also recorded). s9 dry-run truth assumes next serial 5000 and
one SSCC per palet_A6 row (copies repeat it); the per-copy count is given as the alternative. The s10 "8.9X" is the
program's own pre-fix output, not a fixture; `audit_muestra.zpl` gives a by-construction 9.0X case instead. The s3
mixed sheet puts `tienda_58x40` (40 mm tall) on 37 mm stickers: a pre-existing plan quirk, left as is.
Stretch items needing no fixture (rotation, Flate, preview outlines, merged QR path, ^DF/^XF, two-line HRI, Base256,
void/resume, page preview/health) have no truth beyond decode/self-consistency.

Checker notes: optimal Code 128 encodings are not unique, so compare module counts/width and decode, not codeword
lists. QR: segno uses one mode per segment run as it chooses; if the product's mixed-segment optimiser picks a smaller
version, compare by decoding (both must be valid and the product's version ≤ reference). GS1 DataMatrix truth is
"decodes to the element string with FNC1 first", not a stored matrix.

Gaps: the variable-measure EAN layout is Marta's own (28 + 5-digit article + 5-digit grams + check digit, no internal
price check digit), stated in the s7 prompt, so its truth is plain GS1 mod-10 (e.g. 248 g of 0310 → 2800310002484). Nothing is scanned:
bug reports carry the decoded text inline (persona guard).

## Port to the green-field pipeline (2026-12-11)

Ported unchanged (every file byte-identical). All of it is small, so everything is committed (`MANIFEST.json`:
sha256 + make command per file). Added:

| File | What | How made |
|---|---|---|
| `gen/check_truth.py` | writes `truth/checks.json` (flat per-spec truth: module strings, check-digit cases, widths, QR info, grid results, label counts) and copies the hidden check-time inputs to `check_inputs/` | hand-written, stdlib |
| `truth/checks.json` | flat check truth for s1–s10 | `python3 -I gen/check_truth.py --assets .` (after the four generators) |
| `check_inputs/hoja_pedido_decimal.csv`, `hoja_pedido_negativa.csv`, `audit_muestra.zpl` | copies of `truth/hidden/*` so check specs can name them as inputs (specs may read any folder but truth/ and gen/); inputs, not answers | same script |

**`check_inputs/` is never staged on the machine before checks:** it is not under `samples/`, no session lists it as a fixture, and only the hidden-check stage copies these files (into its own stage dir) when a spec names them.

**Regeneration check (2026-12-11):** `labelgen.py` + `enrich.py` (stdlib) in a scratch folder reproduce every sample
and the 1-D / enrichment truth byte for byte. `ref2d.py` / `ref2d_enrich.py` need segno 1.6.6 + ppf-datamatrix 0.2,
which are not installed on this machine (no downloads allowed), so the 2-D truth was not re-run here; its hashes are
from the original build.

**Web replacement:** the s10 chi run page is a terminal menu now; no asset changes (the menu checks reuse the stored
runs 03-11 and 03-13).
