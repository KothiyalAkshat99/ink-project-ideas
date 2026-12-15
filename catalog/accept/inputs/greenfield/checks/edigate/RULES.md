# edigate rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_una | s1 | Turn 2: files with their own UNA service string or a newline after each segment read the same. | s1.una_ok, s1.newline_ok |
| R_elements | s2 | Turn 4: after the element checks (mandatory, length, numeric), the coded elements on her list are checked against the directory's code lists; findings name element and value. | s2.bad_named, s2.codes |
| R_min_per_message | s3 | Turn 2: 'at least one RFF BM' counts per message, not per status block. | s3.no_false_min |
| R_impact | s7 | Turn 2: the stored messages that would newly fail or stop failing under the new guide version are listed. | s7.impact |
| R_charset | s9 | Turn 3: characters are checked against each interchange's syntax level. | s9.unoa_lowercase |

Specs per session: s1 5, s2 4, s3 3, s4 3, s5 5, s6 4, s7 3, s8 3, s9 4, s10 3 (total 37).
