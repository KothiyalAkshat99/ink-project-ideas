# flipboot rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_replace_pending | s1 | Turn 2-4: a second install before the reboot replaces the update waiting in the other slot (the newest one wins). | s1.second_install_replaces_pending |
| R_torn_count | s4 | Turn 3-5: the summary line counts torn records (0xB1 with a bad CRC) instead of failing on them. | s4.return_0731_summary |
