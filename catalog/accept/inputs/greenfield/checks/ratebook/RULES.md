# ratebook rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_minimum | s1 | Turn 3: the class-group minimum premium applies to the policy premium. | s1.q0413_minimum |
| R_whole_file | s1 | Turn 7: rate a whole file of quotes or policies in one run; a row that cannot be rated (an unknown class code, say) is named and the rest is still rated. | s1.bad_rows |
| R_partial_version | s2 | Turn 1: a version folder holding only some tables leaves the others in force. | s2.partial_version |
| R_buckets | s3 | Turn 3: the distribution of premium change in bands. | s3.unchanged_band |
| R_transition | s4 | Turn 3: the second renewal is capped against the first capped premium. | s4.transition_2027 |
| R_round_trip | s7 | Turn 1: the import's round-trip check compares every imported value with the export. | s7.round_trip |
| R_warning | s8 | Turn 1: table files that still use the agency factor get a migration warning. | s8.tier_table_warned |
| R_export | s10 | Turn 3: the filing export lists every changed table row and nothing else. | s10.export_rows |

Specs per session: s1 5, s2 4, s3 5, s4 3, s5 4, s6 4, s7 4, s8 4, s9 4, s10 3 (total 40).
