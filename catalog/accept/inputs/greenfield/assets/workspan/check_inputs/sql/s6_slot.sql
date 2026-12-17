SELECT calendar('hall', 'Mon-Sat A 06:00-14:00 B 14:00-22:00 C 22:00-06:00;eve 60');
SELECT holiday('hall', '2026-03-21', 'Navro''z'), holiday('hall', '2026-05-09', 'Xotira');

SELECT work_slot('hall', NULL, '2026-03-19 15:20', 180), work_slot('hall/A', NULL, '2026-03-19 15:20', 180), work_slot('hall/A', NULL, '2026-03-19 15:20', 481);
SELECT work_slot('hall/A', '2026-03-20 06:00/2026-03-20 08:00,2026-03-20 10:59/2026-03-20 11:00', '2026-03-20', 180), work_slot('hall/A', '2026-03-20 08:59/2026-03-20 11:01', '2026-03-20', 180);
SELECT work_slot('hall', '2026-03-19 00:00/2026-03-23 06:00', '2026-03-19', 60), work_slot('hall', '2026-03-19 06:30/2026-03-19 07:00', '2026-03-19 06:30', 1);
SELECT work_slot('hall', NULL, '2026-03-19', 0);
SELECT work_slot('hall', 'loom 212', '2026-03-19', 10);
SELECT work_slot('hall', NULL, NULL, 10);
