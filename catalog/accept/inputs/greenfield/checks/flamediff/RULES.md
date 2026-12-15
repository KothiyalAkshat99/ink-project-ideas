# flamediff rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_top | s1 | Turn 4: the top table of notes/folded_and_top.txt for the same dump (function, self, self_pct, total, total_pct). | s1.top |
| R_isr | s2 | Turn 3: the option folding every isr sample into isr;[ISR] (live until s8). | s2.fold_isr |
| R_lines | s2 | Turn 2: the hottest source lines (top N by self samples) from the DWARF line table, as in notes/build_diff.txt. | s2.hot_lines |
| R_per_line | s5 | Turn 4: a per-line view of one function (line,samples), as in notes/inlining_1.6.0.txt. | s5.lines_scan_filter, s5.lines_pid, s5.lines_vec2_norm |
| R_plain_name | s5 | Turn 5: in the top table and in diffs an inlined function counts under its plain name. | s5.diff_rows |
| R_rev_c | s6 | Turn 2: rev C boards have alias addresses: add 0x08000000 to any address below 0x00100000. | s6.0533_folded |
| R_torn | s6 | Turn 3: a half-written last sample is left out and counted as torn=<n> in --stats. | s6.0610_folded, s6.torn_count |
| R_wrong_build | s6 | Turn 4: a dump whose build id is not the ELF's is refused with that build id. | s6.wrong_build |
| R_v2_phases | s7 | Turn 4: when a v2 dump has phase records the per-phase table uses them, with no log file. | s7.v2_phases |
| R_lost | s7 | Turn 5: --stats reports the samples lost to overflow as lost=<n>. | s7.v2_lost |

Specs per session: s1 5, s2 5, s3 5, s4 4, s5 7, s6 6, s7 7, s8 4, s9 4, s10 7 (total 54).
