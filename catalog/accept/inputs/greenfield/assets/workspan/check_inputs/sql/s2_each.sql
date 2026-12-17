SELECT calendar('office', 'Mon-Fri 08:00-12:00 13:00-17:00 12:00-12:30;Sat 08:00-13:00');
SELECT * FROM work_spans('office', '2026-03-06 10:10', '2026-03-09 08:01');
SELECT span_union(span(start, stop)) FROM work_spans('office', '2026-03-06', '2026-03-07');
SELECT count(*) FROM work_spans('office', '2026-03-08', '2026-03-09');
SELECT d.day, sum(w.minutes) FROM (SELECT '2026-03-06' AS day UNION SELECT '2026-03-07') d, work_spans('office', d.day, date(d.day, '+1 day')) w GROUP BY d.day;
SELECT * FROM work_spans('nobody', '2026-03-08', '2026-03-09');
