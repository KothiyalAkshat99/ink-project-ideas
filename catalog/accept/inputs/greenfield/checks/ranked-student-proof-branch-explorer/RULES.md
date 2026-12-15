# fitchmark rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_finished | s2 | Turn 3: a proof must also be finished: conclusion reached and no subproof left open, with the reason when it is not. | s2.open_subproof, s2.missing_conclusion |
| R_depends | s3 | Turn 3: which premises and open assumptions a line rests on. | s3.depends_inner, s3.depends_discharged, s3.depends_conclusion |
| R_ranges | s4 | Turn 3: a cited range must be one whole, closed subproof that is still available; say what is wrong with it. | s4.inner_closed_range, s4.not_whole, s4.not_whole2, s4.self_range |
| R_late_premise | s4 | Turn 5: a premise written after the proof has started is refused at its line. | s4.premise_late |
| R_derived | s5 | Turn 2: the derived rules DS, MT, DNE and LEM work from week 5. | s5.week5_4_1, s5.week5_4_4, s5.bad_mt |
| R_demorgan | s5 | Turn 5: DeM works in both directions, for ∧ and for ∨. | s5.week5_4_3, s5.week5_4_6 |
| R_new_outcomes | s6 | Turn 3: three more outcomes: NEW ERROR, BROKE EARLIER and NOW WRONG, each with the line. | s6.new_error_later, s6.broke_earlier, s6.made_worse |
| R_unchanged | s6 | Turn 6: a second attempt that differs only in spacing is UNCHANGED. | s6.unchanged |
| R_fresh | s7 | Turn 3: ∀I and ∃E with the fresh-name conditions from her summary; say which name is not fresh. | s7.valid_6_3, s7.valid_6_7, s7.exists_elim_conclusion, s7.exists_elim_name_in_premise, s7.forall_intro_premise, s7.hidden_valid, s7.hidden_bad |
| R_identity | s7 | Turn 5: identity in formulas, =I and =E. | s7.valid_6_4 |
| R_editor_files | s8 | Turn 3: files with a UTF-8 BOM, "1." numbering or Notepad ANSI load too. | s8.bom_numdot, s8.notepad_ansi |
| R_half_points | s9 | Turn 3: half points for exactly one bad line ending in the conclusion (1.5 on 3-point problems). | s9.half_point |
| R_feedback | s9 | Turn 5: one feedback file per submission, in the Moodle folder layout. | s9.feedback_count, s9.feedback_names_line |
| R_long_proof | s10 | Turn 2: the TA's 5,000-line stress proof checks in under two seconds. | s10.long_proof |

Specs per session: s1 5, s2 14, s3 6, s4 15, s5 9, s6 7, s7 12, s8 10, s9 7, s10 10
