# glossline rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_uses | s2 | Turn 3: `uses WORD` and `ask` as docs/USES.md describes. | s2.uses_nelori, s2.uses_e, s2.uses_two, s2.ask |
| R_own | s2 | Turn 5: `own REF N MEANING` gives one piece of one sentence its own meaning, kept in `\go`. Gone since s7: a refusal passes. | s2.own |
| R_lesson | s3 | Turn 3: `lesson REF... --out F.wav`: each sentence twice with silences, as docs/SOUND.md says. | s3.lesson, s3.lesson_few |
| R_undo | s4 | Turn 3: `undo` and `redo`, back to the same bytes. | s4.undo_all, s4.back_and_forth, s4.forth_said |
| R_bislama | s5 | Turn 3: `booklet --bislama`: Bislama first, our words behind it. | s5.bislama |
| R_respell | s8 | Turn 3: `respell` writes words, pieces and sentences with the letters of the first column. | s8.respell, s8.respell_said, s8.respell_back |
| R_sense | s9 | Turn 3: `sense ID GE --take PLACES` adds a meaning and moves sentences to it; 17.2 works wherever a number is taken. | s9.sense, s9.sense_uses, s9.sense_booklet |
