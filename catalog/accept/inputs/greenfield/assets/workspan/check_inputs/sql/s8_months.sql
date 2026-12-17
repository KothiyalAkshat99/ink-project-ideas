CREATE TABLE workspan_calendar(name TEXT PRIMARY KEY, rule TEXT NOT NULL);
CREATE TABLE workspan_change(calendar TEXT NOT NULL, since TEXT NOT NULL, rule TEXT NOT NULL, PRIMARY KEY(calendar, since));
INSERT INTO workspan_calendar VALUES ('pay', 'Mon-Fri 08:00-12:00 13:00-17:00;Sat 08:00-13:00;round 15'), ('night', 'Mon-Sat 22:00-06:00;round 15'), ('exact', 'Mon-Fri 08:00-12:00 13:00-17:00;Sat 08:00-13:00');
INSERT INTO workspan_change VALUES ('night', '2026-02-11', 'Mon-Sat 04:00-16:07;round 30');
SELECT month, exact, paid, owed FROM rounded_off_months('pay', '2026-01-15 09:20', '2026-04-03 10:11');
SELECT * FROM rounded_off_months('night', '2026-01-31', '2026-03-01');
SELECT count(*) FROM rounded_off_months('exact', '2026-03-01', '2026-03-01');
SELECT sum(owed), rounded_off('night', '2026-01-01', '2026-06-01') FROM rounded_off_months('night', '2026-01-01', '2026-06-01');
SELECT * FROM rounded_off_months('nobody', '2026-01-01', '2026-06-01');
