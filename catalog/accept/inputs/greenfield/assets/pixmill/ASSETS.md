# pixmill assets (internal, local only)

Graça's folders for the local-history society: album-card and loose-print scans, colour photographs from families'
phones and an old parish website, and everything the society's scanner/donors produced (16-bit TIFF masters,
ICC-tagged files, rotated phone photos, broken JPEGs, odd folder names), plus the s7 newspaper page and bulk test folder.

**The pictures are real.** Every master is cut from 34 real originals, all public domain or CC0, listed one by one
(Commons page, download URL, author, licence, sha256) in `gen/originals.tsv`:
- 12 album-card scans of Emilio Biel's 1885 album "20 phot. de Porto et des environs" (BnF scans on Wikimedia
  Commons; Biel died 1915, public domain; the 8 cards with people are left out) and 9 loose prints: 8 Biel
  railway/bridge photographs of the Douro and Tua lines and an old postcard of the D. Maria Pia bridge (public domain);
- 12 CC0 colour photographs from Wikimedia Commons, taken in Porto and northern Portugal (8 from Thierry Marthy's
  "Porto Portugal 2016" set, the Foz lighthouse, the Douro mouth, a brick espigueiro in Vale de Cambra, a foggy day
  over the Porto roofs) plus one hat stall (Wilfredo Rodríguez); Commons' standard 1920 px renditions were
  downloaded (the full originals were rate-limited), the CC0 dedication covers them;
- "A Estação, Jornal Illustrado para a Familia" No. 14, 31 July 1890 (PDF of the page scans, public domain): pages 3–4
  become the s7 newspaper.
No identifiable private person is the subject of any picture. Camera makes/models and scanner software inside the
EXIF/TIFF tags are the real devices a society like this meets (Canon EOS 450D, Canon PowerShot A570 IS,
NIKON COOLPIX P100, Samsung/Xiaomi/Apple/Motorola phones, EPSON Scan, SilverFast 8); the tags are written by the
generators, not copied from the originals.

**No network at generation time.** The originals are downloaded once (done 2026-12-11) and kept in the team's
originals store: folder `originals/pixmill/` in the enrichment tools area next to the ink-ideas checkouts (34 files,
~37 MB). `gen/restore_originals.py --from <that folder>` copies them into this assets folder's `originals/`
(gitignored, MANIFEST `committed:false` with source URL + licence per file) and checks every sha256; everything else
is rebuilt from there. If the store is lost, `gen/originals.tsv` has the URLs to rebuild it by hand.

| Files | Purpose (sessions / checks) | Source | Licence | Size | How made |
|---|---|---|---|---|---|
| `originals/` (34 files, see `gen/originals.tsv`) | the real pictures everything is cut from; never staged | Wikimedia Commons (BnF scans, Flickr CC0 uploads, an 1890 PDF) | public domain / CC0 (per file in the table and in MANIFEST) | 37.4 MB | downloaded once 2026-12-11; restored from the team store by `gen/restore_originals.py` (sha256 checked) |
| `samples/_sources/scans/album_01.jpg` … `album_12.jpg` | album cards: source of the s1/s2/s4/s5/s8/s9/s10 masters and the 12 s9 album-card scans | `gen/make_sources.py` | public domain (Emilio Biel, 1885) | 20.5 MB with the vistas | byte copies of the Biel album-card scans, ~3720×3000 |
| `samples/_sources/scans/vista_01.jpg` … `vista_09.jpg` | loose prints (s3 photos, s5 negative, s9 decoy, s10 NFD folder) | `gen/make_sources.py` | public domain (Biel; `vista_05` an old postcard) | (in the 20.5 MB) | byte copies, 847×655 … 1600×1193 |
| `samples/_sources/photos/foto_01.png` … `foto_12.png` | colour photographs: s1/s2/s3/s4/s6/s9 content | `gen/make_sources.py` | CC0 | 8.8 MB | EXIF-upright, centre 3:2 crop, Lanczos to 768×512; `foto_11` is the foggy day (near-white sky, s9 full-bleed decoy) |
| `samples/_sources/jornal/pagina_3.jpg`, `pagina_4.jpg` | the s7 newspaper spread | `gen/make_sources.py` | public domain (A Estação, 1890) | 1.1 MB | JPEG streams extracted byte-exact from the PDF |
| `samples/masters/s1/` 13 PNG + 9 TIFF | s1 decode/encode + fit-inside resize: 8/16-bit, gray/gray+alpha/RGB/RGBA/palette, Adam7, all 5 filters; TIFF II/MM, none/LZW/LZW+predictor 2/PackBits, strips, ExtraSamples | `gen/make_pixmill.py` (seed 1890) via `gen/imgio.py` (own PNG/TIFF writer) | derived from PD/CC0 | 26.2 MB | crops/scales of the sources; TIFF Software tag "EPSON Scan" |
| `samples/masters/s1/diff/a.png`, `b.png` | s1 `diff` check: max 10, RMSE 1.953125, PSNR 42.316 dB; s4 stretch `diff --heatmap` | `gen/enrich_20261207.py` | derived from CC0 | 1.1 MB | 512×512 RGB from `foto_09` (Foz lighthouse); b = a + 10 in the 100×100 block at (200,160), a ≤ 245 there |
| `samples/masters/s2/` 24 JPEGs | s2 baseline decoder: 4:4:4/4:2:2/4:2:0, 1001×667 / 999×1333, DRI, q12/q100/custom tables, grey, truncated at 62 %, EXIF orientation 6/3, SOF1 + 12-bit files, 4 phone files with EXIF/GPS (Xiaomi Redmi Note 9 Pro, Apple iPhone 11, samsung SM-G991B, motorola moto g(8) power) | make_pixmill.py + enrich_20261207.py (Pillow encoder + byte edits, hand-built EXIF) | derived from PD/CC0 | 3.6 MB | |
| `samples/masters/s3/` 8 orientation JPEGs + lossless twins, 8 EXIF+GPS copies (Canon EOS 450D), colour chart, grey ramp, `foto_01..10.jpg` | s3 EXIF orientation 1–8 → upright pixels; EXIF carry / GPS drop; optimised Huffman (mean saving 1.4 %, `truth/s3_photos.csv`) | make_pixmill.py + enrich | derived from PD/CC0 | 12.0 MB | EXIF written by hand (APP1, II and MM) |
| `samples/masters/s4/` checkerboard, zone plate, slanted edge, 20 photos, `logotipo_ahlb_alfa.png` | s4 resampling quality (gamma-correct mean 188, Lanczos3 vs reference), premultiplied alpha | make_pixmill.py + enrich (`gen/ref_resample.py` = reference resampler) | own work + derived | 42.2 MB | analytic patterns + the real photos |
| `samples/masters/s5/` 10 16-bit MM LZW pred-2 sepia plates (AdobeRGB-compatible ICC), sky gradient, colour chart, ProPhoto-compatible plate | s5 ICC matrix/TRC → sRGB: patch values, no banding in 16→8 | make_pixmill.py; ICC v2 profiles built from published primaries/white point/gamma (`imgio.icc_matrix_profile`) | own work + derived | 23.5 MB | analytic chart + LittleCMS cross-check (±1–2 levels); TIFF Software "SilverFast 8 (old Mac station)" |
| `samples/masters/s6/` 45 donated files | s6 robustness: 6 progressive, 3 CMYK, 1 SOF9 (arithmetic marker only), big-endian EXIF (Canon PowerShot A570 IS), EXIF thumbnail (NIKON COOLPIX P100), `.JPG`, PNG named `.jpeg`, zero-byte file, `(1)` duplicate, exact + near-duplicate groups | make_pixmill.py + enrich | derived from PD/CC0 | 4.4 MB | Pillow + byte edits |
| `samples/masters/s8/` 6 tile masters (orientation 6/8 included) | s8 Deep Zoom pyramid: level sizes, tile counts, edge tiles, overlap | make_pixmill.py | derived | 15.3 MB | resized sources |
| `samples/masters/s9/` 30 planted border/skew scans + 5 decoys + 12 `album_biel_cartao_NN.jpg` | s9 auto-crop + deskew: bbox, content size, skew angle; album cards have no truth (must run without errors) | make_pixmill.py (planted angle/border per file) | derived | 36.5 MB | rotate + pad + lid shading; album cards = the Biel scans at 1800 px |
| `samples/masters/s10/` old recipe .txt, YAML with BOM+CRLF, YAML with an error, NFD folder `Coleção Çerveira/Postais da Ribeira 1905` | s10 recipe migration + Unicode paths | make_pixmill.py | derived | 2.9 MB | written |
| `samples/tools/pxcheck.py` | Graça's own PNG checker (stdlib only), placed as `tools/` | copy of `gen/pxcheck.py` | own work | 6 KB | written |
| `samples/bulk/jornal_1890.tif` | s7 newspaper: 10000×7200 16-bit grey uncompressed MM TIFF, 64-row strips (RSS < 160 MB, < 90 s) | `gen/gen_huge.py --src samples/_sources/jornal` (seed 1890) | public domain (A Estação No. 14, 1890) | 144.0 MB | the real pages 3–4 spread on a flatbed lid: bicubic float resample to 95 % height, gutter shadow, sensor noise |
| `samples/bulk/jornal_1890_pequeno.tif` | s7 in-chat copy 3000×2200 | same, `--width 3000 --height 2200` | same | 13.2 MB | same |
| `samples/bulk/lote_001/` … `lote_012/` (1,500 files) | s7 bulk run: 125 jpg/png/tif masters per folder, 240–720 px; 12 planted corrupt (4 SOF9 JPEGs, 4 TIFF Compression=7, 4 zero-byte PNGs), one per folder → 1,488 done / 12 failed | `gen/gen_bulk.py --src samples/_sources --corrupt 12` (seed 30000; crops seed 30001; corrupt picks seed 30007) | derived from PD/CC0 | 107.6 MB | random crops of the real sources: JPEG colour q85, PNG/TIFF 64-level greyscale |
| `check_inputs/` (s2 scrambled-DRI copy, s4 `grelha_4000x2667.png`/`grelha_2667x4000.png`, s5 `negativo_gray_icc.tif`, s6 progressive cut after 3 scans, s9 `ajustes.csv` + 4 sideways cards in `deitadas/`) | stretch / override checks: the checks feed them to the product | enrich_20261207.py | derived | 7.2 MB | kept out of `masters/sN/` so the main checks' file counts and problem lists stay exact |
| `truth/` (info.csv, pixels.csv, s1_fit_inside.csv, truth_s1.json, s2_*, s3_*, s4_*, s5_*, s6_*, s8_*, s9_*, s10_*, info_enrich.csv, pixels_enrich.csv, flat_checks.json) | hidden-check answers | make_pixmill.py, enrich_20261207.py, `gen/px_flat.py` (1,259 flat keys) | — | 11.8 MB | never copied into a project |
| `truth/s7_bulk/_expected.csv`, `_expected_failures.csv`, `_expected_lotes.csv` | s7 bulk answers (size/format per file, the 12 failures with reason codes, per-folder done/failed) | `gen/gen_bulk.py --truth truth/s7_bulk` writes them here directly | — | 0.1 MB | never inside `samples/bulk/` |

**Staging rules.** `samples/masters/sN/` is placed in the project as `masters/sN/` for session N, `samples/tools/` as
`tools/`, `samples/bulk/` as `bulk/` for s7 (265 MB, the largest session; every other session ≤ 43 MB).
`check_inputs/` is **never staged on the machine before checks**: the check runner copies a file from it into its own
stage folder only when a spec names it as an input (gf.checks accepts any input folder except `truth/` and `gen/`).
`samples/_sources/` and `originals/` are never staged (private asset folders). No answer file is ever written under `samples/`.

**Committed vs generated.** Committed (23.9 MB, every file ≤ 5 MB): `gen/`, `truth/`, `check_inputs/`, `samples/tools/`,
`samples/masters/s2/`, `s1/diff/`, this file, `.gitignore`, `MANIFEST.json`. The rest (`originals/`, `samples/_sources/`,
the other `samples/masters/` folders incl. `s6/` and `s10/` (moved out of git on 2026-12-11: real pictures compress less),
`samples/bulk/`) is gitignored and listed in MANIFEST.json with `committed:false` and its make command; the
`originals/` entries also carry source page, download URL, author and licence.

**Regenerate (from this folder, python 3.12 + numpy + Pillow; ~8 min, peak RSS ~1 GB; no network):**
```
python3 -I gen/restore_originals.py --from "$PIXMILL_ORIGINALS"     # the team store folder originals/pixmill/
python3 -I gen/make_sources.py --originals originals --out samples/_sources
python3 -I gen/make_pixmill.py --src samples/_sources --out samples/masters --truth truth
python3 -I gen/enrich_20261207.py --masters samples/masters --src samples/_sources --truth truth --qa check_inputs
python3 -I gen/px_flat.py .
mkdir -p samples/tools && cp gen/pxcheck.py samples/tools/pxcheck.py
mkdir -p samples/bulk
python3 -I gen/gen_huge.py --src samples/_sources/jornal --out samples/bulk/jornal_1890.tif
python3 -I gen/gen_huge.py --src samples/_sources/jornal --out samples/bulk/jornal_1890_pequeno.tif --width 3000 --height 2200
python3 -I gen/gen_bulk.py --src samples/_sources --out samples/bulk/ --truth truth/s7_bulk --corrupt 12
```
All seeded; a fresh run from the restored originals on 2026-12-11 (numpy 2.3.5, Pillow 12.1.1) matched every
MANIFEST sha256. `make_pixmill.py`/`enrich_20261207.py` self-check (orientation round trips, EXIF read-back,
pixels.csv decode hashes, SOF1 twin equality, 22 s1 files, 24 s4 inputs; s6 dHash within ≤ 3 bits, across ≥ 10).

**Gaps / stand-ins:** the colour photographs are Commons' 1920 px renditions cut to 768×512, not camera files (EXIF
is written by the generators); the 16-bit masters and the s7 spread are upsampled from 8-bit scans, so tonal detail
below 8 bits is interpolated; the SOF9 file has an arithmetic-coding marker over Huffman data (decoder must refuse
it cleanly); no YCCK/Adobe-transform JPEG; ICC profiles are self-built matrix/TRC profiles compatible with Adobe RGB
(1998) / ProPhoto primaries (no vendor profile is redistributed). Pillow's libjpeg-turbo (built with arithmetic
decoding) "opens" the SOF9 files and decodes noise — pixmill must still refuse them.

## Notes kept from the 2026-12-07 enrichment

Hand-checked: (1) diff pair SSE = 100·100·3·10² = 3,000,000 over 786,432 samples → MSE 15625/4096, RMSE 125/64 =
1.953125, PSNR 20·log10(255·64/125) = 42.316 dB. (2) Checkerboard 50 % linear → sRGB 1.055·0.5^(1/2.4) − 0.055 =
0.73536 → 187.52 → 188 for box/triangle/Lanczos3 at 512 and 256. (3) s5 grey patch (0,1) 32768/65535 → ^(563/256) =
0.21768 = Y → L* = 53.79 (a* = b* = 0). (4) Fill 4000×2667 → 300²: scale 100/889 → 450×300, crop x = 75 (portrait:
y = 75, top: 0). (5) s10 900×729 image: 11 DZI levels, 12 + 4 + 9·1 = 25 tiles → 75 for 3 images. (6) s3 GPS
41.139722 N = 41° 8′ 23.00″ (rational 2300/100).

Idea-file statements the truth follows the data on:
- s6 exact duplicates: `familia_sousa_018 (1).jpg` is a near-duplicate of `familia_sousa_004.jpg`, not pixel-identical;
  the byte copy `familia_sousa_022 - Copia.jpg` gives "exactly 2 exact groups".
- s6 near-duplicates: make_pixmill reuses its 24-photo pool, so files 025–040 and the `(1)` file form 16 same-photo
  groups; `truth/s6_groups.csv` lists all 19 groups; 9×8 dHash separates them (within ≤ 3 bits, across ≥ 10 with the
  real sources).
- s5 stretch `stats --steps`: the sky gradient is constant along rows (step 0); the steps are down a column.
- s9 stretch quarter turns: the 4 sideways cards are extra (`check_inputs/s9/deitadas/`), so "no turn on the other"
  means the 35 planted scans + 12 album cards.
- s10 `recipe check RECIPE masters/s10`: the only images are the 3 PNGs inside the NFD subfolder.
- s1: `masters/s1/diff/` sits inside the folder that must give "exactly 22 rows": true for a non-recursive scan.

Conventions: EXIF ImageDescription in s3 is UTF-8 bytes in an ASCII-typed tag (truth gives hex); the s2 phone files
carry only IFD0 DateTime (0x0132), so their DateTimeOriginal cell is empty; s9 override references use Pillow
BICUBIC (compare size ±1 plus a mean-abs tolerance otherwise). `gen/pxcheck.py` reproduces every checked
`truth/pixels.csv` hash and the s1 diff numbers.
