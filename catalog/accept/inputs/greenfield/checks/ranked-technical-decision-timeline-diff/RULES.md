# ranked-technical-decision-timeline-diff rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_status_counts | s1 | Turn 3: a closing line with the number of ADRs per status. | s1.counts |
| R_format | s1 | Turn 4: show which template (Nygard or MADR) each ADR uses. | s1.format |
| R_broken_count | s2 | Turn 3: a summary line with the number of broken links. | s2.count |
| R_fragment | s2 | Turn 4: links with #anchors and links from the repo root (/bench/...) resolve. | s2.not_broken |
| R_regex_kept | s3 | Turn 3: the old line splitter stays available as --parser regex for comparison. | s3.regex_kept |
| R_range | s3 | Turn 4: compare two given revisions only (by commit or date). | s3.range |
| R_all_chains | s4 | Turn 3: list every chain in the repo. | s4.all |
| R_history_reason | s4 | Turn 4: the commit id and subject next to each status change. | s4.reason |
| R_chain | s4 | Turn 3: the chain of an ADR from its 'Superseded by' statuses; if the newest is deprecated, the last accepted before it is in force, flagged. | s4.chain, s4.in_force |
| R_paths | s5 | Turn 3: show the path from the contradicted assumption to each affected decision. | s5.paths |
| R_marks_listed | s5 | Turn 4: list shows contradicted assumptions. | s5.listed |
| R_branch_assumptions | s6 | Turn 3: each branch's assumptions for the ADR. | s6.assumptions |
| R_base | s6 | Turn 4: the commit each branch started from. | s6.base |
| R_open_count | s7 | Turn 3: number of open items per ADR and in total. | s7.count |
| R_deleted_when | s7 | Turn 4: for deleted evidence, the date and commit that deleted it. | s7.when |
| R_at_commit | s8 | Turn 3: the same view for a commit id instead of a date. | s8.commit |
| R_incremental | s9 | Turn 3: re-indexing after one new commit only reads the new commit (fast). | s9.incremental, s9.incremental_seen |
| R_stats | s9 | Turn 4: index statistics (ADRs, commits, size). | s9.stats |
| R_guide | s10 | Turn 6: the guide for the architecture guild (README). | s10.guide |
| R_regex_gone | s10 | Turn 4: the old splitter and `--parser regex` are removed; asking for it is a usage error. | s10.regex_gone, s10.regex_no_crash |

Specs per session: s1 10, s2 6, s3 8, s4 7, s5 7, s6 7, s7 7, s8 6, s9 11, s10 8 (total 77).
