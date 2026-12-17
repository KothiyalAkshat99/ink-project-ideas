# foleybox rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_errors | s1 | Turn 3: a wrong patch: exit 2, no WAV, and FILE:LINE: on stderr, as in docs/patch/errors.txt. | s1.mistakes |
| R_echo | s2 | Turn 4: `echo MS PERCENT`, one line for the whole patch, as in docs/sounds/echo.txt. | s2.echo |
| R_play | s3 | Turn 4: `foley play SCRIPT --patches DIR --out FILE.wav` mixes a little script, as in docs/variation/play.txt. | s3.play |
| R_priority | s4 | Turn 3: the fourth column is a priority, as in docs/voices/priority.txt. | s4.priority |
| R_list | s5 | Turn 3: `foley bank --list FILE.fbk`, as in docs/bank/list.txt. | s5.list |
| R_old | s6 | Turn 3: `foley old DIR` lists the patches that had an echo, as in docs/rooms/old.txt. | s6.old |
| R_distance | s7 | Turn 3: `foley distance A.wav B.wav` prints the distance, as in docs/match/distance.txt. | s7.distance_near, s7.distance_long |
| R_over | s8 | Turn 3: `--over PEAK` lists only what is louder and exits with 1, as in docs/levels/over.txt. | s8.over, s8.over_none |
| R_pulse | s9 | Turn 3: `wave pulse N` in format 2, as in docs/format2/pulse.txt. | s9.pulse, s9.pulse_old |
| R_loop | s10 | Turn 3: `--loop`: the file is as long as the scene and its end goes on at its beginning, as in docs/scene/loop.txt. | s10.loop |
