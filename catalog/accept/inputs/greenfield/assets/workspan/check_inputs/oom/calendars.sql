SELECT calendar('hall', 'Mon-Sat A 06:00-14:00 B 14:00-22:00 C 22:00-06:00;eve 60')
SELECT holiday('hall', '2026-03-21', 'Navro''z')
SELECT move_day('hall', '2026-03-23', '2026-03-15')
SELECT calendar('hall', 'Mon-Sun 08:00-20:00', '2026-07-01')
SELECT worktime('hall', '2026-03-01', '2026-12-01'), work_after('hall/C', '2026-03-01', 4800), is_work('hall', '2026-03-20 23:00')
SELECT worktime_in('hall', '2026-03-20/2026-03-22'), work_slot('hall', '2026-03-02 06:00/2026-03-02 13:00', '2026-03-02', 90)
SELECT * FROM work_spans('hall', '2026-03-01', '2026-04-01')
SELECT name, worktime(name || '/A', '2026-03-01', '2026-04-01') FROM workspan_calendar
SELECT calendar_text('hall')
SELECT calendar_load(replace(calendar_text('hall'), 'calendar hall', 'calendar hall 2') || 'moved 2026-05-04 2026-05-03')
SELECT * FROM workspan_calendar, workspan_holiday, workspan_moved, workspan_change
