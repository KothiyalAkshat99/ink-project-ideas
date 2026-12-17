-- which stops were in which shift
CREATE VIRTUAL TABLE stops USING spanindex;
INSERT INTO stops(id, start, stop) SELECT id, start, stop FROM log;
SELECT spanindex_looked() >= 0;
SELECT count(*), sum(span_minutes(span_and(span(w.start, w.stop), span(s.start, s.stop))))
  FROM work_spans('hall', '2026-01-01', '2026-07-01') w JOIN stops s ON s.start < w.stop AND s.stop > w.start;
SELECT spanindex_looked();
