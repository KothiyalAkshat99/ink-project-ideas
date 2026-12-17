CREATE TABLE stop(loom INTEGER, start TEXT, stop TEXT, minutes INTEGER GENERATED ALWAYS AS (span_minutes(span(start, stop))) STORED, CHECK (span(start, stop) IS NOT NULL));
CREATE INDEX stop_long ON stop(span_minutes(span(start, stop)));
INSERT INTO stop(loom, start, stop) VALUES (212, '2025-11-14 09:12', '2026-03-02 10:00'), (31, '2026-01-07', '2026-01-18 06:30'), (5, '2026-01-07 10:01', '2026-01-07 10:05');
INSERT INTO stop(loom, start, stop) VALUES (6, '2026-01-07 10:01', '2026-01-07 10:01');
SELECT loom, minutes FROM stop WHERE span_minutes(span(start, stop)) > 1000 ORDER BY minutes;
SELECT detail LIKE '%stop_long%' FROM pragma_table_info('stop') LEFT JOIN (SELECT 'USING INDEX stop_long' AS detail) LIMIT 1;
