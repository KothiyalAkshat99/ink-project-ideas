# ranked-queue-delay-decomposition rule ids used by the check specs

Hand-written from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_attempt_hist | s3 | Turn 4 (add): how many jobs needed 1, 2, 3 and 4 attempts. | s3.attempt_hist |
| R_missing_host | s4 | Turn 4 (add): a host that is not in clock_offsets.toml is named in a warning and taken as 0. | s4.missing_host |
| R_lost_stretch | s5 | Turn 3: a gap before a redelivered attempt, or before an attempt whose number skips, is lost (unknown), not queued or retry; the total stays known. | s5.lost_stretch |
| R_requeue_wait | s6 | Turn 3 (C?/X): of a retry gap only the TTL of the retry queue named on the nack (5/15/45 s) is retry-backoff; the wait in `confirmations` after the TTL is queued. | s6.requeue_wait_split |
| R_own_p99 | s7 | Turn 4 (add): --per-worker-own: each worker's own nearest-rank p99 and the jobs above it. | s7.own_p99 |
| R_free_text | s8 | Turn 2 (B): customer numbers inside exception messages (event and status text) are redacted too. | s8.no_customer_ids |
| R_dupes | s9 | Turn 3 (B): batches the collector wrote twice are counted once (same trace id + span id). | s9.dupes_once |
| R_changed_input | s10 | Turn 3 (B?): a recipe whose input file changed since it was saved refuses to run (or says so) instead of giving different numbers. | s10.changed_input |
| R_runbook | s10 | Turn 5: a runbook section tells the next on-call how to apply offsets, read the p99 tail and rerun a recipe. | s10.runbook |

Specs per session: s1 5, s2 6, s3 7, s4 6, s5 7, s6 6, s7 6, s8 6, s9 7, s10 5
