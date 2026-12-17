CREATE VIRTUAL TABLE stops USING spanindex(loom, reason);
INSERT INTO stops VALUES (1, '2026-03-20 21:10', '2026-03-20 22:40', 212, 'shaft'), (2, '2026-03-20 08:00', '2026-03-20 08:05', 31, NULL), (3, '2026-03-19 08:00', '2026-03-22', 2.5, x'00ff');
SELECT * FROM stops WHERE start < '2026-03-21' AND stop > '2026-03-20 12:00' ORDER BY id;
SELECT id, typeof(loom), typeof(reason) FROM stops ORDER BY id;
SELECT id FROM stops WHERE loom = 31;
UPDATE stops SET reason = 'thread' WHERE loom = 31;
SELECT reason, count(*) FROM stops GROUP BY reason ORDER BY reason;
SELECT id, loom, reason FROM stops_data ORDER BY id;
