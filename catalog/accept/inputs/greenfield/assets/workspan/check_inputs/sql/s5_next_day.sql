CREATE VIRTUAL TABLE stops USING spanindex;
INSERT INTO stops(id, start, stop) VALUES (5, '2026-03-20 21:10', '2026-03-20 22:40'), (3, '2026-03-20 20:00', '2026-03-21 22:40');
.reopen
SELECT * FROM stops WHERE start < '2026-03-20 22:00' AND stop > '2026-03-20 22:40';
INSERT INTO stops(start, stop) VALUES ('2026-03-20 21:10', '2026-03-20 22:50');
SELECT id FROM stops WHERE start < '2026-03-20 22:00' AND stop > '2026-03-20 22:40' ORDER BY id;
SELECT * FROM stops_data ORDER BY id;
SELECT m.name, p.name, upper(p.type), p."notnull", p.pk FROM sqlite_master m, pragma_table_info(m.name) p WHERE m.type = 'table' AND m.sql NOT LIKE 'create virtual%' ORDER BY m.name, p.cid;
