SELECT workspan_version();
SELECT workspan_upgrade();
SELECT workspan_version();
SELECT workspan_upgrade();

SELECT type, name FROM sqlite_master WHERE name NOT LIKE 'sqlite_autoindex%' ORDER BY name;
SELECT m.name, p.name, upper(p.type), p."notnull", p.pk FROM sqlite_master m, pragma_table_info(m.name) p WHERE m.type = 'table' AND m.sql NOT LIKE 'create virtual%' ORDER BY m.name, p.cid;
SELECT * FROM workspan_calendar ORDER BY name;
SELECT * FROM workspan_holiday ORDER BY day;
SELECT id, start, typeof(start), stop, typeof(stop) FROM stops_data WHERE id > 1998 ORDER BY id;
SELECT * FROM visits_data ORDER BY id;
PRAGMA integrity_check;

SELECT count(*), min(start), max(stop), sum(loom) FROM stops;
SELECT s.id, s.start, s.stop, s.loom FROM stops s WHERE s.start < '2026-03-20 12:00' AND s.stop > '2026-03-20 06:00' ORDER BY s.id;
SELECT * FROM march ORDER BY start;
SELECT worktime('hall', '2026-01-01', '2027-01-01'), worktime('hall/C', '2026-06-28', '2026-07-05'), worktime('pay', '2026-03-04 08:07', '2026-03-04 17:00');
SELECT loom, minutes FROM stop WHERE span_minutes(v) = 90 ORDER BY loom, minutes;
SELECT * FROM visits ORDER BY id;

INSERT INTO stops VALUES (9001, '2026-03-20 07:00', '2026-03-20 07:30', 5, 1);
UPDATE stops SET stop = '2026-03-20 12:00' WHERE id = 1540;
DELETE FROM stops WHERE id = 1999;
INSERT INTO visits(start, stop) VALUES ('2026-04-01T08:00:00', '2026-04-01 09:00');
SELECT holiday('hall', '2026-09-01', 'Mustaqillik kuni'), calendar('shop', 'Mon-Sat 09:00-18:00'), calendar('hall', 'Mon-Fri A 08:00-20:00', '2027-01-01');
INSERT INTO visits(start, stop) VALUES ('2026-04-01 08:00:01', '2026-04-01 09:00');
SELECT * FROM visits ORDER BY id;
SELECT * FROM stops_data WHERE id IN (1540, 9001);
.reopen

SELECT count(*), min(start), max(stop), sum(loom) FROM stops;
SELECT s.id, s.start, s.stop, s.loom FROM stops s WHERE s.start < '2026-03-20 12:00' AND s.stop > '2026-03-20 06:00' ORDER BY s.id;
SELECT * FROM march ORDER BY start;
SELECT worktime('hall', '2026-01-01', '2027-01-01'), worktime('hall/C', '2026-06-28', '2026-07-05'), worktime('pay', '2026-03-04 08:07', '2026-03-04 17:00');
SELECT loom, minutes FROM stop WHERE span_minutes(v) = 90 ORDER BY loom, minutes;
SELECT * FROM visits ORDER BY id;
