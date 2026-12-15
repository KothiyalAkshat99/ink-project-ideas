# gcodels rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_limits | s1 | Turn 2: a program that names its machine is checked against that machine's .limits file (W101-W104 of docs/diagnostics.txt). | s1.limits, s1.calls_and_tools, s1.clean_file |
| R_definition | s1 | Turn 5: go-to-definition from a P-number to the program's O line and from a #variable to the first block that writes it. | s1.definition_program, s1.definition_variable |
| R_hover | s2 | Turn 3: hover on a system variable shows its description from docs/system_vars.csv. | s2.hover |
| R_common | s2 | Turn 4: W301 of docs/diagnostics.txt when a block writes a common variable #500-#999. | s2.common_write_warning |
| R_stats | s4 | Turn 4: --stats in replay prints, for every document change, how many lines it re-parsed (for the big posts coming next). | — |
| R_cp1252 | s7 | Turn 3: a file that is not UTF-8 is read as Windows-1252, and its variables and definitions count like any other file's. | s7.survives_and_answers |

Specs per session: s1 7, s2 6, s3 3, s4 5, s5 3, s6 10, s7 4, s8 4, s9 5, s10 3 (total 50).
