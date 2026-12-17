SELECT calendar('hall', ' Mon-Sat A 06:00-14:00   B 14:00-22:00 ;; eve 60 ');
SELECT holiday('hall', '2026-05-09', 'Xotira'), holiday('hall', '2026-03-21', 'Navro''z'), move_day('hall', '2026-03-23', '2026-03-15'), calendar('hall', 'Sun 10:00-12:00', '2026-07-01'), calendar('hall', 'Sat 10:00-12:00', '2026-06-01');
SELECT calendar_text('hall');
SELECT calendar_text('nobody');
SELECT calendar('empty', ''), calendar_text('empty');
