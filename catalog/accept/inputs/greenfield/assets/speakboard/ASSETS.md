# speakboard assets (more50 card #35)

Everything is own work (CC0). Docs, notes and boards/kitchen.board are hand-written; the rest is made by `gen/mkdata.py` with the reference model
`gen/speakref.py` (Python standard library, fixed seeds). No downloads, no recordings of anybody.
**Nobody said any of this.** Josie, her family and her talk are invented; `talk/` comes from a small grammar with habits (wishes of the day, pairs of words that make the third one certain). The "voice" is made of sine tones with a little noise at both ends.

Regenerate: `python3 gen/mkdata.py .` from this folder (two to three minutes; rewrites everything except docs/, notes/, boards/kitchen.board, check_inputs/tools/ and gen/).

| File(s) | Purpose | Sessions |
|---|---|---|
| `samples/docs/*.md` | how Andre wants it, one doc per topic | the session that names it |
| `samples/notes/` | receipts, messages, kitchen-table notes | s1-s9 |
| `samples/boards/` | the first board with a file of hits; boards for school and grandmother | s1, s2, s6, s10 |
| `samples/talk/` | 30 days of sentences, 28 days by day, 13 day files with times | s3, s4, s5 |
| `samples/voice/` | 19 words and phrases and 26 letters as tones | s8 |
| `check_inputs/s1` .. `s10` | boards with every kind of cell, mistakes, hits, other talk, lines and logs after every pick | same |
| `check_inputs/tools/*.py` | judges: price of a layout, letters still to hit, the plug, what a model tells, forgetting, samples of a WAV | s3, s5, s7, s8, s9 |
| `truth/` | expected prints and files | all |
| `gen/` | generator and reference model | never staged |
