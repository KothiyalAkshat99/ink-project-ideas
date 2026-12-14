# otsift assets: control-centre and substation captures, point lists and switching orders

`gen/build_all.py` (stdlib only, deterministic) writes everything. No real capture, utility or person is used. The
captures are written by a hand-written pcapng/pcap writer; frames follow the public DNP3 (IEEE 1815: link frames
with CRC per 16-byte block, transport header, application layer, CROB g12v1, binary input events g2v2, class
polls, unsolicited responses) and IEC 60870-5-104 layouts (APCI I/S/U formats, ASDU types 13, 31, 46 and 103,
CP56Time2a in AST). The transmission operator, substations (QASR-380, NAKHEEL-132, WADI-132), IP plan, engineers
and orders are fictional; order numbers carry the Hijri year 1447. TCP checksums are zero (checksum offload on the
capture host). Truth applies Faisal's written rules (`samples/notes/reconcile_rules.txt`) to the controls the
generator planted; an independent decoder was run over the captures while carding.

Regenerate: `python3 -I gen/build_all.py` (seconds). `--big` adds `samples/captures/big/` (2.87 GB, about 40 s, not
committed; its sha256 is in MANIFEST.json).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/captures/CC-SPAN_20251102.pcapng` | Sunday ACC SPAN, 24 h: 14 executions, a cancelled SELECT, a refused close and its retry, a retransmitted DIRECT_OPERATE, a control split over two TCP segments, a missing ACTCON, an earth switch that never indicates | s1, s2, s5, s6, s8, s9 | generated | CC0 | 1.5 MB | build_day_captures() |
| `samples/captures/CC-SPAN_20251107.pcapng` | Friday SPAN: capacitor switched on a Friday; window 20:00-00:30 across midnight | s1, s2 | generated | CC0 | 1.2 MB | build_day_captures() |
| `samples/config/points.csv`, `samples/config/otcc_mapping.csv` | SCADA point list (bilingual descriptions); compliance team's finding → OTCC reference table | s1, s5 | generated | CC0 | 2 KB | POINTS, OTCC_MAP |
| `samples/orders/sheets/*.txt`, `samples/orders/standing/ST-1447-007.txt` | typed switching orders (one with inexact tags), standing permission Sun-Thu 07:00-15:00 | s2, s4, s8, s9 | generated | CC0 | 3 KB | build_orders(), big_order_sheets() |
| `samples/notes/*.txt` | incident email, reconcile rules, indication limits, field report, 72 h note, OMS memo, WADI note, GPS note | s1-s10 | generated | CC0 | 6 KB | constants |
| `samples/captures/CC-SPAN_20251105_usbcopy.pcapng` | copy cut 37 bytes into a block | s3 | generated | CC0 | 0.39 MB | build_field_s3() |
| `samples/captures/QASR380_TAP_20251109.pcapng` | TAP with 96-byte snap length: 25 cut frames | s3, s5 | generated | CC0 | 0.16 MB | build_field_s3() |
| `samples/captures/big/QASR380_TAP_20251110_72h.pcapng` (not committed) | 72 h station LAN: GOOSE, two DNP3 masters, IEC 104 link with a 40 s capture gap; 6 controls | s4 | generated | CC0 | 2.87 GB | build_big() (`--big`) |
| `samples/docs/switching_order_language_v1.txt`, `samples/orders/sol/*.sol`, `samples/captures/CC-SPAN_20251112.pcapng` | the planning office's order language; Sunday orders as `.sol`; a step executed out of sequence | s6-s10 | generated | CC0 | 0.16 MB | build_sol() |
| `samples/captures/WADI132_20251112_legacy.pcap`, `samples/config/points_2025-11-12.csv` | classic pcap, nanosecond magic, 802.1Q VLAN 118/120, IEC 104 on port 2405 | s7 | generated | CC0 | 0.45 MB | build_wadi() |
| `samples/captures/NAKHEEL132_TAP_20251120.pcapng` | TAP clock 41.25 s ahead drifting 0.5 s/h; clock-sync every 30 min | s10 | generated | CC0 | 0.39 MB | build_gps() |
| `check_inputs/hostile/` | 16 hand-made hostile captures (zero/huge block lengths, caplen past block, bad BOM, BE section, lying DNP3/104 lengths, bad CRC, bad IHL/data offset, unknown blocks, bad interface id, 65535 CROBs, option overrun, empty, cut header) + 12 seeded mutations (seed 1447); never staged | s3 | generated | CC0 | 0.2 MB | hostile_corpus() |
| `check_inputs/bad_orders/` | 10 `.sol` files with one first error each; never staged | s6 | generated | CC0 | 4 KB | build_sol() |
| `truth/otsift.json` | timelines, findings per capture, offsets, frame numbers, error positions, corrected times | all | generator | — | 14 KB | main() |
