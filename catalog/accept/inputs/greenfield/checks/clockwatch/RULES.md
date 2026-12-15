# clockwatch rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_gaps | s1 | Turn 4: check also lists the gaps per host (no sample for more than 64 s, start and end) and the number of samples. | s1.md02_gap |
| R_status | s2 | Turn 3: `clockwatch status` lists every host with its last sample, samples recorded and state. | s2.status_hosts |
| R_mute | s5 | Turn 4: `mute <host> --until <time>` keeps a host's alerts quiet; unacknowledged alerts escalate after 15 minutes. | s5.mute |
| R_ack | s5 | Turn 3: `ack <id> --reason` records who acknowledged an alert and why; the history shows it. | s5.ack |
| R_dated_class | s6 | Turn 2: class changes are dated (registry/class_changes.csv); each sample is judged by the class in force at its time. | s6.bo01_dated |
| R_windows | s7 | Turn 3: intervals and gaps inside a maintenance window carry its change number (maintenance/windows.csv). | s7.gw07_annotated, s7.gw08_gap |
| R_inbox | s9 | Turn 2: each alert is appended to the router's inbox as a JSON line in the note's format. | s9.router_inbox |
| R_old_config | s9 | Turn 4: configs that still set escalation or mutes load with a warning that names them. | s9.old_config |
| R_export | s10 | Turn 4: an export of a host's evidence carries the hashes; `verify` on an edited export fails and names the record. | s10.tamper |

Specs per session: s1 6, s2 4, s3 4, s4 4, s5 6, s6 4, s7 4, s8 6, s9 4, s10 4 (total 46).
