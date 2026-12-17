# driftcart assets — Thiago's papers, tracks, keys, ghosts, bad nets (more50 #6)

Everything is made here: docs, notes and the jam's tracks are hand-written for this card; tracks, keys, ghosts, links, logs and
truth come from `gen/gen.py` (seeded, Python standard library) with the karts of `check_inputs/tools/cart.py`, the painter and
drivers of `gen/tracks.py` and the reference program `gen/driftcart.py`. The tracks carry names of places around São Leopoldo
and are not maps of them. All people are invented. Own work, CC0. Nothing is downloaded.

Regenerate from this folder: `python3 -I gen/gen.py` (about 80 seconds; rewrites samples/{tracks,keys,ghosts,links,logs},
check_inputs/{tracks,keys,ghosts,links,logs,want,traces,junk} and truth/).

| Files | What | Sessions |
|---|---|---|
| samples/docs/TRACK.md, KART.md, SCREEN.md; samples/tracks/treino, vale, quintal; samples/keys/first.keys | the track format, how a kart drives in decimals, the screen | s1 |
| samples/docs/GHOST.md; samples/tracks/feitoria.track | time trial and ghosts | s2 |
| samples/docs/FIXED.md; samples/tables/sine.txt; samples/keys/vale.keys; samples/ghosts/ | the same physics in whole numbers; ghosts of Rafa and Bia driven by it | s3 |
| samples/docs/BOXES.md; samples/tracks/rodoviaria.track | bumping, boxes, catch-up, logs, cup | s4 |
| samples/docs/NET.md; samples/links/three-flats.link; samples/keys/flat-*.keys | rollback; what the net did one evening | s5 |
| samples/docs/SEASON.md; samples/notes/group.txt; samples/logs/ | the end of catch-up, best three, a head start; five nights, four with catch-up | s6 |
| samples/docs/BUDGET.md; samples/links/wifi-gone.link | at most 24 ticks in a frame | s7 |
| samples/docs/DRIVERS.md | what the three drivers have to reach | s8 |
| samples/docs/FIXED-2.md | the new numbers | s9 |
| samples/docs/CHECK.md; samples/jam/ | what can be wrong with a track; seven of 41 | s10 |
| check_inputs/tools/ | cart.py drives keys again, judge.py and look.py compare, trackcheck.py, links.py makes a long bad net, sine.txt | all |
| check_inputs/tracks/ | the tracks above and six that the person never saw | all |
| check_inputs/want/ | places and times the first two sessions are compared with, with a tolerance, for both physics | s1, s2 |
| check_inputs/{keys,ghosts,links,logs,traces,junk,jam}/ | key files, edited ghosts, nets, changed logs, noise, broken tracks | all |
| truth/ | states, results, screens; `_v2` under physics 2, `_off` after catch-up went | all |
