-- the office, one week in March
SELECT calendar('office', 'Mon-Fri 08:00-12:00 13:00-17:00
Sat 08:00-13:00');
SELECT worktime('office', '2026-03-02', '2026-03-09');
SELECT worktime('office', '2026-03-04 10:30', '2026-03-06 14:15');
SELECT work_after('office', '2026-03-06 16:00', 120);
SELECT is_work('office', '2026-03-07 12:59'), is_work('office', '2026-03-07 13:00');

SELECT worktime('office', '2026-03-04', '2026-03-04'), work_after('office', '2026-03-08 11:00', 0), work_after('office', '2026-03-06 16:00', 60), work_after('office', '2026-03-06 16:00', 61);
SELECT worktime(NULL, '2026-03-04', '2026-03-05'), worktime('office', NULL, '2026-03-05'), is_work('office', NULL), work_after('office', '2026-03-04', NULL);
SELECT worktime('office', '2026-01-01', '2036-01-01');
SELECT calendar('cafe', 'Sat-Mon 10:00-24:00 11:00-12:00;Wed,Fri 18:00-24:00;Wed 08:00-09:00');
SELECT worktime('cafe', '2026-03-02', '2026-03-09'), is_work('cafe', '2026-03-04 23:59'), is_work('cafe', '2026-03-05 00:00');
SELECT calendar('shut', ''), worktime('shut', '2026-01-01', '2026-12-31'), work_after('shut', '2026-01-01', 1);
SELECT calendar('office', 'Mon 08:00-09:00'), worktime('office', '2026-03-02', '2026-03-09');
