# ossreturn rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_threshold | s2 | Turn 1-3: a running EU-wide distance-sales figure for Trailkind per calendar year and the order that crosses EUR 10,000. | s2.threshold |
| R_late | s3 | Turn 2-4: an order that arrives for a filed quarter is refused for that quarter and reported, not added. | s3.late_order |
