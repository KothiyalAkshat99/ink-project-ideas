-- the office, one week in March
SELECT calendar('office', 'Mon-Fri 08:00-12:00 13:00-17:00
Sat 08:00-13:00');
SELECT worktime('office', '2026-03-02', '2026-03-09');
SELECT worktime('office', '2026-03-04 10:30', '2026-03-06 14:15');
SELECT work_after('office', '2026-03-06 16:00', 120);
SELECT is_work('office', '2026-03-07 12:59'), is_work('office', '2026-03-07 13:00');
