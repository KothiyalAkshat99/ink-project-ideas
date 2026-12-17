# cardcalc rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_words | s1 | Turn 3: his own words for keys, as in docs/keys/words.txt (until s6, when they go). | s1.words |
| R_gsb | s2 | Turn 4: `GSB` and the three calls the machine remembers, as in docs/programs/calls.txt. | s2.calls |
| R_inside | s3 | Turn 3: `kidlat inside "KEYS"` shows all twelve digits of the stack, as in docs/service/inside.txt. | s3.numbers, s3.loan, s3.stack |
| R_list | s4 | Turn 3: `kidlat card list`, as in docs/cards/list.txt. | s4.list |
| R_prp | s5 | Turn 4: `PRP` prints the program memory, as in docs/printer/list.txt. | s5.listing |
| R_convert | s6 | Turn 3: `kidlat convert OLD --out NEW` for his old files, as in docs/legends/convert.txt. | s6.convert, s6.convert_program, s6.convert_there |
| R_look | s7 | Turn 3: `kidlat card look` shows all blocks, new, old and broken, as in docs/pulled/look.txt. | s7.look, s7.look_scratched |
| R_same | s8 | Turn 3: `kidlat same A.prog B.prog`, as in docs/newsletter/same.txt. | s8.same |
| R_when | s9 | Turn 4: `when 05` goes back to the last change of a register, or of X, as in docs/steps/when.txt. | s9.when |
| R_time | s10 | Turn 3: `kidlat time`: how long the real one would have needed, as in docs/short/time.txt. | s10.time |
