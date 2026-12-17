# stitchwise rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_total | s1 | Turn 3: `sw total FILE` prints rows, widest and stitches as in docs/first/total.txt. | s1.total, s1.total_lace |
| R_pad | s2 | Turn 3: with a line `pad k` (or another stitch of one use and one make) in the head, a row that comes up short is filled with that stitch to its end. | s2.pad |
| R_use | s3 | Turn 4: `use NAME from FILE` takes a name out of a file of motifs, as in docs/language/LANGUAGE.md. | s3.use |
| R_office | s4 | Turn 3: patterns from the Windows computer (byte order mark, CR LF, tabs, blanks at the end, no last line end) work like any other. | s4.office_gorro, s4.office_bufanda, s4.office_guantes, s4.office_vincha, s4.office_column, s4.office_first |
| R_sizes | s5 | Turn 4: `sw sizes FILE --sizes TABLE` prints one line for each size, `S: cast on 108, 49 rows, widest 108, at the end 12`. | s5.list, s5.list_vests |
| R_where | s6 | Turn 3: below `pad is gone` one line for each row in which pad had something to do, `row 31, line 10: 6 k`, as in docs/pad/PAD.md. | s6.where_sorata, s6.where_curso, s6.where_loops, s6.where_sized |
| R_prove | s7 | Turn 3: `sw prove FILE LEAFLET` says `same` or `differs at row 7`, `differs at cast on`, `differs at bind off`, exit code 1, as in docs/leaflet/LEAFLET.md. | s7.prove_ok, s7.prove_row, s7.prove_cast, s7.prove_count, s7.prove_off |
| R_prove_short | s8 | Turn 3: `sw prove` understands the two joined lines as well. | s8.prove_ok, s8.prove_wrong |
| R_changes | s9 | Turn 3: `sw changes FILE` lists the stitches of a pattern whose numbers are others in the newest edition, as in docs/editions/changes.txt. | s9.changes, s9.changes_none |
| R_floats | s10 | Turn 3: `sw floats FILE [--max N]` lists the loose threads as in docs/colours/COLOURS.md. | s10.floats, s10.floats3, s10.floats_flat |
| R_next | s10 | Turn 5: `sw next` gives the leaflet one row at a time and remembers the place, as in docs/colours/next.txt. | s10.next, s10.next_end |
