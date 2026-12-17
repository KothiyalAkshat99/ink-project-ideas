# speakboard rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_log | s2 | Turn 3: `run --log FOLDER --day D --from HH:MM` writes what is said into day files. Gone since s9: a refusal passes. | s2.log |
| R_log_once | s7 | Turn 3: with --log what she said is in the log exactly once, whenever the power went. --log is gone since s9. | s7.said_once |
| R_forget | s9 | Turn 3: `forget FOLDER --model FILE` learns from the old day files, deletes them, and survives the plug. | s9.forget, s9.forget_plug, s9.forget_tells |
