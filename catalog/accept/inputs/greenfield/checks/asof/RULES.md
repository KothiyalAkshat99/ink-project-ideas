# asof rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_sum_7d | s1 | Turn 3: the amount the customer spent in the last 7 days, sum_amount_7d, for the same points. | s1.sum_amount_7d |
| R_merchants_30d | s1 | Turn 4: how many different card merchants in the last 30 days, n_merchants_30d, next to the other two. | s1.n_merchants_30d |
| R_snapshots | s2 | Turn 4: daily snapshot files that the training build reads when present (live until s8). | s2.snapshot |
| R_prior_labels | s2 | Turn 3: prior_labels, the reports on the customer's own transactions known by then, in the training set and for points files. | s2.train_rows |
| R_train_log | s3 | Turn 3: training sets are cut from the raw log as well, by the same as-known rules. | s3.train_counts, s3.train_rows |
| R_new_payee | s4 | Turn 2: new_payee for points that carry the Pix key of the transfer being decided. | s4.new_payee |

Specs per session: s1 5, s2 4, s3 7, s4 4, s5 4, s6 4, s7 6, s8 4, s9 10, s10 5 (total 53).
