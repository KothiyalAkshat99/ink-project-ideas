# gcodels assets — Valeria's shop share, recorded editor sessions, rules files and the broken post

Everything is generated (stdlib only, deterministic, fixed seeds). Truth comes from `gen/gcode.py`, a small independent
checker of her two contracts (`samples/docs/diagnostics.txt`, `samples/docs/rules_language.txt`), written without any
product. The shop, the plants, machines, customers and people are fictional; the programs follow public Fanuc-style
Macro B syntax and copy no vendor manual. Transcripts hold client messages only (one JSON-RPC message per line, URIs
under `file:///shop/`), so the server's answers and the dumped diagnostics are what the checks read.

Regenerate and verify:
```
python3 -I gen/build_all.py      # samples/ (except posted/), check_inputs/bad_rules*, truth/gcodels.json  (~2 s)
python3 -I gen/bigpost.py        # check_inputs/big/ (12 MB, committed:false), samples/posted/O7000_excerpt.nc, truth/s5_big.json  (~5 s)
```

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/docs/diagnostics.txt`, `samples/docs/replay.txt`, `samples/shop/machines/{VMC-03,VMC-05}.limits`, `samples/shop/programs/O1001-O1004.nc`, `samples/shop/programs/lib/O9010.nc`, `samples/transcripts/s1_first_look.jsonl` | the diagnostic catalogue and her replay habit; limits; four programs (S9000, the customer's inch program with Ø/Á, calls and tools, the lathe copy) | s1 | generated | CC0 | 7 KB | s1() |
| `samples/docs/system_vars.csv`, `samples/shop/programs/{O1005,O1006}.nc`, `samples/shop/programs/lib/O9020.nc`, `samples/transcripts/s2_macros.jsonl` | system variable table (hover); tool-life writes (W301), unclosed comment, missing macro | s2 | generated | CC0 | 3 KB | s2() |
| `samples/transcripts/s3_typing_O1003.jsonl`, `samples/transcripts/s3_typing_O1001.jsonl` | 40 and 60 ranged edits incl. multi-line pastes and deletions | s3 | generated (seeded) | CC0 | 39 KB | s3() |
| `samples/transcripts/s4_old_editor.jsonl`, `samples/notes/old_editor.txt` | full sync, rootPath, bogus cancel, unknown request | s4 | generated | CC0 | 3 KB | s4() |
| `samples/posted/O7000_excerpt.nc` | first 2,000 lines of the surfacing post | s5 | generated (seeded) | CC0 | 57 KB | bigpost.py |
| `samples/shop/machines/rules/{VMC-03,VMC-05,HMC-01}.rules`, `samples/docs/rules_language.txt`, `samples/shop/programs/hmc/O2001.nc` (lone CR), `samples/shop/programs/O1007.nc`, `samples/transcripts/s6_rules.jsonl` | rules language and files; long-tool spindle limit; HMC G28 rule | s6 | generated | CC0 | 4 KB | s6() |
| `samples/incidents/2025-12-post-crash/{field_report.txt,replay_after_indexing.jsonl}`, `samples/shop/programs/incoming_post/O3001-O3005`, `samples/shop/programs/O1008.nc` | hostile corpus: 50,000 open brackets, 2 MB unclosed comment, NUL bytes, CR-only, Windows-1252 | s7 | generated | CC0 | 4.1 MB | s7() |
| `samples/notes/tool_life_standard_2026.txt` | the reason W301 goes | s8 | generated | CC0 | <1 KB | s8() |
| `samples/notes/new_editor.txt`, `samples/shop/programs/O1009.nc`, `samples/transcripts/s9_new_editor_utf8.jsonl` | utf-8 client; accents before every checked column | s9 | generated | CC0 | 2 KB | s9() |
| `samples/shop/machines/rules/families/vmc_small.rules`, `samples/shop/machines/rules/{VMC-11,VMC-12}.rules`, `samples/shop/programs/apodaca/O4001.nc`, `O4002.nc`, `samples/notes/apodaca_plant.txt`, `samples/transcripts/s10_apodaca.jsonl` | family rules and `extends` | s10 | generated | CC0 | 3 KB | s10() |
| `check_inputs/bad_rules/*.rules` (7), `check_inputs/bad_rules_transcript.jsonl` | one mistake each at a known line:col; never staged | s6 | generated | CC0 | 2 KB | s6() |
| `check_inputs/big/O7000.nc`, `check_inputs/big/s5_big_edits.jsonl` | 200,000-line post + open and 30 edits; never staged, `committed:false` | s5 | generated (seeded) | CC0 | 12 MB | bigpost.py |
| `truth/gcodels.json`, `truth/s5_big.json` | diagnostics, definitions, hover, rule-error positions, utf-8/utf-16 variants, big-program result | all | generators | — | 10 KB | build_all.py, bigpost.py |

Truth is computed with the whole final workspace (`samples/shop/`), because the checks replay every session's
transcript against that folder; the programs that calls must not find (P1234, P4321, P5555, P7777, P9030) are never
defined anywhere.
