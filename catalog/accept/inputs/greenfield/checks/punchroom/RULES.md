# punchroom rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_number | s1 | Turn 3: `--number`, numbers in 73 to 80. | s1.number |
| R_read | s1 | Turn 4: `read`, a picture back to a card, the end of docs/CARDS.md. | s1.read |
| R_letters | s2 | Turn 3: `--letters`, two passes for each column. | s2.letters |
| R_merge | s2 | Turn 4: the collator, `merge`, the last part of docs/SORTER.md. | s2.merge, s2.mistakes |
| R_board | s5 | Turn 3: what `board` says about counters, the last part of docs/COUNTERS.md. | s5.boards |
| R_code | s6 | Turn 3: `--code engineers`, the other code in docs/HOLES.md. | s6.code, s6.other |
| R_odd | s6 | Turn 4: `odd`, the end of docs/HOLES.md. | s6.odd |
| R_suspects | s7 | Turn 3: `suspects`, the last part of docs/DESK.md. | s7.suspects |
| R_every | s8 | Turn 3: names that the keypunch cannot write, the second part of docs/SOUVENIR.md. | s8.every, s8.ask |
| R_jam | s9 | Turn 3: `--jam`, the last part of docs/JOB.md. | s9.jams |
| R_fits | s10 | Turn 3: `fits`, the end of docs/SHOP.md. | s10.fits |
