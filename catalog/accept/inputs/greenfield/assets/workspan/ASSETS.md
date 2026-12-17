# workspan assets — Zarina's pages, queries, calendars and old databases (more50 #9)

Docs, notes, the queries in samples/sql and samples/hall.cal are hand-written for this card; scripts, calendars, databases and truth come from a seeded generator.
All people, the mill and its numbers are invented; Navro'z, Xotira va qadrlash kuni, Mustaqillik kuni and the custom of moving days by decree are real, the dates
in the scripts are examples. Own work, CC0, except for two files:

| File | From | Licence |
|---|---|---|
| samples/sqlite/sqlite3.h, samples/sqlite/sqlite3ext.h | SQLite 3.45.1, https://sqlite.org/2024/sqlite-amalgamation-3450100.zip, unchanged | public domain (https://sqlite.org/copyright.html) |

Truth comes from a reference in C (`gen/ref/`: core.c without SQLite, ext.c the extension, wspan.c the program), because the product is loaded into SQLite; everything it
says about working time, sets, free places and rounding is compared with `gen/model.py`, a slow model in Python with nothing in common. `REF_STAGE=n` gives the product after session n.

Regenerate from this folder: `python3 -I gen/gen.py` (gcc and Python's sqlite3; under a minute; rewrites check_inputs/{sql,cal,oom,db}, samples/db and truth/).
The checks of s7 with oom.c need gcc and SQLite as a shared library: `libsqlite3.so.0` where gcc looks (Debian, Ubuntu: package libsqlite3-0, there with python3), or else
the one that Python's `_sqlite3` is linked with, which the adapter asks `ldd` for. A Python with SQLite built in and no such file is not enough. All other checks use Python's `sqlite3`, which must be able to load extensions.
The old databases are VACUUMed; another version of SQLite writes other bytes in their headers.

| Files | What | Sessions |
|---|---|---|
| samples/docs/SPANS.md; samples/sqlite/ | spans and sets; the headers | s1 |
| samples/docs/CALENDAR.md; samples/sql/week.sql | a week, holidays, quarters | s2 |
| samples/docs/SHIFTS.md; samples/sql/hall.sql | nights, changes, moved days, names | s3 |
| samples/docs/CORE.md; samples/hall.cal | the core alone, a calendar as a file | s4 |
| samples/docs/JOIN.md; samples/notes/looms.txt; samples/sql/join.sql | the index, its bound | s5 |
| samples/docs/PLAN.md | free places, circles of days | s6 |
| samples/docs/MEMORY.md; samples/notes/night-report.txt | no memory, odd input, read-only | s7 |
| samples/docs/QUARTERS.md; samples/notes/inspection.txt | why rounding goes, what is owed | s8 |
| samples/docs/SECONDS.md; samples/db/hall2-2026.db | seconds, versions; a database of version 1 | s9 |
| samples/docs/WALL.md | a month, Uzbek names, iCalendar | s10 |
| check_inputs/tools/ask.py, oom.c, ics.py | runs scripts of SQL; an allocator that fails at every call; reads iCalendar | all |
| check_inputs/sql, cal, oom, db | scripts, calendars and lists of calls, statements for oom.c, old databases | all |
| truth/ | answers; `_10` where the last version says something else | all |
