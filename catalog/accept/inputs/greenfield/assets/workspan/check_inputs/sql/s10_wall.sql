SELECT calendar('hall', 'Mon-Sat A 06:00-14:00 B 14:00-22:00 C 22:00-06:00;eve 60');
SELECT holiday('hall', '2026-03-21', 'Navro''z'), holiday('hall', '2026-05-09', 'Xotira');

SELECT holiday('hall', '2026-03-08', 'Xalqaro xotin-qizlar kuni'), move_day('hall', '2026-03-23', '2026-03-15');
SELECT line FROM wall('hall', '2026-03');
SELECT line FROM wall('hall/C', '2026-05');
SELECT calendar('mixed', 'Mon-Fri 08:00-12:00 13:00-17:00;Fri L 18:00-19:00 E1 06:00-07:00;Sat A 01:00-02:00 B 02:00-03:00 C 03:00-04:00 D 04:00-05:00 E 05:00-06:00 F 06:00-07:00 G 07:00-08:00'), holiday('mixed', '2026-02-13', 'Friday, the 13th');
SELECT line FROM wall('mixed', '2026-02');
SELECT count(*) FROM wall('hall', '2026-08');
SELECT * FROM wall('hall', '2026-13');
SELECT * FROM wall('nobody', '2026-03');
