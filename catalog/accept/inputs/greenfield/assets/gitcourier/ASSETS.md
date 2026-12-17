# gitcourier assets — Pita's pages, lessons, sticks and timetables (more50 #10)

Everything is made for this card; nothing is downloaded. Docs, notes and the lessons are hand-written; the bundle, sticks, scripts, timetables and truth come from a
seeded generator. All people and the Office of Island Schools are invented; the islands, villages and Independence Day are real, the timetable is not. Own work, CC0.

Regenerate from this folder: `python3 -I gen/gen.py` (Python standard library and git 2.38 or newer; ten minutes or so; rewrites samples/lessons.bundle, samples/sticks,
check_inputs/{isles,given,plans} and truth/). `REF_STAGE=n` gives the reference (`gen/courier.py`) after session n. Packs in sticks depend on the version of git that writes them.

| Files | What | Sessions |
|---|---|---|
| samples/docs/LETTER.md; samples/lessons.bundle; samples/notes/term-1.txt | the form of a letter; the repository of Apia; how the first term went | s1 |
| samples/docs/REMOTE.md | the stick as a git remote | s2 |
| samples/docs/SCHOOLS.md | passing on, joining, two versions, visits | s3 |
| samples/docs/NEWS.md | the screen | s4 |
| samples/docs/PULLED.md; samples/notes/boat.txt; samples/sticks/manono-wharf | a stick pulled out, with an empty letter | s5 |
| samples/docs/EXAM.md | sealed branches | s6 |
| samples/docs/ROOM.md | what others have | s7 |
| samples/docs/VISITS.md; samples/notes/principal.txt; samples/sticks/from-the-drawer | why names go; an old stick full of them | s8 |
| samples/docs/TWO.md; samples/sticks/february | letter 2; a stick from before | s9 |
| samples/docs/FERRY.md; samples/notes/ferry.txt | the timetable | s10 |
| check_inputs/tools/isles.py | plays schools, sticks and boats with real repositories, reads letters by the documents alone, pulls the stick out, measures, looks for secrets | all |
| check_inputs/isles/ | the scripts it plays, one per spec | all |
| check_inputs/given/ | the bundle, old sticks (old1, old3, old5, old7, apolima, broken, tomorrow, blue-drawer), keys for the screen, passwords | s1, s4, s6, s8, s9 |
| check_inputs/plans/ | his timetable and three others | s10 |
| truth/ | what is said and found; `_N` where a later session changes it | all |
