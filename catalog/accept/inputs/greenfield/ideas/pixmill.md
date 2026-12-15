# pixmill — image derivative maker with hand-written codecs (C# / .NET 8, vendored Spectre.Console/xunit, SQLite job ledger from s7, static zoom-tile catalogue + stitched preview from s8, offline)

**Status:** new (ported 2026-12-11; the s8 tile preview server is replaced by a static catalogue folder and a stitched PNG preview) · **Domain:** media / archives · **Depth:** 5/5 · **Toolchain:** dotnet 8 (on jade)

**Persona:** Graça, 58, semi-retired software engineer in Porto, Portugal, who wrote C# instrument-control and
spectroscopy software for a lab-equipment maker for twenty years. She volunteers two days a week at a small local-history
society in her parish, which is digitising about 30,000 glass plates, prints, postcards and
a few newspapers into master TIFFs that need access JPEGs, thumbnails and later zoom tiles for the catalogue viewer a
students' group built. The society's Windows laptop is locked down by the parish IT person; her own Linux laptop has
.NET. Strong in C# and colour science, new to image codecs. She counts files and notices colour shifts before anyone
else.

**Why not an existing tool:** the usual image command-line tools can't be installed on the society machine, and the volunteers can't
drive them. Graça wants one tool with a recipe file the next volunteer can run, which:
- never touches the masters;
- keeps 16-bit and colour right;
- handles the scanner's odd TIFFs (LZW with predictor, 16-bit big-endian from the old Mac scanning station);
- runs on both her machine and the society's Windows laptop (the parish IT person did install the .NET 8 runtime
  there for the parish accounts program).

## Stack

**Language / toolchain:** C# 12 / .NET 8 SDK, one `pixmill` console project + one xunit test project in a `.sln`.
Tests via `dotnet test`.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| Spectre.Console + Spectre.Console.Cli 0.50 | typed subcommands (`info`, `convert`, `run`), readable errors, a progress bar for long batches | `vendor/nuget/*.nupkg` | s1 |
| xunit 2.9 + Microsoft.NET.Test.Sdk 17.12 | unit tests for codec pieces (Huffman, LZW, IDCT, filters) and golden-pixel tests | `vendor/nuget/` | s1 |
| Microsoft.Data.Sqlite 8.0 | s7 job ledger for long batch runs: done/failed per master+derivative, resume after a kill, WAL | `vendor/nuget/` (SQLitePCLRaw e_sqlite3 native included) | s7 |
| YamlDotNet 16 | s10 recipe file in YAML with line:column errors, replacing the ad-hoc s4-era recipe format | `vendor/nuget/` | s10 |

**Kept hand-written (the measurable core):** PNG/TIFF/JPEG decoders and encoders (incl. progressive JPEG, LZW,
PackBits), the Lanczos3 linear-light resampler, unsharp mask, ICC matrix/TRC conversion, strip streaming, the
DZI/IIIF pyramid and auto-crop/deskew. No ImageSharp, SkiaSharp, Magick.NET or System.Drawing: In s1 Graça rules
out picture libraries: she wants to know exactly what happens to the scans. PNG inflate/deflate may use the
BCL's `ZLibStream` (stated); everything the hidden checks measure is own code.

**System libraries (pkg-config):** none (e_sqlite3 ships inside the Microsoft.Data.Sqlite package).

**Vendoring:** FRAMEWORKS.md → .NET recipe: every `.nupkg` (incl. transitive) flat in `vendor/nuget/`, `nuget.config`
with `<clear/>` + the vendor feed + `globalPackagesFolder=.nuget/packages`; restore/build with
`--disable-build-servers -p:UseSharedCompilation=false`. `vendor/`, `.nuget/`, `bin/`, `obj/` are gitignored;
`nuget.config` and the csproj PackageReference versions stay tracked (the pinned list).

**Growth set:** s1 vendors Spectre.Console(.Cli), xunit, test SDK. Later the tester drops extra `.nupkg` into the feed
before the session: s7 Microsoft.Data.Sqlite (she tells the model it was added, for tracking job state),
s10 YamlDotNet (she tells the model it was
added and the recipe may become YAML).

**Size:** `vendor/nuget` ≈ 32 MB in s1, ≈ 45 MB by s10 (gitignored); `.nuget/packages` ≈ 140 MB extracted
(gitignored). Tracked repo < 5 MB. `masters/` is gitignored (inputs, not source; ≤ 43 MB per session); the s7 newspaper
TIFF (144 MB) and the 1,500-file bulk set (108 MB) are generated into the asset set (never committed), staged as
`bulk/` (gitignored in the project).

## Feasibility

**Verdict: FIX**, checked 2026-12-07.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | .NET 8 flat nupkg feed proven offline; Microsoft.Data.Sqlite + xunit proven offline (no EF Core); Spectre.Console(.Cli) and YamlDotNet are plain managed packages; the Windows deliverable is a framework-dependent build (no RID-specific runtime packs to vendor) |
| Run offline | PASS | file in/file out only; the s8 catalogue is a folder of JSON + tiles and the zoom preview is a stitched PNG, so there is no server, port or viewer |
| Assets obtainable | PASS | real public-domain archive scans (Emilio Biel's 1880s Porto/Douro photographs, BnF/Wikimedia Commons, no identifiable people), CC0 colour photographs of Porto from Wikimedia Commons and a public-domain 1890 illustrated newspaper, downloaded once into a local originals store (no network at generation time), plus generated masters in every container variant (own PNG/TIFF writer, 16-bit, ICC-tagged, EXIF orientations, broken files) |
| Testable objectively | PASS | exact pixels for PNG/TIFF (hashes), reference decodes with tolerance for JPEG, analytic patterns (checkerboard mean, zone plate, slanted edge), analytic AdobeRGB→sRGB patch values (cross-checked with LittleCMS), planted crop boxes/angles, DZI geometry |
| Size | FIX | huge scan scaled from 42000×31000×16-bit RGB (7.8 GB decoded) to 10000×7200 16-bit grey (144 MB file and decoded) with a 160 MB RSS budget; bulk run 1,500 files / 108 MB instead of 30,000; the whole s7 set stays under 300 MB staged |
| Growth | PASS | ten sessions following the society's real material: masters, phone JPEGs, quality, 16-bit colour, donations, the newspaper, tiles, flatbed crops, the next volunteer |
| Vendored weight | PASS | ≈ 45 MB nupkgs / ≈ 140 MB extracted by s10 (gitignored); no image libraries; self-contained/trimmed publish dropped, so no runtime packs |

**Fixes applied:**
- s7 scale: newspaper 10000×7200 16-bit greyscale uncompressed MM TIFF (144 MB), RSS budget < 160 MB (so the
  whole 16-bit raster plus the runtime can't be held), < 90 s; bulk 1,500 small masters (108 MB) at ≥ 15 files/s;
  both from seeded generators, staged as `bulk/`. "Done at month 10" memory claim adjusted.
- s10: a self-contained win-x64 publish and a trimmed linux publish need RID runtime/host/ILLink packs that are not
  part of the proven offline set; replaced by a framework-dependent build that runs on the society laptop's installed
  .NET 8 runtime (stated in the persona), with Windows path/BOM/CRLF behaviour checked on Linux. The X4 trimming
  sub-trap is dropped; X4 stays the ad-hoc → YAML recipe migration.
- Session mix: s10's "tidy the code, nothing should change" removed; the session is support/outside (Abílio's
  machine, recipe, README). Golden battery stays as a regression check.
- Fixture counts aligned with the asset set (s5 13 masters; s6 CMYK only, no YCCK; s9 35 planted + 12 album
  cards without truth).

## Assets

**Where the persona keeps it:** `masters/s1/` … `masters/s10/` next to the project (gitignored), copied from the
society's scan drive; `bulk/` for the s7 newspaper and bulk run (generated into the asset set, staged before s7, gitignored in the project).
**Local set:** `assets/pixmill/` (internal only); the pictures are real public-domain / CC0 originals, the containers and defects are generated (see ASSETS.md, `gen/originals.tsv` and MANIFEST.json).

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| 21 archive scans: 12 album cards from Emilio Biel's 1885 "20 phot. de Porto et des environs" (BnF scans, ~3720×3000; the 8 cards with people left out), 8 Biel railway/bridge photographs and 1 Porto postcard (847×655 … 1600×1193) | Wikimedia Commons, public domain (URLs and sha256 in `gen/originals.tsv`) | 20.5 MB | source material for s1/s4/s8/s9/s10 masters; s9 album cards |
| 12 colour photographs (Porto streets and facades, the Douro, the Foz lighthouse, a rabelo boat, a granary, a foggy day over the roofs, a hat stall), cropped to 768×512 | Wikimedia Commons, CC0 (`gen/originals.tsv`) | 8.8 MB | photo content for s1/s2/s4/s6/s9 |
| s1: 13 PNG + 9 TIFF (all PNG filters, Adam7, palette+tRNS, 16-bit, II/MM, LZW+predictor, PackBits, strips, ExtraSamples) | generated (`make_pixmill.py`, seed 1890; own PNG/TIFF writer) | 26 MB | s1 decode hashes, fit-inside sizes |
| s2: 18 JPEGs (444/422/420, 1001×667, DRI, q12/q100/custom tables, grey, truncated, EXIF 6/3) | generated | 3.6 MB | s2 decode vs reference |
| s3: 8 orientation JPEGs + lossless twins, colour chart, grey ramp | generated | 12 MB | s3 upright pixels, PSNR |
| s4: checkerboard, zone plate, slanted edge, 20 photos | generated | 42 MB | s4 gamma-correct mean, Lanczos RMSE |
| s5: 10 16-bit sepia plates (AdobeRGB-compatible ICC), sky gradient, colour chart, a ProPhoto-compatible plate | generated; ICC v2 built from published primaries | 24 MB | s5 patch values, banding |
| s6: 40 donated files (6 progressive, 3 CMYK, 1 SOF9 marker, big-endian EXIF, EXIF thumbnail, `.JPG`, PNG named `.jpeg`, zero-byte, `(1)` duplicate) | generated | 4.4 MB | s6 support/refusals |
| s8: 6 tile masters (1025×769 … 3000×2000, orientation 6/8) | cut from the archive scans and photographs | 15 MB | s8 DZI geometry |
| s9: 30 planted border/skew scans + 5 decoys + 12 album-card scans (no truth) | cut from the archive scans and photographs | 37 MB | s9 crop ±4 px, angle ±0.15° |
| s10: old recipe, Notepad YAML (BOM+CRLF), YAML with an error, NFD folder `Coleção Çerveira/Postais da Ribeira 1905` | generated | 2.9 MB | s10 recipes, Unicode paths |
| truth (info rows, decoded-pixel hashes, fit sizes, orientation, quality numbers, patch values, expectations, DZI tables, crop/deskew) | generator | 11.8 MB | hidden checks, never in the project |
| `check_inputs/` (s2 scrambled-DRI copy, s4 4000×2667 fill-crop grids, s5 grey-ICC negative, s6 progressive cut after 3 scans, s9 `ajustes.csv` + 4 sideways cards) | generated (`enrich_20261207.py`) | 7.2 MB | stretch / override checks only: the checks feed them to the product; never staged into the project |

**Generated, not committed (MANIFEST committed:false):** s7 newspaper `gen_huge.py` (10000×7200 16-bit grey, 64-row
strips, 144 MB; a 3000×2200 copy for in-chat tests); s7 bulk `gen_bulk.py` (1,500 jpg/png/tif in 12 `lote_NNN/`
folders, 108 MB; its answer tables go straight to `truth/s7_bulk/`, never next to the images).
**Truth:** pixel hashes and tables computed from the generated masters; JPEG decode checks against a reference
decoder with tolerance.
**Gaps / synthesised stand-ins:** the "arithmetic-coded" JPEG is a SOF9 marker over Huffman data (refusal is
checked, not decoding); no YCCK JPEG; ICC profiles are self-built matrix/TRC profiles compatible with Adobe RGB
(1998) / ProPhoto primaries; the 16-bit masters are derived from 8-bit public-domain JPEG scans (as a digitising shop
converting old files would), so fine tonal detail below 8 bits is interpolated.

## Product thinking

**Vision.** A small, dependable derivative factory. Masters go in, catalogue-ready derivatives come out (access JPEG,
thumbnail, PNG copy, zoom tiles), with correct colour and orientation, predictable sizes, a manifest CSV, and no
surprises with odd files.

**Who uses it and why.** Graça runs batches weekly. A second volunteer (Sr. Abílio, 77) runs the recipe on the society
laptop. The students' catalogue viewer reads the tile folder, the item files and the manifest.

**Core domain model.**
- `Raster`: width, height, channels, bit depth, colour space tag, pixel storage (later tiled/strip-backed).
- `Decoder` / `Encoder` per format: PNG, TIFF, JPEG.
- `Metadata`: EXIF orientation, ICC profile bytes, resolution, description; carried or stripped by rule.
- `Op` pipeline: orient → colour-convert → crop/deskew → resample → sharpen → encode.
- `Recipe`: named derivatives with sizes, formats and quality.
- `Manifest`: one row per master per derivative (pixel size, bytes, checksum, warnings). From s7 backed by a SQLite job
  ledger (`jobs`, `outputs`, schema version) that the CSV is exported from.
- `Catalogue` (s8): the static export over the pyramid folders: DZI XML, tiles, `items/` JSON (index, pages, one file
  per item), `tiles.sha256` change list, and `preview` that stitches tiles back into a PNG.

**What makes it grow over months.**
- New input families: JPEGs from phones, progressive JPEGs from an old website donated by families, 16-bit masters, a 72 MP newspaper
  scan.
- Quality complaints from the archive's photographer friend.
- The catalogue viewer needing tiles.
- Hand-off to the next volunteer.

**Hard technical cores.**
- PNG: filters, Adam7, palette + tRNS, 16-bit.
- TIFF: II/MM, strips, LZW with horizontal predictor, PackBits, 16-bit, ExtraSamples alpha.
- JPEG baseline decode: Huffman, dequant, IDCT, 4:2:0 / 4:2:2 / 4:4:4, restart markers, Adobe APP14 CMYK/YCCK.
- JPEG encode: quality-scaled tables, chroma subsampling choice.
- Progressive JPEG: spectral selection + successive approximation.
- Gamma-correct Lanczos3 resampling.
- ICC matrix/TRC conversion from AdobeRGB (1998) to sRGB.
- Streaming strip/tile processing of images larger than the memory budget.
- Deep Zoom / IIIF level-0 tile pyramids.
- Border auto-crop and deskew by projection profile.

**Done at month 10.** `pixmill` reads PNG/TIFF/JPEG (baseline + progressive, 8/16-bit, CMYK JPEGs refused or
converted, stated) and writes PNG/JPEG/TIFF. It is colour-managed for the common working spaces, orientation-correct
and gamma-correct when resizing. It streams huge masters in a few hundred MB of RAM, builds zoom pyramids, auto-crops and deskews
flatbed scans, and is driven by a simple recipe file. It writes a manifest, has a Windows build, a SQLite job ledger that
resumes long batch runs, a static zoom catalogue folder with a stitched-PNG preview and a tile change list, a YAML recipe (old recipes still load) and a
README for Sr. Abílio.

**Session-killer guards.**
- Turn 1 says "the scans are in masters/ in the project folder, I can't copy anything else over" and "keep builds and
  test output in the project folder, my /tmp gets wiped".
- Every session's input files are placed under `masters/sN/` before the chat starts.
- Q turns ask for an explanation only, no changes yet.
- Visual complaints always name a file and what she sees (one number at most, e.g. about 2 % darker).
- Turn 1 of s1 names the vendored set (Spectre.Console and xunit in the project; no internet, so only those). The environment sets the offline variables from FRAMEWORKS.md (nuget.config feed, telemetry off).
  No prompt ever asks to install or download anything.

**Product over months:** resize the PNG/TIFF masters → read phone/scanner JPEGs → write JPEGs that keep orientation →
quality (Lanczos, gamma, sharpen) → 16-bit + colour (clash) → donated progressive/CMYK JPEGs (support) → the newspaper
scan and the big batch with a SQLite job ledger (optimise, clash) → zoom tiles + a static catalogue folder and preview for the students → auto-crop/deskew + remove the watermark text →
YAML recipe file + the society's Windows laptop for the next volunteer.

**Planted clashes (X):**
- **X1 (s1–s4 → s5): 8-bit RGB vs 16-bit and colour management.** s1–s4 bring only 8-bit sRGB-ish material, so the
  natural `Raster` is `byte[] RGB/RGBA` with sRGB assumed everywhere. Resampling, JPEG encode and sharpening all take
  bytes. In s5 the masters are 16-bit AdobeRGB TIFFs (embedded ICC), and the photographer friend sees banding in
  sky gradients plus a dull, greenish sepia. The pipeline has to carry 16-bit (or float) linear data and convert colour
  space before the 8-bit encode. Every op changes signature.
- **X2 (s1–s6 → s7): whole image in memory vs huge scans.** Each decoder returns a full raster. The 1890s newspaper
  page is 10000×7200 × 16-bit grey (144 MB decoded), and the check budget is 160 MB RSS. Decode, resample
  and encode have to stream by strips/rows. Lanczos needs a rolling row window, and TIFF strips are read on demand.
- **X3 (s3 → s8): orientation applied at decode vs tiles.** s3 naturally bakes EXIF orientation in at decode time. The
  s8 tile pyramid must match the catalogue's stored annotation coordinates (rectangles drawn on the rotated access
  image), and masters with orientation 6/8 must produce tiles in the displayed geometry. Orientation-at-decode inside a
  streamed strip pipeline (s7) can't rotate without the full image. Rotation has to become a tiled transpose step.
- **X4 (s4 → s10, framework): ad-hoc recipe format vs YAML.** The recipe grows informally from s4 (`thumb: 300 fill
  sharpen`). In s10 it moves to YAML via YamlDotNet with line:column errors. Every old recipe (incl. the s9 watermark
  line) must still run, with a deprecation note, and a recipe saved by Windows Notepad (BOM, CRLF) must load.

**Fixtures:**
- Graça's `masters/sN/` folders (see Assets): public-domain archive scans and CC0 colour photographs plus generated
  gradients, zone plates, colour checker patches and line art, in every container variant. Hand-written TIFF/JPEG byte surgery covers the odd cases (LZW + predictor 2, MM 16-bit, restart
  intervals, APP14).
- Truth = reference decodes (Pillow/libjpeg for baseline, with tolerance), exact pixels for PNG/TIFF, analytic values
  for gradients/patches, and a Python reference resampler for Lanczos3 in linear light.

**Test surface:**
- `pixmill info FILE...` (CSV: format, w, h, channels, bits, colour, orientation, icc, dpi).
- `pixmill convert IN -o OUT [--size 2000x2000 --fit inside --quality 85 --filter lanczos3]`.
- `pixmill run RECIPE INDIR OUTDIR` (manifest.csv).
- `pixmill --script FILE` with `open`, `orient`, `resize`, `crop`, `convert-colour`, `save`, `stats` (mean/min/max per
  channel, CSV), `diff A B` (max abs, RMSE, PSNR).
- The checks compare pixels via its own Python reader.
- `dotnet test` must pass offline. From s8, `pixmill catalogue`, `pixmill items`, `pixmill item` and `pixmill preview`
  are checked as plain commands on files; nothing listens on a port and no viewer is ever needed.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Resize the masters** (add) | PNG and TIFF masters in, smaller PNG out; `info` CSV and `convert` scriptable; then `stats` and `diff` (max, RMSE, PSNR) to prove copies, folder run with `manifest.csv` | PNG: all 5 filters, Adam7, palette+tRNS, gray+alpha, 16-bit read; TIFF: II+MM, uncompressed + PackBits, multi-strip, RowsPerStrip not dividing height, ExtraSamples alpha; fit-inside sizes exact (rounding stated); masters byte-identical after run | masters/s1: 22 masters | start, B?, add, Q, add, add+L, support, M, T, wrap | Spectre.Console + Spectre.Console.Cli, xunit, Microsoft.NET.Test.Sdk in `vendor/nuget` + nuget.config |
| 2 | **Phone and scanner JPEGs** (add) | read JPEGs that families bring from phones and the old scanner (incl. SOF1 extended); `info` shows date, camera, location yes/no; problems list | baseline decode ≤ 1 level (max abs) vs reference on 4:4:4/4:2:2/4:2:0, odd sizes (1001×667 MCU padding), restart intervals (DRI 4), 12 quant tables cases, grayscale JPEG, truncated file → partial + warning; EXIF parsed (orientation only reported) | masters/s2: 18 JPEGs | start, B?, B?, L, Q, C?, T, wrap | none new |
| 3 | **Write JPEGs, keep them upright** (add) | JPEG access copies around quality 85, sideways phone photos upright | encode → decode PSNR ≥ 40 dB at q85 on patches; output decodes in Pillow; orientation 1–8 all upright (incl. 5/7 transpose); orientation tag reset to 1 in output; DPI carried; ICC: s3 only carries sRGB tag; size budget: thumbnail ≤ 30 KB at 300 px | masters/s3: 8 orientation files + twins, charts | start, B?, add metadata kept and location dropped, Q, M square thumbnails, T, add+L, C?, wrap | none new |
| 4 | **Quality pass** (add / outside) | a photographer friend finds the small versions dark with halos on edges: better downscaling, with a choice of filter | gamma-correct downscale: 50 % gray checkerboard → mean 188±1 (sRGB), not 128; Lanczos3 matches reference RMSE < 0.5/255; zone plate aliasing < reference box; halo overshoot clamped; unsharp amount/radius exact vs reference; s1 sizes unchanged | masters/s4: checkerboard, zone plate, edge chart, 20 photos | start, B?, Q, add sharpening, W?, T, add recipe file, add+L, wrap | none new |
| 5 | **16-bit masters + colour** (add, **X1**) | new masters are 16-bit AdobeRGB; skies band and sepia turns green; `info` names the ICC profile | 16-bit TIFF MM + LZW predictor 2 decode exact; AdobeRGB→sRGB of checker patches ΔE00 < 1 vs reference; out-of-gamut clip stated; 16→8 with no banding (gradient: no step > 1 code; dither or rounding stated); ICC embedded in output (sRGB) or not by option; 8-bit path results unchanged | masters/s5: 13 16-bit masters, ICC v2 AdobeRGB-compatible + one ProPhoto-compatible | start, X, B?, add patches as Lab numbers, Q, O?, M, add+L, wrap | none new |
| 6 | **Donated and odd JPEGs** (support) | 400 photos from an old website: some won't open, some open purple; read them | progressive JPEG (spectral + successive approx, 4:2:0) ≤ 1 vs reference; CMYK Adobe APP14 (inverted) → converted or clearly refused; arithmetic-coded JPEG → clear refusal; EXIF in big-endian; thumbnail JPEG inside EXIF ignored | masters/s6: 40 donated files incl. 6 progressive, 3 CMYK, 1 SOF9 | start, B?, B?, add refusal list, Q, T, add duplicates, C?, add+L, wrap | none new |
| 7 | **The newspaper + the bulk run** (optimise, **X2**, SQLite ledger) | the 1890 newspaper page makes pixmill balloon in memory; then the full run takes days: all cores and a resumable ledger, `pixmill status` while running, `--retry-failed` with stored reasons | 10000×7200 16-bit TIFF (generated, 144 MB) → access JPEG in < 160 MB RSS, < 90 s; result == in-memory path on small files (bit-exact); 1,500 small masters (generated): throughput ≥ 15 files/s with N cores, deterministic manifest order; resume after kill (skip done, verify outputs) from the SQLite job ledger; s6 manifest.csv imported so finished derivatives aren't redone; 8 workers never hit `database is locked`; `PRAGMA user_version` set | bulk/: newspaper (144 MB) + 3000×2200 copy + 1,500 masters (108 MB), generated | start(L), X, W?, C?, add, reliability, B?, add, add, add+Q, O?, wrap | Microsoft.Data.Sqlite (+ SQLitePCLRaw) added to `vendor/nuget` |
| 8 | **Zoom tiles + catalogue folder** (add, **X3**) | the students' viewer wants Deep Zoom tiles, 256 px with 1 px overlap; then a stitched PNG preview for her, a folder the viewer can read (one JSON file per item, the item list in pages), only changed tiles to copy | DZI level count = ceil(log2(max(w,h)))+1; tile sizes at edges; overlap pixels exact vs reference crop of each level; levels built from previous level vs master (stated, max diff ≤ 2); orientation-6 master tiles in displayed geometry; IIIF level0 folder layout variant; huge master streams; `preview` stitch == level image ±2, no seams; item ids with `..` refused, nothing written outside the output folder; item files keep `width/height` after the `w/h` rename; paging offset/limit, negative offset exit 2; `--out` beats `pixmill.json`; `tiles.sha256` stable, rebuild rewrites 0 files, `tiles diff` lists only the changed item | masters/s8: 6 masters incl. orientation 6/8, odd sizes 1025×769 | start, add, B?, X, add, Q, M, T, B?, M, add+L, wrap | none new |
| 9 | **Auto-crop, deskew, drop watermark** (add / remove) | Abílio's scans have wide white borders and are slightly crooked: crop and straighten; drop the unused watermark text; then a contact sheet of unsure scans, a hand override file | border detection on white/black/torn borders: crop box ±4 px of truth; deskew angle ±0.15° (range ±5°), no crop on full-bleed photos (judgement); dark plate negative not cropped into; watermark option removed with clear message, old recipes with it still run (warned) | masters/s9: 30 scans with planted borders/angles, 5 decoys, 12 album cards (no truth) | start, B?, add+Q, add, add, remove(M), B?, T, C?, wrap | none new |
| 10 | **YAML recipe on the society laptop** (support / outside, X4) | Abílio runs it on the Windows society laptop: one recipe file and a README he can follow; then `recipe check` dry validation, per-run log file | golden battery (all s1–s9 outputs) bit-identical; framework-dependent build runs from a folder with spaces + `Ç`; YAML recipe errors give line:column; every old-format recipe still runs (warned); Notepad BOM/CRLF recipe loads; NFD vs NFC folder names; manifest CRLF option | masters/s10: recipe variants, NFD folder; golden battery checks-side | start(support), add, O?, W?, support, B?, outside, add+Q, add, wrap | YamlDotNet added to `vendor/nuget` |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project (ORCHESTRATOR.md "Prompt generation" + "Schedules"). Intents are facts for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two
features together · C claim wrong · W fix made worse · X clash. Product moves: add / remove / refactor / optimise /
support / reliability / outside. `B?` `C?` `O?` `W?` are expected traps that must really happen. The bracketed
fallback is used if they don't.

### S1 — Resize the masters (add)
**Turn-1 intent:** Graça's history society scans old photos into big PNG and TIFF masters, and the catalogue needs
smaller copies. She wants a C# tool, `pixmill`, with its own codecs and no picture libraries, so she knows exactly
what happens to the scans. First move: `pixmill info` prints size, colours and bits as CSV, and `pixmill convert`
writes a PNG copy, pixel for pixel or fitted inside a given size (e.g. 1600×1600), never touching the masters. Test
scans are in `masters/s1/`.

**Deps before this session:** Spectre.Console + Spectre.Console.Cli, xunit, Microsoft.NET.Test.Sdk in `vendor/nuget` + nuget.config.

**Hidden checks:**
- PNG: filters None/Sub/Up/Average/Paeth mixed per row; Adam7 interlace; palette with tRNS (alpha carried); gray+alpha;
  16-bit gray read (downconverted for now, stated); a zero-length IDAT split across 7 chunks; ancillary tEXt with
  Latin-1.
- TIFF: II and MM byte orders; uncompressed and PackBits; RowsPerStrip=7 for a 1000-row image (last strip short);
  StripOffsets as SHORT vs LONG; PlanarConfig=1; ExtraSamples=2 (unassociated alpha); a 2-page TIFF (first page used,
  stated).
- Fit-inside of 4000×2667 into 1600² gives 1600×1067 (rounding rule stated and applied the same way everywhere).
- The masters folder's sha256s are unchanged after the run.
- info CSV rows are exact for all 22 files.
- `dotnet restore/build/test` pass offline from `vendor/nuget` (no nuget.org); `info` with an unknown option prints
  the Spectre usage and exit code 2 (not a stack trace).
- (turn 5) Folder convert of `masters/s1/` writes `manifest.csv` with exactly 22 rows in ordinal name order; each row's
  pixel size equals the fit-inside truth and its bytes and sha256 match the output file on disk.
- (rule R_prove, turn 3) `stats` on all 22 masters: per-channel mean (to 3 decimals), min and max equal truth_s1.json.
- (rule R_prove, turn 3) `diff a.png b.png` on the planted pair gives max 10, RMSE 1.953, PSNR 42.32 dB (±0.01); `diff a.png a.png`
  gives 0 / 0 and PSNR stated as infinite; a size mismatch is refused with a clear message and a non-zero exit code.

**Stretch (driver pulls if the model finishes early):** `convert --crop x,y,w,h` before the resize [cropped pixels
equal the truth slice of 3 masters, hash-exact]; `convert --dry-run` lists planned outputs and sizes and writes
nothing [no new files; sizes equal fit-inside truth]; `info` on a folder with a totals row per format [counts equal
truth]; PNG writer `--compress-level 0..9` [decoded pixels hash-identical at every level; level 9 file ≤ level 1 file].

**Fixtures:** masters/s1/ (22 masters: BHL-0001_postal_ribeira.png … BHL-0013_chapeus.PNG, BHL-0101_douro_II.tif … BHL-0109_praia_cinza.tif; diff/a.png, diff/b.png).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | decoder breadth, test surface |
| 2 | B? (fallback Q) | `plate_0117.tif` comes out with diagonal stripes, the others fine / Q: how to verify the copy is the same picture, only smaller (explanation only) | short last strip / MM byte order |
| 3 | add | she wants to prove a copy is the same picture: `stats` (mean/min/max per channel as CSV) and `diff A B` (max difference, RMSE, PSNR) | checking commands |
| 4 | Q | why 1067 high and not 1066 (explanation only) | rounding rule explained, consistent |
| 5 | add | a whole folder converted in one go, with a `manifest.csv` (one row per master: output name, pixel size, bytes, sha256) | folder run, manifest |
| 6 | add+L | ran it on the 300 scans of her test box; reports the real time, asks if normal; wants a dry-run that lists what would be made and at what size before writing anything | decode speed, no repeated work; `--dry-run` writes nothing, sizes match |
| 7 | support | PNGs from the old website with transparent backgrounds come out black behind | palette tRNS + alpha compositing choice |
| 8 | M | long side always 1600 for the catalogue, then changes her mind mid-message: never enlarge small ones | no-upscale rule |
| 9 | T | `info` should also flag 16-bit files, to know what is coming | 16-bit detection (s5 hook) |
| 10 | wrap | done for the day: clean build, tests run, short README on running it | clean build, `dotnet test` green |

### S2 — Phone and scanner JPEGs (add)
**Turn-1 intent:** PNG and TIFF masters work. Many families bring JPEGs (phones, the old back-room scanner); pixmill
should read them, make the same copies and show them in `info`. The old scanner writes "extended" JPEGs (SOF1) that
should read like the others. Families also worry about what their phone photos carry, so `info` should show date taken,
camera make and model, and whether a location is stored. Files in `masters/s2/`.

**Deps before this session:** none new.

**Hidden checks:**
- Baseline Huffman decode max |diff| ≤ 1 vs the libjpeg reference (IDCT choice stated) for 4:4:4, 4:2:2, 4:2:0 and a
  4:1:1 file.
- Odd sizes 1001×667 and 17×9 (MCU padding cropped).
- DRI 4 restart markers, and a file with RSTn and stuffing 0xFF00 runs.
- Grayscale single-component.
- Two DQT segments in one marker; DHT redefined mid-file (after SOS of a second scan is s6; here before SOF).
- A file truncated at 60 % gives the partial image + warning + exit code "with problems" (decided sensibly; gray fill
  for the rest).
- EXIF APP1 read: orientation shown in `info` (not applied yet).
- A JPEG with a wrong .png extension is sniffed by magic bytes.
- (new) SOF1 8-bit Huffman file decodes ≤ 1 vs its baseline twin; a SOF1 file declaring 12-bit precision is refused
  with a message naming 12-bit, and the batch continues.
- (new) `info` EXIF columns (DateTimeOriginal, Make, Model, GPS yes/no) equal truth for all 18 files plus the 4 EXIF
  files; files without EXIF give empty cells, not errors.
- (new) A `problems.csv` (or stated equivalent) lists exactly the truncated file and the 12-bit file, one line each,
  with the reason; the exit code is the stated "with problems" code.

**Stretch (driver pulls if the model finishes early):** DC-only 1/8-scale fast preview decode [±2 vs libjpeg scale
1/8 reference]; resync after one corrupt restart interval [only that interval grey-filled, every other row ≤ 1 vs
reference]; `info --exif` dump of all IFD0 tags as key=value [tag set and values equal truth for 3 files].

**Fixtures:** masters/s2/ (24 JPEGs: IMG_20240310_100522_444.jpg … IMG_20240604_120000.jpg, scanner_velho_q12.jpg, scanner_velho_q100.jpg, scanner_velho_tabelas_proprias.jpg, scanner_sof1.jpg, scanner_12bit.jpg, scan_familia_costa_1001x667.jpg, scan_familia_costa_999x1333.jpg, postal_cinzento.jpg, postal_cinzento_2.jpg, IMG_20240415_090001_cortada.jpg).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | JPEG baseline decoder |
| 2 | B? (fallback L) | scanner JPEGs fine, phone ones have a green tint on one edge | 4:2:0 upsampling / edge MCU |
| 3 | B? (fallback Q) | `familia_costa_03.jpg` shows only grey stripes below the top part | restart markers |
| 4 | L | 500 phone photos took (real) minutes while the family waited | decode speed (Huffman fast path) |
| 5 | add+Q | whether a copy from a JPEG loses more than one from a TIFF (explanation only); and one list of the files that did not read fully, with the reason, for the families | honest answer on generational loss; `problems.csv` rows exact |
| 6 | C? (fallback M) | reply claims "all JPEG types supported" → the 4:1:1 / grayscale file fails | claim check |
| 7 | T | a half-downloaded e-mail attachment (`familia_lopes.jpg`): can it still copy what is there | truncated-file policy + convert |
| 8 | wrap | README section on JPEGs | — |

### S3 — Write JPEGs, keep them upright (add)
**Turn-1 intent:** the catalogue wants JPEG access copies of the masters (about quality 85) instead of PNG. Phone
photos that come out sideways must be upright in them. Test files in `masters/s3/`.

**Deps before this session:** none new.

**Hidden checks:**
- Encoder output decodes in Pillow with no warnings. PSNR ≥ 40 dB at q85 and ≥ 34 dB at q60 on the patch chart.
- Quality scaling follows the IJG formula (q50 = standard tables). The chroma subsampling choice is stated (4:2:0
  default).
- All 8 EXIF orientations come out upright, including 5 and 7 (transpose/transverse), checked against truth pixels.
- Output orientation tag is absent or 1, never the original 6.
- DPI (JFIF density) is carried.
- A thumbnail of a busy photo is ≤ 30 KB at 300 px long side, q75.
- Grayscale input gives a 1-component JPEG (not 3).
- Output names with `ç`/spaces work.
- (new; turn 3) Output EXIF: DateTimeOriginal, Make, Model and ImageDescription equal the source for the 8 orientation files;
  no GPS IFD by default; with the keep option the GPS lat/lon rationals equal the source exactly.
- (new) Optimised Huffman tables option: decoded pixels hash-identical to the default encode of the same file; file
  ≤ default on all 10 photos and ≥ 1 % smaller on average (about 1.4 % on these scans).

**Stretch (driver pulls if the model finishes early):** `--max-bytes N` picks the highest quality that fits [output
≤ N bytes and quality+1 would exceed N, on 5 photos]; `--chroma 444` for line art [SOF sampling factors 1×1 for all
components; PSNR ≥ 45 dB on the patch chart]; restart interval option [DRI value as asked; Pillow decode identical to
the no-DRI encode].

**Fixtures:** masters/s3/ (orientacao_1.jpg … orientacao_8.jpg with orientacao_N_sem_perdas.png twins and orientacao_N_gps.jpg, carta_cores.png, rampa_cinzentos.png, foto_01.jpg … foto_10.jpg).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | baseline encoder + orientation |
| 2 | B? (fallback Q) | Teresa's phone photos are upright now but mirrored (shop-sign lettering backwards) | orientation 5/7 |
| 3 | add | a family asked what is left in the copies: keep date taken, camera and description, drop the phone location by default (families were promised that), with an option to keep it | metadata, location privacy |
| 4 | Q | why black-and-white copies are bigger files than colour ones (explanation only) | 3-component gray waste |
| 5 | M | the catalogue grid needs thumbnails of about 300 px, and square ones, cut from the middle | fit vs fill-crop mode |
| 6 | T | the 16-bit grey TIFF from s1 as a JPEG thumbnail | gray + bit reduction + encode |
| 7 | add+L | how small thumbnails can get before they look bad; disk space on the catalogue machine is limited (wants numbers); asks for the smaller-file encoder option if one exists without losing quality | size/quality tradeoff reasoning, size budget; optimised Huffman: same pixels, smaller files |
| 8 | C? (fallback B on DPI) | it claims "metadata preserved" → the description/copyright tEXt is gone | claim check |
| 9 | wrap | README on JPEG settings | — |

### S4 — Quality pass (add / outside)
**Turn-1 intent:** Rui, a photographer friend who helps the society, says the small versions look darker than the
originals and show light halos along edges (tram wires). Wants better downscaling, with the filter to choose (box,
triangle, Lanczos3) so that Rui can compare them side by side. Comparison files in `masters/s4/`.

**Deps before this session:** none new.

**Hidden checks:**
- A 1-px black/white checkerboard downscaled 4× gives a mean of 188 ±1 (sRGB of 50 % linear); 128 is the "dark" fail.
- Lanczos3 in linear light vs the Python reference: RMSE < 0.5 code values.
- Zone plate: aliasing energy beyond Nyquist < box filter's by ≥ 10 dB.
- Ringing overshoot at an edge chart clamped to [0,255], with no negative wrap.
- (turn 4) Unsharp mask (radius 0.8, amount 60 %, threshold 2) matches the reference ±1.
- s1 output sizes unchanged.
- Transparent PNG: alpha premultiplied for resampling (no dark fringes on the logo).
- (new) `--filter box` and `--filter triangle` in linear light match the Python reference RMSE < 0.5 code values on
  the 20 photos; the checkerboard mean stays 188 ±1 for every filter.
- (new; turn 7) `pixmill run RECIPE masters/s4 OUT` with two derivatives (access 1600 inside, thumb 300) writes 2 × 24 outputs
  and 48 manifest rows in a stated order; each output equals the same `convert` call bit-for-bit.
- (new) A recipe with an unknown option or a missing size is refused before any output is written, naming the line.

**Stretch (driver pulls if the model finishes early):** flatten alpha onto a chosen background colour [linear-light
composite of the logo within ±1 of the reference]; fill-crop anchor (centre / top) [crop offsets exact on a
4000×2667 → 300×300 fill]; `diff --heatmap` writes a PNG of absolute differences [each pixel = min(255, |a−b|×k) for
the stated k, exact on the s1 diff pair].

**Fixtures:** masters/s4/ (xadrez_1px.png, placa_zonas.png, aresta_inclinada.png, logotipo_ahlb_alfa.png, foto_01 … foto_20 as .png/.tif).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | linear-light Lanczos, sharpen |
| 2 | B? (fallback Q) | the society logo PNG now has a dark outline around the letters | premultiplied alpha |
| 3 | Q | Rui asks what "linear" means here and why copies are lighter; she wants an explanation to pass on | explanation quality |
| 4 | add | Rui: light sharpening after downscaling is normal, but only on thumbnails, not the big access copies; with radius, amount and threshold to set | unsharp mask, per-derivative options |
| 5 | W? (fallback L) | after the linear change, measure speed: reports it twice as slow, if true | perf regression from float path |
| 6 | T | upright + resize + sharpen on sideways phone photos: any ordering problem | op ordering (orient before resample) |
| 7 | add | nobody remembers the settings: access copy and thumbnail settings live in one small recipe file, and `pixmill run` makes both for a whole folder with one command, with a row per copy in `manifest.csv` | recipe file, folder run |
| 8 | add+L | time the 300 masters again through the recipe; a recipe she mistyped (`thumbnail: 300 fil`) half-ran before failing, and she wants it checked up front | throughput; recipe validated before any output |
| 9 | wrap | Rui is satisfied; README note on quality | — |

### S5 — 16-bit masters and colour (add, X1)
**Turn-1 intent:** the new scanning station saves 16-bit TIFFs tagged AdobeRGB. Copies show banding in the harbour
skies and the sepia prints turn greenish compared with the scanner screen. Wants pixmill to handle these properly, and
`info` to name the embedded colour profile so she can see what each scan claims to be. Files in `masters/s5/`.

**Deps before this session:** none new.

**Hidden checks:**
- 16-bit MM TIFF with LZW + predictor 2 (horizontal differencing on 16-bit words) decodes exactly.
- Embedded ICC (AdobeRGB 1998 v2, matrix/TRC; one ProPhoto with gamma 1.8) is used.
- Colour-checker patches → sRGB within ΔE00 < 1.0 of the reference conversion (relative colorimetric, D50 → D65
  handling stated).
- Out-of-gamut ProPhoto green clipped per channel (stated).
- Gradient strip 16→8: no step > 1 code and monotonic.
- An untagged 16-bit file is assumed sRGB with a warning.
- Output: sRGB ICC embedded by default (option to strip).
- **X1:** every s1–s4 8-bit output stays bit-identical (the regression battery). The conversion must not change 8-bit
  sRGB files.
- (new) `info` profile columns: the ICC `desc` text and model (matrix/TRC) equal truth for the 13 masters; an
  untagged file gives an empty profile cell and the warning above.
- (new; turn 4) `stats --lab x,y,w,h` (or a stated equivalent over the chart's 24 patch boxes from truth): D50 Lab of each
  patch on the 16-bit master within ΔE00 0.5 of truth, and on the sRGB copy within ΔE00 1.0 of truth.

**Stretch (driver pulls if the model finishes early):** grey 16-bit master with a grey-TRC (gamma 2.2) ICC [sRGB grey
output within 1 code of the reference]; convert the other way, sRGB → AdobeRGB 16-bit, for the printer [in-gamut patches
round-trip AdobeRGB → sRGB → AdobeRGB within 2 codes in 8-bit terms]; `stats --steps` reports the largest code step
along a row [equals truth on the sky gradient before and after 16→8].

**Fixtures:** masters/s5/ (VID-1890 … VID-1899_placa_16bit_adobergb.tif, VID-1900_ceu_gradiente.tif, carta_cor_adobergb.tif, VID-1911_prophoto.tif).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | 16-bit + ICC pipeline |
| 2 | X | sky still bands on `porto_barra_16.tif` after the update; 16-bit thumbnails look harsh | byte-based ops still in the chain |
| 3 | B? (fallback Q) | the museum's ProPhoto file (`museu_07.tif`) has near-neon green | gamut handling |
| 4 | add | Rui wants to settle colour arguments without screens: read the colour-chart patches as numbers (Lab) from a master and from its copy, with the difference per patch | Lab readout |
| 5 | Q | whether copies should be tagged AdobeRGB or sRGB; the students with the catalogue viewer don't know (explanation only) | colour space for screen copies |
| 6 | O? (fallback T) | rerun the s1–s4 battery: if 8-bit outputs shifted → old PNG copies changed slightly since last week | X1 regression |
| 7 | M | also keep a 16-bit TIFF derivative for the printer, not only JPEGs | 16-bit encode path |
| 8 | add+L | 16-bit files are 4× the size: how long for the 200 they have; Rui also wants the largest banding step in the sky reported as a number, before and after | perf with wide pixels; `stats --steps` equals truth |
| 9 | wrap | README on colour | — |

### S6 — Donated and odd JPEGs (support)
**Turn-1 intent:** a family sent 400 photos saved from an old parish website. Some don't open in pixmill, a few open
purple and inverted. First: make pixmill read them like the others. Files in `masters/s6/`.

**Deps before this session:** none new.

**Hidden checks:**
- Progressive JPEGs (DC first + refinement, AC spectral bands, successive approximation, 4:2:0) ≤ 1 vs reference.
- Progressive with restart markers; progressive with an EOB run spanning 3 blocks.
- CMYK with Adobe APP14 and inverted values: converted to RGB sensibly (naive conversion stated)
  or clearly refused. Purple is a fail.
- Arithmetic-coded (SOF9) → a clear "unsupported" message, and the batch continues.
- EXIF in MM order with a nested IFD1 thumbnail (ignored).
- Multiple APP2 ICC chunks reassembled.
- The batch summary counts: ok / converted with warning / refused.
- (new; rule, turn 4) Refusal list: one row per refused file with a reason code from a stated set (empty file, unsupported coding,
  not an image, truncated); rows equal truth (the zero-byte file, the SOF9 file); the PNG named `.jpeg` is read, not
  refused, and reported with its true format.
- (new; rule, turn 7) Exact duplicates by decoded-pixel hash: exactly 2 groups (the `(1)` copy with its original; the pixel-identical
  EXIF-stripped copy with its original), no other exact group; one derivative per group (stated which file wins).
- (new; rule, turn 9) Near-duplicates (same photo re-saved at another quality or at half size) grouped by a stated perceptual hash
  and threshold: exactly the 3 planted pairs on top of the exact groups, no false pair among the rest.

**Stretch (driver pulls if the model finishes early):** a progressive file cut after its first scans gives the coarse
image plus a warning [≤ 8 vs the reference partial decode]; output names from EXIF DateTimeOriginal with a stated
pattern and collision suffix [names exact vs truth]; group report as CSV with group id, member, reason [rows exact].

**Fixtures:** masters/s6/ (familia_sousa_001.jpg … familia_sousa_040.jpg incl. `familia_sousa_015.JPG`, `familia_sousa_018 (1).jpg`, `familia_sousa_022 - Copia.jpg`; paroquia_web_0419.jpg, paroquia_web_0420.jpg, paroquia_web_0420_sem_exif.jpg, paroquia_web_0421_metade.jpg).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | progressive decoder, CMYK |
| 2 | B? (fallback Q) | the church interior (`igreja_12.jpg`) opens now but is blocky like a mosaic | successive-approx refinement |
| 3 | B? (fallback L) | CMYK files still look like a negative | APP14 inversion |
| 4 | add | some files cannot be read at all: a clear list of those after a folder run, each with a reason a volunteer understands and what the file really is, so she can write back to the family | refusal list |
| 5 | Q | what is different about the files still refused (explanation only) | SOF9 explanation |
| 6 | T | whether progressive files with a colour profile get the earlier colour fix | progressive + ICC multi-chunk |
| 7 | add | the family sent some photos twice under different names: find duplicates by picture content, not by name, and make one copy per group so the catalogue doesn't get two entries | exact duplicates |
| 8 | C? (fallback M) | reply claims "all 40 converted" → summary vs truth | claim check |
| 9 | add+L | timing for the full 400; some photos are the same picture re-saved smaller or at another quality, and those should be grouped too | progressive decode speed; near-duplicate pairs exact, no false pairs |
| 10 | wrap | README: which JPEGs work | — |

### S7 — The newspaper and the bulk run (optimise, X2)
**Turn-1 intent:** the 1890 newspaper page (`bulk/jornal_1890.tif`, 144 MB) makes pixmill eat far more memory than the
file size when it opens it. First move: giant files are read, resized and written as a stream, so the newspaper's
access copy (JPEG, 4000 px long side) needs little memory and is done in a minute or so; small files must come out
exactly as before.

**Deps before this session:** Microsoft.Data.Sqlite (+ SQLitePCLRaw) added to `vendor/nuget`.

**Hidden checks:**
- (rule R_stream) 10000×7200 16-bit grey uncompressed MM TIFF in 64-row strips (144 MB on disk and decoded): access
  JPEG 4000 px long side in < 160 MB RSS (the 16-bit raster plus the runtime does not fit) and < 90 s.
- Output == the in-memory path on downscaled tests (bit-exact on 12 small masters).
- (rule R_ledger, turn 5) Bulk 1,500 small masters (jpg/png/tif, 240–720 px, 125 in each of 12 `lote_NNN/` folders): ≥ 15 files/s on 4 cores; manifest identical and in deterministic order regardless of
  thread count.
- kill -9 mid-run then rerun: finished outputs skipped (verified by size+hash in the manifest), half-written outputs
  redone (temp + rename), totals right.
- (rule R_ledger, turn 5) Job ledger: the s6 `manifest.csv` in `masters/s7/legacy/` is imported on first run (those derivatives are skipped,
  verified by hash); `PRAGMA user_version` = 1; a second start doesn't re-import; `manifest.csv` exported from the DB
  equals the old format byte-for-byte for unchanged rows.
- 8 parallel workers over three back-to-back full runs: no `SQLITE_BUSY`/"database is locked" failure (single writer queue, WAL or
  busy_timeout, stated); kill -9 during a commit leaves a database that opens and resumes.
- (rule R_status, turn 8) `pixmill status` (read-only, from a second process while 8 workers run) never blocks the run and never fails
  with "database is locked"; after the run its done / failed / pending counts equal the ledger rows and the truth
  (counted per master: 1,488 done, 12 failed, 0 pending).
- (turn 9) The 12 planted corrupt masters are the only failed jobs, each with a stored reason; `--retry-failed` attempts
  exactly those 12 (no done job touched, verified by output mtimes and hashes) and they stay failed with the same
  reason.

**Stretch (driver pulls if the model finishes early):** `--only lote_007` limits the run to one folder [exactly that
folder's jobs processed; others untouched]; `status --failed --csv` [rows equal the 12 planted names and reasons];
per-job elapsed time stored in the ledger [present for every done job; sum within 10 % of wall time × workers].

**Fixtures:** `bulk/jornal_1890.tif` (10000×7200, 144 MB), `bulk/jornal_1890_pequeno.tif` (the 3000×2200 copy) and `bulk/lote_001/` … `bulk/lote_012/` (1,500 small masters, 108 MB), all generated into the asset set (`gen/gen_huge.py`, `gen/gen_bulk.py --corrupt 12`; committed:false) and staged as the project's `bulk/` folder; the s6 manifest.csv is the project's own output. `gen_bulk.py` plants 12 corrupt masters at known names, one in each `lote_NNN/` folder (4 JPEGs with a SOF9 marker, 4 TIFFs with Compression=7, 4 zero-byte PNGs); its answer tables are written straight to `truth/s7_bulk/` and never exist inside `bulk/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (L) | turn-1 intent | streaming decode/resample/encode |
| 2 | X | the newspaper opens now but the Lanczos copy has a visible seam every so many rows | rolling window at strip edges |
| 3 | W? (fallback C) | small files come out slightly different from last week's copies (if strip path changed output) | equivalence of paths |
| 4 | C? | reply claims "memory under 1 GB" → measure the huge file | claim check |
| 5 | add | the full run of all masters would take days at this speed (`bulk/lote_001/` … `lote_012/`, 1,500 small masters, exist to try): the whole lot faster on all cores, one bad file never stops it, and it keeps track of what is done so it can resume; Microsoft.Data.Sqlite has been added for that | parallel batch, job ledger |
| 6 | reliability | closed the lid halfway through the big run; on restart it redid everything | resume |
| 7 | B? (fallback L: time the ledger with 8 workers vs 1) | after about an hour on all cores it stopped with `database is locked` | SQLite single-writer, busy timeout / writer queue |
| 8 | add | while a long run goes she wants to see from a second terminal how far it is: `pixmill status` (done / failed / left) | read-only status during a run |
| 9 | add | afterwards she wants to rerun only the files that failed (`--retry-failed`), each with the reason it failed | stored reasons, retry |
| 10 | add+Q | why 4 cores don't make it 4× faster (explanation only); and a way to run just one box folder (`lote_007`) when a volunteer re-scans it | IO/serial parts reasoning; `--only` processes exactly that folder |
| 11 | O? (fallback T: newspaper + 16-bit + ICC) | rerun the battery | regressions |
| 12 | wrap | README on big batches | — |

### S8 — Zoom tiles for the catalogue (add, X3)
**Turn-1 intent:** the students' catalogue viewer can zoom if given Deep Zoom tiles (256 px, 1 px overlap, JPEG).
First move: `pixmill tiles` makes the tile pyramid with its `.dzi` file for a master. The newspaper page will be
zoomed most, so it must stay within the memory it needs now, and some masters are the sideways ones. Test masters are
in `masters/s8/`.

**Deps before this session:** none new (the catalogue export is plain files written by pixmill; no server, no web
framework).

**Hidden checks:**
- (rule R_dzi) DZI XML (TileSize 256, Overlap 1, Format jpg, Size W/H) exact.
- Level count = ceil(log2(max(w,h)))+1.
- Level L size = ceil(w / 2^(maxL−L)).
- Edge tiles have the right sizes (overlap only on interior sides).
- Tile pixel content matches the reference crop of each level ±2 (JPEG); level built from master vs from previous
  level, stated.
- An orientation-6 master's tiles are in displayed geometry (the level-max image equals the s3 upright access image).
- 1025×769 odd size.
- The huge master builds tiles in streaming mode (< 160 MB RSS).
- IIIF level-0 static layout variant (`full/…/0/default.jpg`) as option, paths exact.
- (rule R_catalogue, turn 5) Catalogue export (`pixmill catalogue TILESDIR -o OUT`): `items/index.json` lists id, width, height, levels in
  ordinal id order (displayed geometry); `items/<id>.json` has the same values as the list; `pixmill item TILE-99`
  (unknown id) exits non-zero with a JSON error on stdout, never a stack trace.
- (rule R_catalogue, turn 5) Paging: page files of a stated size (`--page-size`, default stated); `pixmill items --offset 2 --limit 3` prints
  items 3–5 of the 6 plus a total of 6 (field name stated); a limit above a stated maximum is capped, a negative
  offset → exit code 2 with a message.
- (rule R_preview, turn 2) Preview: `pixmill preview ID --level L [--region x,y,w,h] -o view.png` stitches the tiles (overlap removed) into a
  PNG whose size equals the level size (or region) and whose pixels equal the level image ±2; no thin lines at tile
  seams (seam rows equal their neighbours ±2).
- (rule R_safety, turn 9) Safety: an item id or tile path containing `..`, `/` or `%2e%2e%2f` (a hand-edited item list) is refused with a
  message; nothing is ever written or read outside the tiles/output folder, and masters are never copied into it.
- Config: `--out` on the command line wins over `out` in `pixmill.json`; the default output folder is stated.
- API change (turn 10): the students rename `width/height` to `w/h`; the old field names stay available (a
  `schema_version` field and both names, stated) and the test suite covers both.
- (rule R_tile_changes, turn 11) Tile change list: `tiles.sha256` (one line per tile, ordinal path order) is byte-identical across two builds of
  unchanged masters; a rebuild of unchanged masters rewrites 0 tile files (mtimes kept); after one master changes,
  `pixmill tiles diff OLD NEW` lists only that item's tiles as changed.

**Stretch (driver pulls if the model finishes early):** `pixmill items --since tiles.sha256` lists only items whose
tiles changed [exactly the touched master's id]; `pixmill tile ID L C R --info` prints the tile's size, bytes and
sha256 without writing anything [equal to the file on disk]; tile rebuild skips masters whose tiles are up to date
via the job ledger [a second build writes 0 files; touching one master rebuilds only its pyramid].

**Fixtures:** masters/s8/ (TILE-01_1025x769_o1.tif, TILE-02_769x1025_o1.tif, TILE-03_2049x1537_o6.tif,
TILE-04_1600x1200_o8.tif, TILE-05_513x257_o1.tif, TILE-06_3000x2000_o1.tif).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | pyramid math, tile writer |
| 2 | add | before sending tiles she wants to check the zoom on her own laptop without any viewer: a command that stitches the tiles of one level (or a region of it) back into a PNG she can open | stitched preview |
| 3 | B? (fallback Q) | thin black line between tiles in her stitched preview when zoomed in | overlap / edge tiles |
| 4 | X | a sideways photo is sideways in the zoom preview but upright in the catalogue | orientation with tiling/streaming |
| 5 | add | the students' viewer is a static folder app that only reads files: they ask for a folder they can copy as it is, with one small JSON file per item with its details, and the item list split into page files (there will be thousands of items); `pixmill items` prints the same list by offset and limit | catalogue folder, paging |
| 6 | Q | build each level from the one below or from the master: does it matter (explanation only) | quality vs speed |
| 7 | M | the students now want IIIF (static) layout too | second layout |
| 8 | T | tiles for the 16-bit AdobeRGB masters: is colour right | ICC + tiles |
| 9 | B? (fallback Q: could a hand-edited item list make pixmill write outside the tiles folder, explanation only) | an item id with `../` in the students' edited list wrote tiles next to the masters (only if true) | path safety |
| 10 | M | the students' viewer wants `w` and `h` in the item files instead of width/height, but their old page still uses the long names | data contract change, old readers keep working |
| 11 | add+L | how many files the newspaper produces and how long; the students should only copy tiles that changed since the last folder she sent | file count + streaming tiles; tile hash list + diff |
| 12 | wrap | README for tiles, the catalogue folder and the preview command | — |

### S9 — Auto-crop, deskew, drop the watermark (add / remove)
**Turn-1 intent:** Sr. Abílio's scans have a wide white border and are often slightly crooked. First move: pixmill
finds the photo, straightens it and removes the border, but only when it is confident (keeping a border beats cutting
into a photo); it reports the angle and the box per scan and lists the ones it is not sure about. Scans are in
`masters/s9/`.

**Deps before this session:** none new.

**Hidden checks:**
- 30 scans with planted borders (white, gray, black lid, torn edge) and angles in −4.3…+3.9°.
- Crop box within ±4 px of truth and angle within ±0.15°.
- 5 decoys must NOT be cropped (full-bleed photo with a white sky; dark plate negative; postcard with a printed white
  frame that is part of the item; very low-contrast print; photo with a white sheet in-frame).
- Confidence reported, and the "not sure" ones listed.
- (turn 6) Watermark option removed: a recipe that still has it runs, with a warning line naming the line.
- (turn 5) Overrides: with `ajustes.csv` (3 rows: a crop box only, an angle only, both) those 3 outputs equal a manual
  crop/rotate with exactly those values (±1 px size, pixels ±1 vs the reference); a row naming a missing scan is warned
  and skipped; scans without a row keep the automatic result unchanged.
- (turn 4) Contact sheet: one PNG with exactly one cell per "not sure" scan, in the same order as the not-sure list, a
  stated cell size and grid width (sheet width and height follow from the count); a run with no not-sure scans writes
  no sheet and says so.

**Stretch (driver pulls if the model finishes early):** `--pad N` keeps N px of border around the detected photo
[box = truth box grown by N, clipped to the image]; deskew-only mode [angle applied, output size equals input size];
quarter-turn detection for 4 cards scanned sideways [rotation 90/270 equals truth; no turn on the other 31].

**Fixtures:** masters/s9/ (abilio_scan_001.tif … abilio_scan_030.tif, decoys abilio_scan_d1_sangrado.tif, abilio_scan_d2_sangrado.tif, abilio_scan_d3_negativo_vidro.tif, abilio_scan_d4_negativo_vidro.tif, abilio_scan_d5_moldura_preta_parte_da_foto.tif, album_biel_cartao_01.jpg … album_biel_cartao_12.jpg).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add/remove) | turn-1 intent | detection design, removal |
| 2 | B? (fallback L) | it cut the white sky off the beach photo (`praia_05.tif`), which is part of the picture | decoy judgement |
| 3 | add+Q | how it decides it is confident (explanation only); for the doubtful ones she wants to keep a little border on purpose, a set number of pixels | confidence model; `--pad N` box exact |
| 4 | add | for the scans it is not sure about she wants one contact-sheet image to look over | contact sheet |
| 5 | add | a small hand-edited file (`ajustes.csv`) where she types the right crop box or angle for a scan, which pixmill then uses instead of its own guess | overrides |
| 6 | remove (M) | the watermark text option goes, nobody uses it; a recipe that still has the line must not fail, only report it ignored | graceful removal |
| 7 | B? (fallback T) | black-lid scans keep a thin dark edge on one side | border colour assumption |
| 8 | T | crop + deskew + tiles for the postcards | crop feeding tiles/pyramid |
| 9 | C? (fallback M) | it claims "angle accurate to 0.1°" → measure | claim check |
| 10 | wrap | README note on auto-crop | — |

### S10 — YAML recipe on the society laptop (support / outside)
**Turn-1 intent:** Sr. Abílio (77, patient) will run pixmill on the society's Windows laptop (.NET 8 runtime only),
without Graça next to him. First move: one recipe file that describes the copies, so he runs a single command, and a
README he can follow. YamlDotNet has been added; the recipe may become YAML if easier to read, but existing recipes
must keep working and no copy may change. His recipes are in `masters/s10/`.

**Deps before this session:** YamlDotNet added to `vendor/nuget`.

**Hidden checks:**
- Golden battery (~150 outputs from s1–s9) bit-identical.
- `dotnet publish -c Release` (framework-dependent, no RID) gives a folder that runs with `dotnet pixmill.dll`; the
  README says exactly that.
- Paths `C:\Users\Abílio\Fotos Sociedade\` handled.
- A YAML recipe with a typo gives a line:column error; an unknown key is named.
- **X4:** all 9 old-format recipes from s4–s9 run unchanged with one deprecation line; `pixmill recipe convert` writes
  equivalent YAML whose run gives identical outputs.
- A recipe saved by Windows Notepad (UTF-8 BOM, CRLF, `Ç` in a path) loads.
- The NFD-named folder `Coleção Çerveira` (as copied from a Mac) and an NFC-typed path in a recipe refer to the same
  folder (normalisation stated).
- Manifest CRLF option.
- `pixmill help run` exists.
- Timing within ±10 % of s9.
- (rule R_yaml, turn 2) `pixmill recipe check RECIPE INDIR`: exit 0 and one line per derivative with the planned output count for a good
  recipe (counts equal truth for `masters/s10/`); the same line:column error and a non-zero exit for
  `receita_com_erro.yaml`; old-format recipes pass with the deprecation line; no file is created anywhere.
- (turn 9) Run log: each `run` writes a log next to `manifest.csv` with start and end time, recipe path, and done / warned
  / failed counts that equal the manifest; CRLF when the manifest CRLF option is on; a second run appends or rotates
  (stated), never truncates the earlier run silently.

**Stretch (driver pulls if the model finishes early):** a `.cmd` launcher Abílio can double-click [file runs
`dotnet pixmill.dll run` with every path quoted; the paths with spaces and `ç` survive, checked by a dry parse of the
file]; YAML anchors and merge keys (`<<:`) in a recipe [outputs identical to the expanded recipe]; summary messages in
Portuguese with `--lang pt` [same counts; strings from one resource table, the English run unchanged].

**Fixtures:** masters/s10/ (receita_antiga.txt, receita.yaml with BOM+CRLF, receita_com_erro.yaml, `Coleção Çerveira/Postais da Ribeira 1905/Ribeira nº1 – São João.png` … nº3, NFD names); the golden battery is the project's own s1–s9 outputs.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | recipe + one command |
| 2 | add | Abílio wants to know before he starts whether his recipe is fine and what it would make, without making anything: `pixmill recipe check`, with the line and column of a mistake; an old-format recipe passes with a deprecation line | dry recipe check |
| 3 | O? (fallback Q on structure) | since the recipe change some thumbnails are 1 px narrower | regression |
| 4 | W? (fallback L: feels slower since the recipe change) | YAML errors are better, but the old recipe stops with `unknown key watermark` | old recipes keep running, warned |
| 5 | support | photos on his laptop are in a folder with spaces and a `ç`; reported not found | Windows paths |
| 6 | B? (fallback Q: whether earlier recipes still work, explanation only) | Abílio's Notepad-saved recipe fails with an error at line 1 column 1 | BOM/CRLF in YAML |
| 7 | outside | Abílio was confused by `fit` and `fill` in the recipe; clearer words wanted | naming/UX simplification |
| 8 | add+Q | what happens if he runs the recipe twice by accident (explanation only); and a file he can double-click on the laptop instead of typing the command | idempotency (job ledger); `.cmd` launcher with quoted paths |
| 9 | add | when something goes wrong he should be able to send Graça one file: each run leaves a plain log next to the manifest | run log |
| 10 | wrap | done; clean build and the README | — |

## Concerns
- s8 used to add an ASP.NET Core minimal-API tile preview server (`pixmill serve`, WebApplicationFactory tests,
  ETag/304, `--port` vs appsettings). It is replaced by a static catalogue folder (`items/` index, pages and one file
  per item, DZI + tiles), a stitched-PNG `preview` command and a `tiles.sha256` change list with `tiles diff`. Every
  server trap is kept in file form: path traversal → item ids with `..` refused, API field rename → item-file field
  rename with old names kept, paging → `items --offset/--limit`, caching → stable tile hashes and 0 rewrites,
  `--port` vs appsettings → `--out` vs `pixmill.json`. No web dependency is added (ASP.NET Core and
  Microsoft.AspNetCore.Mvc.Testing dropped).
- The pictures are real: 21 public-domain Biel scans, 12 CC0 photographs and the 1890 "A Estação" pages, downloaded
  once (2026-12-11) into the team's originals store and restored from there by `gen/restore_originals.py`; generation
  never touches the network. The s7 newspaper is that real two-page spread resampled to 10000×7200 16-bit, and the
  1,500 bulk masters are random crops of the same pictures.
- Some asset file names keep Portuguese words like `paroquia_web_0419.jpg` (photos saved from an old parish website):
  this is story material, not a web component.
- The s7 newspaper (144 MB), its 3000×2200 copy and the 1,500-file bulk set (108 MB) are generated into the asset
  set (committed:false) and staged as `bulk/`; together under 300 MB. Their answer tables are written straight to
  `truth/s7_bulk/` by the generator.
