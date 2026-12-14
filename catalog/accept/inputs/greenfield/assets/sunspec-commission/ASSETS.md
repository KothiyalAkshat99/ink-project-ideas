# sunspec-commission assets — Tamsin's `commissioning/` folder, the QA device emulator and the truth

Regenerate (stdlib Python only, from this folder; deterministic):
```
python3 -I gen/make_assets.py --out .        # dumps, site inventory, Pellam dumps, QA site image, quirks, probes, truth/
python3 -I gen/ref_site_scan.py --assets .   # optional: re-calibrates truth/site_timing.json (host-dependent times)
```
`make_assets.py` reads the committed SunSpec JSON and the hand-written sheets and map file; it never touches the notes,
`tools/ptypair.py`, the sheets, the map or `check_inputs/qa_modbus.py`.

## Real material: SunSpec information model definitions

| Item | Value |
|---|---|
| Source | sunspec/models GitHub repository, `json/` folder + `LICENSE`, tag **v2026-04-20** (commit `a0b3e732ca9c163889a9c33f41c9315668a2488c`) |
| URL fetched | https://codeload.github.com/sunspec/models/tar.gz/refs/tags/v2026-04-20 (fetched once, 2026-12-12) |
| Tarball sha256 | `ef31dbc1c580d1832c7d1f3369dcde9c3d3e9f2b99e67c5f2b5c6e7613666442` (583,940 bytes; not committed) |
| Licence | **Apache License 2.0**, confirmed from the repository's `LICENSE` file (copied unchanged next to the models); redistribution of the unmodified files with the licence is allowed |
| Attribution | SunSpec Alliance, SunSpec information model definitions (sunspec/models) |
| Used | 18 model files (1, 101, 103, 120–124, 126, 160, 203, 213, 701–705, 713) + `schema.json`, byte-identical to the tag; `README.txt` (persona's note on where they came from) is own text |

Per-file sha256 of the copied files (`samples/commissioning/sunspec-models/`):

| File | Bytes | sha256 |
|---|---|---|
| `LICENSE` | 11357 | `c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4` |
| `model_1.json` | 3381 | `04af1c080d2fe21cb620233c5d20308d3386170deec035694c8c1f13720ad31d` |
| `model_101.json` | 13892 | `9d223f5e09734c70cec9435ac107f1e41fa54029ba2895f57e513a8f9d8df2bc` |
| `model_103.json` | 14165 | `5b5dd26a9cb8058e32c1f70f5c3a9681d326cbb37068d1f3b9765b5188fe7455` |
| `model_120.json` | 9040 | `9fef637dfe8ba3974abf776642360df5d1ecc8ed6ff8b6ffc72fd6d94c7b6c02` |
| `model_121.json` | 11320 | `fb85cfcad89093ff5175347a28eb5739bc55e81510b8388347710cc2257300cb` |
| `model_122.json` | 11116 | `b2ea1d4b28b0d9d7b5d792fe0eafb6b0c68bcd564c3cba31e2c3262bab6725f8` |
| `model_123.json` | 9853 | `bceda31f15c184034c2c8c2bb80c54e4e45c6bacd54b4fccab837b3651e6364a` |
| `model_124.json` | 9353 | `2ff59d8c13569778f8ec89cfc0f260242a23f0506b5c8400079dc96e740c9354` |
| `model_126.json` | 21827 | `ab0186c770187f7fe75dfe786a14b798eb8af66e4aba09e0e6944ba9db19e657` |
| `model_160.json` | 12979 | `43934f58ae2de0aec647e439d195dd29d623d90579b7e3b0e003d5920c26a2d0` |
| `model_203.json` | 23241 | `0038b9bf820a91e3629ca6d0cf12c4eddedd25127f1fbbb93aa458209e83012b` |
| `model_213.json` | 19487 | `7492f37c4ed60986e1a1a11201a8458e93ed454ca090941187e02cb0b4874dcf` |
| `model_701.json` | 32927 | `0ef1c1968241e9ac3d7e4a1ed0da2c63c420a37d7f71bfe300e8da8ce31b34dd` |
| `model_702.json` | 26666 | `30aee97da4ae71a92cdb13d7c04e99d649fd89459be95294511c7a57862954ee` |
| `model_703.json` | 5518 | `96c01118a8fc262947c7f45f6aea0ff99ac113eefe46e1885b7135d8132bb881` |
| `model_704.json` | 33213 | `3600babfeec08fa17349012281a80e992e404229127b3f27f62528d3f4522cb9` |
| `model_705.json` | 16282 | `407f01cac4d8fb38f1ff40381cff8f3056306dd610ad04b1cb2d9d3483422526` |
| `model_713.json` | 4027 | `1d3e0d06ee10b02c81cbe01a3eab146a9ba75bc850783c8baaa1119539d294c0` |
| `schema.json` | 5432 | `cf7c3700c4be402c48cf16f91417873a1d707a4805e19d80fb5c951ec2fbc576` |

## Everything else (own work, CC0)

All brands (Arvenko, Wendmark, Solvane, Pellam), the contractor, sites, serial numbers, IP addresses and people are
fictional. Register images are built from the real model definitions by the reference encoder in `gen/sunspec_ref.py`
(engineering values → raw registers with each device's scale factors; not-implemented patterns where a firmware lacks
a point; repeating groups sized per firmware), seed 2318.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/commissioning/dumps/bench/ax20_bench_2026-09-03.csv` | Arvenko AX20-TL bench unit, service-tool export (0-based address, hex): models 1, 103, 120–123, vendor 64110, every point populated | s1–s5, s9 | generated | CC0 | 4 KB | make_assets.py |
| `samples/commissioning/dumps/bench/ax20_bench_modpoll.txt` | the same unit's first 125 registers as a modpoll `-t 4:hex` capture (`[40001]` = address 40000) | s1 (R_modpoll) | generated | CC0 | 3 KB | make_assets.py |
| `samples/commissioning/dumps/bench/ax10_training_rig.csv` | 2019 AX10-S: Common model L = 65 (no pad), model 101, 120 | s2 (R_short_common) | generated | CC0 | 2 KB | make_assets.py |
| `samples/commissioning/dumps/datasheet/wendmark_wm3ct.csv` | WM3-CT meter, SunSpec at register 0, models 1 + 203 (int + SF, TotWh_SF = +1) | s2 (R_meter_base0) | generated | CC0 | 2 KB | make_assets.py |
| `samples/commissioning/dumps/site/oakfield-cold-store/INV01..06.modpoll.txt`, `METER.modpoll.txt` | Oakfield captures, multi-poll modpoll files; AX33 fw 3.2 with not-implemented patterns of every type (int16 0x8000, uint16/enum16/bitfield16 0xFFFF, uint32/bitfield32 0xFFFFFFFF, acc32/acc64 0, all-zero strings, sunssf 0x8000 under a normal-looking DCA raw 2341), INV04 WH = 0, INV05 VMax 264.5; WM3-F float meter (model 213) with NaN for per-phase PF/var | s6 | generated | CC0 | 80 KB | make_assets.py |
| `samples/commissioning/dumps/site/eastgate-dc/A01..D10.csv` | 40 AX33 fw 3.4.1 exports; A04 limit 100 % / DISABLED, B09 ECPNomHz 60.00, C03 fw 3.3.9 | s7 | generated | CC0 | 330 KB | make_assets.py |
| `samples/commissioning/sites/eastgate-dc/inventory.csv` | asset-register export: tag, block, gateway_ip, port, unit_id, make, model, serial | s7 | generated | CC0 | 2 KB | make_assets.py |
| `samples/commissioning/dumps/datasheet/solvane_hx10_fw240.csv`, `solvane_hx6_fw172.csv` | DER models 701–705, 713, 160; 705 3×4 (HX10) and 2×6 (HX6) curves, 160 with 3 / 2 trackers, 702 four registers longer than the JSON on fw 2.4; curve 1 ReadOnly = R | s8 | generated | CC0 | 10 KB | make_assets.py |
| `samples/commissioning/dumps/site/mill-lane/pellam_u1..3.csv` | Pellam PS-8 input + holding tables (`table,address,value`), U32 low word first | s10 | generated | CC0 | 3 KB | make_assets.py |
| `samples/commissioning/sheets/*.yaml` (6) | her commissioning sheets: Haverleigh (s4/s5), Oakfield (s6), Eastgate (s7), Solvane template (s8), Kingsway fixed after the near miss (s9), Mill Lane Pellam (s10) | s4–s10 | hand-written | CC0 | 6 KB | — |
| `samples/commissioning/maps/pellam-ps8.yaml` | her transcription of the (fictional) Pellam register table | s10 | hand-written | CC0 | 2 KB | — |
| `samples/commissioning/notes/*.md` (6) | bench behaviour, Oakfield visit, Eastgate gateways, Solvane hybrids, Kingsway near miss, Pellam RS-485 | s3, s6–s10 | hand-written | CC0 | 9 KB | — |
| `samples/commissioning/tools/ptypair.py` | her stdlib-Python pair of linked raw pseudo-terminals (socat stand-in) | s10 | hand-written | CC0 | 1 KB | — |
| `samples/commissioning/sunspec-models/README.txt` | where the models came from | s2 | hand-written | CC0 | <1 KB | — |
| `check_inputs/qa_modbus.py` | QA device emulator (TCP gateways and RTU on a pty, quirks, wire record) and probe client for her simulator | all checks | hand-written | — | 24 KB | — |
| `check_inputs/quirks/*.json` | bench (64-register limit, late answers, socket resets), bench clamp, Eastgate gateways (50 ms gap, 2 connections, C07 flaky, D10 0x0B), Pellam bus (first CRC garbled) | s3, s5, s7, s10 | generated | — | 1 KB | make_assets.py |
| `check_inputs/probes/*.txt` | probe scripts for her simulator (s1 bench, s1 modpoll, s6 replay, s10 RTU) | s1, s6, s10 | generated | — | 1 KB | make_assets.py |
| `check_inputs/eastgate_site.json` | the 40 images grouped by gateway for the emulator's site mode | s7 | generated | — | 130 KB | make_assets.py |
| `check_inputs/sheets/haverleigh_typo.yaml` | Haverleigh sheet with `121.VMaxx` | s4 (R_sheet_typo) | hand-made copy | — | 1 KB | — |
| `truth/truth.json` | per device: base, chain (id, L, start, extra registers), every decoded point (value, address, raw, implemented); sheet comparisons and verdicts; write addresses/raw values; Eastgate results; Pellam values and sheet results; probe expectations | all | reference decoder | — | 410 KB | make_assets.py |
| `truth/checks.json` | flat keys used by the specs (dotted SunSpec paths can't be truth keys) | all | reference decoder | — | 1 KB | make_assets.py |
| `truth/site_timing.json` | wall times of three reference scanners against the Eastgate emulator (sequential ≈ 42 s, per gateway ≈ 12 s, interleaved ≈ 3.7 s) and the 10 s budget | s7 | `gen/ref_site_scan.py` run 2026-12-12 | — | 1 KB | calibration run (host-dependent, kept as recorded) |
| `gen/sunspec_ref.py`, `gen/make_assets.py`, `gen/ref_site_scan.py` | reference encoder/decoder, generator, site-scan calibration | — | own code | — | 100 KB | — |

Sizes: samples ≈ 0.53 MB (92 files), check_inputs ≈ 0.2 MB, truth ≈ 0.41 MB, gen ≈ 0.1 MB; everything committed,
nothing above 0.5 MB per file. Staged per session: the whole `commissioning/` folder (0.53 MB) before s1.

**Change 2026-12-14 (front-load pass):** `samples/commissioning/notes/oakfield-visit.md` gained her list of SunSpec's
not-implemented values per point type and how the tool should treat them (NOT IMPLEMENTED, INCOMPLETE, `set`
refuses), so the s6 turn-1 ask can point to the note instead of restating the rules. Samples, truth and checks are
unchanged; MANIFEST hashes regenerated.
