# shoreline assets: voyage files, link profiles, loss traces, shore captures and Hernán's notes

`gen/build_all.py` (stdlib only, deterministic, under a second) generates everything with
`python3 -I gen/build_all.py`. Nothing comes from outside. The foundation, the ships Cormorán and Petrel, the crew
names, the satellite plan, the weather bulletin and the e-mail are all fictional. Binary payloads (photos, video,
GRIB) are SHAKE-256 output behind a format-like header, so they are incompressible and look like what they stand for
only by name. Text payloads (logbook, mail, status, bulletin) are Spanish text from seeded generators.

Truth (`truth/shoreline.json`):
- sha256, size and 1 KB chunk count of every file a check sends;
- the capture files' payload hashes, chunk counts and the expected first reply prefix (`53480102` for a v1
  HELLO_ACK, `53480202` for v2);
- the v2 mtime;
- the logbook edits;
- the bounds the checks use.

The time and byte ranges come from a carding-time event simulation of the link model in `notes/simulated_link.txt`
with a simple paced sender: photo at 2 % loss 22.2 s, rain fade 30.8 s, fjords video 81.4 s, three shared photos
20.8–21.9 s. Each range allows at least 20 % headroom. The captures were decoded independently during carding, and
both reassemble to the truth hash.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/notes/simulated_link.txt`, `samples/notes/wire_v1.txt` | link model, trace format, stats line; wire v1 | s1 | generated | CC0 | 5 KB | LINK_NOTE, WIRE_V1 |
| `samples/links/vsat.link`, `samples/links/loss1.trace` | 2/4 Mbit/s, 300 ms one-way, 96 KB queue; 1 % random loss, 65,536 positions per direction | s1- | generated | CC0 | 133 KB | trace_iid() |
| `samples/voyage/estado_buque.txt`, `samples/voyage/fotos/IMG_2025-09-05_0832.jpg` | small text file; 4,718,592-byte photo | s1, s2, s5, s6, s7, s8 | generated | CC0 | 4.8 MB | main() |
| `samples/outbox/cola.txt`, `samples/notes/outbox_and_bill.txt`, `samples/voyage/meteo/grib_2025-09-06.grb2`, `samples/voyage/correo/tripulacion_2025-09-06.mbox` | outbox queued 03:30–04:35 UTC on 7 Sept 2025, across Chile's spring-forward; classes; bill; parity request | s2, s9 | generated | CC0 | 1.3 MB | main(), mbox() |
| `samples/links/fjords.link`, `samples/notes/fjords_field_report.txt`, `samples/voyage/video/canal_messier_parte1.mp4` | 62 s outage; crash-point request; 4 MB video | s3, s10 | generated | CC0 | 4.2 MB | main() |
| `samples/voyage/bitacora/dia05/bitacora_viaje.csv`, `.../dia06/bitacora_viaje.csv`, `samples/notes/logbook_delta.txt` | 2.6 MB logbook; day 6 = 3 corrected lines (lengths change) + 6 h appended | s4, s10 | generated | CC0 | 5.3 MB | logbook() |
| `samples/links/loss2.trace`, `samples/notes/rapa_nui_leg.txt` | 2 % random loss | s5- | generated | CC0 | 133 KB | trace_iid() |
| `samples/links/rainfade.link`, `samples/links/rainfade.trace`, `samples/notes/rainfade_report.txt` | Gilbert–Elliott bursts (about 3.6 % loss, mean burst about 33) and fades at 6–10 s and 14–18.5 s | s6, s8 | generated | CC0 | 133 KB | trace_ge() |
| `samples/notes/wire_v2.txt`, `samples/captures/shore_v1_parte_meteo.slcap`, `samples/captures/shore_v2_estaciones.slcap`, `samples/captures/README.txt`, `samples/voyage/meteo/parte_meteo_2025-09-08.txt` | v1 sender capture (3 % loss, parity, reorder, duplicates, retransmission rounds); v2 capture with mtime, class and an unknown TLV 200 | s7, s8 | generated | CC0 | 770 KB | capture() |
| `samples/notes/parity_decision.txt` | the removal decision | s8 | generated | CC0 | 1 KB | main() |
| `samples/voyage/fotos/cadetes_guardia_{a,b,c}.jpg`, `samples/notes/sharing_the_link.txt` | three equal 1,572,864-byte photos | s9 | generated | CC0 | 4.7 MB | jpeg_like() |
| `samples/voyage_petrel/bitacora/bitacora_viaje.csv`, `samples/notes/second_ship.txt` | the second ship's logbook, same name | s10 | generated | CC0 | 0.7 MB | logbook() |
| `check_inputs/hostile.slcap` | HELLO naming `../../fuera_de_la_carpeta.txt`, junk and short lines; never staged | s7 hunt | generated | CC0 | 1 KB | main() |
| `truth/shoreline.json` | hashes, capture facts, bounds | all | generator | — | 6 KB | main() |

Total committed: about 22 MB; largest file 4.7 MB. Nothing is uncommitted.
