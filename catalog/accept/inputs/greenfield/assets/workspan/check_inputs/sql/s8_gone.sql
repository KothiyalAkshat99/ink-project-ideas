SELECT calendar('new', 'Mon-Fri 08:00-12:00 13:00-17:00;Sat 08:00-13:00;round 15');
CREATE TABLE IF NOT EXISTS workspan_calendar(name TEXT PRIMARY KEY, rule TEXT NOT NULL);
INSERT INTO workspan_calendar VALUES ('pay', 'Mon-Fri 08:00-12:00 13:00-17:00;Sat 08:00-13:00;round 15'), ('ten', 'round 10;Mon 08:00-09:00');
SELECT worktime('pay', '2026-03-04 08:07', '2026-03-04 17:00'), worktime('pay', '2026-03-04 08:00', '2026-03-04 08:07'), worktime('ten', '2026-03-02 08:01', '2026-03-03');
SELECT worktime_in('pay', '2026-03-04 08:07/2026-03-04 09:00,2026-03-04 13:08/2026-03-04 14:00');
SELECT calendar_text('pay'), calendar_text('ten');
SELECT calendar_load(calendar_text('pay')), worktime('pay', '2026-03-04 08:07', '2026-03-04 17:00');
SELECT calendar_load('calendar x
Mon 08:00-09:00
round 15');
SELECT calendar('new', 'Mon-Fri 08:00-12:00 13:00-17:00;Sat 08:00-13:00'), worktime('new', '2026-03-04 08:07', '2026-03-04 17:00');
