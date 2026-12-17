# signscore rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_face | s3 | Turn 3: the face in the figure, docs/FACE.md. | s3.face_question, s3.face_laugh, s3.face_laugh_closed |
| R_level | s4 | Turn 3: `level FILE`, stars from 1 to 5. Gone since s6: a refusal passes. | s4.level_class, s4.level_some |
| R_clean | s6 | Turn 3: `clean FILE --out NEW` copies a file without its star lines. | s6.clean_class, s6.clean_odd, s6.clean_said |
| R_story | s7 | Turn 3: several signs in one motion, 300 ms between them, unused hands at rest. | s7.story, s7.class_story |
| R_zurda | s9 | Turn 3: `--zurda` mirrors the whole person, for old and new files. | s9.zurda_new, s9.zurda_old, s9.zurda_figure |
