# ranked-grant-restriction-cost-planner rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_gl_totals | s1 | Turn 3: totals per GL account for the quarter. | s1.gl_totals |
| R_excel_tie | s1 | Turn 4: import the old Excel allocation export and show where it does not tie to the opening balances. | s1.excel |
| R_clause_text | s2 | Turn 3: a refusal quotes the clause text, not only its number. | s2.clause_text |
| R_audit | s2 | Turn 4: an audit list of every allocation and refusal so far. | s2.audit |
| R_period_preview | s3 | Turn 3: before allocating, list the rows of a tracking option dated after an award's end. | s3.preview |
| R_three_way | s4 | Turn 3: three-way splits with one share left on core funds. | s4.three_way, s4.three_way_mal |
| R_split_detail | s4 | Turn 4: show each share's exact product before rounding and which share got the leftover cent. | s4.detail |
| R_refusal_summary | s5 | Turn 4: after a plan run, a count of allocations, drafts and refusals with the refusals listed. | s5.refusals |
| R_draft_list | s5 | Turn 5: the list of drafts waiting for the finance director. | s5.drafts |
| R_approve | s5 | Turn 3: approve --file plans/approvals_2026-10-09.csv turns the signed drafts approved; the balances CSV gains approved and draft columns. | s5.after_approval, s5.wash_threshold, s5.wash_idc, s5.tb_idc |
| R_whatif_idc | s6 | Turn 3: the what-if also shows the indirect that would go with the excluded costs. | s6.idc |
| R_audit_link | s7 | Turn 3: the audit shows the correction next to the original with a link between them. | s7.link |
| R_exit_code | s8 | Turn 3: a blocked proposal exits non-zero so the programme team's script notices. | s8.exit |
| R_gl_detail | s9 | Turn 3: the GL Detail sheet lists every allocation behind the report with its journal number. | s9.gl_detail |
| R_readme | s10 | Turn 5: the run book (README) for her assistant. | s10.readme |
| R_import_removed | s10 | Turn 3: import-excel is removed now that Xero is the source; calling it gives a usage message, not a crash. | s10.removed, s10.removed_no_crash |

Specs per session: s1 8, s2 7, s3 7, s4 7, s5 9, s6 5, s7 5, s8 5, s9 7, s10 8 (total 68).
