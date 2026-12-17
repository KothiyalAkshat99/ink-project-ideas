SELECT calendar('fours', 'cycle 4 2026-01-05
1 A 08:00-20:00
2 B 20:00-08:00');
SELECT start, stop FROM work_spans('fours', '2026-01-04', '2026-01-12');
SELECT is_work('fours', '2025-12-28 09:00'), is_work('fours', '2025-12-29 09:00'), is_work('fours', '1990-01-01 12:00'), worktime('fours/B', '2026-01-01', '2027-01-01');
SELECT holiday('fours', '2026-01-09', 'x'), move_day('fours', '2026-01-13', '2026-01-15'), start, stop FROM work_spans('fours', '2026-01-08', '2026-01-19');
SELECT calendar('a', 'cycle 4;1 08:00-20:00');
SELECT calendar('a', 'cycle 4 2026-01-05;5 08:00-20:00');
SELECT calendar('a', 'cycle 4 2026-01-05;Mon 08:00-20:00');
SELECT calendar('a', 'Mon 08:00-20:00;cycle 4 2026-01-05');
SELECT calendar('a', 'eve 30;cycle 3 2026-01-05;1-2,3 08:00-20:00') IS NOT NULL;
