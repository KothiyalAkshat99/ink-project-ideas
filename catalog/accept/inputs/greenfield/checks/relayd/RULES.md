# relayd rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_rejects | s1 | Turn 2-4: a frame with an invalid class or a length that does not match its version is rejected and counted; a frame cut off at the end is discarded; the rest of the stream ingests. | s1.rejects |
| R_simulator | s1 | Turn 5: records are forwarded in batches with an ack window, and a virtual-time simulator runs that forwarding over a link trace and reports per class what went in, what was delivered and the worst latency. | s1.all_delivered |
| R_bad_conf | s2 | Turn 2-4: a site file with an invalid value is refused naming the file, line and key; the running config stays as it was. | s2.bad_conf_refused |
| R_reload | s2 | Turn 3: an edited site file is picked up on a reload (signal or relayctl reload) without restarting the daemon. | s2.hot_reload |
| R_alarm_first | s3 | Turn 2-4: alarms go first and are never held back by the budget (their bytes still count). | s3.alarms |
| R_burst | s3 | Turn 5: a burst catch-up option in the site file: after an outage of ten minutes or more, ignore the budget for up to two hours to flush the backlog. | s3.burst |
| R_oldest | s5 | Turn 2-4: status shows the oldest unsent record's time per class. | s5.status_oldest |
| R_deadband | s6 | Turn 2-4: valve intervals whose mean moved less than 2.0 from the last one sent are skipped; power tags are never downsampled. | s6.power_not_downsampled |
| R_burst_warning | s7 | Turn 2: a site file or option still asking for burst catch-up gets a warning naming it; the budget holds. | s7.warning |
| R_fleet_limits | s9 | Turn 2: the fleet run finishes in minutes and in bounded memory. | s9.fleet |
| R_dups | s10 | Turn 2-4: a v2 record re-sent with a sequence already held is dropped and counted as a duplicate. | s10.duplicates |
