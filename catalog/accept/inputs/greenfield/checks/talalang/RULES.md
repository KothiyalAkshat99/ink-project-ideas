# talalang rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_strokes | s1 | Turn 3: `tala strokes FILE --cycles N` prints the list of strokes as the last part of docs/theka/THEKA.md says: exact matras, sample to the nearest. | s1.list_teental, s1.list_dadra, s1.list_ektal, s1.list_short |
| R_badbar | s1 | Turn 5: a vibhag bar that does not stand where a vibhag begins is refused with a message and nothing is written. | s1.bad_bar |
| R_only | s2 | Turn 3: `--only NAMES` and `--mute NAMES` choose layers, for render and for strokes. | s2.only, s2.mute |
| R_human | s2 | Turn 4: `human MS seed N` moves every stroke by chance by at most MS ms; the same seed gives the same file again. | s2.human_near, s2.human_again, s2.human_moves |
| R_functions | s3 | Turn 3: khali( ), double( ), rev( ) and tihai( , ) as docs/language/LANGUAGE.md describes them, with their own mistakes. | s3.mukhra, s3.functions_deep, s3.function_mistakes |
| R_steps | s4 | Turn 3: `tempo T from cycle N` changes the tempo on the sam of cycle N. | s4.steps_list, s4.steps_heard |
| R_where | s4 | Turn 5: `tala where FILE TIME` prints the cycle and the matra in which that moment falls. | s4.where |
| R_bangla | s5 | Turn 3: `--names TABLE` writes the bols as the table says, for example in Bengali script. | s5.ektal_bangla |
| R_lean | s7 | Turn 3: `lean MATRA +MSms` plays everything written in that matra that much late or early, in every layer and cycle (docs/lean/LEAN.md). | s7.lean, s7.lean_heard |
| R_taps | s7 | Turn 5: `tala lean TAPS.csv` prints the lean lines from measured taps: the plain average per matra, a tenth of a ms, half away from zero, none for 0.0. | s7.taps, s7.taps_halves |
| R_log | s8 | Turn 3: `--log FILE` writes one line per save: on which cycle it took effect, which layers changed, are new or gone, or where the mistake is. | s8.log, s8.log_seam |
| R_limits | s9 | Turn 3: a line that makes more than 100,000 strokes is a mistake at the `*`, brackets more than 64 deep at the 65th; exactly that many are fine. | s9.too_much_million, s9.too_much_in_steps, s9.too_much_deep, s9.too_much_only_brackets, s9.sixty_deep, s9.exactly_the_limit |
| R_stems | s10 | Turn 4: `tala stems FILE --cycles N --out DIR` writes one WAV per layer, DIR/<layer>.wav, that add up to the whole. | s10.stems |
