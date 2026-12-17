# chiproll rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_instruments | s1 | Turn 3: instruments with volume and arp lists, as in docs/song/instruments.txt. | s1.lists, s1.lists_wrong |
| R_wav | s1 | Turn 4: `./chiproll wav`, as in docs/song/wav.txt. | s1.wav |
| R_noise | s2 | Turn 3: drums with noise and tone lists, as in docs/effects/noise.txt. | s2.ferry, s2.drums, s2.hiss |
| R_pan | s2 | Turn 5: `pan`, two channels in the WAV file, as in docs/effects/pan.txt (until s8). | s2.pan, s2.pan_log |
| R_time | s3 | Turn 4: `./chiproll time`, as in docs/timing/time.txt. | s3.times |
| R_commands | s4 | Turn 3: commands with a colon (rows, patterns, order, instruments, tempo), as in docs/editor/commands.txt. | s4.commands |
| R_history | s5 | Turn 4: `:history` lists the steps, as in docs/undo/history.txt. | s5.history |
| R_midi | s6 | Turn 3: `./chiproll midi`, as in docs/mml/midi.txt. | s6.midi, s6.midi_to |
| R_unpack | s7 | Turn 3: `./chiproll unpack`, as in docs/pack/unpack.txt. | s7.unpack, s7.torn |
| R_voice | s8 | Turn 3: `wav --voice`, as in docs/mono/voice.txt. | s8.voice |
| R_upgrade | s9 | Turn 3: `./chiproll upgrade`, as in docs/format2/upgrade.txt. | s9.upgrade |
| R_set | s10 | Turn 3: `./chiproll set`, several songs as one log, as in docs/roll/set.txt. | s10.evening |
