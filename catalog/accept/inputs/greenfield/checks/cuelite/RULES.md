# cuelite rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_artnet | s1 | Turn 6: ArtDmx as docs/ARTNET.md says: `--artnet FILE` on render dumps the packets back to back, `run --artnet-to ADDRESS` sends them live, and the README carries the Art-Net credit. | s1.artnet_dump, s1.artnet_wrap, s1.artnet_two_universes, s1.artnet_credit |
| R_script | s1 | Turn 2: `--script FILE` on render with GO, BACK and GOTO as docs/PLAYBACK.md says. | s1.evening_frames, s1.evening_fades, s1.second_show |
| R_log | s1 | Turn 5: `--log FILE` lists the cues that started and the commands that were ignored, as docs/PLAYBACK.md says. | s1.evening_log, s1.second_log |
| R_print | s2 | Turn 3: `print` from an effect goes to the log (`--log FILE`) as docs/EFFECTS.md says. | s2.hall_log |
| R_stop | s2 | Turn 4: a script that does not compile or raises an error is stopped for its cue as docs/EFFECTS.md says, with its line in the log. | s2.second_frames, s2.second_log |
| R_at | s5 | Turn 3: `render ... --at INSTANT` as docs/SCHEDULE.md says: the schedule starts the cues, and the engine comes up as after a power cut. | s5.spring_change_log, s5.monday_restart |
| R_cap | s5 | Turn 4: the cap of the schedule section holds on the output between its two times, whatever cue or effect runs. | s5.permit_night_frames, s5.permit_night_channels, s5.spring_change_frames, s5.autumn_change |
| R_upgrade | s9 | Turn 3: `cuelite upgrade OLD --out NEW` writes a format 1 show as format 2 as docs/SHOW2.md says; the result plays the same frames. | s9.upgrade_foyer, s9.upgraded_plays_the_same, s9.upgrade_hall |
| R_stacklog | s10 | Turn 3: log lines name the stack as docs/STACKS.md says, and the schedule works per stack. | s10.house_log, s10.one_stack_log |
