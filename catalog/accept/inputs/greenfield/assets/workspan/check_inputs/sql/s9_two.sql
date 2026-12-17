SELECT worktime('office', '2026-03-16', '2026-03-23');
SELECT calendar('office', 'Mon 08:00-09:00', '2026-04-01'), move_day('office', '2026-03-23', '2026-03-22');
SELECT m.name, p.name, upper(p.type), p."notnull", p.pk FROM sqlite_master m, pragma_table_info(m.name) p WHERE m.type = 'table' AND m.sql NOT LIKE 'create virtual%' ORDER BY m.name, p.cid;
SELECT workspan_version();
