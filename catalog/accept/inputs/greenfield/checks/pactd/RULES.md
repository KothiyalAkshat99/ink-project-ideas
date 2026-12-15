# pactd rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_validate | s1 | Turn 4: a record with an unknown unit or an impossible date is reported with its file and field; the rest load. | s1.validate, s1.validate_fields |
| R_business_days | s1 | Turn 3: notice periods in business days are counted as notes/notice_rules.txt says, so every contract has its deadline. | s1.deadlines, s1.business_days |
| R_parse_error | s2 | Turn 4: a malformed query is refused with a readable message pointing at the position. | s2.parse_error |
| R_not_binding | s2 | Turn 2: 'not' binds to the term right after it: 'not auto_renew and x' means (not auto_renew) and x. | s2.not_binding |
| R_fulltext | s2 | Turn 3: a `~` operator searches the clause notes (and other text fields) for a piece of text. | s2.fulltext |
| R_new_file | s3 | Turn 3-5: a contract file added while the daemon runs is picked up without a restart. | s3.new_file |
| R_future_amendment | s5 | Turn 2-4: an amendment applies from its effective date, not before. | s5.future |
| R_history | s5 | Turn 3: `history ID` shows each clause of a contract over time, with the amendment that changed it. | s5.history |
| R_tilde_gone | s7 | Turn 2: the ~ operator is refused with a message that points to grep; notes stay in the records. | s7.tilde_refused, s7.tilde_any_field |
| R_digest | s10 | Turn 3: a weekly digest file per owner with the obligations due that week. | s10.digest, s10.digest_window |
