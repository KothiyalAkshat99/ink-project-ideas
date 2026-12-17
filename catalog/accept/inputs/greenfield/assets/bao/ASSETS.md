# bao assets — Neema's pages, games, records and positions (more50 #5)

Everything is made here. Docs, notes and the game files in samples/ are hand-written for this card; the rules of Oware, Kalah and bao la kiswahili are traditional and described in our own words, simplified where the page says so.
Records, positions and the games nobody has shown to her come from the seeded generator `gen/gen.py` with the reference engine `gen/mancala.py` and the reference program `gen/bao.py` (Python standard library). All people and
firms are invented; Dar es Salaam, Samora Avenue and Kariakoo are real. Own work, CC0. Nothing is downloaded.

Regenerate from this folder: `python3 -I gen/gen.py` (about four minutes; rewrites samples/{records,positions}, check_inputs/s*, check_inputs/games and truth/).

| Files | What | Sessions |
|---|---|---|
| samples/docs/OWARE.md, BOARD.md; samples/records/office-1.txt | rules, board and record | s1 |
| samples/docs/LANGUAGE.md; samples/games/oware.game, kalah.game; samples/records/kalah-1.txt | games in a file | s2 |
| samples/docs/FOUR-ROWS.md; samples/games/bao.game; samples/records/juma-1.txt | hand, house, corners; sixteen moves from the bench | s3 |
| samples/docs/THINK.md | what a position is worth | s4 |
| samples/docs/TABLE.md | certain values | s5 |
| samples/docs/POWER.md | power cuts | s6 |
| samples/docs/WORKERS.md; samples/notes/slow.txt; samples/positions/ | eight workers, three deep positions | s7 |
| samples/notes/juma.txt; samples/records/rehema-4.rec | why the easy level goes; a record that has it | s8 |
| samples/docs/EDITIONS.md; samples/corrected/; samples/records/kalah-31.rec, bao-31.rec | three corrections; records from before | s9 |
| samples/docs/REVIEW.md; samples/records/kalah-sunday.rec | after the game | s10 |
| check_inputs/games/ | seven games she never saw | s2 to s7 |
| check_inputs/tools/cutcheck.py | pulls the plug at every step | s6 |
| check_inputs/s1..s10/ | games, positions and records she never saw | all |
| truth/ | expected texts | all |
