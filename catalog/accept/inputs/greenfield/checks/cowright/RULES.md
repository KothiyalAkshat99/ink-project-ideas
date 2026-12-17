# cowright rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person brings it up in that turn).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_move | s1 | Turn 3: `move`, of a line and of a whole scene (docs/PLAY.md, "move"). | s1.move |
| R_read | s1 | Turn 4: `read`: a whole draft from a text file (docs/PLAY.md, "read"). | s1.read |
| R_cast | s2 | Turn 3: `cast`: who has how much, and who can be doubled (docs/PARTS.md, "cast"). | s2.cast, s2.doubled |
| R_both | s3 | Turn 3: two change the same line: both stay, as a and b (docs/TOGETHER.md, "Both"). | s3.both, s3.cast |
| R_choose | s3 | Turn 5: `choose` (docs/TOGETHER.md). | s3.choose |
| R_wait | s4 | Turn 3: what is done in a locked scene waits and is done after the unlock (docs/LOCKS.md). | s4.release |
| R_before | s4 | Turn 5: what was done before the lock was known (docs/LOCKS.md). | s4.before |
| R_many | s5 | Turn 3: a moved scene, a file that was read: one undo (docs/UNDO.md). | s5.many |
| R_redo | s5 | Turn 4: `redo` (docs/UNDO.md, "redo"). | s5.redo, s5.redo_mix |
| R_decide | s6 | Turn 2: `accept` and `decline` (docs/SUGGEST.md). | s6.decide, s6.cutline |
| R_undo | s6 | Turn 4: undo of suggest, accept and decline (docs/SUGGEST.md, end). | s6.undo |
| R_history | s7 | Turn 4: `history` of a line (docs/NOLOCKS.md, "history"). | s7.history |
| R_cut | s7 | Turn 5: `history --cut`. | s7.history_both |
| R_two | s8 | Turn 3: renamed twice, by two people, to a name that exists (docs/NAMES.md). | s8.again, s8.two |
| R_hist8 | s8 | Turn 4: `history` shows the words as they would be shown today (docs/NAMES.md). | s8.history |
| R_undo8 | s8 | Turn 4: undo of a rename. | s8.undo |
| R_mentions | s8 | Turn 5: `mentions` (docs/NAMES.md, end). | s8.mentions |
| R_pack9 | s9 | Turn 3: packs from a tidied folder (docs/YEAR.md, "Packs"). | s9.pack, s9.twotidy, s9.open |
| R_pen | s10 | Turn 3: no number twice: a new pen after damage (docs/BROKEN.md). | s10.van, s10.gap, s10.tidied |
| R_rescue | s10 | Turn 5: `rescue` (docs/BROKEN.md, end). | s10.rescue |
| R_twice | s10 | Turn 4: one id, two contents. | s10.twice |
