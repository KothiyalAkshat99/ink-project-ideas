
SELECT calendar('hall', 'Mon-Sat A 06:00-14:00 B 14:00-22:00 C 22:00-06:00;eve 60');
SELECT holiday('hall', '2026-03-21', 'Navro''z'), holiday('hall', '2026-05-09', 'Xotira');

CREATE TABLE log(id INTEGER PRIMARY KEY, loom INTEGER, start TEXT, stop TEXT, reason INTEGER);
WITH RECURSIVE r(i, x) AS (SELECT 1, 12345 UNION ALL SELECT i + 1, (x * 1103515245 + 12345) & 2147483647 FROM r WHERE i < 100000)
INSERT INTO log SELECT i, 1 + (x / 7) % 400, strftime('%Y-%m-%d %H:%M', '2026-01-01', '+' || ((x / 11) % 525600) || ' minutes'), strftime('%Y-%m-%d %H:%M', '2026-01-01', '+' || ((x / 11) % 525600 + 1 + (x / 1000003) % 40) || ' minutes'), 1 + (x / 13) % 19 FROM r;
INSERT INTO log VALUES (100000 + 1, 212, '2025-11-14 09:12', '2026-12-20 10:00', 3), (100000 + 2, 31, '2026-01-07 06:00', '2026-01-18 06:30', 4), (100000 + 3, 305, '2026-03-20 18:00', '2026-03-28 07:00', 19), (100000 + 4, 7, '2026-05-02 00:10', '2026-08-30 12:00', 2);

CREATE VIRTUAL TABLE stops USING spanindex;
INSERT INTO stops(id, start, stop) SELECT id, start, stop FROM log;
SELECT count(*) >= 0 FROM stops WHERE start < '2000-01-01';
SELECT spanindex_looked() >= 0;
SELECT count(*), (SELECT count(*) FROM work_spans('hall/C', '2026-01-01', '2026-12-31')) FROM work_spans('hall/C', '2026-01-01', '2026-12-31') w JOIN stops s ON s.start < w.stop AND s.stop > w.start;
SELECT spanindex_looked();
