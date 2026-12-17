# workspan — working time as something SQL knows (C, SQLite extension)

**Status:** more50 card #9 · **Domain:** time arithmetic, database internals, reports for a factory · **Depth:** 5/5 ·
**Platform:** one shared library for SQLite and, from s4 on, a small program on the same core; everything is asked in SQL through Python's `sqlite3`; no network, no windows ·
**Hard milestones:** H9@s3, H18@s5, H15@s7, H16@s9

**Persona:** Zarina Yuldasheva, 33, she, Tashkent (Uzbekistan). Zarina makes the numbers for Kumush Ip, a cotton spinning mill in Chirchiq (invented): who worked when, which loom stood why, what the night costs. She thinks in sets. She writes window functions from memory, reads query plans like others read the weather, and
puts every wish as a query with the answer that must come out, worked out by hand on paper first. In C she has read one and a half books. She can follow a function and ask why a line is there, but she does not see what is missing in it. That is her weak spot: **when the SELECT is right, the code is right, for her.** What happens without memory, with a
text of two megabytes or in the next connection does not occur to her, and she only finds out from Jahongir, who runs the server, at nine in the morning.

**Why now:** every report of the last six years has its own CASE for the night shift, forty lines long, and no two of them are the same. In March the government moved three days around Navro'z, and each of them was wrong in its own way.

**Why not something that exists:** SQLite has dates, but no spans and no idea of work. Larger databases have ranges and no shifts; calendars in Python count row by row, outside the query. She wants it where the data is: in a WHERE, in an index, in a JOIN with 100,000 stops.

**Place, concretely:** (1) Before Navro'z and the two hayit the government moves days by decree, a few weeks ahead: a Monday is free, and a Saturday is worked for it (s3). (2) The mill runs in three shifts, in a hall with looms from three decades and one server that has 1 GB of memory and makes its backup at two (s7). (3) The labour inspection wants a CD (s8, s9), and in the hall hangs a calendar of a
bank, with a camel on it (s10: hers is in Uzbek).

## Stack

C (GCC 13, GNU C11 or C17), CMake 3.28, SQLite's two headers 3.45.1 in `sqlite/`, which she has put there. `cmake -S . -B build && cmake --build build` gives `build/workspan.so`; tests through CTest, SQL through `python3` with `enable_load_extension`. No other packages, no network.

**Hand-written, the core:** time without a library, sets of spans, calendars with nights, changes and moved days, table-valued functions, an index as a virtual table with a tree, an extension that survives each missing allocation, two forms of file side by side.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | the two headers are committed (public domain); SQLite itself comes with Python |
| Assets | PASS | scripts of SQL, calendars, four small databases, notes; about 1.5 MB |
| Testable | PASS | a script goes in, rows come out; a model in Python that keeps every day apart answers 2,000 random questions; the allocator of the checks fails at every call, one after the other |
| jade | PASS | gcc, cmake, python3 with its sqlite3 and libsqlite3.so.0 |

## Product thinking

**Vision.** One word in SQL for each thing that a factory says about time, and the answer is right for a night in March six years ago.

**Who uses it.** Zarina in every report; Jahongir, who has to load it into his server; Dilnoza in payroll; Rustam, a foreman with an old computer and one question a day; the mechanics; the labour inspection, with a CD.

**Core model.** `Time`, `Set` (spans in order), `Rule` (days or a circle of days, stretches with names), `Calendar` (rules since when, holidays, moved days), `Walk` (the stretches from some moment on), `Index` (stops by start, with the latest stop above each half), `Form` (how a database writes it down), `Error` (a text, or no memory).

**Planted clashes.**
- **X1 (s2 → s3): a day has its hours.** Then the night belongs to the day before, the hours to the day on which they were valid, and the Saturday to the Monday.
- **X2 (s2 → s4): everything is written against SQLite.** Then Rustam has no SQLite.
- **X3 (s2 → s5 → s8): `round 15` is in the middle of `worktime`,** in old calendars, in files and in what was paid. It goes, and is needed once more to say what is owed.
- **X4 (s1 → s7): a function gives a result.** Nobody asked what it gives when there is no memory.
- **X5 (s1 → s5 → s9): times are texts to the minute,** in the index too, in eleven databases that other people open with the old version.

**Done at month 10.** An extension that can be loaded into a server at two in the morning, a join that does not read what began before, files that stay what they are, and a calendar on the wall.

**Prompt guards.** Names, tables and texts of errors as in the docs; nothing but SQLite's headers; no network; an error is never NULL.

**Test surface.** `build/workspan.so` and `build/wspan`, as in the docs.

## Roadmap

| # | Session (kind) | Hard | In short |
|---|---|---|---|
| 1 | Pieces of time (add) | — | a span in SQL; then together, without, one by one |
| 2 | The office (add) | — | a week as a rule, work from here to there; holidays, quarters of an hour |
| 3 | The spinning hall (support) | H9 | nights, new hours, moved days, the evening before, shifts by name |
| 4 | Rustam's computer (refactor) | — | the counting without SQLite, and a program with it |
| 5 | Which stops were in which shift (optimise) | H18 | a virtual table that does not look at what is elsewhere |
| 6 | Three hours for loom 212 (add) | — | the next free place; how many at once; crews in a circle of days |
| 7 | Two in the morning (reliability) | H15 | no memory, at any call; texts from elsewhere; read-only |
| 8 | To the minute (remove) | — | quarters of an hour go; what is owed |
| 9 | Eleven databases (support) | H16 | seconds, a new form, and old files that stay old |
| 10 | Instead of the camel (add) | — | a month on paper, in Uzbek, and in the phones |

Shape: from a desk into the hall (s1 to s3), out of the database and back in (s4, s5), a wish of the mechanics (s6), then the server, the inspection and the other halls say what they need (s7 to s9), and something for the wall (s10). Not `add`: s3, s4, s5, s7, s8, s9.

## Session plans

> Menu, not a script. Intents are facts for the prompt writer, never wording.

### S1 — Pieces of time (add)
**Turn-1 intent:** Zarina is an analyst in a cotton mill, and each report has its own forty lines of CASE for "how many minutes of this fall into that". She wants it as functions in SQLite, in C, an extension called workspan; the two headers are in sqlite/. First move: the table of functions in docs/SPANS.md, `span` to `span_and`, built with CMake to build/workspan.so so that Python's sqlite3 loads it. Putting sets together and taking them apart stands in the same document and can wait.
**Fixtures:** `docs/SPANS.md`, `sqlite/sqlite3.h`, `sqlite/sqlite3ext.h`
**Hidden checks:** a script with the functions, sets that come in unsorted, 1900 to 2199; thirteen wrong inputs with their texts; index, CHECK and generated column; (rule, turn 3) together and without, 300 random sets; (rule, turn 4) one by one, in joins.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | an extension that loads, time without a library, errors in words |
| 2 | Q | why is it allowed in an index, what did that take | deterministic, and what it promises |
| 3 | add | `span_or`, `span_minus`, and `span_union` as an aggregate | state between rows, NULLs |
| 4 | add | `span_each`, to join with a set out of another table | a table-valued function, an argument from another row |
| 5 | B? | her query gives nothing for rows in which the set is NULL; is that right | yes, and how LEFT JOIN does it |
| 6 | T | the examples of her document as tests | — |
| 7 | wrap | how she loads it, on one line, for Jahongir too | — |

### S2 — The office (add)
**Turn-1 intent:** minutes are one thing, work is another: from Friday 16:00, when are two hours of work over? First move: a week as a rule, stored in a table under a name, and `worktime`, `is_work` and `work_after` with it, as in "The week" in docs/CALENDAR.md; sql/week.sql is what she tries first. She also writes into that table with her own SQL, and that counts at once. Holidays, the quarters of payroll and a row for each stretch are in the same document and come after the plain week is right.
**Fixtures:** `docs/CALENDAR.md`, `sql/week.sql`
**Hidden checks:** the office and a café that is open over Sunday; twelve mistakes; her own INSERT, UPDATE, ROLLBACK; (rule, turn 3) holidays; (rule, turn 4) quarters; (rule, turn 5) one by one, and 320 random questions.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a small language, a table that others write into |
| 2 | C? | changed a rule with UPDATE, and it still counts the old one; since when is it kept somewhere | what is stored twice |
| 3 | add | holidays, with a title | a second table that may not be there |
| 4 | add | `round 15` for payroll, each stretch | where one rounds |
| 5 | add | `work_spans`, so that she can look at it | the same walk, seen |
| 6 | Q | ten years of `worktime` in a query: day by day, or how? | — |
| 7 | M | a calendar that does not exist should be NULL? no. An error is better (no spec) | a person who knows why |
| 8 | wrap | the five functions in a comment at the top of her report | — |

### S3 — The spinning hall (support)
**Turn-1 intent:** the office was practice. The hall works in three shifts, through the night and into Sunday, and on 1 April the hours change; the government has moved days around Navro'z. First move: nights, hours that are valid from a day on, and moved days, the first three sections of docs/SHIFTS.md, for all functions there are; sql/hall.sql is March as it was, and 36,000 is what she got on paper. The shorter evening before a holiday and the shifts by name are further down, and she wants to see March right first.
**Fixtures:** `docs/SHIFTS.md`, `sql/hall.sql`
**Hard part:** (H9) a minute belongs to a day that may not be its own. The night of the 20th is worked on the holiday; a Sunday is worked like a Monday, but with the hours valid on that Sunday; on the day of the change an old night runs into a new morning, and counts once. And `work_after` has to be right over all of it, over years. As she would see it: on the 21st six hours are missing; the night from Saturday to Sunday ends at midnight; on the Sunday that was worked nobody is in the hall; the report over the change has 60 minutes too many; the evening before the holiday is shorter for shift B. Checked with March and April as she has them, and with 400 random questions, later 640 more, about halls with nights, two changes, twelve holidays and six moved days, against a model that keeps each day apart.
**Hidden checks:** March in the hall; a change in the middle of a night; moved days that meet holidays; 400 random questions; (rule, turn 3) the evening before, 320 more; (rule, turn 4) shifts by name, 320 more.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | to which day a minute belongs |
| 2 | Q | the 29th to the 2nd as a table, with the reason for each line | to show one's reckoning |
| 3 | add | `eve 60`: the last shift before a holiday ends an hour earlier | which one starts last |
| 4 | add | `hall/C`: only the night shift | a name that is in one of three rules |
| 5 | B? | by hand she gets 60 minutes less for the 20th | who is right, line by line |
| 6 | L | all of March for each shift, next to what payroll had (no spec) | — |
| 7 | wrap | which of the old reports are wrong, and by how much | — |

### S4 — Rustam's computer (refactor)
**Turn-1 intent:** Rustam is foreman, has a computer from 2009 without any database, and asks her each morning when an order will be through. Counting time has nothing to do with SQLite, so it should not know of it. First move: the counting as a library of its own, and `wspan` with it, which reads a calendar from a text file; "Two things" and "A calendar file" in docs/CORE.md, the file is hall.cal. What SQL answers stays the same to the minute. Getting calendars from the database into such a file and back is the last section, for when both stand on the same legs.
**Fixtures:** `docs/CORE.md`, `hall.cal`
**Hidden checks:** minutes, after, spans, shifts, four broken files; no symbol of SQLite in `wspan`; the 400 questions of s3 and the 320 of s2 again; (rule, turn 3) `calendar_text`, `calendar_load`, and nothing half.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | a border through the middle of the code |
| 2 | Q | what does the thin layer still do; a picture in ten lines | — |
| 3 | add | a calendar as a text out of the database, and back, all or nothing | an order that does not depend on when it was typed |
| 4 | T | the core with its own tests, without Python | a small header for asserts |
| 5 | M | Rustam writes 6.00 instead of 06:00. No, he learns it (no spec) | — |
| 6 | support | build it so that it runs on his computer: static, old processor (no spec) | — |
| 7 | wrap | a note for Rustam, four lines, one example | — |

### S5 — Which stops were in which shift (optimise)
**Turn-1 intent:** 100,000 stops, 311 nights, which falls into which: started at 10:40 and still running at 16:15, notes/looms.txt. First move: a virtual table `spanindex` for stops that a join by start and stop can use, the first section of docs/JOIN.md, with `spanindex_looked()` and the bound she has written there, also with loom 212, which has been standing since November; sql/join.sql is the query. Further columns, and minutes of work within a set, are the other two sections and come when the join is quick.
**Fixtures:** `docs/JOIN.md`, `notes/looms.txt`, `sql/join.sql`
**Hard part:** (H18) sorted by start one finds at once where to stop looking, and not where to begin: one long stop from November is enough, and everything before has to be read. SQLite has to be told which conditions help, in which direction, and how much it costs, or it joins the other way round. And it has to be right for each condition, also odd ones, and after ROLLBACK. As she would see it: quick for January and slow for December; 15 million looked at; loom 212 is missing in March; with OR there are fewer rows than without the index. Checked by the number of rows looked at for two joins over 100,004 stops (below 10 for each found and 2,000 for each shift; the reference needs a sixth and a seventeenth of that, reading from the beginning 17 and 21 times the bound), by thirty conditions compared with an ordinary table, and by changes with savepoints.
**Hidden checks:** three joins with 20,004 stops; two joins under the bound; thirty conditions; INSERT, UPDATE, DELETE, ROLLBACK, DROP; the next day; (rule, turn 3) further columns; (rule, turn 4) `worktime_in`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | an index for pieces of time |
| 2 | C? | EXPLAIN QUERY PLAN says SCAN, so it is not used? | what the plan calls it, and what is true |
| 3 | add | `spanindex(loom, reason)`, so that she does not need a second join | values as they were |
| 4 | add | `worktime_in`: minutes of work in a set of spans | — |
| 5 | Q | what does one more INSERT cost while the table is being read | honest about the other side |
| 6 | support | the report of looms.txt, reason by shift, half a year (no spec) | the query for which all of it was made |
| 7 | T | conditions at random against an ordinary table | — |
| 8 | wrap | two lines with numbers, before and after | — |

### S6 — Three hours for loom 212 (add)
**Turn-1 intent:** the part for loom 212 is through the customs. Now the mechanics ask when the hall can do without it for three hours, and she looks through two lists with a ruler. First move: `work_slot`, the first free place within one stretch of work, as in "A slot" in docs/PLAN.md. Below that she has written how many mechanics are needed at once, and the crew that works in circles of four days; both belong to April's plan and are next.
**Fixtures:** `docs/PLAN.md`
**Hidden checks:** a hall around Navro'z, stretches that touch, places that end exactly; 320 random questions, a fifth of them for places; (rule, turn 3) how many at once, 200 spans; (rule, turn 4) circles, with holidays, moved days, evenings and changes, 320 random questions.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | two sets, one hole that is large enough |
| 2 | B? | it offers 06:00 on a Monday, and there is a holiday on Saturday; is that the first one | a walk shown step by step |
| 3 | add | `span_depth`, the most at once | an aggregate that has to keep them all |
| 4 | add | `cycle 4`, also before its first day | weekdays were everywhere |
| 5 | M | the crew calls the days 1 to 4, not 0 to 3. Good, it is like that (no spec) | — |
| 6 | support | the plan for April: who, when, which loom (no spec) | — |
| 7 | wrap | the answer for the mechanics in one sentence, and how she asks it next time | — |

### S7 — Two in the morning (reliability)
**Turn-1 intent:** Jahongir has loaded the extension into the server, and last night it took the process down with 14 connections, notes/night-report.txt. There was no memory; SQLite can live with that, and workspan can not. First move: "No memory" in docs/MEMORY.md, for everything there is by now, functions, aggregates, tables, the index, loading: an allocation may fail at any call, and then it is SQLITE_NOMEM, nothing is lost and nothing is half. What other systems send at night, and databases that nobody may write, are in the document too, but those are for tomorrow.
**Fixtures:** `docs/MEMORY.md`, `notes/night-report.txt`
**Hard part:** (H15) there are hundreds of places at which it can fail, and most of them are not in her code: a bound text, a prepared statement, a value that has to become text, an error message itself. A failed look at a table looks like "there are no holidays". As she would see it: the server is gone; the report is there and has no holidays in it; NULL in one cell; "no calendar hall", and it exists; after a week the process is twice as large. Checked with an allocator that gives nothing at the k-th call, for every k, for 29 statements: only SQLITE_NOMEM or the right result, then the same statement again, and at the end SQLite has every byte back; and by the names the library takes from outside.
**Hidden checks:** spans, calendars and index under that allocator; no `malloc`; (rule, turn 3) a BLOB, long texts in Uzbek, a rule of 2 MB, 100,000 spans, nonsense in her tables; (rule, turn 4) two read-only databases.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | every way out of every function |
| 2 | Q | how many places were there, and how did you find them | a count, and what was not looked at |
| 3 | support | 02:00, part two: what else comes in | a limit in bytes that does not cut a letter |
| 4 | support | read-only, and from a CD | reading must not make a table |
| 5 | T | the failing allocator as a test in the repository, with CTest | — |
| 6 | C? | the SELECT was always right. So what exactly was wrong? | for somebody who does not read C |
| 7 | wrap | to Jahongir: may he load it again, and what if | — |

### S8 — To the minute (remove)
**Turn-1 intent:** the labour inspection was there, notes/inspection.txt: whoever works to the minute is paid to the minute. Quarters of an hour, which Dilnoza had wanted, go. First move: "Gone" in docs/QUARTERS.md: nothing rounds any more, in SQL and in `wspan`, old calendars that still say `round 15` are read as if they did not, and new ones are refused. How much is owed to whom since January is the second half of the document; first it has to be right from now on.
**Fixtures:** `docs/QUARTERS.md`, `notes/inspection.txt`
**Hidden checks:** old and new calendars with `round`, in tables, texts and files; the hall of s3 as it was; (rule, turn 3) what is owed, 120 random questions, also over a change from 15 to 30; (rule, turn 4) month by month.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | a line that is still there and means nothing |
| 2 | Q | who has such a calendar, how does she find them in eleven databases | one query |
| 3 | add | `rounded_off`: what was paid too little, by the rule of that day | the old reckoning, kept for one question |
| 4 | add | the same by month, as payroll did it | a stretch over the end of a month |
| 5 | M | those who got too much: zero instead of a negative number? the director decides, leave it (no spec) | — |
| 6 | wrap | two sentences for the inspection, no word of C | — |

### S9 — Eleven databases (support)
**Turn-1 intent:** the new looms report seconds, and texts in the index are too large; docs/SECONDS.md. First move: "Seconds", "The new form of spanindex" and "The old ones": new databases are version 2 and keep numbers; databases of the first version open, read and write as ever, and stay what they are, because hall 2 still has the old extension, and one is on a CD. db/hall2-2026.db is a real one. `workspan_upgrade()`, for those that may move, and what happens with a version that does not exist yet, are the last section and come after nothing old breaks.
**Fixtures:** `docs/SECONDS.md`, `db/hall2-2026.db`
**Hard part:** (H16) the old file does not say that it is old, and it may have only some of the tables; the same virtual table has two ways to be written; each place that makes a table has to ask which world it is in; and reading from a CD may not even leave a mark. The other program is the old one, and nobody can change it any more. As she would see it: all stops are in January 1970; hall 2 says "is not a time" after she has looked into it; a new table for holidays, and the file is suddenly version 2; her index on span_minutes is corrupt. Checked with files that were written by the reference as it was after s1, s2 and s5: every query as before, also read-only; after writing, tables and values exactly as the old version would have left them; and after moving the same answers, in the same connection.
**Hidden checks:** seconds everywhere; a fresh database; hall 2 read, from a CD, and written; a database with two tables; seconds into an old one; (rule, turn 3) moving, then writing, closing, asking again; (rule, turn 4) a version 3.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | two worlds in one program |
| 2 | C? | show with the old version that hall 2 can still read it | a proof with a program from five sessions ago |
| 3 | add | `workspan_upgrade`, `workspan_version` | all or nothing, with the table still open |
| 4 | support | a database of version 3, from the future | — |
| 5 | Q | which of the eleven should move, and when | not all |
| 6 | M | a number after the point, 1.5, in a report in which commas are usual: her business (no spec) | — |
| 7 | T | a small old database as a test, in the repository | — |
| 8 | wrap | a table: which version can do what with which file | — |

### S10 — Instead of the camel (add)
**Turn-1 intent:** in the hall hangs the calendar of a bank, with a camel, without shifts, and everybody writes on it. Zarina wants to hang up one that is true, for each month, printed with a fixed font. First move: `wall(name, month)`, a line per row, and the same from `wspan`, "A month" in docs/WALL.md, with nothing at the ends of the lines. Uzbek names, and the file for everybody's phone, are there as well; she shows the English one to Rustam first.
**Fixtures:** `docs/WALL.md`
**Hidden checks:** months that begin on a Sunday and end on a Tuesday, moved days, holidays, only one shift, seven names on one day; `wspan`; (rule, turn 3) in Uzbek; (rule, turn 4) the events, taken apart as a phone does it.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a page with columns, out of everything there is |
| 2 | M | the star after the number, or before? after, as in the document (no spec) | — |
| 3 | add | in Uzbek, Du to Yak, Yanvar to Dekabr | names of other lengths in the same columns |
| 4 | add | `calendar_ics`: one's own shift in the phone, with Navro'z | lines of 75 bytes and letters of two |
| 5 | Q | a year on one sheet, does that fit (no spec) | — |
| 6 | support | Rustam prints it in capitals; what does the program do with `HALL.CAL` (no spec) | — |
| 7 | T | one month as a test, to be read by eye | — |
| 8 | wrap | what is on the wall, and what one sees first | — |

## Concerns

- Loading goes through Python's `sqlite3`, whose SQLite is a little older or newer than the headers; nothing newer than 3.38 is used. The allocator of s7 needs `libsqlite3.so.0`, on which Python stands on Ubuntu.
- `spanindex_looked()` is counted by the program itself. The document says what counts; the checks compare it with the rows that were found, so it can not be zero.
- Truth comes from a reference in C, as the product is in C, and is compared with a model in Python where both can say something. Old databases were written by that reference.
- Uzbek months and days are in Latin letters, as the mill writes them.
