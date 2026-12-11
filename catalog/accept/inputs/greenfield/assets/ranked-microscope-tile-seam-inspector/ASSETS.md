# seamcheck assets (card ranked-microscope-tile-seam-inspector) — Amara's scan folders

Everything is generated (own work, CC0) by `gen/build_all.py` with `gen/tiles.py` (numpy + stdlib): a procedural
"tissue" image (cell-like Gaussian blobs, fibres, smooth background) is cut into 256 x 256 tiles at known integer
positions on a 224 px grid (32 px nominal overlap), multiplied by per-tile gain and (s4) an off-centre vignetting
field, with Gaussian noise, and written as baseline little-endian 16-bit greyscale TIFF (uncompressed, one strip).
`positions.csv` is written as a microscope's position export: stage micrometres at each tile's top-left, stage Y up,
0.65 µm per pixel, one row per tile in acquisition order (s5 is a snake). The s6 scan carries a periodic
calibration-grid patch (8 px period) over the s005–s006 overlap only. At build time a reference matcher (high-passed
normalised cross-correlation over ±12 px) is run on every seam read back from disk and asserted to recover the true
shift with a second-peak ratio below 0.5, except the grid seam (ratio 0.997). No public images are used.

Regenerate (from this folder): `python3 -I gen/build_all.py` (about 5 s).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/scans/s1/` kidney_10x_s001–s004.tif, positions.csv, README_positions.txt | nominal 2 x 2 | s1 | generated, seed 101 | CC0 | 0.54 MB | build_all |
| `samples/scans/s2/` liver_10x_s001–s004.tif, positions.csv | s002 off by (+2, +1) px | s2, s3 | seed 202 | CC0 | 0.54 MB | build_all |
| `samples/scans/s4/` lung_20x_s001–s004.tif, flatfield_10x.tif, positions.csv | vignetting + gains 1.00/1.00/1.15/0.92 | s4 | seed 404 | CC0 | 0.67 MB | build_all |
| `samples/scans/s5/` brain_10x_s001–s016.tif, positions.csv | 4 x 4 snake, third row +6 px | s5–s10 | seed 505 | CC0 | 2.1 MB | build_all |
| `samples/scans/s6/` grid_10x_s001–s009.tif, positions.csv | grid over s005–s006; s006 (+3, −2) | s6 | seed 606 | CC0 | 1.2 MB | build_all |
| `samples/scans/s7/` blendtest_s001/s002.tif, positions.csv | flat 1000 and 3000 | s7, s9 | generated | CC0 | 0.27 MB | build_all |
| `samples/scans/s8/` colon_10x_s001–s008.tif, positions.csv (lists s009) | missing corner; s005 (−3, +2) | s8 | seed 808 | CC0 | 1.1 MB | build_all |
| `samples/notes/s8_missing_tile.txt` | the user's email | s8 | hand-written in build_all | CC0 | <1 KB | build_all |
| `samples/fiji/TileConfiguration.registered.txt` | Fiji's output format (another scan) | s10 | hand-written in build_all | CC0 | <1 KB | build_all |
| `truth/seamcheck.json` | positions, seam deviations, reference matches and peak ratios, gains and ratios (with and without flat field), blend values, raw tile hashes, missing tile | s1–s10 | generator | — | 15 KB | build_all |
| `check_inputs/tcparse.py`, `tiffpx.py`, `pngstat.py` | QA measurers (stdlib) run by the adapter; never staged | s3–s10 | hand-written | CC0 | 12 KB | hand-written |

Totals: committed ≈ 6.5 MB; nothing uncommitted.

Truth notes: positions are integers, relative to the first tile, image axes (x right, y down). Seam deviations are
measured shift minus nominal step. Gain ratios are B/A over the nominal overlap; both directions are accepted. Blend
values assume weights summing to one across the overlap; checks allow about ±1 px of ramp definition.
