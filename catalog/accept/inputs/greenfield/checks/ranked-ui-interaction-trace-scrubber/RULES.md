# ranked-ui-interaction-trace-scrubber rule ids used by the check specs

Hand-written from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_unfinished | s1 | Turn 4 (add): a B with no matching E (recording stopped mid-scope) is listed as unfinished, not dropped. | s1.unfinished |
| R_no_input | s2 | Turn 4 (add): an a11y event before the trace started or more than 1 s after the latest input belongs to no input and is shown as such. | s2.no_input |
| R_offscreen | s3 | Turn 4 (add): the viewer must also run without a display: QT_QPA_PLATFORM=offscreen and a --screenshot option. | s3.screenshot |
| R_dump_model | s3 | Turn 5 (add): the viewer can dump what the panel shows (frame, state, slices) as JSON next to the screenshot. | s3.frame3_panel, s3.frame3_starts_only, s3.frame2_dropped |
| R_dropped_frames | s4 | Turn 4 (add): the slow interaction also says how many frames were dropped while it ran. | s4.dropped_frames |
| R_none_slow | s4 | Turn 5 (T): on a recording where nothing is over 50 ms it says so plainly instead of naming the worst. | s4.none_slow |
| R_pair_by_key | s5 | Turn 2 (X): the 4.13 recording starts with a click, so keys are paired by the nth typed character, not by seq; per-key latencies on both builds. | s5.pair_by_key |
| R_noise | s5 | Turn 4 (T): two recordings of the same build must not report a moved stage. | s5.rerun_no_move |
| R_truncated | s6 | Turn 4 (add): a recording cut off by a crash is read up to the last complete event and said to be truncated. | s6.crash_file |
| R_name_in_event | s7 | Turn 3 (B): the old "Opened record: <name>" debug instant carries the patient name in the event name; cut it to "Opened record: [redacted]". | s7.name_in_event_name |
| R_whole_pairs | s8 | Turn 2 (B): a B/E (or async b/e) pair that overlaps the cut is kept whole, both halves, so Perfetto does not show "did not end". | s8.pairs_whole |
| R_full_capture | s9 | Turn 2: the 90-minute capture is summarised in seconds. | s9.full_capture_fast |
| R_same_output | s9 | Turn 4 (M): the summary comes out byte-identical run after run (no map order, no thread timing). | s9.same_output |
| R_one_writer | s10 | Turn 2 (refactor): put all writing of traces in one place; every export (redact, reduce, case) goes through the same writer, which always redacts. | s10.case_redacted, s10.reduce_redacts_too |
| R_readme | s10 | Turn 5 (add): a README for QA: how to open the case in Perfetto and what the summary says. | s10.readme |

Specs per session: s1 6, s2 4, s3 6, s4 6, s5 5, s6 4, s7 5, s8 4, s9 5, s10 7
