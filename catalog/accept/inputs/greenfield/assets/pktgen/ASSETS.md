# pktgen assets: CCSDS space packets, station pass files and TM frames for a fictional two-cubesat mission

`gen/build_all.py` (stdlib only, deterministic, fixed seeds) generates everything in about 2 seconds:
`python3 -I gen/build_all.py`. No real spacecraft data is used. Layouts follow the public CCSDS standards: Space
Packet Protocol 133.0-B-2 (6-byte primary header, 11-bit APID, 14-bit sequence count), a PUS-C-style secondary header,
CRC-16/CCITT-FALSE packet error control, and TM Synchronization and Channel Coding / TM Space Data Link Protocol
132.0-B-3 frames (ASM 1ACFFC1D, first-header pointer, idle data 0x7FE, idle packets APID 0x7FF). The mission (NILA-1,
NILA-2), the company, the stations (BLR, SVL, LS2) and all people are fictional. NavIC week/time-of-week values use the
NavIC (IRNSS) time epoch of 22 August 1999, 5 s ahead of UTC since 2017.

Every packet is built from field values the generator chooses; truth is those values (and counts derived from what
the generator damaged or dropped), never a re-decode. An independent decoder written during carding (not shipped)
re-decoded every pass, the corpus and the frame file and matched the truth.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/specs/nila.layout` | the mission layout file, format 1 (header comments define the format) | s1- | generated | own (CC0) | 4 KB | spec_v1() |
| `samples/notes/ground_record_format.txt` | station record format (ASM, ERT, length) | s1 | generated | CC0 | <1 KB | GROUND_RECORD |
| `samples/archive/NILA1_2025-03-03_0412_BLR.pkt` | NILA-1 pass, 2,315 packets, 7 HK lost at the station | s1, s2 | generated | CC0 | 123 KB | s1() |
| `samples/archive/NILA1_2025-03-03_0419_SVL.pkt` | overlapping pass: 509 shared packets, 2 CRC-damaged, ADCS sequence wrap, 3 HK lost by both | s2 | generated | CC0 | 124 KB | s2() |
| `samples/notes/tc_commanding.txt`, `samples/notes/payload_c_header_request.txt` | TC conventions; the imager team's C header request | s3 | generated | CC0 | 1 KB | TC_NOTE, PAYLOAD_C |
| `samples/archive/NILA2_2025-06-14_0731_BLR.pkt`, `samples/notes/fsw23_upload.txt` | NILA-2 after FSW 2.3: realtime HK layout 2, interleaved recorder playback from before the switch-over (120 layout 1, 120 layout 2); limit material (battery dip, CCD over-temperature, one-sample and two-sample blips) | s4, s6, s8, s9 | generated | CC0 | 154 KB | s4() |
| `samples/corpus/groundfuzz/gf_*.pkt` (14) | the ground team's hostile corpus: one class of damage per file | s5 | generated | CC0 | 50 KB | hostile_variants() |
| `samples/archive/NILA2_2025-07-01_0918_SVL.pkt`, `samples/notes/GS-INC-2025-0702.txt` | glitched pass (4 damaged records) and the incident note | s5 | generated | CC0 | 71 KB | s5() |
| `samples/specs/calibration.txt`, `samples/specs/limits.txt` | TVAC table, focus polynomial; OP-07 limit sets with persistence | s6 | generated | CC0 | 1.4 KB | CAL_TXT, LIM_TXT |
| `samples/specs/FORMAT-v2.txt`, `samples/specs/nila_imager.layout2` | format 2 agreement and the imager team's file | s7 | generated | CC0 | 2.4 KB | FORMAT2_DOC, spec_v2_imager() |
| `samples/archive/NILA2_2025-08-20_1102_BLR.pkt` | pass with 10 `img_stats` packets (0 to 15 bands) | s7, s9 | generated | CC0 | 71 KB | s7() |
| `samples/specs/archive/nila_2024-11.layout`, `samples/specs/archive/nila_2025-07.layout`, `samples/archive/NILA1_2024-11-18_0207_BLR.pkt` | archived format 1 snapshots (the July one with a layout 2 block) and a Nov 2024 archive | s7, s8 | generated | CC0 | 63 KB | main(), s7() |
| `samples/notes/payload_moved_to_rust.txt` | the imager team drops C | s8 | generated | CC0 | <1 KB | PAYLOAD_RUST |
| `samples/notes/ARB_AR-2025-031.txt` | anomaly review board request | s9 | generated | CC0 | <1 KB | ARB |
| `samples/frames/NILA2_2025-10-06_0544_LS2.cadu`, `samples/notes/LS2_delivery_icd.txt` | 73 CADUs (VC0 realtime, VC1 playback, VC7 idle; one VC0 frame dropped, one VC1 frame with a bad FECF) | s10 | generated | CC0 | 83 KB | s10() |
| `check_inputs/hostile_holdout/h_*.pkt` (15) | held-back hostile files, same 14 classes plus one combined; never staged | s5 | generated | CC0 | 43 KB | s5() |
| `check_inputs/format3.layout2`, `check_inputs/bad_line.layout` | a format 3 file; a format 1 file with a bad type on line 25; never staged | s1, s7 | generated | CC0 | 3 KB | main() |
| `truth/pktgen.json` | field values per checked packet, counts, CRC failures, gaps, duplicates, limit events, calibrated values, bit offsets, frame losses | all | generator | — | 20 KB | main() |

Totals: about 0.9 MB committed, nothing uncommitted.
