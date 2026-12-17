# The server has 1 GB

notes/night-report.txt. The report runs at 02:00 next to a backup, and sometimes there is no memory. SQLite says "out of memory", rolls back, and goes on. My extension took the whole process down, with everybody's connections in it.

## No memory

- Every allocation goes through `sqlite3_malloc`, `sqlite3_realloc`, `sqlite3_free` and what SQLite hands out itself. No `malloc`, `calloc`, `strdup` in `workspan.so`.
- Any one of them may fail, at any time: in a function, in an aggregate, in a table-valued function, in `spanindex`, while the extension is being loaded. Then the statement ends with `SQLITE_NOMEM`, not with another error, not with a wrong result, not with NULL.
- The report runs between `BEGIN` and `COMMIT`; after an error it says `ROLLBACK`, and then everything is as it was before `BEGIN`. The connection can be used, and the same statement with enough memory gives the right result.
- When the last connection is closed, everything is given back: `sqlite3_memory_used()` is 0.

I try this with a small C program that gives SQLite an allocator which fails at the k-th call, for every k until it goes through.

## What else comes in at night

Texts from other systems. Each of these is an error in words, none of them a crash, however long the text is:

- A BLOB where a text is wanted, a number where a span is wanted: `"17" is not a span`. The quotes have at most the first 60 bytes of it, then `...`. No cut in the middle of a letter.
- A rule of 2 MB, a set of 100,000 spans: these are fine. Result longer than SQLite allows (`SQLITE_LIMIT_LENGTH`): `SQLITE_TOOBIG`.
- A row in my own tables that is nonsense (I write into them, after all): `calendar "hall": line 1: "Mno" is not a day`, in every function that uses that calendar, and only there.

## Nobody may write

A database opened read-only, or with a copy on a CD: everything that only reads works, also when the tables were never made. `calendar(...)` says what SQLite says.
