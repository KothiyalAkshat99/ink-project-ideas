SELECT calendar('pay', 'Mon-Fri 08:00-12:00 13:00-17:00;round 15');
SELECT worktime('pay', '2026-03-04 08:07', '2026-03-04 12:00'), worktime('pay', '2026-03-04 08:08', '2026-03-04 12:00'), worktime('pay', '2026-03-04 08:07', '2026-03-04 16:52'), worktime('pay', '2026-03-04 08:00', '2026-03-04 08:07'), worktime('pay', '2026-03-04 08:00', '2026-03-04 08:08');
SELECT is_work('pay', '2026-03-04 08:01'), work_after('pay', '2026-03-04 08:07', 10);
SELECT calendar('ten', 'round 10;Mon-Fri 08:00-12:00'), worktime('ten', '2026-03-04 08:05', '2026-03-04 12:00'), worktime('ten', '2026-03-04 08:06', '2026-03-04 12:00');
SELECT calendar('no', 'round 61;Mon 08:00-09:00');
