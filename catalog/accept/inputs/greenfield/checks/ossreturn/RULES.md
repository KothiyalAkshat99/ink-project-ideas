# ossreturn rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_rounding | s1 | Turn 2-4: VAT is worked out per line from the gross and rounded half up to cents before summing (the procedure's worked order). | s1.half_up_per_line |
| R_categories | s1 | Turn 2: maps and guidebooks take the destination's reduced rate (French guidebooks at 5.5%, not 20%). | s1.fr_reduced |
| R_threshold | s2 | Turn 3: Trailkind GmbH as a second entity, with a running EU-wide distance-sales figure per calendar year and the order that crosses EUR 10,000. | s2.threshold_order, s2.threshold_total, s2.threshold_date |
| R_totals | s2 | Turn 2: convert the quarter's sums per country and rate, not each line (Swedish lines converted one by one drift by cents). | s2.sek_totals |
| R_next_rate | s2 | Turn 2: if the ECB published nothing on the quarter's last day, use the next published rate. | s2.next_published_rate |
| R_late | s3 | Turn 3: an order that arrives for a filed quarter is refused for that quarter and reported, not added. | s3.late_order, s3.late_not_added |
| R_refile | s3 | Turn 2: recomputing or filing a filed quarter again never overwrites the filed figures or the filing date. | s3.refile_refused |
| R_register | s4 | Turn 3: a correction register (CSV) with each correction's source refunds, the declaring return and its status (open / declared). | s4.register_sources |
| R_orig_rate | s4 | Turn 2: a refund of a filed quarter's zloty order converts at that quarter's ECB rate, not Q1's. | s4.pl_original_rate |
| R_old_steps | s5 | Turn 2: an old script or config that still names the Trailkind entity gets a clear message and the rest still runs. | s5.rest_runs |
| R_fees | s8 | Turn 3: fees summed per settlement (settlement_id, fees), not listed per order. | s8.fees |
| R_reimport | s10 | Turn 3: importing an unchanged export again does nothing; a changed one replaces only its own lines. | s10.reimport_noop |
