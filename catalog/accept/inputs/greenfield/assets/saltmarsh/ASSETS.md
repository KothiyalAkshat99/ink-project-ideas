# saltmarsh assets — Wiremu's papers, maps, saves, logs (more50 #2)

Everything is made here: docs and notes are hand-written for this card; maps, key files, saves, logs and truth come from
`gen/gen.py` (seeded, Python standard library) with the reference model `gen/marsh.py` and the reference program
`gen/saltmarsh.py`. The maps carry names of real inlets of the South Island and are not maps of them. The names of the nights
follow one common form of the maramataka; the paper says that it is the persona's grandmother's calendar and that others count
otherwise. All people are invented. Own work, CC0. Nothing is downloaded.

Regenerate from this folder: `python3 -I gen/gen.py` (about 6 minutes, rewrites samples/{maps,saves,logs}, check_inputs/{maps,s*}
and truth/). Docs, notes, nanny/list.txt and check_inputs/tools are hand-written.

| Files | What | Sessions |
|---|---|---|
| samples/docs/MARSH.md, SCREEN.md; samples/maps/aramoana.map | ground, tide, keys, screen | s1 |
| samples/docs/CREATURES.md; samples/maps/karitane.map, papanui.map | the first ecology; a marsh with crabs only, one with everybody | s2 |
| samples/docs/BIG.md, SAVE.md; samples/maps/okarito.map; samples/notes/priya.txt | the window, hunger, saves and away; a lagoon of 200 x 60 | s3 |
| samples/notes/big.txt | what a look is, and how many | s4 |
| samples/docs/MOON.md; samples/maps/hoopers.map; samples/nanny/ | nights, neap tides, spear, rāhui, her list | s5 |
| samples/docs/POWER.md; samples/notes/battery.txt | the promise of a save, the kill switch | s6 |
| samples/docs/FIFTY.md; samples/notes/flat.txt | fifty a day; the vote against hunger | s7 |
| samples/docs/ECOLOGY-2.md; samples/saves/ferry-april.save | burrows and kuaka; a save of the first version | s8 |
| samples/docs/LOG.md; samples/logs/; samples/notes/hamish.txt | key logs and fingerprints | s9 |
| samples/docs/NEW.md | what a fair marsh is | s10 |
| check_inputs/tools/marshcheck.py | judge of generated marshes | s10 |
| check_inputs/maps/ | the maps above and five that the person never saw | all |
| check_inputs/s1..s9/ | key files, saves written by the s3 version, a save with 5,000 animals, a folder of broken saves, logs | all |
| truth/ | screens, censuses, traces; `_v7` after hunger went, `_v2` under the second ecology | all |
