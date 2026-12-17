SELECT calendar('h', 'Mon-Sat 06:00-14:00 14:00-22:00 22:00-06:00;eve 60');
SELECT holiday('h', '2026-03-21', 'Navro''z');
SELECT * FROM work_spans('h', '2026-03-20', '2026-03-24');
SELECT holiday('h', '2026-03-23', 'two in a row'), worktime('h', '2026-03-20', '2026-03-25');
SELECT calendar('o', 'Mon-Fri 08:00-12:00 13:00-14:00;eve 60'), holiday('o', '2026-03-20', 'x'), holiday('o', '2026-03-23', 'y'), worktime('o', '2026-03-18', '2026-03-25');
SELECT start, stop FROM work_spans('o', '2026-03-18', '2026-03-25');
SELECT calendar('two', 'Mon-Fri 08:00-17:00 08:00-12:00;eve 120'), holiday('two', '2026-03-20', 'x'), worktime('two', '2026-03-19', '2026-03-20');
