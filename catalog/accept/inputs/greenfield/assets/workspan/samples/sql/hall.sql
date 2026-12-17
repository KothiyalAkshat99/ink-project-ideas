-- the spinning hall, as it was in March 2026
SELECT calendar('hall', 'Mon-Sat 06:00-14:00 14:00-22:00 22:00-06:00');
SELECT holiday('hall', '2026-03-08', 'Xalqaro xotin-qizlar kuni');
SELECT holiday('hall', '2026-03-21', 'Navro''z');
SELECT move_day('hall', '2026-03-23', '2026-03-15');
SELECT calendar('hall', 'Mon-Sat 07:00-15:00 15:00-23:00 23:00-07:00', '2026-04-01');
SELECT worktime('hall', '2026-03-01', '2026-04-01');
