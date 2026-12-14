# overs rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_refusal_says_why | s1 | Turn 2-4: each refused entry is reported with the reason (free hit, bowled last over, over limit, new batter not in), so he knows at the ground what was not taken. | s1.refusals_are_said |
| R_two_decimals | s2 | Turn 2-4: averages, strike rates and economy rates with two decimals, halves rounded up, a dash when there is nothing to divide by. | s2.season_two_decimals |
| R_redo_dropped | s3 | Turn 2-4: after undo, typing a new entry drops what was undone: redo then says there is nothing to redo. | s3.redo_after_new_entry |
| R_edit_parity | s3 | Turn 3-5: edit of a past ball is refused when it would move the strike, change the ball count or add/remove a wicket; he must undo back to it instead. | s3.edits |
| R_unknown_names | s4 | Turn 2-4: names the register does not know (guests, new players) are listed by the import, never silently turned into new players or dropped. | s4.guest_named |
| R_other_match_refused | s5 | Turn 2-4: books of two different matches (match id differs) are refused, not merged. | s5.other_match_refused |
| R_multiline_errors | s6 | Turn 3-5: errors in a query spread over several lines give the line and the column of the bad token. | s6.error_unterminated_line2, s6.error_unknown_column_line3 |
| R_split_over | s7 | Turn 2-4: when a bowler cannot finish an over, each bowler is charged with the balls he bowled and the over is a maiden for neither. | s7.injured_bowler |
| R_zone_query_says_gone | s8 | Turn 2-4: a query that names zone is refused with a message that zones were removed (not a generic unknown-field error). | s8.zone_query_says_removed |
| R_migration_report | s9 | Turn 2-4: migrating a version 1 book prints what changed: every `retired` that became `retired hurt`, and the zones dropped. | s9.migrate_report |
| R_retired_out_counts | s9 | Turn 3-5: retired out counts as an out in queries (averages) and as a wicket for the side, never as the bowler's. | s9.retired_out_in_queries |
| R_same_bytes | s10 | Turn 3-5: the same query over the same books gives the same bytes every time (row order, number format). | s10.same_bytes |
