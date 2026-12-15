# passplan rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_wib | s1 | Turn 1: all times shown to the team in WIB (UTC+7). | s1.wib_not_utc |
| R_doppler | s1 | Turn 3: a Doppler table for a chosen pass, 435 MHz downlink, offsets in Hz. | s1.doppler_aos, s1.doppler_los |
| R_staffing | s2 | Turn 2: nobody is on duty during Friday prayers and on campus holidays; a pass touching those times is UNSTAFFED. | s2.friday_prayers |
| R_logbook | s2 | Turn 4: the plan is saved in a file and exported as the logbook CSV. | s2.plan |
| R_first_contact | s3 | Turn 2: the first-contact passes from the archived December 2024 TLEs, epoch day 366 included. | s3.leap_day_366, s3.leap_day_366_eve |
| R_stats | s4 | Turn 3: --stats prints one line exactly 'stats: sgp4_calls=N'. | s4.stats_line |
| R_script | s5 | Turn 4: --script runs an editing session with no terminal (uplink commands included) and --dump writes the final screen as plain text. | s5.scripted_edits, s5.dump_shows_assignment, s5.dump_shows_status |
| R_templates | s6 | Turn 2: :template NAME adds a template's commands in order as one step, refused as a whole over 6 commands. | s6.undo_sequence |
| R_depth | s6 | Turn 4: the status line shows how many steps can be undone. | s6.undo_depth |
| R_conflicts | s8 | Turn 2: the merge lists every conflict with both values, notes and command orders included. | s8.note_conflict, s8.order_conflict |
| R_budget | s10 | Turn 3: the fortnight for both stations fits in 750,000 SGP4 calls. | s10.sgp4_calls |

Specs per session: s1 7, s2 6, s3 7, s4 11, s5 5, s6 4, s7 4, s8 5, s9 3, s10 5 (total 57).
