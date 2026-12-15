# flipboot rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_replace_pending | s1 | Turn 4: a second install before the reboot replaces the update waiting in the other slot (the newest one wins). | s1.second_install_replaces_pending |
| R_fbimg | s1 | Turn 7: `fbimg verify IMAGE --board B2` checks an image against docs/IMAGE-V1.md and prints the code docs/ERRORS.md gives, in its order (signatures not checked yet). | s1.verify_codes |
| R_sim_stats | s1 | Turn 8: `--stats` on the simulator prints `write_steps=N flash_reads=M hash_bytes=K` at the end of the run, as docs/SIM.md says. | s1.stats_counts_write_steps |
| R_rollback | s1 | Turn 3: an image booted three times without confirming is rolled back on the next boot, as rule 5 of docs/BOOTPOLICY.md says. | s1.rollback_after_three_trial_boots, s1.ping_pong_between_slots |
| R_image_checks | s1 | Turn 5: an install checks the image as docs/ERRORS.md says, in its order, prints the code, and a refused image changes nothing (signatures not checked yet). | s1.refused_images_change_nothing |
| R_sms | s2 | Turn 5: a `sms NUMBER` script step stores the number, and on a rollback the trace shows `SMS NUMBER ROLLBACK VERSION`. | s2.sms_on_rollback, s2.rollback_with_sms_number |
| R_torn_count | s4 | Turn 3-5: the summary line counts torn records (0xB1 with a bad CRC) instead of failing on them. | s4.return_0731_summary |
