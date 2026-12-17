SELECT count(*), min(start), max(stop), sum(loom) FROM stops;
SELECT s.id, s.start, s.stop, s.loom FROM stops s WHERE s.start < '2026-03-20 12:00' AND s.stop > '2026-03-20 06:00' ORDER BY s.id;
SELECT * FROM march ORDER BY start;
SELECT worktime('hall', '2026-01-01', '2027-01-01'), worktime('hall/C', '2026-06-28', '2026-07-05'), worktime('pay', '2026-03-04 08:07', '2026-03-04 17:00');
SELECT loom, minutes FROM stop WHERE span_minutes(v) = 90 ORDER BY loom, minutes;
SELECT * FROM visits ORDER BY id;
