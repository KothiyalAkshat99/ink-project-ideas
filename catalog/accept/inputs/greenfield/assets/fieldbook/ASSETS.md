# fieldbook assets: the dig tablets' change logs and evening bundles

`gen/build_all.py` (stdlib only, deterministic, a few seconds) simulates the three tablets of a fictional excavation
in the Jordan Valley (site code TQS) through the 2026 season: each tablet keeps an append-only change log (its own
changes and what it received at the evening sync) with a Lamport counter, and each evening its whole log is copied
to a bundle. Incidents are planted on fixed days (concurrent edits and a wrong clock on 8 April, Arabic text and
Arabic-Indic digits on 14 April, a mistaken relation and a same-as on 21 April, the v2 form on 28 April, phase
changes from the old tablet on 19 May, damaged cards on 26 May). Truth is computed by the reference merge in the
generator, which follows the notes in `samples/notes/` exactly. All people, the site and the texts are fictional;
the Department of Antiquities template is written for the card.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/tablet_logs/T1_2026-03-29.jsonl`, `samples/notes/notebook_format.txt` | first-day log; change format and exports | s1 | generated | CC0 | 25 KB | Season.run(), NOTE_S1 |
| `samples/bundles/<date>_<tablet>/` (MANIFEST, ops.jsonl, photos/) for 30 Mar, 2, 7, 8, 14, 21, 28 Apr, 12, 19 May | cumulative evening bundles | s2-s9 | generated | CC0 | 2.6 MB | write_bundle() |
| `samples/bundles/2026-05-26_*` | tablet 2 truncated mid-line, tablet 3 with a half photo | s10 | generated | CC0 | 0.76 MB | write_bundle(damage=...) |
| `samples/notes/*.txt`, `samples/config/materials.csv`, `samples/config/season.txt` | Rami's rules per decision; material names in Arabic | s2-s10 | written for the card | CC0 | 15 KB | constants |
| `samples/season2025/` (120 bundles, v1, no photo files) | last season's copies for the rebuild | s7 | generated, `--big`, not committed | CC0 | 11.4 MB | build_big() |
| `check_inputs/tablet_logs/T3_2026-03-29.jsonl`, `check_inputs/bundles/2026-04-09_*`, `check_inputs/bundles/2026-05-26_T1_nomanifest` | held-back log and bundles; a bundle without MANIFEST; never staged | s1, s3, s10 | generated | CC0 | 0.43 MB | main() |
| `truth/` | exports, search results, sheets, matrix texts, registers, import lines, `fieldbook.json` (planted ids, counts, s7 bounds) | all | generator | — | 0.1 MB | main(), build_big() |
