# hivecell rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_frames | s1 | Turn 2: each wake becomes a record and goes out as a version-1 frame, printed as BOOT and TX lines. | s1.frames_exact |
| R_gateway | s1 | Turn 3: at the end of the run the sim prints the records the gateway received (GW lines). | s1.gateway_records, s1.frost_negative |
| R_energy | s2 | Turn 5: --energy in the sim prints the energy of every wake and the total, from docs/energy_model.txt (they want the numbers before the battery work). | (none) |
| R_returned | s2 | Turn 2: the sim boots from a returned logger's flash image (--flash-in) and sends the records it never got out, once. | s2.returned_logger |
| R_alerts | s2 | Turn 4: a weight loss of the alert threshold or more sends at once with the alert flag (docs/alerts.txt). | s2.swarm_alert |
| R_brownout | s4 | Turn 5: --brownout-at <kind>:<k> in the sim, as in docs/brownout_testing.txt (they want it before the Takapau loggers come back). | (none) |
| R_csv | s7 | Turn 3: the gateway CSV export of docs/gateway_csv.txt; records from before the sensor have an empty humidity. | s7.gateway_csv |

Specs per session: s1 6, s2 4, s3 4, s4 2, s5 8, s6 3, s7 4, s8 3, s9 4, s10 4 (total 42).
