# spanwise assets (ranked-visual-inspection-alignment-notebook): Gareth's photos/, bms/, targets/, alignment/, regions/, journals/, report/

Everything is generated (own work, CC0). Glanmor County Council, bridge B127 and the inspectors are fictional.
Camera makes/models (Olympus TG-5, OM System TG-7) appear only as EXIF strings, as real cameras write them.

Regenerate everything (≈ 15 s, Python 3.10+ with numpy and Pillow; deterministic, seeded):
```
python3 -I gen/make_assets.py --out .
```
Each element face is a planar wall model at 1 px = 1 mm (procedural concrete, formwork joints, stains, pits,
cracks; 2025 adds crack growth and spalls; the stickers are drawn last). Photos are rendered through a pinhole camera
homography (f = 1450 px, 1200×900), blurred, noised and saved as JPEG with EXIF (DateTimeOriginal, ExposureTime,
FNumber, ISO). Truth comes from the known homographies.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/photos/visit_2019-06/*.JPG` + `photo_log_2019.csv` | six element faces + a general view; log `;`-separated with legacy names | s1+ | rendered | CC0 | 1.2 MB | make_assets.py |
| `samples/photos/visit_2025-06/*.JPG` + `photo_log_2025.csv` | the same faces from other angles, a close-up, a general view; moss over A2 T4; low light under the soffit | s1+ | rendered | CC0 | 1.5 MB | make_assets.py |
| `samples/photos/visit_2025-09_followup/P9020007.JPG` | follow-up of pier 1 north (no log) | s9 | rendered | CC0 | 0.2 MB | make_assets.py |
| `samples/bms/B127_elements.csv` | BMS element export with LegacyRef | s1 | generated | CC0 | 1 KB | make_assets.py |
| `samples/targets/*_targets.csv` + README | target layout sheets in mm | s2+ | generated | CC0 | 2 KB | make_assets.py |
| `samples/alignment/B127-{P1N,A2,SOF1}_points.csv` | clicked target positions (±0.4 px; A2 T4 on the moss edge) | s2, s5, s8 | generated | CC0 | 1 KB | make_assets.py |
| `samples/regions/B127-P1N_regions.json`, `B127-SOF1_regions.json`, `condition_scale.txt` | regions drawn on the 2019 photos; rating scale | s6, s8, s9 | generated | CC0 | 3 KB | make_assets.py |
| `samples/journals/toughbook-{gareth,sian}.jsonl` + README | offline field notes with bases | s7, s10 | hand-written | CC0 | 3 KB | make_assets.py |
| `samples/report/report_fields.csv` + README | Word template field list | s10 | hand-written | CC0 | 1 KB | make_assets.py |
| `check_inputs/extra_P1S_angled.JPG` | a 35° photo for detection (check-only) | s4 checks | rendered | CC0 | 0.2 MB | make_assets.py |
| `check_inputs/B127-A2_points_clean.csv` | A2 points with T4 re-clicked (check-only) | s5 checks | generated | CC0 | 1 KB | make_assets.py |
| `truth/s1_register.csv` | photo register | s1, s9 | generator | CC0 | 1 KB | make_assets.py |
| `truth/s2_corners_P1N.csv`, `s2_residuals_P1N.csv` | true homography corners; DLT residuals | s2, s3, s5 | generator | CC0 | 1 KB | make_assets.py |
| `truth/s4_targets_*.csv` | true target centres per 2025 photo and the extra photo | s4, s6 | generator | CC0 | 3 KB | make_assets.py |
| `truth/s5_outlier_A2.csv`, `s6_areas_P1N.csv`, `s7_*.csv`, `s8_exposure_SOF1.csv`, `s9_regions_in_followup.csv`, `s10_regions_P1N.csv`, `truth.json` | outlier, face areas, merge, exposure, reprojected regions, report rows, all homographies | s5-s10 | generator | CC0 | 30 KB | make_assets.py |

Staging: `samples/<dir>/` → project `<dir>/` at the session that brings it. `check_inputs/` and `truth/` are never
staged.
