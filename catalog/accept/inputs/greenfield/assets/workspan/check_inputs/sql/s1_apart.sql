SELECT n, start, stop, minutes FROM span_each('2026-03-20 08:00/2026-03-20 12:00,2026-03-20 13:00/2026-03-20 17:00');
SELECT count(*) FROM span_each(NULL);
CREATE TABLE crew(name TEXT, free TEXT);
INSERT INTO crew VALUES ('Rustam', '2026-03-21/2026-03-22,2026-03-24/2026-03-26'), ('Lola', NULL), ('Aziz', '2026-03-25/2026-03-25 12:00');
SELECT name, start, minutes FROM crew, span_each(free) ORDER BY name, start;
SELECT name, (SELECT max(minutes) FROM span_each(crew.free)) FROM crew ORDER BY name;
SELECT * FROM span_each('x');
