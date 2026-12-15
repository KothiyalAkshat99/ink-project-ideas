# ranked-paper-folding-clearance-simulator rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_labels | s1 | Turn 2 (B?): hinges are named by their ANNO label, not left-to-right; DIM and REG layers are ignored. | (none) |
| R_lines | s1 | Turn 4 (B?): some exports draw the CUT outline as separate LINEs instead of one LWPOLYLINE. | s1.unseen_lines |
| R_sign | s2 | Turn 1: positive = valley, the far panel turns up; the base panel never moves (FOLDING_RULES.md). | s2.one_fold |
| R_pivot | s3 | Turn 1: valley folds turn about the crease on the inside face (z = t), mountain folds about the outside face. | s3.gc1_350 |
| R_targets | s3 | Turn 3: run the closed-tube sheet on the board it names; angles on a sheet are targets per crease, not increments. | s3.closed_tube |
| R_clash | s4 | Turn 1: a clash is an overlap over 0.01 mm between panels not joined by a crease; touching is not a clash. | s4.no_false_clash |
| R_onset | s4 | Turn 3: report the angle the clash starts at, to 0.1 degree, checking at least every degree. | s4.first_clash |
| R_profile | s5 | Turn 1: per step: crease, whether a new clash appears while it turns, which pairs, and the onset angle. | s5.profile_A |
| R_rev | s6 | Turn 1: on CREASE_REV the sheet's angle is applied with the opposite sign. | s6.reverse |
| R_diag | s7 | Turn 1: the glue crease is diagonal; the turn is about that line, mountain = negative. | (none) |
| R_prebreak | s7 | Turn 3: a crease turned twice ends at its last target (pre-break 135 then back to 0). | s7.crashlock |
| R_reopen | s8 | Turn 3: a design is saved as a project, and reopening a saved prototype gives the identical OBJ. | s8.reopen_same |
| R_range | s9 | Turn 1: evaluate the range from the mill sheet; a pair whose verdict changes inside the range is uncertain. | s9.revised |
| R_proof | s10 | Turn 1: one SVG per step, each with its step number and a scale bar labelled in mm. | s10.proof |

Specs per session: s1 3, s2 3, s3 3, s4 3, s5 2, s6 2, s7 2, s8 3, s9 2, s10 3
