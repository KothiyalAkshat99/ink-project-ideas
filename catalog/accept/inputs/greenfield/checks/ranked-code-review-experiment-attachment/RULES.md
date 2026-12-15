# ranked-code-review-experiment-attachment rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_by_text | s1 | Turn 3: pin by the text of the line instead of its number. | s1.by_text |
| R_outside_hunk | s1 | Turn 4: refuse a pin on a line the patch does not show, saying why. | s1.outside |
| R_replay | s2 | Turn 3: replay a pin from its saved manifest alone, without naming the series again. | s2.replay |
| R_reanchor_report | s3 | Turn 3: say for each pin whether it stayed, moved (old and new line) or could not be found. | s3.report |
| R_no_run_ambiguous | s4 | Turn 3: an ambiguous pin is not run; it is reported as ambiguous instead of pass or fail. | s4.no_run |
| R_run_all | s5 | Turn 3: run every pin against v3; stale pins are listed as stale, not run. | s5.run_all |
| R_history_json | s6 | Turn 3: the history as JSON with series version, commit and outcome per run. | s6.json |
| R_redaction_list | s7 | Turn 3: the bundle says what was redacted, in which file, without the value. | s7.redaction_listed |
| R_redact | s7 | Turn 2: secrets in a fixture, like the staging API token, are redacted in the bundle, and the bundle still reproduces. | s7.no_token |
| R_check_prereqs | s8 | Turn 3: a command that lists every pin's missing files without running anything. | s8.prereqs |
| R_queue_reason | s9 | Turn 3: the queue says why each pin is queued (moved, stale, ambiguous). | s9.reason |
| R_fast | s9 | Turn 4: importing and rescanning the thirty pins takes seconds, a minute at the very most. | s9.time |
| R_readme | s10 | Turn 5: README for the team. | s10.readme |

Specs per session: s1 7, s2 7, s3 6, s4 6, s5 6, s6 5, s7 6, s8 6, s9 6, s10 6 (total 61).
