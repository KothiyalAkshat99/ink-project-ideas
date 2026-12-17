# Stops and shifts

notes/looms.txt. 400 machines, 100,000 stops a year, and the question: which stops were in which shift? SQLite compares each with each. `span_overlaps` in a join is beautiful and takes until Thursday.

## spanindex

    CREATE VIRTUAL TABLE stops USING spanindex;
    INSERT INTO stops(id, start, stop) VALUES (17, '2026-03-20 21:10', '2026-03-20 22:40');
    SELECT w.start, s.id FROM work_spans('hall/C', '2026-03-01', '2026-04-01') w JOIN stops s ON s.start < w.stop AND s.stop > w.start;

- Columns `id` (an integer, also the rowid; without one the next number), `start`, `stop`. Texts as in docs/SPANS.md, they come out in order. Errors as there. An `id` that is there already, or no start or stop: an error too, the words do not matter.
- What is in it lies in an ordinary table next to it, `stops_data(id INTEGER PRIMARY KEY, start TEXT NOT NULL, stop TEXT NOT NULL)`, and is there the next day. Nothing else of it is in the file; what is needed to be quick is made in memory. `DROP TABLE stops` takes it along.
- INSERT, DELETE, UPDATE; ROLLBACK takes them back.
- Any condition on `start` and `stop` gives what it gives with an ordinary table: `<`, `<=`, `>`, `>=`, `=`, BETWEEN, one of them alone, none, `id = 17`, with OR, with a time compared to text in any form that SQLite allows.

`spanindex_looked()` gives the number of rows of all spanindex tables that were looked at since it was asked the last time. Looked at is: start or stop of a stop was compared with what is wanted, or a row was given out. Putting the index in order after changes does not count.

**How many I want:** for a join as above at most 10 for each row found, and 2000 for each shift. Most stops last minutes. Some do not: loom 212 has been standing since November. They are the reason why "sort by start and begin somewhere near" looks quick and is not.

## More columns

`CREATE VIRTUAL TABLE stops USING spanindex(loom, reason)`: further columns, behind the three, with any value, as they were given; in `stops_data` too, under their names. Conditions on them work as usual.

## Within work

`worktime_in(name, set)`: minutes of work of this calendar within a set of spans. With `round` it rounds as `worktime` does, each stretch. NULL is NULL.
