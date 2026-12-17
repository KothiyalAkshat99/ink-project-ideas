# trucodeck assets — Joaquín's papers, deals, matches (more50 #1)

Everything is made here: the docs and notes are hand-written for this card; deals, matches, scripts and truth come from
`gen/gen.py` (seeded splitmix64, Python standard library) with the engine `check_inputs/tools/truco.py` and the reference
program `gen/trucodeck.py` + `gen/zorro.py`. Truco is a traditional game; the rules are written the way this group plays
them, in Joaquín's own words, and the truth follows those papers (the Uruguayan ones as "my cousin's family plays"). All
people and the club are invented; Rosario, Echesortu and Montevideo are real places. Own work, CC0. Nothing is downloaded.

Regenerate from this folder: `python3 -I gen/gen.py` (about 25 s, rewrites samples/{deals,partidas,bar,uy,barrio},
check_inputs/s*/ and truth/). Docs, notes, dichos, check_inputs/tools are hand-written.

| Files | What | Sessions |
|---|---|---|
| samples/docs/REGLAS.md, ACTA.md; samples/deals/jueves.txt | the game, how a hand is written down; 40 hands of a Thursday | s1 |
| samples/docs/PARTIDA.md, BARAJA.md, FLOR.md; samples/partidas/jueves-*.truco | match files, the shuffle, flor; three matches | s2 |
| samples/docs/VISTA.md, DOS.md; samples/notes/tincho-se-queja.txt | what a seat knows; curtain and the machine's input | s3 |
| samples/docs/RIVALES.md, DICHOS.md, PISTA.md, ARENA.md; samples/dichos/; samples/partidas/manso-con-pista.truco | two fixed rivals, sayings, the coach, the arena | s4 |
| samples/notes/zorro.txt | what the Zorro has to reach | s5 |
| samples/docs/REPASO.md, REVANCHA.md; samples/notes/grupo-jueves.txt | after the match, the rematch, why the coach goes | s6 |
| samples/docs/DEL-BAR.md; samples/bar/ | four matches typed on a phone | s7 |
| samples/docs/URUGUAY.md; samples/uy/; samples/notes/nacho.txt | the muestra; three matches of the cousin | s8 |
| samples/docs/CUATRO.md; samples/partidas/cuatro-*.truco; samples/notes/cuatro.txt | four players and señas | s9 |
| samples/docs/CAMPEONATO.md; samples/barrio/; samples/notes/barrio.txt | the championship | s10 |
| check_inputs/tools/truco.py, juez.py | independent engine and the judge of saved matches | s3, s5 |
| check_inputs/s1..s10/ | scripts of entries, matches the person never saw, broken files, twin matches (only never-shown cards differ), twin deals | all |
| truth/ | actas, views, reviews, tables | all |
