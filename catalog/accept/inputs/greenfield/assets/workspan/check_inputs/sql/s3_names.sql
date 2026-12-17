SELECT calendar('hall', 'Mon-Sat A 06:00-14:00 B 14:00-22:00 C 22:00-06:00;eve 60');
SELECT holiday('hall', '2026-03-21', 'Navro''z');
SELECT worktime('hall/A', '2026-03-16', '2026-03-23'), worktime('hall/B', '2026-03-16', '2026-03-23'), worktime('hall/C', '2026-03-16', '2026-03-23'), worktime('hall', '2026-03-16', '2026-03-23');
SELECT start, stop FROM work_spans('hall/C', '2026-03-19', '2026-03-24');
SELECT is_work('hall/B', '2026-03-20 21:30'), work_after('hall/C', '2026-03-16', 1000);
SELECT worktime('hall/D', '2026-03-16', '2026-03-23');
SELECT calendar('hall', 'Mon-Sat D1 08:00-20:00', '2026-04-01'), worktime('hall/D1', '2026-03-16', '2026-04-03'), worktime('hall/A', '2026-03-30', '2026-04-03');
SELECT worktime('/A', '2026-03-16', '2026-03-23');
