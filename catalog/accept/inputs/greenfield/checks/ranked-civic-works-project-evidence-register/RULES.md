# ranked-civic-works-project-evidence-register rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_sections | s1 | Turn 3: subtotals per section of the bid for her monthly summary. | s1.sections |
| R_json | s1 | Turn 5: the item list also as JSON for her scripts, agreeing with the table to the cent. | s1.all_items_json |
| R_no_work | s2 | Turn 4: rain days with no lines are listed as no-work days. | s2.no_work_days |
| R_bad_cell | s2 | Turn 6: a report with a bad quantity cell is refused alone with file and row; the rest imports. | s2.bad_cell |
| R_due | s3 | amount due against what was actually paid | s3.paid_as_paid |
| R_item_view | s4 | an item view listing the reports behind an item | s4.item_view |
| R_history | s5 | contract amount history by change order | s5.history |
| R_frozen | s6 | a paid estimate never changes | s6.frozen_after_paid |
| R_statement | s7 | per-subcontractor statement for a month | s7.statement |
| R_reason | s8 | a decision records who, when and why | s8.decision_record |
| R_bg_import | s9 | the window imports in the background with progress | s9.window_import |
| R_overrun | s10 | Turn 4: an over/underrun table per item for the close-out letter. | s10.overrun_table |
| R_old_import | s10 | Turn 3: the old per-file import command is removed and tells scripts to use the folder import. | s10.old_import_removed |

Specs per session: s1 7, s2 7, s3 7, s4 5, s5 8, s6 6, s7 5, s8 6, s9 5, s10 5 (total 61).
