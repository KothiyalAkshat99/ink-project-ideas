-- 320 questions
SELECT calendar('c0', 'cycle 9 2026-03-30
1 A 00:45-08:30
4 A 10:45-22:45
5 A 22:45-02:45 B 14:15-02:15
6 A 09:45-17:45 X9 00:15-08:15 C 19:15-03:00
7 A 06:00-14:00 B 00:45-12:45
8 A 00:15-08:15 B 03:15-11:15
9 A 09:30-17:30 B 18:00-02:00 C 12:45-00:45
eve 45');
SELECT holiday('c0', '2026-01-01', 'a day');
SELECT holiday('c0', '2026-01-09', 'a day');
SELECT holiday('c0', '2026-02-06', 'a day');
SELECT holiday('c0', '2026-02-20', 'a day');
SELECT holiday('c0', '2026-03-01', 'a day');
SELECT holiday('c0', '2026-07-05', 'a day');
SELECT holiday('c0', '2026-08-21', 'a day');
SELECT holiday('c0', '2026-08-31', 'a day');
SELECT holiday('c0', '2026-09-23', 'a day');
SELECT holiday('c0', '2026-10-04', 'a day');
SELECT holiday('c0', '2026-11-25', 'a day');
SELECT holiday('c0', '2027-01-16', 'a day');
SELECT move_day('c0', '2026-04-24', '2026-11-24');
SELECT move_day('c0', '2026-06-25', '2026-12-17');
SELECT move_day('c0', '2026-07-29', '2026-02-23');
SELECT move_day('c0', '2026-09-29', '2026-06-20');
SELECT move_day('c0', '2026-12-02', '2026-03-10');
SELECT move_day('c0', '2027-01-04', '2026-12-09');
SELECT calendar('c0', 'cycle 8 2026-09-06;1-2 A 03:00-10:45 B 16:15-00:15;4,6 A 11:00-19:00 X9 05:00-17:00 C 21:45-05:30;eve 300', '2026-06-25');
SELECT calendar('c0', 'cycle 6 2026-05-13
1-2 A 12:45-16:45
4,6 A 12:45-20:30 B 18:00-02:00
eve 60', '2026-12-03');
SELECT worktime('c0/C', '2026-09-05 13:10', '2026-09-05 20:13');
SELECT is_work('c0/B', '2026-10-30 09:06');
SELECT worktime('c0/C', '2026-10-04 09:29', '2026-10-06 05:42');
SELECT worktime('c0', '2027-01-08 19:03', '2027-01-11 10:05');
SELECT work_after('c0/B', '2026-07-09 11:31', 76);
SELECT worktime('c0', '2026-08-20 20:00', '2026-08-21 03:42');
SELECT work_after('c0', '2026-04-10 14:24', 30);
SELECT is_work('c0', '2026-06-23 22:08');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c0', '2026-02-01 18:00', '2026-02-01 20:57');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c0/C', '2026-12-07 22:52', '2026-12-12 13:45');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c0/C', '2026-06-29 12:20', '2026-07-02 06:12');
SELECT worktime('c0/B', '2026-03-10 10:45', '2026-03-10 13:44');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c0/B', '2026-04-22 01:09', '2026-04-22 04:34');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c0/C', '2026-12-25 19:12', '2026-12-26 03:26');
SELECT worktime('c0/A', '2026-08-26 08:53', '2026-08-26 11:13');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c0/C', '2026-12-14 05:05', '2026-12-14 10:42');
SELECT is_work('c0/A', '2026-05-27 13:23');
SELECT worktime('c0/A', '2026-02-14 14:48', '2026-02-18 00:47');
SELECT work_after('c0', '2026-06-08 06:37', 30);
SELECT worktime('c0/A', '2026-06-04 09:31', '2026-06-09 20:31');
SELECT worktime('c0', '2026-11-09 15:03', '2026-11-14 10:02');
SELECT is_work('c0', '2026-10-16 20:43');
SELECT is_work('c0/X9', '2026-04-01 20:18');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c0/A', '2026-04-26 18:07', '2026-04-27 00:07');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c0/B', '2026-02-24 14:37', '2026-03-10 11:57');
SELECT work_after('c0', '2027-02-02 00:53', 2149);
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c0/C', '2026-10-10 02:33', '2026-10-23 23:53');
SELECT work_after('c0/X9', '2026-03-28 10:34', 4737);
SELECT is_work('c0/X9', '2026-10-10 14:05');
SELECT is_work('c0/C', '2027-01-25 12:05');
SELECT is_work('c0/A', '2026-12-30 13:24');
SELECT is_work('c0', '2026-12-25 06:30');
SELECT work_after('c0/A', '2026-02-16 03:19', 1);
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c0/C', '2026-04-19 04:11', '2026-05-03 01:31');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c0/C', '2026-12-12 21:17', '2026-12-13 01:36');
SELECT worktime('c0/X9', '2026-03-10 12:57', '2026-04-09 20:52');
SELECT work_after('c0/A', '2026-08-01 11:08', 480);
SELECT worktime('c0/X9', '2026-06-30 03:57', '2026-06-30 11:45');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c0', '2026-07-13 03:24', '2026-07-27 00:44');
SELECT is_work('c0', '2026-01-03 01:10');
SELECT calendar('c1', 'cycle 4 2026-08-25;1 A 10:30-22:30 B 23:00-07:00;2 A 00:00-12:00 B 05:45-13:45;3 A 06:45-14:30 B 04:00-12:00;4 A 13:15-21:00 B 06:30-10:30;eve 60');
SELECT holiday('c1', '2026-01-13', 'a day');
SELECT holiday('c1', '2026-02-14', 'a day');
SELECT holiday('c1', '2026-03-28', 'a day');
SELECT holiday('c1', '2026-04-30', 'a day');
SELECT holiday('c1', '2026-05-02', 'a day');
SELECT holiday('c1', '2026-05-27', 'a day');
SELECT holiday('c1', '2026-06-09', 'a day');
SELECT holiday('c1', '2026-06-19', 'a day');
SELECT holiday('c1', '2026-07-04', 'a day');
SELECT holiday('c1', '2026-09-01', 'a day');
SELECT holiday('c1', '2026-09-28', 'a day');
SELECT holiday('c1', '2026-12-19', 'a day');
SELECT move_day('c1', '2026-01-13', '2026-03-25');
SELECT move_day('c1', '2026-02-06', '2026-10-06');
SELECT move_day('c1', '2026-03-31', '2026-01-08');
SELECT move_day('c1', '2026-04-03', '2026-01-07');
SELECT move_day('c1', '2026-06-01', '2027-02-15');
SELECT move_day('c1', '2026-08-31', '2026-02-07');
SELECT calendar('c1', 'cycle 4 2026-09-21;1 X9 06:15-14:15 B 02:00-10:00;2 A 22:00-10:00 X9 15:30-19:30;3 A 10:45-14:45;4 A 21:30-01:30 B 09:45-21:45 C 03:30-11:30;eve 60', '2026-04-20');
SELECT calendar('c1', 'cycle 9 2026-08-14
2 A 16:30-20:30
3 A 21:45-05:45 B 18:00-02:00
5 A 15:15-03:15
6 A 02:30-14:30
7 A 06:15-18:15 B 13:00-21:00
8 A 12:45-00:45 X9 00:00-12:00
eve 60', '2026-07-07');
SELECT work_after('c1/B', '2026-08-30 22:44', 30);
SELECT worktime('c1', '2026-08-15 13:34', '2026-08-15 15:03');
SELECT is_work('c1/C', '2026-02-05 21:15');
SELECT is_work('c1/C', '2026-03-05 09:58');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c1/A', '2027-02-03 19:38', '2027-02-04 01:11');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c1/B', '2026-03-12 04:16', '2026-03-12 06:03');
SELECT work_after('c1/X9', '2026-06-17 15:52', 1);
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c1/A', '2026-06-10 18:26', '2026-06-15 01:39');
SELECT work_after('c1', '2026-11-28 01:02', 30);
SELECT is_work('c1', '2026-05-30 07:58');
SELECT is_work('c1/C', '2026-12-07 07:22');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c1/X9', '2026-05-14 23:04', '2026-05-23 20:22');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c1/A', '2026-08-14 13:31', '2026-08-28 10:51');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c1/A', '2027-01-21 15:33', '2027-02-04 12:53');
SELECT is_work('c1/B', '2026-08-12 15:12');
SELECT is_work('c1/X9', '2026-07-16 04:42');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c1/X9', '2026-08-16 15:42', '2026-08-23 01:52');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c1', '2026-06-08 08:15', '2026-06-22 05:35');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c1', '2026-07-27 01:20', '2026-07-27 04:28');
SELECT work_after('c1/C', '2026-05-22 21:58', 480);
SELECT worktime('c1/A', '2026-03-16 03:15', '2026-03-21 21:05');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c1', '2026-08-31 19:10', '2026-08-31 21:27');
SELECT work_after('c1/C', '2026-11-17 16:43', 30);
SELECT worktime('c1/X9', '2026-04-19 04:47', '2026-06-18 12:39');
SELECT work_after('c1', '2026-03-24 05:09', 480);
SELECT worktime('c1', '2026-11-25 04:11', '2026-11-27 19:21');
SELECT is_work('c1', '2026-03-26 17:33');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c1/X9', '2026-09-29 10:23', '2026-10-05 16:44');
SELECT is_work('c1/X9', '2026-12-27 05:10');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c1/C', '2026-06-09 09:24', '2026-06-09 15:19');
SELECT work_after('c1/X9', '2026-04-27 18:14', 1);
SELECT work_after('c1/C', '2026-07-07 11:28', 480);
SELECT is_work('c1', '2026-04-19 22:29');
SELECT worktime('c1/C', '2026-01-04 06:05', '2026-01-04 13:23');
SELECT work_after('c1/C', '2026-07-05 06:33', 30);
SELECT worktime('c1/A', '2026-07-12 11:30', '2026-07-12 14:16');
SELECT worktime('c1', '2026-07-27 02:05', '2026-08-16 18:18');
SELECT is_work('c1/A', '2026-08-08 06:52');
SELECT work_after('c1/B', '2026-09-20 00:09', 1);
SELECT worktime('c1/B', '2027-02-03 19:32', '2027-02-08 00:37');
SELECT calendar('c2', 'cycle 9 2026-10-20;1-2 A 18:45-02:45 X9 22:30-06:15 C 10:30-18:15;4,6 A 04:30-12:30;eve 300');
SELECT holiday('c2', '2026-01-22', 'a day');
SELECT holiday('c2', '2026-02-19', 'a day');
SELECT holiday('c2', '2026-03-17', 'a day');
SELECT holiday('c2', '2026-04-11', 'a day');
SELECT holiday('c2', '2026-06-25', 'a day');
SELECT holiday('c2', '2026-07-10', 'a day');
SELECT holiday('c2', '2026-11-01', 'a day');
SELECT holiday('c2', '2026-11-10', 'a day');
SELECT holiday('c2', '2026-11-29', 'a day');
SELECT holiday('c2', '2026-12-10', 'a day');
SELECT holiday('c2', '2026-12-12', 'a day');
SELECT holiday('c2', '2026-12-21', 'a day');
SELECT move_day('c2', '2026-01-24', '2026-12-11');
SELECT move_day('c2', '2026-05-04', '2026-11-27');
SELECT move_day('c2', '2026-05-17', '2026-08-20');
SELECT move_day('c2', '2026-06-25', '2026-11-06');
SELECT move_day('c2', '2026-08-20', '2027-01-11');
SELECT move_day('c2', '2026-12-15', '2026-10-31');
SELECT calendar('c2', 'cycle 4 2026-10-02
1 X9 20:30-04:30 B 20:45-08:45
2 A 18:00-02:00 X9 12:15-20:00 X9 08:00-20:00
3 X9 20:30-08:30 B 07:00-15:00
4 A 22:15-06:15 B 07:15-15:00
eve 300', '2026-09-28');
SELECT calendar('c2', 'cycle 8 2026-07-11;1-2 X9 01:00-05:00 B 04:45-16:45;4,6 A 06:00-13:45 B 08:15-16:15 X9 15:45-23:30;eve 60', '2026-11-21');
SELECT is_work('c2', '2027-01-20 16:06');
SELECT worktime('c2', '2026-04-03 19:57', '2026-04-04 01:02');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c2', '2027-01-13 09:08', '2027-01-13 10:43');
SELECT is_work('c2', '2026-04-04 14:13');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c2/B', '2026-01-31 17:42', '2026-02-03 07:52');
SELECT work_after('c2', '2026-05-06 18:45', 480);
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c2/X9', '2026-01-23 18:09', '2026-02-06 15:29');
SELECT work_after('c2', '2026-03-14 12:36', 2578);
SELECT work_after('c2', '2026-11-19 04:31', 1);
SELECT worktime('c2/X9', '2026-02-25 13:18', '2026-03-04 07:56');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c2/C', '2026-05-04 22:56', '2026-05-08 01:19');
SELECT work_after('c2/A', '2026-04-07 00:27', 2393);
SELECT work_after('c2/B', '2026-12-15 15:36', 480);
SELECT is_work('c2/A', '2026-09-07 01:16');
SELECT worktime('c2', '2026-11-30 08:28', '2026-11-30 16:59');
SELECT is_work('c2/X9', '2026-03-26 09:25');
SELECT worktime('c2/B', '2026-02-23 07:28', '2026-02-23 08:40');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c2/B', '2026-12-09 01:33', '2026-12-09 06:51');
SELECT worktime('c2/C', '2026-04-21 09:43', '2026-06-14 16:03');
SELECT worktime('c2/C', '2026-01-05 04:09', '2026-01-05 05:43');
SELECT is_work('c2', '2026-03-08 13:59');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c2/X9', '2027-01-03 03:12', '2027-01-17 00:32');
SELECT worktime('c2', '2026-09-27 17:03', '2026-12-03 11:20');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c2', '2026-10-12 16:04', '2026-10-26 13:24');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c2/C', '2026-01-26 15:35', '2026-02-01 15:09');
SELECT worktime('c2', '2026-11-26 08:39', '2027-01-27 23:00');
SELECT work_after('c2', '2027-01-14 15:08', 1);
SELECT is_work('c2/A', '2026-05-23 02:40');
SELECT work_after('c2', '2026-08-09 10:53', 480);
SELECT worktime('c2/X9', '2026-04-24 19:03', '2026-07-01 03:57');
SELECT worktime('c2', '2026-10-04 20:45', '2026-10-09 09:01');
SELECT work_after('c2', '2026-02-06 20:17', 2313);
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c2/C', '2026-06-06 09:53', '2026-06-07 20:05');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c2/C', '2026-03-10 22:43', '2026-03-24 20:03');
SELECT work_after('c2', '2026-11-22 06:14', 30);
SELECT work_after('c2', '2026-09-04 18:10', 480);
SELECT is_work('c2', '2027-01-12 18:02');
SELECT work_after('c2', '2026-08-03 14:40', 30);
SELECT worktime('c2', '2026-10-12 19:44', '2026-11-22 21:11');
SELECT is_work('c2', '2026-08-20 06:30');
SELECT calendar('c3', 'cycle 4 2026-12-23;2 A 14:45-22:30 X9 15:00-03:00 C 12:00-19:45;4 A 14:15-22:15 X9 15:00-23:00 C 06:45-18:45;eve 60');
SELECT holiday('c3', '2026-01-14', 'a day');
SELECT holiday('c3', '2026-05-03', 'a day');
SELECT holiday('c3', '2026-05-06', 'a day');
SELECT holiday('c3', '2026-05-31', 'a day');
SELECT holiday('c3', '2026-07-22', 'a day');
SELECT holiday('c3', '2026-08-11', 'a day');
SELECT holiday('c3', '2026-09-16', 'a day');
SELECT holiday('c3', '2026-10-30', 'a day');
SELECT holiday('c3', '2026-12-31', 'a day');
SELECT holiday('c3', '2027-02-03', 'a day');
SELECT holiday('c3', '2027-02-22', 'a day');
SELECT move_day('c3', '2026-03-31', '2026-03-17');
SELECT move_day('c3', '2026-05-07', '2026-07-09');
SELECT move_day('c3', '2026-09-16', '2026-07-07');
SELECT move_day('c3', '2026-09-30', '2026-05-21');
SELECT move_day('c3', '2027-01-17', '2026-05-19');
SELECT move_day('c3', '2027-02-11', '2026-12-12');
SELECT calendar('c3', 'cycle 8 2026-09-28;6 A 05:45-17:45 B 15:45-23:45;7 A 02:30-06:30;8 A 20:00-00:00;eve 60', '2026-05-15');
SELECT calendar('c3', 'cycle 9 2026-11-05
1-2 X9 07:30-15:15 B 08:15-20:15
4,6 A 00:45-08:45 B 00:00-12:00
eve 60', '2026-10-08');
SELECT worktime('c3/B', '2026-06-02 12:43', '2026-06-02 20:29');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c3/C', '2026-03-02 08:31', '2026-03-16 05:51');
SELECT work_after('c3/A', '2026-06-13 05:57', 30);
SELECT is_work('c3', '2026-08-17 19:42');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c3/C', '2026-04-13 21:29', '2026-04-19 04:26');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c3/B', '2026-10-02 02:29', '2026-10-05 13:47');
SELECT work_after('c3/X9', '2026-06-26 06:25', 1);
SELECT worktime('c3/A', '2026-04-14 21:03', '2026-04-19 11:36');
SELECT is_work('c3', '2026-07-03 20:34');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c3/A', '2026-08-01 05:03', '2026-08-04 10:02');
SELECT worktime('c3/B', '2026-06-15 07:25', '2026-07-27 18:44');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c3', '2027-01-31 06:32', '2027-02-14 03:52');
SELECT worktime('c3/C', '2026-07-21 09:11', '2026-07-27 19:17');
SELECT worktime('c3/B', '2026-09-19 16:46', '2026-09-19 18:51');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c3/X9', '2026-05-10 15:54', '2026-05-24 13:14');
SELECT work_after('c3/B', '2026-10-07 17:25', 480);
SELECT work_after('c3', '2026-06-27 04:10', 30);
SELECT is_work('c3/C', '2026-02-13 20:05');
SELECT work_after('c3/C', '2026-04-16 09:40', 480);
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c3/C', '2026-01-27 06:55', '2026-02-10 04:15');
SELECT worktime('c3/A', '2026-07-27 13:26', '2026-09-14 13:20');
SELECT work_after('c3/X9', '2026-11-20 22:49', 1499);
SELECT is_work('c3/A', '2026-12-30 16:03');
SELECT worktime('c3/X9', '2026-08-17 22:00', '2026-08-18 06:42');
SELECT is_work('c3', '2026-07-11 10:15');
SELECT is_work('c3/B', '2026-01-11 16:44');
SELECT worktime('c3', '2026-12-02 04:50', '2026-12-02 07:09');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c3/B', '2026-08-16 04:25', '2026-08-16 05:06');
SELECT worktime('c3/B', '2026-05-25 16:47', '2026-05-25 20:40');
SELECT is_work('c3/A', '2026-02-21 06:24');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c3/X9', '2026-03-10 04:54', '2026-03-24 02:14');
SELECT worktime('c3', '2026-08-06 20:17', '2026-08-07 03:16');
SELECT worktime('c3', '2026-07-25 10:51', '2026-07-31 00:10');
SELECT work_after('c3/X9', '2026-02-12 06:26', 30);
SELECT is_work('c3/C', '2026-02-24 02:17');
SELECT work_after('c3', '2026-07-02 14:51', 480);
SELECT is_work('c3/X9', '2026-01-18 01:48');
SELECT is_work('c3/C', '2026-10-18 09:35');
SELECT worktime('c3', '2026-10-12 23:49', '2026-10-15 19:23');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c3', '2026-02-14 05:43', '2026-02-20 22:29');
SELECT calendar('c4', 'cycle 4 2026-11-12;1 A 05:30-13:15 B 21:00-01:00;2 A 08:45-16:45 B 10:00-22:00;3 A 19:30-03:30;4 A 03:30-11:15 B 01:00-09:00;eve 45');
SELECT holiday('c4', '2026-01-06', 'a day');
SELECT holiday('c4', '2026-04-02', 'a day');
SELECT holiday('c4', '2026-05-14', 'a day');
SELECT holiday('c4', '2026-05-25', 'a day');
SELECT holiday('c4', '2026-05-31', 'a day');
SELECT holiday('c4', '2026-07-05', 'a day');
SELECT holiday('c4', '2026-07-23', 'a day');
SELECT holiday('c4', '2026-09-22', 'a day');
SELECT holiday('c4', '2026-10-13', 'a day');
SELECT holiday('c4', '2026-12-05', 'a day');
SELECT holiday('c4', '2027-01-25', 'a day');
SELECT move_day('c4', '2026-01-21', '2026-04-13');
SELECT move_day('c4', '2026-03-25', '2027-02-13');
SELECT move_day('c4', '2026-04-28', '2026-04-19');
SELECT move_day('c4', '2026-05-16', '2027-01-28');
SELECT move_day('c4', '2026-08-30', '2026-12-16');
SELECT move_day('c4', '2026-09-11', '2026-04-19');
SELECT calendar('c4', 'cycle 6 2026-04-11;1-2 A 16:15-00:15 B 23:00-11:00;4,6 A 17:15-01:15;eve 45', '2026-04-09');
SELECT calendar('c4', 'cycle 6 2026-11-28;1-2 A 05:30-09:30 X9 05:30-09:30;4,6 A 06:30-14:15 B 10:45-18:30;eve 45', '2026-10-07');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c4/X9', '2026-10-09 03:30', '2026-10-09 04:19');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c4/X9', '2026-05-02 16:18', '2026-05-02 22:13');
SELECT worktime('c4', '2026-11-06 09:24', '2026-11-06 09:30');
SELECT work_after('c4', '2027-01-25 13:45', 1);
SELECT work_after('c4/A', '2027-01-18 08:27', 480);
SELECT worktime('c4/X9', '2027-01-02 00:00', '2027-01-02 02:07');
SELECT worktime('c4', '2026-07-22 02:05', '2026-07-22 10:47');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c4', '2026-03-02 17:11', '2026-03-02 20:48');
SELECT worktime('c4/A', '2026-11-07 15:18', '2026-11-08 00:32');
SELECT worktime('c4/X9', '2026-05-28 10:06', '2026-05-28 15:22');
SELECT is_work('c4/B', '2027-01-04 20:39');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c4/X9', '2026-07-20 15:41', '2026-07-26 09:18');
SELECT worktime('c4', '2027-01-24 02:12', '2027-01-29 18:55');
SELECT worktime('c4', '2027-01-13 03:41', '2027-01-16 03:15');
SELECT is_work('c4/X9', '2026-10-24 15:01');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c4/B', '2026-05-21 17:57', '2026-05-28 07:10');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c4', '2026-09-04 19:47', '2026-09-18 04:45');
SELECT worktime('c4/X9', '2026-09-01 08:28', '2026-09-01 10:53');
SELECT is_work('c4', '2026-10-16 13:42');
SELECT worktime('c4', '2026-05-28 00:27', '2026-06-20 01:41');
SELECT work_after('c4/B', '2027-01-07 17:25', 30);
SELECT worktime('c4/X9', '2026-10-04 02:37', '2026-10-06 05:47');
SELECT work_after('c4', '2026-03-02 13:52', 2338);
SELECT worktime('c4', '2027-01-27 21:39', '2027-01-27 23:28');
SELECT is_work('c4', '2027-01-26 13:44');
SELECT worktime('c4/B', '2026-09-01 15:29', '2026-09-01 21:12');
SELECT work_after('c4', '2026-06-30 09:46', 480);
SELECT is_work('c4', '2026-11-08 06:36');
SELECT is_work('c4', '2026-12-12 01:03');
SELECT work_after('c4/A', '2026-10-27 11:38', 480);
SELECT work_after('c4/A', '2026-12-20 23:47', 4192);
SELECT is_work('c4/A', '2026-01-30 05:34');
SELECT work_after('c4/A', '2026-01-13 11:15', 30);
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c4/B', '2026-08-22 22:53', '2026-08-23 05:57');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c4/X9', '2026-11-17 12:45', '2026-11-17 16:37');
SELECT is_work('c4', '2026-06-05 05:16');
SELECT worktime('c4/B', '2026-11-09 16:10', '2027-01-10 01:08');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c4', '2026-03-30 06:32', '2026-04-03 21:06');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c4/A', '2026-04-18 13:13', '2026-04-18 20:04');
SELECT is_work('c4', '2026-04-16 03:05');
SELECT calendar('c5', 'cycle 6 2026-07-03
1-2 A 12:45-16:45 B 20:00-03:45
4,6 X9 22:30-02:30 B 08:30-12:30
eve 60');
SELECT holiday('c5', '2026-03-07', 'a day');
SELECT holiday('c5', '2026-05-15', 'a day');
SELECT holiday('c5', '2026-05-30', 'a day');
SELECT holiday('c5', '2026-07-02', 'a day');
SELECT holiday('c5', '2026-08-31', 'a day');
SELECT holiday('c5', '2026-09-19', 'a day');
SELECT holiday('c5', '2026-11-04', 'a day');
SELECT holiday('c5', '2026-12-10', 'a day');
SELECT holiday('c5', '2026-12-14', 'a day');
SELECT holiday('c5', '2026-12-18', 'a day');
SELECT holiday('c5', '2026-12-24', 'a day');
SELECT holiday('c5', '2027-01-22', 'a day');
SELECT move_day('c5', '2026-04-25', '2026-04-30');
SELECT move_day('c5', '2026-04-30', '2026-09-28');
SELECT move_day('c5', '2026-08-04', '2026-05-04');
SELECT move_day('c5', '2026-08-18', '2026-07-18');
SELECT move_day('c5', '2026-10-09', '2027-01-07');
SELECT move_day('c5', '2026-12-23', '2026-08-15');
SELECT calendar('c5', 'cycle 6 2026-07-01
1 X9 18:00-06:00 X9 13:00-20:45
3 A 23:30-07:30 X9 18:45-02:30 C 20:15-04:15
4 X9 05:30-09:30 X9 04:00-12:00
5 A 20:00-00:00 B 01:45-09:45 C 04:00-11:45
6 A 10:15-18:15 B 10:45-18:45
eve 60', '2026-04-02');
SELECT calendar('c5', 'cycle 4 2026-07-02;1 A 13:15-21:15;2 X9 03:30-11:30;3 A 01:45-09:45 B 03:45-11:30;4 X9 09:30-17:30 X9 20:15-04:00 X9 02:45-14:45;eve 300', '2027-02-10');
SELECT work_after('c5', '2026-09-11 15:51', 4665);
SELECT work_after('c5', '2026-07-01 14:22', 30);
SELECT worktime('c5', '2026-05-27 04:03', '2026-06-02 09:10');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c5/A', '2026-12-03 10:01', '2026-12-17 07:21');
SELECT is_work('c5/A', '2026-01-31 14:42');
SELECT worktime('c5', '2026-08-10 23:38', '2026-08-11 17:53');
SELECT worktime('c5', '2026-03-16 19:51', '2026-03-16 21:44');
SELECT is_work('c5/B', '2026-12-04 05:07');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c5', '2026-01-18 01:57', '2026-01-19 01:14');
SELECT is_work('c5/B', '2026-05-22 19:31');
SELECT work_after('c5/B', '2026-07-21 01:12', 480);
SELECT is_work('c5', '2026-10-11 17:29');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c5', '2026-08-22 08:23', '2026-08-28 09:12');
SELECT is_work('c5/B', '2026-05-21 14:07');
SELECT is_work('c5/B', '2026-07-16 19:43');
SELECT work_after('c5', '2026-10-17 14:08', 30);
SELECT work_after('c5/B', '2026-04-27 21:10', 1);
SELECT is_work('c5/C', '2026-01-13 22:54');
SELECT is_work('c5/X9', '2026-12-15 16:29');
SELECT is_work('c5/B', '2027-01-15 00:10');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c5/B', '2026-04-17 09:10', '2026-04-18 00:37');
SELECT worktime('c5/B', '2026-12-26 05:51', '2026-12-26 12:23');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c5', '2026-07-21 13:36', '2026-07-28 03:33');
SELECT work_after('c5/X9', '2026-10-19 18:35', 2633);
SELECT is_work('c5', '2026-06-30 18:40');
SELECT worktime('c5', '2026-02-17 09:08', '2026-02-17 11:40');
SELECT work_after('c5', '2026-09-29 12:04', 1);
SELECT is_work('c5/B', '2026-04-28 02:50');
SELECT worktime('c5/B', '2026-05-17 23:27', '2026-05-18 08:20');
SELECT worktime('c5/X9', '2026-08-17 11:47', '2026-09-27 09:07');
SELECT work_after('c5', '2027-01-27 16:35', 4636);
SELECT is_work('c5/X9', '2026-04-05 04:07');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c5/C', '2026-01-09 11:07', '2026-01-23 08:27');
SELECT work_after('c5/A', '2026-01-02 12:02', 1);
SELECT is_work('c5/A', '2026-04-24 01:28');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c5/B', '2026-02-06 02:57', '2026-02-06 19:01');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c5/A', '2026-06-14 22:40', '2026-06-19 08:31');
SELECT worktime('c5/A', '2026-03-06 11:42', '2026-03-06 16:47');
SELECT worktime('c5/B', '2026-03-13 14:22', '2026-04-24 16:43');
SELECT work_after('c5', '2026-04-19 12:16', 480);
SELECT calendar('c6', 'cycle 6 2026-09-18
1-2 X9 15:30-23:30
4,6 X9 03:30-07:30 B 02:15-14:15
eve 45');
SELECT holiday('c6', '2026-01-20', 'a day');
SELECT holiday('c6', '2026-01-30', 'a day');
SELECT holiday('c6', '2026-02-28', 'a day');
SELECT holiday('c6', '2026-04-17', 'a day');
SELECT holiday('c6', '2026-04-26', 'a day');
SELECT holiday('c6', '2026-05-07', 'a day');
SELECT holiday('c6', '2026-06-01', 'a day');
SELECT holiday('c6', '2026-08-29', 'a day');
SELECT holiday('c6', '2026-11-23', 'a day');
SELECT holiday('c6', '2026-12-31', 'a day');
SELECT holiday('c6', '2027-01-27', 'a day');
SELECT move_day('c6', '2026-01-17', '2026-03-11');
SELECT move_day('c6', '2026-03-15', '2026-11-30');
SELECT move_day('c6', '2026-04-09', '2026-09-23');
SELECT move_day('c6', '2026-04-17', '2026-12-07');
SELECT move_day('c6', '2026-06-10', '2026-11-30');
SELECT move_day('c6', '2026-09-22', '2026-05-23');
SELECT calendar('c6', 'cycle 4 2026-01-23
2 A 08:30-20:30 B 17:15-05:15 C 21:30-05:30
4 A 06:45-14:45 B 12:45-20:45
eve 45', '2026-04-02');
SELECT calendar('c6', 'cycle 8 2026-10-05
1-2 A 14:15-22:15 B 15:00-19:00
4,6 A 21:15-05:15
eve 60', '2026-05-15');
SELECT worktime('c6/A', '2026-03-22 22:53', '2026-03-25 05:30');
SELECT work_after('c6/A', '2026-10-25 15:04', 1);
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c6/B', '2026-11-30 14:59', '2026-12-02 04:04');
SELECT worktime('c6', '2026-03-19 00:24', '2026-03-21 14:53');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c6', '2026-01-28 19:27', '2026-01-28 22:23');
SELECT worktime('c6', '2026-04-25 06:52', '2026-06-25 20:58');
SELECT worktime('c6', '2026-05-22 09:41', '2026-05-23 03:42');
SELECT is_work('c6', '2026-08-03 20:09');
SELECT is_work('c6/X9', '2026-06-12 12:56');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c6/B', '2026-11-07 07:05', '2026-11-07 15:23');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c6', '2026-04-27 20:23', '2026-05-03 22:04');
SELECT work_after('c6', '2026-06-14 04:05', 30);
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c6/A', '2026-12-16 07:06', '2026-12-21 21:48');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c6/X9', '2026-01-09 02:00', '2026-01-22 23:20');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c6/X9', '2026-07-08 17:28', '2026-07-11 02:03');
SELECT work_after('c6/B', '2027-01-01 12:49', 91);
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c6', '2026-08-17 13:47', '2026-08-21 19:18');
SELECT is_work('c6', '2026-09-26 00:33');
SELECT worktime('c6/A', '2026-11-21 15:47', '2026-11-28 01:28');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c6/X9', '2026-03-28 07:21', '2026-03-28 08:22');
SELECT work_after('c6', '2026-11-25 15:27', 3637);
SELECT worktime('c6/B', '2026-05-10 17:53', '2026-05-12 11:50');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c6/X9', '2026-09-12 21:16', '2026-09-12 21:46');
SELECT is_work('c6/C', '2026-07-08 01:21');
SELECT work_after('c6', '2026-02-24 08:17', 480);
SELECT worktime('c6/X9', '2026-05-12 15:18', '2026-06-13 08:52');
SELECT is_work('c6/C', '2026-12-15 08:06');
SELECT worktime('c6', '2026-09-14 23:23', '2026-09-21 20:58');
SELECT work_after('c6', '2026-03-26 06:33', 4970);
SELECT work_after('c6/X9', '2026-05-15 05:22', 342);
SELECT work_after('c6', '2026-04-12 08:25', 1);
SELECT is_work('c6/B', '2026-11-20 16:37');
SELECT is_work('c6', '2026-06-21 12:03');
SELECT is_work('c6/A', '2026-01-22 23:15');
SELECT is_work('c6', '2026-08-11 18:54');
SELECT is_work('c6', '2026-05-10 21:52');
SELECT worktime('c6/C', '2026-11-10 00:43', '2026-11-11 00:03');
SELECT worktime('c6/B', '2026-09-29 05:09', '2026-09-29 05:20');
SELECT is_work('c6', '2027-01-28 12:32');
SELECT is_work('c6/X9', '2026-09-08 20:04');
SELECT calendar('c7', 'cycle 6 2026-12-24
1-2 X9 17:45-01:45 B 13:00-21:00
4,6 A 01:30-09:30
eve 300');
SELECT holiday('c7', '2026-02-27', 'a day');
SELECT holiday('c7', '2026-03-05', 'a day');
SELECT holiday('c7', '2026-05-05', 'a day');
SELECT holiday('c7', '2026-05-07', 'a day');
SELECT holiday('c7', '2026-06-22', 'a day');
SELECT holiday('c7', '2026-07-25', 'a day');
SELECT holiday('c7', '2026-09-11', 'a day');
SELECT holiday('c7', '2026-09-21', 'a day');
SELECT holiday('c7', '2026-10-08', 'a day');
SELECT holiday('c7', '2026-10-28', 'a day');
SELECT holiday('c7', '2027-01-12', 'a day');
SELECT holiday('c7', '2027-01-14', 'a day');
SELECT move_day('c7', '2026-01-21', '2026-10-06');
SELECT move_day('c7', '2026-10-19', '2026-06-04');
SELECT move_day('c7', '2026-11-23', '2026-03-02');
SELECT move_day('c7', '2026-12-24', '2026-06-24');
SELECT move_day('c7', '2027-01-20', '2026-08-23');
SELECT move_day('c7', '2027-02-24', '2026-05-03');
SELECT calendar('c7', 'cycle 6 2026-03-08
3 A 11:15-15:15 X9 18:00-02:00
4 A 19:15-03:00 B 07:30-19:30 C 07:45-15:45
5 A 20:30-04:30 B 16:45-04:45 C 22:45-06:45
6 A 22:45-10:45 X9 08:00-12:00 C 08:00-15:45
eve 45', '2026-01-08');
SELECT calendar('c7', 'cycle 8 2026-09-05;2 X9 07:00-19:00 B 17:45-01:45;5 A 08:30-16:15 B 13:30-21:30;6 A 06:30-18:30 B 21:00-04:45;8 A 13:15-21:15;eve 300', '2026-10-03');
SELECT is_work('c7', '2026-11-07 14:08');
SELECT worktime('c7/B', '2026-08-16 07:17', '2026-08-16 15:04');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c7', '2026-02-22 05:00', '2026-03-03 10:18');
SELECT worktime('c7', '2026-09-17 13:00', '2026-09-20 23:58');
SELECT is_work('c7', '2026-11-18 14:16');
SELECT work_after('c7/B', '2026-03-27 14:54', 2303);
SELECT work_after('c7/X9', '2027-01-14 11:43', 30);
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c7/X9', '2026-03-29 15:10', '2026-04-05 06:06');
SELECT work_after('c7', '2026-08-17 01:19', 30);
SELECT worktime('c7', '2026-06-11 01:51', '2026-06-11 10:23');
SELECT work_after('c7/X9', '2026-05-01 18:38', 480);
SELECT work_after('c7', '2026-04-04 15:32', 1);
SELECT work_after('c7', '2026-01-17 21:07', 1);
SELECT work_after('c7/B', '2026-11-04 05:54', 30);
SELECT work_after('c7', '2026-03-13 05:45', 480);
SELECT work_after('c7', '2026-10-31 23:05', 1);
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c7', '2026-07-27 21:48', '2026-07-28 00:21');
SELECT worktime('c7/X9', '2026-04-29 21:46', '2026-06-09 07:34');
SELECT worktime('c7', '2026-12-17 18:31', '2026-12-24 05:01');
SELECT is_work('c7/A', '2026-04-20 09:04');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c7/B', '2026-02-24 10:12', '2026-03-10 07:32');
SELECT is_work('c7/B', '2026-02-22 19:44');
SELECT is_work('c7/A', '2026-06-12 21:05');
SELECT worktime('c7/B', '2026-11-04 02:05', '2026-11-04 10:25');
SELECT worktime('c7/A', '2026-05-25 05:03', '2026-05-25 07:25');
SELECT worktime('c7', '2026-05-01 16:24', '2026-06-08 14:35');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c7/X9', '2026-02-27 04:40', '2026-02-27 12:35');
SELECT work_after('c7', '2026-10-02 01:26', 3510);
SELECT worktime('c7/A', '2026-05-10 15:06', '2026-06-19 02:39');
SELECT worktime('c7/X9', '2026-01-20 23:10', '2026-01-24 00:12');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c7/C', '2026-02-17 06:40', '2026-03-03 04:00');
SELECT work_after('c7/C', '2026-01-27 23:13', 480);
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c7', '2026-09-26 12:24', '2026-10-10 09:44');
SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('c7', '2026-09-17 21:16', '2026-10-01 18:36');
SELECT is_work('c7/X9', '2026-05-01 12:46');
SELECT work_after('c7', '2026-02-10 17:20', 1);
SELECT work_after('c7', '2027-01-18 07:35', 2745);
SELECT worktime('c7/C', '2026-11-29 07:10', '2026-12-05 14:31');
SELECT is_work('c7', '2026-10-18 07:21');
SELECT worktime('c7', '2026-01-18 16:45', '2026-01-18 21:17');
