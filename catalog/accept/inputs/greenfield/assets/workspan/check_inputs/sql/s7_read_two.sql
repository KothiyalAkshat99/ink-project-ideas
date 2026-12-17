SELECT worktime('office', '2026-03-16', '2026-03-23'), work_after('office', '2026-03-20 16:00', 120);
SELECT count(*), sum(minutes) FROM work_spans('office', '2026-03-16', '2026-03-23');
.fails
SELECT calendar('office', 'Mon 08:00-09:00');
.fails
SELECT holiday('office', '2026-03-17', 'x');
SELECT worktime('office', '2026-03-16', '2026-03-23');
