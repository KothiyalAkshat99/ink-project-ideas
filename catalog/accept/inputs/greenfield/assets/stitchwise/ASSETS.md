# stitchwise assets (more50 #13)

All own work, CC0: patterns, pages and notes written by hand; check files and truth made by `gen/make.py` (Python standard library, no clock, no network) with the reference model `gen/knitmodel.py` (whole numbers and fractions only).
Stitch names and abbreviations are common knitting vocabulary; the patterns are invented for this card and come out on paper, nobody has knitted them.

Regenerate, from this folder: `python3 -I gen/make.py` (a few seconds). `gen/refcli.py` is the command line over the model used to run the checks.

| Files | What | Sessions |
|---|---|---|
| `samples/stitches/taller.st` | the co-op's stitches | s1-s10 |
| `samples/docs/<topic>/*` | her pages and notes | s1-s10 |
| `samples/patterns/<topic>/*` | hats, scarf, motifs, sizes, order 118, pullover, sleeve, llamas; `office/` has byte order marks, CR LF and tabs on purpose | s1-s10 |
| `check_inputs/s*/` | patterns, stitch files, size tables and leaflets only the checks use | s1-s10 |
| `check_inputs/lists/*.txt`, `check_inputs/words/edition1.csv` | worked lists and stitch words for the reader of leaflets | s7-s8 |
| `check_inputs/tools/knittool.py` | reads leaflets in both languages and compares | s7-s8 |
| `truth/` | worked lists, charts, places of mistakes, totals, loose threads | all |
