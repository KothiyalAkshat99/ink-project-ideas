# ranked-publication-errata-dependency-map rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_matrix | s1 | which ids are in which editions, as a matrix | s1.matrix |
| R_roundtrip | s2 | the register keeps hand-written comments | s2.comment_survives |
| R_second | s3 | the 2021 bend-radius correction found the same way | s3.bend_radius |
| R_quickref | s6 | the quick reference follows the approved wording | s6.wrapped_sentence |
| R_number | s8 | the moved passage's new printed section number | s8.section_number |
| R_plain | s10 | plain AsciiDoc output only | s10.no_html |

Specs per session: s1 6, s2 6, s3 5, s4 4, s5 3, s6 4, s7 5, s8 4, s9 5, s10 5 (total 47).
