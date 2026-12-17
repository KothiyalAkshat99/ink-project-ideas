SELECT calendar('a', 'Mon 08:00-09:00
Tue 08:00-10:00 ');
SELECT name, replace(rule, char(10), '/') FROM workspan_calendar;
SELECT m.name, p.name, upper(p.type), p."notnull", p.pk FROM sqlite_master m, pragma_table_info(m.name) p WHERE m.type = 'table' AND m.sql NOT LIKE 'create virtual%' ORDER BY m.name, p.cid;
INSERT INTO workspan_calendar VALUES ('b', 'Sun 10:00-12:00');
SELECT name, worktime(name, '2026-03-02', '2026-03-09') FROM workspan_calendar ORDER BY name;
UPDATE workspan_calendar SET rule = 'Sun 10:00-13:00' WHERE name = 'b';
SELECT worktime('b', '2026-03-02', '2026-03-09');
BEGIN;
UPDATE workspan_calendar SET rule = 'Sun 10:00-20:00' WHERE name = 'b';
SELECT worktime('b', '2026-03-02', '2026-03-09');
ROLLBACK;
SELECT worktime('b', '2026-03-02', '2026-03-09');
DELETE FROM workspan_calendar WHERE name = 'b';
SELECT worktime('b', '2026-03-02', '2026-03-09');
