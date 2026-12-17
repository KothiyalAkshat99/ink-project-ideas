SELECT calendar('office', 'Mon-Fri 08:00-12:00 13:00-17:00;Sat 08:00-13:00');
SELECT worktime('office', '2026-03-16', '2026-03-30'), holiday('office', '2026-03-21', 'Navro''z'), holiday('office', '2026-03-23', 'moved');
SELECT worktime('office', '2026-03-16', '2026-03-30'), is_work('office', '2026-03-21 09:00'), work_after('office', '2026-03-20 16:00', 120);
SELECT * FROM workspan_holiday ORDER BY day;
SELECT holiday('office', '2026-03-23', NULL), worktime('office', '2026-03-16', '2026-03-30');
SELECT holiday('office', '2026-03-32', 'x');
INSERT INTO workspan_holiday VALUES ('office', '2026-03-17', 'mine');
SELECT worktime('office', '2026-03-16', '2026-03-30');
