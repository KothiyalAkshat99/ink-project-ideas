# labelspool assets: a Lima hospital lab's orders, printers and label rules

`gen/build_all.py` (Python 3.10+, standard library only) builds everything in samples/, truth/ and
check_inputs/bad|down/ in about 3 s: `python3 -I gen/build_all.py`. Regeneration is byte-identical. MANIFEST.json
holds every file's sha256 and command. `check_inputs/tools/` is hand-written.

**Real material.** None. The labelling conventions follow public practice: the CLSI GP41 order of draw, Zebra ZPL
II commands, and the documented field layout of the Zebra `~HS` host status reply.

**Generated / written for the card.** Everything else is generated or written for the card:

- The test catalogue, wards, printers and pools, routing rules, supervisors, the hospital and its staff (Jorge,
  Dr. Salas, the quality committee) and every note.
- Patients are random combinations of common Peruvian given names and surnames, with random history numbers. They
  are not real people.
- Comas is a real district of Lima, used only as the new site's name.

**The reference.** The generator holds the notes in code:

- `tubes_of()` and `assign_ids()` (E1–E6) and `zpl()` (the template).
- `pool_of()` and `parts_of()` (P1–P5, ward copies, the s9 rules file).
- `dispatch()` (round robin, ~HS downs, fallback once, held).
- `simulate()` (windows in turn, the seeded printing time).
- The v1/v2 replies, the trace rows and the reprint audit.

Every truth file comes from it. A mini spooler written only from the notes, run against `fakeprinters.py`,
reproduced the plain, ward-copy, downs and held-scenario streams exactly (2026-12-14).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/data/pruebas.csv` | test catalogue: 33 tests, tube, section | s1– | written for the card | CC0 | 1 KB | TESTS |
| `samples/ordenes/ordenes_2025-08-14.csv` | 64 orders, 166 labels: gel split, blood cultures, Ñahui, an order after midnight | s1 | generated | CC0 | 6 KB | make_orders() |
| `samples/ordenes/lote_2025-08-15.csv` | 420 orders, 1,018 labels | s2–s8, s10 | generated | CC0 | 38 KB | make_orders() |
| `samples/ordenes/manana_2025-09-15.csv`, `ventanilla_{1..8}_2025-09-15.csv` | the morning: 600 orders with window and arrive_ms (a group of 40 at window 3), and one file per window | s4 | generated | CC0 | 0.11 MB | make_orders() |
| `samples/ordenes/lote_sedes_2025-12-22.csv` | 460 orders over two sites | s9 | generated | CC0 | 45 KB | make_orders() |
| `samples/config/printers.csv`, `printers_2sedes.csv`, `reglas_ruteo.conf`, `supervisores.csv` | 40 and 64 printers, routing rules, supervisor codes | s2, s9, s10 | written for the card | CC0 | 8 KB | printers_central(), main() |
| `samples/control/lis_v1_2025-08-15.txt`, `lis_v2_ejemplo.jsonl` | recorded LIS sessions | s2, s6 | generated | CC0 | 2 KB | main() |
| `samples/reimpresiones/reimpresiones_2025-08-15.csv` | 19 reprint requests | s10 | generated | CC0 | 1 KB | main() |
| `samples/notes/*` | Rosa's notes, Jorge's drill note, the committee's report | s1–s10 | written for the card | CC0 | 12 KB | constants |
| `check_inputs/tools/fakeprinters.py`, `lineclient.py` | fake Zebra printers (answer ~HS, record bytes, go down on schedule) and a line client; never staged | checks | written for the card | CC0 | 6 KB | hand-written |
| `check_inputs/down/caidas_2025-08-15.csv`, `sin_micro_ni_hosp.csv` | down schedules for the fake printers | s5, s8 | generated | CC0 | 1 KB | main() |
| `check_inputs/bad/ordenes_rotas.csv`, `prueba_desconocida.csv` | robustness and the unknown-test rule | s1 | generated | CC0 | 5 KB | main() |
| `truth/render_2025-08-14.zpl`, `stream_TOM01_2025-08-15.zpl` | exact ZPL | s1, s2 | reference | CC0 | 62 KB | zpl() |
| `truth/streams_*.csv`, `held_*.csv`, `specimens_2025-08-15.csv` | per-printer received labels, held parts, all ids | s2, s3, s5, s7, s9 | reference | CC0 | 0.2 MB | dispatch() |
| `truth/sim_*.csv`, `live_parts_2025-09-15.csv` | simulation per part and per window; tube order per part | s4 | reference | CC0 | 86 KB | simulate(), parts_of() |
| `truth/v1_replies_2025-08-15.txt`, `v2_replies.txt` | control replies | s2, s6 | reference | CC0 | 1 KB | main() |
| `truth/trace_2025-08-15_caidas.csv`, `audit_reimpresiones_2025-08-15.csv`, `reprint_streams_2025-08-15.csv` | traces, reprint audit | s8, s10 | reference | CC0 | 3 KB | main() |
| `truth/labelspool.json` | facts quoted by the specs | all | reference | CC0 | 2 KB | main() |
