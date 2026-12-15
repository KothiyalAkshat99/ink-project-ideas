# restatewatch rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_dump | s1 | Turn 3: every load writes one CSV per company into a dump folder for the analysts' notebooks. | s1.dump |
| R_history | s2 | Turn 3: `history <cik> <tag> <period end>` lists every filing that reported the figure, in filed order. | s2.adtran_lineage, s2.adtran_order |
| R_parquet | s7 | Turn 3: export can also write Parquet. | s7.export_parquet |
| R_old_config | s7 | Turn 2: a config that still sets the dump option loads with a clear warning and writes no dump. | s7.old_config |
| R_qhistory | s8 | Turn 3: a history of saved-query runs (who, what, when). | s8.history |
| R_manifest | s9 | Turn 2: a manifest of zip hashes; loading the folder again reads only new or changed zips. | s9.incremental |

Specs per session: s1 7, s2 4, s3 5, s4 4, s5 4, s6 5, s7 5, s8 4, s9 5, s10 3 (total 46).
