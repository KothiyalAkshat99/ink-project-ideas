# fablelock rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_things | s1 | Turn 3: things: take, drop, `things`, and exits that need something. | s1.things |
| R_endings | s1 | Turn 4: endings, good and bad. | s1.ends |
| R_when | s2 | Turn 3: texts that change, `text when` (docs/RULES.md). | s2.texts_that_change, s2.harbour, s2.mill, s2.mill_home |
| R_play_refuses | s3 | Turn 4: `play` of a story with mistakes prints them and does not start. | s3.play_refuses |
| R_undo | s4 | Turn 3: `undo` (docs/CARRY.md). | s4.undo |
| R_once | s4 | Turn 4: `text once` (docs/CARRY.md). | s4.once |
| R_keep | s4 | Turn 5: `--keep FILE` (docs/CARRY.md). | s4.keep |
| R_scripts | s5 | Turn 3: `--scripts DIR`, a shortest script for every trap (docs/PROVE.md). | s5.scripts_souk, s5.scripts_mill, s5.scripts_bazaar |
| R_prove_book | s6 | Turn 3: `prove` of a book, every chapter from every way it can begin (docs/BOOK.md). | s6.prove_nights, s6.hopeless_beginning |
| R_rubbish | s7 | Turn 3: a cache folder full of rubbish is as good as an empty one, without a word about it. | s7.rubbish |
| R_note | s8 | Turn 3: what an old story with `carry` says when it is read. | s8.it_says_so |
| R_late | s9 | Turn 3: `always too late`: an ending or a `do` that something further up always takes first. | s9.second, s9.third |
| R_missing | s10 | Turn 3: `words STORY --lang L`, what is not translated yet (docs/WORDS.md). | s10.missing, s10.missing_french |
| R_type | s10 | Turn 4: `way` and `cmd`: typing in the language too (docs/WORDS.md). | s10.typed_in_darija, s10.typed_in_french |
