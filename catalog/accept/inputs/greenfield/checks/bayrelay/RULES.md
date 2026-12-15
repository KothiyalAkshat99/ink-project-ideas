# bayrelay rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_offsets | s1 | Turn 3: the decoder names every problem (bad CRC, garbage, cut-off frame) with its byte offset and carries on. | s1.decode_offsets |
| R_queue | s1 | Turn 5: the queue listing shows what the relay stored for a machine, in sale order and each ticket once, after the capture is sent to it. | s1.stored_once_in_order, s1.cut_frame_not_stored |
| R_gaps | s2 | Turn 3: a gap report per machine (missing sequence ranges). | s2.gap_report, s2.gap_report_clean |
| R_flat_rtc | s2 | Turn 4: tickets from machines that booted with a flat RTC battery (clock before 2020) get the relay's time, using the offset from that boot's first HELLO; a relay option fixes the relay clock so the bench run repeats. | s2.flat_rtc_corrected |
| R_stats | s3 | Last turn: --stats counters (frames in, tickets stored, repeats, rejected over quota, bytes written and read, fsyncs). | — |
| R_alert | s4 | Turn 3: an SMS alert file in the spool folder when a machine hits its daily limit (once per machine per business day). | s4.alert_spooled |
| R_import | s5 | Turn 3: import a raw frame dump (the depot laptop's capture) into the queue, skipping what is already stored. | s5.import_laptop, s5.import_order_447 |
| R_record | s6 | Last turn: --record writes every machine session to a transcript file (same C/S hex format). | — |
| R_sha | s6 | Turn 3: a .sha256 file next to every batch (sha256sum format). | s6.sha_files |
| R_once | s6 | Turn 4: draining again without new tickets makes no new batch; a batch file is never rewritten. | s6.second_drain_empty |
| R_status_flags | s7 | Turn 4: status lists machines with a flat RTC and machines with sequence gaps. | s7.status_flags |
| R_status | s7 | Turn 3: a status for the night, per SACCO the undrained tickets and the oldest one, machines seen per hour, quota state. | s7.status_totals |
| R_flat_list | s10 | Turn 3: a list of machines that sent flat-battery times since August, with their ticket counts. | s10.flat_list |

Specs per session: s1 7, s2 6, s3 5, s4 5, s5 7, s6 7, s7 5, s8 5, s9 5, s10 6 (total 58).
