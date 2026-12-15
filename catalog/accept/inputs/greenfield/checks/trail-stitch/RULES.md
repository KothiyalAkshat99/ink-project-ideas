# trail-stitch rule ids used by the check specs

Made from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_source_at_instant | s1 | Turn 3: for any instant she asks which device gave the fix: watch, phone, or both where both logged it | s1.source_1001_watch, s1.source_1002_both, s1.source_1003_phone |
| R_disagreement_choice | s1 | Turn 4: where the devices disagree at one instant the tool shows both positions and uses the one she picks, whatever order the files come in; inputs stay untouched | s1.disagree_visible, s1.disagree_prefer_watch, s1.disagree_prefer_phone, s1.reverse_order_same_walk |
| R_distances | s1 | Turn 5: a distance line per device and for the joined walk | s1.hohgant_watch_distance |
| R_undo_one_edit | s2 | Turn 5: she can mark a split by hand and undo just the last split mark she made; the real gaps and her earlier source choice stay | s2.split_then_undo, s2.split_counts |
| R_missing_ele | s3 | a fix without height stays without height in the export; only real 0 m is written as 0 | s3.ele_missing_stays_missing, s3.lakeshore_zero_heights |
| R_join_note | s3 | Turn 4: a short note next to the export lists the conflicts, the source she chose and the number of gaps | s3.note_names_choice, s3.note_gap_count |
| R_gap_dashed | s4 | Turn 5: on the map a gap is drawn dashed (or otherwise apart), never as a walked line | s4.lauter_gaps_dashed |
| R_map_view | s4 | Turn 4: a first map view of the walk as an SVG (one path per segment, the junction marked by name) with a JSON file describing the view (bbox in degrees, projection, segments with fix counts, markers) | s4.svg_structure, s4.svg_junction_marker, s4.state_bbox |
| R_content_detect | s5 | a file is read by what is inside, not by its extension (the mailed .txt copy of the CSV) | s5.mailed_copy_reads |
| R_geojson | s5 | Turn 2: the phone app's GeoJSON (times in coordTimes) reads as the same fixes as its GPX. | s5.geojson_points, s5.geojson_positions |
| R_heart_rate | s5 | Turn 4: heart rate from the watch file's vendor extension is kept as a column of the timeline. | s5.watch_hr, s5.watch_hr_value |
| R_unknown_fields | s5 | Turn 5: fields the tool does not understand are reported by name for every file. | s5.csv_unknown_fields, s5.geojson_unknown |
| R_wpt_export | s6 | the waypoints go out with the exported GPX and appear on the map views | s6.export_waypoints, s6.view_shows_stops |
| R_redo | s7 | Turn 4: undo and redo step through the edit log one edit at a time and redo restores exactly the same walk | s7.redo_same_walk, s7.undo_only_last_drop, s7.undo_all_restores, s7.cleaned_timeline |
| R_pause | s7 | Turn 2: a pause is collapsed to one fix as an edit in the log. | s7.cleaned_distance, s7.cleanup_stable |
| R_clock_offset | s8 | Turn 3: the tool suggests a clock offset for the wrong device and she can apply it (and undo it) as an edit | s8.offset_suggested, s8.shift_applied, s8.shift_undo_brings_conflict |
| R_day_png | s9 | Turn 4: a PNG overview per local day next to the SVG views | s9.day_png |
| R_archive_log | s10 | Turn 3: the archive also holds the edit log as text and the SVG map. | s10.listing_complete, s10.log_lists_edit |
