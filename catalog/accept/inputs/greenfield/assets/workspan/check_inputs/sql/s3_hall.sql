-- the spinning hall, as it was in March 2026
SELECT calendar('hall', 'Mon-Sat 06:00-14:00 14:00-22:00 22:00-06:00');
SELECT holiday('hall', '2026-03-08', 'Xalqaro xotin-qizlar kuni');
SELECT holiday('hall', '2026-03-21', 'Navro''z');
SELECT move_day('hall', '2026-03-23', '2026-03-15');
SELECT calendar('hall', 'Mon-Sat 07:00-15:00 15:00-23:00 23:00-07:00', '2026-04-01');
SELECT worktime('hall', '2026-03-01', '2026-04-01');

SELECT * FROM work_spans('hall', '2026-03-05', '2026-03-25');
-- the night before the holiday, and the evening of it
SELECT is_work('hall', '2026-03-21 05:59'), is_work('hall', '2026-03-21 06:00'), is_work('hall', '2026-03-21 22:00'), is_work('hall', '2026-03-22 01:00'), is_work('hall', '2026-03-15 05:00'), is_work('hall', '2026-03-15 06:00');
-- new hours in the middle of a night
SELECT worktime('hall', '2026-03-31', '2026-04-03'), worktime('hall', '2026-04-01 05:00', '2026-04-01 08:00'), is_work('hall', '2026-04-01 06:30');
SELECT work_after('hall', '2026-03-19 06:00', 4800), work_after('hall', '2026-03-31 20:00', 600);
SELECT worktime('hall', '2026-01-01', '2036-01-01');
