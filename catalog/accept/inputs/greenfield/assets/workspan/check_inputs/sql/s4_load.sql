SELECT calendar_load('calendar wild
Mon-Sat A 06:30-14:30 B 04:30-12:15
eve 60
since 2026-06-26
Mon-Sat A 21:00-09:00 B 04:45-12:30
eve 60
since 2026-10-17
Mon-Fri X9 23:15-07:15 B 17:00-21:00
Wed X9 21:45-09:45 B 02:30-10:30
eve 60
holiday 2026-01-27 Navro''z
holiday 2026-02-27 Hayit
holiday 2026-03-23 Navro''z
holiday 2026-04-14 Navro''z
holiday 2026-05-08 Mustaqillik kuni
holiday 2026-06-18 Navro''z
holiday 2026-06-29 Navro''z
holiday 2026-08-20 Navro''z
holiday 2026-10-05 Hayit
moved 2026-03-25 2026-08-16
moved 2026-04-11 2026-03-14
moved 2026-04-20 2026-04-04
moved 2026-04-22 2026-02-02
');
SELECT calendar_text('wild') = 'calendar wild
Mon-Sat A 06:30-14:30 B 04:30-12:15
eve 60
since 2026-06-26
Mon-Sat A 21:00-09:00 B 04:45-12:30
eve 60
since 2026-10-17
Mon-Fri X9 23:15-07:15 B 17:00-21:00
Wed X9 21:45-09:45 B 02:30-10:30
eve 60
holiday 2026-01-27 Navro''z
holiday 2026-02-27 Hayit
holiday 2026-03-23 Navro''z
holiday 2026-04-14 Navro''z
holiday 2026-05-08 Mustaqillik kuni
holiday 2026-06-18 Navro''z
holiday 2026-06-29 Navro''z
holiday 2026-08-20 Navro''z
holiday 2026-10-05 Hayit
moved 2026-03-25 2026-08-16
moved 2026-04-11 2026-03-14
moved 2026-04-20 2026-04-04
moved 2026-04-22 2026-02-02
', worktime('wild', '2026-01-01', '2026-12-31'), worktime('wild/A', '2026-01-01', '2026-12-31');
SELECT count(*), min(day) FROM workspan_holiday;
SELECT calendar_load('calendar wild
Mon 08:00-09:00');
SELECT calendar_text('wild'), (SELECT count(*) FROM workspan_holiday), (SELECT count(*) FROM workspan_change), (SELECT count(*) FROM workspan_moved);
SELECT calendar_load('calendar wild
# a remark
Mon 08:00-10:00
Mno 08:00-09:00');
SELECT calendar_load('calendar other
Mon 08:00-10:00
holiday 2026-03-21 a
holiday 2026-13-21 b');
SELECT calendar_load('Mon 08:00-10:00');
SELECT calendar_text('wild'), (SELECT count(*) FROM workspan_calendar);
