# ranked-publication-errata-dependency-map rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_matrix | s1 | Turn 4: which ids are in which editions, as a matrix | s1.matrix |
| R_editions | s1 | Turn 2: editions 2 and 3 are indexed too, each with the section numbers and appendix letter it was printed with. | s1.ed2_numbering, s1.ed3_numbering |
| R_problems | s1 | Turn 5: an anchor used twice and an include whose file is missing are reported with their places, and the rest is still indexed. | s1.broken_edition |
| R_roundtrip | s2 | Turn 5: the register keeps her hand-written comments when the tool writes it. | s2.comment_survives |
| R_merge | s2 | Turn 3: reports about the same error become one correction with all their report ids; a report about an error already in the log joins that entry. | s2.torque_reports_merged, s2.one_correction_for_torque, s2.existing_teflon |
| R_unplaced | s2 | Turn 4: reports that cannot be placed are listed with the cited section, not guessed. | s2.unresolved |
| R_second | s3 | Turn 4: the corrections of the old log are searched too, the 2021 bend radius with its table row among them. | s3.bend_radius |
| R_derived | s4 | Turn 3: the lbf·ft values next to a use belong to the correction (85 N·m = 63 lbf·ft), and `erratum apply` previews the fix line by line. | s4.derived_values, s4.m10_untouched |
| R_apply | s5 | Turn 3: `erratum apply --write` changes all places of a change set together or none. | s5.applied_all |
| R_quickref | s6 | Turn 4: the preview replaces the wrapped sentence whole and the quick reference follows the approved wording. | s6.wrapped_sentence |
| R_approve | s6 | Turn 2: one proposal is approved with who and when, the other becomes superseded, a second approval on the same sentence is refused. | s6.approve_supersedes, s6.second_approval_refused |
| R_stillwrong | s7 | Turn 2: approved before the cut-off but the source still has the error: "listed as fixed, still wrong". | s7.status_e_2021_01_ed2p2, s7.status_e_2023_01_ed3p1 |
| R_oop | s7 | Turn 3: printings out of print say so and never show open. | s7.status_e_2025_01_ed1p2 |
| R_number | s8 | Turn 3: the moved passage is shown with its new printed section number. | s8.section_number |
| R_refind | s8 | Turn 3: on the current tree of the Git edition the uses are found again in their new places. | s8.uses_after_move |
| R_xrefs | s8 | Turn 4: cross-references that still point at the old anchor are listed with their places. | s8.broken_xrefs |
| R_write | s9 | Turn 2: the batch is written in approval order, a fix that builds on an earlier one after it, and a second run changes nothing. | s9.batch_write, s9.chained_fix, s9.second_run_noop |
| R_speed | s9 | Turn 3: the whole batch runs in seconds. | s9.speed |
| R_plain | s10 | Turn 5: plain AsciiDoc output only, no HTML. | s10.no_html |
| R_oldreport | s10 | Turn 3: `erratum report --csv` is removed and points to `publish`. | s10.old_report_removed |
| R_printer | s10 | Turn 4: the printer's change list for ed3 printing 3: file:line, old text, new text. | s10.printer_list |

Specs per session: s1 6, s2 6, s3 5, s4 4, s5 3, s6 4, s7 5, s8 4, s9 5, s10 5 (total 47).
