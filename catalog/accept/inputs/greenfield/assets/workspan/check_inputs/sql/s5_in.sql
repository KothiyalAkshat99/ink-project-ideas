SELECT calendar('hall', 'Mon-Sat A 06:00-14:00 B 14:00-22:00 C 22:00-06:00;eve 60');
SELECT holiday('hall', '2026-03-21', 'Navro''z'), holiday('hall', '2026-05-09', 'Xotira');

SELECT worktime_in('hall', '2026-03-20 04:00/2026-03-20 07:00,2026-03-21 04:00/2026-03-23 08:00'), worktime_in('hall/C', '2026-03-20 04:00/2026-03-20 07:00'), worktime_in('hall', NULL);
SELECT calendar('p', 'Mon-Fri 08:00-12:00;Tue 13:00-14:00;round 15'), worktime_in('p', '2026-03-02 08:07/2026-03-02 09:00,2026-03-03 08:00/2026-03-03 13:08');
SELECT worktime_in('hall', 'now');
