SELECT calendar('hall', 'Mon-Sat A 06:00-14:00 B 14:00-22:00 C 22:00-06:00;eve 60');
SELECT holiday('hall', '2026-03-21', 'Navro''z'), holiday('hall', '2026-05-09', 'Xotira');
SELECT line FROM wall('hall', '2026-03', 'uz');
SELECT line FROM wall('hall', '2026-09', 'uz') LIMIT 2;
SELECT line FROM wall('hall', '2026-03', 'ru');
