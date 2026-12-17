SELECT calendar('m', 'Mon-Fri 08:00-17:00;Sat 08:00-13:00');
SELECT move_day('m', '2026-03-23', '2026-03-14'), move_day('m', '2026-03-24', '2026-03-22');
SELECT start, minutes FROM work_spans('m', '2026-03-13', '2026-03-26');
SELECT holiday('m', '2026-03-14', 'a holiday is stronger'), worktime('m', '2026-03-13', '2026-03-26');
SELECT move_day('m', '2026-03-23', '2026-03-29'), worktime('m', '2026-03-13', '2026-03-31');
SELECT calendar('m', 'Mon 09:00-10:00', '2026-03-25'), start, stop FROM work_spans('m', '2026-03-29', '2026-03-30');
SELECT move_day('m', '2026-03-24', NULL), * FROM workspan_moved;
SELECT is_work('m', '2026-03-24 10:00'), is_work('m', '2026-03-22 10:00');
