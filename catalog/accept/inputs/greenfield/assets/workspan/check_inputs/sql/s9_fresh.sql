CREATE VIRTUAL TABLE stops USING spanindex(loom);
INSERT INTO stops(start, stop, loom) VALUES ('2026-03-20 10:00', '2026-03-20 11:30', 7), ('1960-01-01', '2026-03-20 10:30', 8);
SELECT * FROM stops_data;
SELECT * FROM workspan_meta;
SELECT m.name, p.name, upper(p.type), p."notnull", p.pk FROM sqlite_master m, pragma_table_info(m.name) p WHERE m.type = 'table' AND m.sql NOT LIKE 'create virtual%' ORDER BY m.name, p.cid;
SELECT * FROM stops WHERE start < '2026-03-20 11:00' AND stop > '2026-03-20 10:30';
SELECT workspan_version();
